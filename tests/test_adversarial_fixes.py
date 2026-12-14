"""对抗审核发现的取消、完整译文、上下文和 Qt 生命周期回归。"""

import ctypes as C
import gc
import os
import threading
import unittest
import warnings
import weakref
from unittest.mock import Mock, patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
from PySide6.QtCore import QCoreApplication, QEvent
from PySide6.QtWidgets import QApplication

from app.config import DEFAULTS
from app.latest_frame_buffer import FramePacket
from app.main import App
from app.ocr_engine import OcrLine
from app.storage import Storage
from app.translation_runtime.contracts import (
    IncompleteTranslationError, TranslationContextError, TranslationRequest, TranslationResult,
)
from app.translation_runtime.llama_native import LlamaNativeBackend
from app.translation_runtime.prompts import clean_output
from app.translation_runtime.router import TranslationRouter
from app.window_watcher import WindowWatcher


class NativeContextTests(unittest.TestCase):
    def backend(self, max_tokens, token_count):
        backend = LlamaNativeBackend("runtime/llama-native", dict(DEFAULTS, max_tokens=max_tokens))
        backend._model = backend._ctx = 1
        backend._prompt = Mock(return_value=b"prompt")
        dll = Mock()
        dll.llama_n_ctx.return_value = 2048
        dll.llama_tokenize.side_effect = (
            lambda vocab, text, length, tokens, capacity, *args:
            token_count if capacity >= token_count else -token_count
        )
        dll.llama_decode.return_value = 0
        dll.llama_sampler_sample.return_value = 1
        dll.llama_vocab_is_eog.return_value = False

        def token_piece(vocab, token, buffer, *args):
            C.memmove(buffer, b"x", 1)
            return 1

        dll.llama_token_to_piece.side_effect = token_piece
        backend._dll = dll
        return backend

    def test_large_output_presets_use_remaining_context(self):
        request = TranslationRequest("Hello", "自动", "简体中文", "ai", "model", 0, lambda: False)
        for max_tokens in (512, 2048, 4096, 8192):
            with self.subTest(max_tokens=max_tokens):
                backend = self.backend(max_tokens, 2046)
                self.assertEqual(backend.translate(request).text, "xx")
                self.assertEqual(backend._dll.llama_sampler_sample.call_count, 2)

    def test_prompt_without_output_space_raises_typed_context_error(self):
        backend = self.backend(8192, 2048)
        request = TranslationRequest("Hello", "自动", "简体中文", "ai", "model", 0, lambda: False)
        with self.assertRaises(TranslationContextError):
            backend.translate(request)
        backend._dll.llama_decode.assert_not_called()


class _RouterTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qapp = QApplication.instance() or QApplication([])

    def setUp(self):
        self.storage = Storage(":memory:")
        self.router = TranslationRouter(dict(DEFAULTS), self.storage)
        self.router._ai.preload = Mock()
        self.router._ai.close = Mock()
        self.router.preload()

    def tearDown(self):
        self.router.close()
        self.storage.close()

    @staticmethod
    def result(request, text):
        return TranslationResult(text, request.source_language, request.target_language,
                                 request.mode, request.model_id, request.session_version)


class RouterCompletenessTests(_RouterTestCase):
    def test_chinese_context_error_splits_source(self):
        seen = []

        def infer(request):
            seen.append(request.text)
            if len(request.text) > 256:
                raise TranslationContextError("翻译提示超过 llama.cpp 上下文上限")
            return self.result(request, "part")

        self.router._ai.translate = Mock(side_effect=infer)
        source = "汉" * 500
        self.assertEqual(self.router.translate(source), "part\npart")
        self.assertEqual(seen, [source, source[:250], source[250:]])

    def test_empty_fragment_is_not_cached_as_whole_source(self):
        source = "A" * 350 + " " + "B" * 350
        self.router._ai.translate = Mock(side_effect=lambda request: self.result(
            request, "甲" if request.text.startswith("A") else ""
        ))
        with self.assertRaises(IncompleteTranslationError):
            self.router.translate(source)
        self.assertEqual(self.storage.count_translation_cache(), 0)
        self.router._ai.translate.side_effect = lambda request: self.result(
            request, "甲" if request.text.startswith("A") else "乙"
        )
        self.assertEqual(self.router.translate(source), "甲\n乙")
        calls = self.router._ai.translate.call_count
        self.assertEqual(self.router.translate(source), "甲\n乙")
        self.assertEqual(self.router._ai.translate.call_count, calls)

    def test_old_incomplete_cache_namespace_is_not_reused(self):
        model = f"{self.router.model_id}:source=自动"
        self.router.cache.put("Hello", "简体中文", model, "local-ai-v1", "残缺旧结果")
        # v2 提示词会让 HY-MT 混入说明文字，升级后不得复用
        self.router.cache.put("Hello", "简体中文", model, "local-ai-v2", "简体中文译文：你好")
        self.router._ai.translate = Mock(side_effect=lambda request: self.result(request, "完整新结果"))
        self.assertEqual(self.router.translate("Hello"), "完整新结果")
        self.router._ai.translate.assert_called_once()


class LiveCompletenessTests(_RouterTestCase):
    def run_frames(self, mode, texts, on_create=None):
        watcher = WindowWatcher(Mock(), self.router, dict(DEFAULTS), region=(0, 0, 64, 32),
                                profile="region", display_mode=mode)
        self.addCleanup(watcher.deleteLater)
        if on_create is not None:
            on_create(watcher)
        frames = iter(texts)
        current = {"text": ""}

        def packet(timeout=None):
            try:
                text, revision = next(frames)
            except StopIteration:
                watcher._running = False
                watcher._consumer_stop_event.set()
                return None
            current["text"] = text
            watcher._content_revision = revision
            frame = np.full((32, 64, 3), revision, dtype=np.uint8)
            return FramePacket(frame, epoch=revision, has_changed=True, changed_ratio=1.0,
                               work_revision=revision, content_revision=revision)

        watcher._frame_buffer.get = packet
        watcher._recognize_live_lines = Mock(side_effect=lambda *args: [
            OcrLine(line, .99, (0, i * 12, 20, i * 12 + 10))
            for i, line in enumerate(current["text"].splitlines())
        ])
        watcher._result_manager.dispatch_replacement = Mock(return_value=True)
        watcher._result_manager.dispatch_subtitle = Mock(return_value=True)
        watcher._result_manager.dispatch_history = Mock(return_value=True)
        watcher._inference_loop()
        return watcher

    def test_lines_are_shown_one_by_one_and_empty_line_falls_back_to_source(self):
        self.router._ai.translate = Mock(side_effect=lambda request: self.result(
            request, "你好" if request.text == "Hello" else ""
        ))
        watcher = self.run_frames("subtitle", [("Hello\nWorld", 1)] * 10)
        # 每行只翻译一次，空译文不重试
        self.assertEqual([c.args[0].text for c in self.router._ai.translate.call_args_list],
                         ["Hello", "World"])
        shown = [c.args[0] for c in watcher._result_manager.dispatch_subtitle.call_args_list]
        self.assertEqual(shown, ["你好", "你好\nWorld"])
        history = watcher._result_manager.dispatch_history
        history.assert_called_once()
        self.assertEqual(history.call_args.args[:2], ("Hello\nWorld", "你好\nWorld"))

    def test_replace_mode_translates_wrapped_lines_as_one_paragraph(self):
        self.router._ai.translate = Mock(side_effect=lambda request: self.result(request, "你好世界"))
        watcher = self.run_frames("replace", [("Hello\nWorld", 1)] * 10)
        # 两行紧挨、左对齐、等高：合成一段只翻译一次
        self.assertEqual([c.args[0].text for c in self.router._ai.translate.call_args_list],
                         ["Hello World"])
        payload = watcher._result_manager.dispatch_replacement.call_args.args[0]
        self.assertEqual([block.text for block in payload.blocks], ["你好世界"])
        self.assertEqual(payload.blocks[0].rect, (0, 0, 20, 22))
        watcher._result_manager.dispatch_history.assert_called_once()

    def test_changed_line_only_retranslates_that_line_and_keeps_others_visible(self):
        words = {"A": "甲", "B": "乙", "C": "丙", "X": "叉"}
        seen = []

        def infer(request):
            seen.append(request.text)
            return self.result(request, words[request.text])

        self.router._ai.translate = Mock(side_effect=infer)
        watcher = self.run_frames("subtitle", [("A\nB\nC", 1)] * 3 + [("A\nX\nC", 2)] * 3)
        # 第二屏只有中间一行变化：模型只翻译这一行；先显示缓存命中的第 1、3 行再补上第 2 行
        self.assertEqual(seen, ["A", "B", "C", "X"])
        shown = [c.args[0] for c in watcher._result_manager.dispatch_subtitle.call_args_list][-2:]
        self.assertEqual(shown, ["甲\n丙", "甲\n叉\n丙"])

    def test_background_changes_during_translation_do_not_interrupt_or_drop(self):
        # 视频字幕：文字不变而背景每帧变化，截屏线程在翻译期间不断推进内容版本
        holder = {}

        def infer(request):
            watcher = holder["watcher"]
            watcher._content_revision += 1
            return self.result(request, {"Hello": "你好", "World": "世界"}[request.text])

        self.router._ai.translate = Mock(side_effect=infer)
        frames = [("Hello\nWorld", rev) for rev in range(1, 30, 2)]
        watcher = self.run_frames("subtitle", frames, on_create=lambda w: holder.update(watcher=w))
        # 一次翻完，不因像素变化中断重来
        self.assertEqual([c.args[0].text for c in self.router._ai.translate.call_args_list],
                         ["Hello", "World"])
        calls = watcher._result_manager.dispatch_subtitle.call_args_list
        self.assertEqual([c.args[0] for c in calls], ["你好", "你好\n世界"])
        watcher._result_manager.dispatch_history.assert_called_once()
        # 界面守卫：此时内容版本已远超派发时的版本，但同一世代的译文仍应显示
        app = App.__new__(App)
        app._watch_session_id = 1
        app._watcher = watcher
        app._watch_paused = False
        app._watch_display_mode = "subtitle"
        app.subtitle = Mock()
        app.log = Mock()
        text, gen_id = calls[-1].args[:2]
        app._on_watch_subtitle_guarded(text, 1, watcher, gen_id)
        app.subtitle.set_text.assert_called_once_with("你好\n世界")

    def test_frames_captured_before_reset_are_skipped_without_ocr(self):
        self.router._ai.translate = Mock(side_effect=lambda request: self.result(request, "新"))
        # 最近一次重置发生在内容版本 5：版本 3 的帧是重置前截取的旧帧
        watcher = self.run_frames("subtitle", [("Old", 3)] * 2 + [("New", 6)] * 3,
                                  on_create=lambda w: setattr(w, "_reset_revision", 5))
        self.assertEqual([c.args[0].text for c in self.router._ai.translate.call_args_list], ["New"])
        # 旧帧不做识别；重置后首帧识别一次，其后相同画面按静止帧跳过
        self.assertEqual(watcher._recognize_live_lines.call_count, 1)

    def test_changed_line_only_with_local_cache_disabled(self):
        # 关闭“保存本地翻译缓存”时，仍靠本次监视的内存记录只翻译变化的行，且不写入硬盘缓存
        self.router._cfg["translation_cache_enabled"] = False
        words = {"A": "甲", "B": "乙", "C": "丙", "X": "叉"}
        seen = []

        def infer(request):
            seen.append(request.text)
            return self.result(request, words[request.text])

        self.router._ai.translate = Mock(side_effect=infer)
        watcher = self.run_frames("subtitle", [("A\nB\nC", 1)] * 3 + [("A\nX\nC", 2)] * 3)
        self.assertEqual(seen, ["A", "B", "C", "X"])
        shown = [c.args[0] for c in watcher._result_manager.dispatch_subtitle.call_args_list]
        self.assertEqual(shown[-2:], ["甲\n丙", "甲\n叉\n丙"])
        self.assertEqual(self.storage.count_translation_cache(), 0)

    def test_fully_cached_screen_is_shown_in_one_dispatch_without_model(self):
        self.router._ai.translate = Mock(side_effect=lambda request: self.result(
            request, {"Hello": "你好", "World": "世界"}[request.text]
        ))
        watcher = self.run_frames("subtitle", [("Hello\nWorld", 1)] * 3 + [("World", 2)] * 3
                                  + [("Hello\nWorld", 3)] * 3)
        self.assertEqual(self.router._ai.translate.call_count, 2)
        shown = [c.args[0] for c in watcher._result_manager.dispatch_subtitle.call_args_list]
        # 回到已翻译过的画面时一次显示完整译文，不再逐行重建
        self.assertEqual(shown[-2:], ["世界", "你好\n世界"])

    def test_untranslated_frame_shows_source_without_history(self):
        self.router._ai.translate = Mock(side_effect=lambda request: self.result(
            request, "旧译文" if request.text == "Previous" else ""
        ))
        watcher = self.run_frames("subtitle", [("Previous", 1)] + [("Untranslated", 2)] * 10)
        self.assertEqual([c.args[0].text for c in self.router._ai.translate.call_args_list],
                         ["Previous", "Untranslated"])
        self.assertEqual(watcher._result_manager.dispatch_subtitle.call_args.args[0], "Untranslated")
        self.assertEqual(watcher._result_manager.dispatch_history.call_count, 1)

    def test_pause_mid_batch_drops_remaining_lines_and_retranslates(self):
        holder, seen = {}, []

        def infer(request):
            seen.append(request.text)
            if len(seen) == 1:
                # 翻译第一行途中用户暂停/切换语言：会话被轮换
                holder["watcher"]._rotate_translation_session()
            return self.result(request, {"Hello": "你好", "World": "世界"}[request.text])

        self.router._ai.translate = Mock(side_effect=infer)
        watcher = self.run_frames("subtitle", [("Hello\nWorld", 1)] * 10,
                                  on_create=lambda w: holder.update(watcher=w))
        # 被取消的第一批不显示；下一帧重新翻译并完整显示
        self.assertEqual(seen, ["Hello", "Hello", "World"])
        dispatch = watcher._result_manager.dispatch_subtitle
        self.assertEqual(dispatch.call_args.args[0], "你好\n世界")
        self.assertEqual(dispatch.call_count, 2)
        watcher._result_manager.dispatch_history.assert_called_once()

    def test_translation_error_shows_source_then_retries_next_frame(self):
        calls = []

        def infer(request):
            calls.append(request.text)
            if len(calls) == 1:
                raise RuntimeError("模型尚未加载完")
            return self.result(request, "你好")

        self.router._ai.translate = Mock(side_effect=infer)
        watcher = self.run_frames("subtitle", [("Hello", 1)] * 10)
        self.assertEqual(calls, ["Hello", "Hello"])
        shown = [c.args[0] for c in watcher._result_manager.dispatch_subtitle.call_args_list]
        self.assertEqual(shown, ["Hello", "你好"])
        watcher._result_manager.dispatch_history.assert_called_once()


class WordResultTests(unittest.TestCase):
    def test_latest_selection_wins_even_when_older_worker_finishes_last(self):
        app = App.__new__(App)
        app._word_request_id = 0
        app._quitting = False
        app._word_selection_service = Mock(is_busy=False)
        app._ensure_translation_ready = Mock(return_value=True)
        app.translate_win = Mock(target_language="简体中文")
        app.ocr, app.translator, app.log = Mock(), Mock(), Mock()
        app.cfg = {"history_enabled": False}
        app._run_worker, app._show_error = Mock(), Mock()
        first, second = Mock(), Mock()
        with patch("app.main.OcrTranslateWorker", side_effect=[first, second]):
            for text in ("A", "B"):
                app._word_translate()
                app._on_word_text_ready(text, 1, 2)
        second.finished_ok.connect.call_args.args[0]("B", "乙")
        first.finished_ok.connect.call_args.args[0]("A", "甲")
        first.failed.connect.call_args.args[0]("旧错误")
        app.translate_win.target_language = "English"
        second.failed.connect.call_args.args[0]("已换语言")
        app._show_error.assert_not_called()
        app.translate_win.show_result.assert_called_once_with("B", "乙", 13, 18)


class WatcherLifetimeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qapp = QApplication.instance() or QApplication([])

    def test_stopped_watcher_and_internal_bridges_are_destroyed(self):
        app = App.__new__(App)
        app._retired_watchers = []
        app._stopping_watch = False
        app.qapp = self.qapp
        app.log = Mock()
        watcher = WindowWatcher(Mock(), Mock(), {}, region=(0, 0, 64, 32))
        seen = []
        watcher.subtitle_ready[str, int].connect(
            lambda text, gen, w=watcher: seen.append(text)
        )
        watcher._running = False
        watcher.start()
        self.assertTrue(watcher.wait(3000))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            self.assertTrue(app._join_watcher(watcher))
        watcher.subtitle_ready[str, int].emit("late", 1)
        self.assertEqual(seen, [])
        watcher_ref, result_ref = weakref.ref(watcher), weakref.ref(watcher.result_manager)
        del watcher
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        self.qapp.processEvents()
        gc.collect()
        self.assertIsNone(watcher_ref())
        self.assertIsNone(result_ref())

    def test_retired_watcher_is_destroyed_after_thread_finishes(self):
        entered, release = threading.Event(), threading.Event()

        class HeldWatcher(WindowWatcher):
            def run(self):
                entered.set()
                release.wait(3)

        app = App.__new__(App)
        app._retired_watchers = []
        watcher = HeldWatcher(Mock(), Mock(), {}, region=(0, 0, 64, 32))
        watcher.start()
        try:
            self.assertTrue(entered.wait(1))
            app._stopping_watch = False
            app.log = Mock()
            with warnings.catch_warnings(), patch.object(watcher, "wait", side_effect=AssertionError):
                warnings.simplefilter("ignore", RuntimeWarning)
                self.assertFalse(app._join_watcher(watcher))
            self.assertIn(watcher, app._retired_watchers)
            self.assertIsNot(getattr(watcher, "_delete_scheduled", False), True)
        finally:
            release.set()
            self.assertTrue(watcher.wait(3000))
        watcher_ref = weakref.ref(watcher)
        self.qapp.processEvents()
        self.assertEqual(app._retired_watchers, [])
        del watcher
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        gc.collect()
        self.assertIsNone(watcher_ref())


class DialogueCleaningTests(unittest.TestCase):
    def test_normal_dialogue_prefixes_are_preserved(self):
        for text in ("Of course I can help you.", "没问题，我明天会到。", "Sure, I'll come.",
                     "当然可以。", "好的\n我们明天见。", "Sure translation is difficult."):
            with self.subTest(text=text):
                self.assertEqual(clean_output(text), text)
