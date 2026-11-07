# -*- coding: utf-8 -*-
"""统一 UI 主题、颜色令牌和动态样式。"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QSizeGrip, QWidget


THEME_DARK = "dark"
THEME_LIGHT = "light"


@dataclass(frozen=True)
class ThemeColors:
    """所有窗口共享的主题令牌。颜色值使用 Qt stylesheet 格式。"""

    mode: str
    panel_bg: str
    panel_border: str
    settings_panel_bg: str
    card_bg: str
    card_border: str
    text: str
    text_muted: str
    text_subtle: str
    text_disabled: str
    field_bg: str
    field_border: str
    field_border_focus: str
    field_focus_bg: str
    button_bg: str
    button_hover: str
    button_pressed: str
    button_checked: str
    button_checked_border: str
    dropdown_bg: str
    dropdown_fg: str
    dropdown_selection_bg: str
    dropdown_selection_fg: str
    menu_bg: str
    menu_border: str
    tooltip_bg: str
    tooltip_border: str
    control_bg: str
    control_border: str
    scrollbar_bg: str
    scrollbar_handle: str
    scrollbar_handle_hover: str
    grip_rgb: tuple[int, int, int]
    grip_alphas: tuple[int, int, int]
    panel_rgb: tuple[int, int, int, int]
    text_rgb: tuple[int, int, int, int]
    muted_rgb: tuple[int, int, int, int]
    field_rgb: tuple[int, int, int, int]
    accent_rgb: tuple[int, int, int, int]
    border_rgb: tuple[int, int, int, int]

    def qcolor(self, value: tuple[int, int, int, int]) -> QColor:
        return QColor(*value)


_DARK = ThemeColors(
    mode=THEME_DARK,
    panel_bg="rgba(18, 22, 30, 235)",
    panel_border="rgba(255, 255, 255, 28)",
    settings_panel_bg="rgba(16, 20, 28, 246)",
    card_bg="rgba(255, 255, 255, 8)",
    card_border="rgba(255, 255, 255, 16)",
    text="#ffffff",
    text_muted="rgba(255, 255, 255, 170)",
    text_subtle="rgba(255, 255, 255, 120)",
    text_disabled="rgba(255, 255, 255, 80)",
    field_bg="rgba(255, 255, 255, 20)",
    field_border="rgba(255, 255, 255, 45)",
    field_border_focus="rgba(0, 150, 255, 180)",
    field_focus_bg="rgba(0, 0, 0, 60)",
    button_bg="rgba(255, 255, 255, 30)",
    button_hover="rgba(255, 255, 255, 52)",
    button_pressed="rgba(255, 255, 255, 18)",
    button_checked="rgba(0, 140, 255, 180)",
    button_checked_border="rgba(0, 180, 255, 220)",
    dropdown_bg="#191d26",
    dropdown_fg="#ffffff",
    dropdown_selection_bg="rgba(0, 140, 255, 180)",
    dropdown_selection_fg="#ffffff",
    menu_bg="rgba(22, 26, 36, 248)",
    menu_border="rgba(255, 255, 255, 36)",
    tooltip_bg="rgba(18, 22, 30, 240)",
    tooltip_border="rgba(255, 255, 255, 45)",
    control_bg="rgba(15, 18, 26, 235)",
    control_border="rgba(255, 255, 255, 25)",
    scrollbar_bg="rgba(0, 0, 0, 110)",
    scrollbar_handle="rgba(255, 255, 255, 75)",
    scrollbar_handle_hover="rgba(255, 255, 255, 130)",
    grip_rgb=(255, 255, 255),
    grip_alphas=(230, 170, 110),
    panel_rgb=(18, 22, 30, 230),
    text_rgb=(255, 255, 255, 255),
    muted_rgb=(255, 255, 255, 175),
    field_rgb=(255, 255, 255, 25),
    accent_rgb=(0, 140, 255, 180),
    border_rgb=(255, 255, 255, 55),
)

_LIGHT = ThemeColors(
    mode=THEME_LIGHT,
    panel_bg="rgba(248, 250, 252, 238)",
    panel_border="rgba(15, 23, 42, 52)",
    settings_panel_bg="rgba(248, 250, 252, 238)",
    card_bg="rgba(255, 255, 255, 165)",
    card_border="rgba(15, 23, 42, 35)",
    text="#172033",
    text_muted="rgba(31, 41, 55, 175)",
    text_subtle="rgba(71, 85, 105, 175)",
    text_disabled="rgba(71, 85, 105, 110)",
    field_bg="rgba(255, 255, 255, 220)",
    field_border="rgba(15, 23, 42, 58)",
    field_border_focus="rgba(0, 112, 230, 190)",
    field_focus_bg="rgba(255, 255, 255, 245)",
    button_bg="rgba(255, 255, 255, 150)",
    button_hover="rgba(255, 255, 255, 220)",
    button_pressed="rgba(226, 232, 240, 210)",
    button_checked="rgba(0, 120, 215, 190)",
    button_checked_border="rgba(0, 100, 200, 220)",
    dropdown_bg="#ffffff",
    dropdown_fg="#172033",
    dropdown_selection_bg="rgba(15, 23, 42, 14)",
    dropdown_selection_fg="#172033",
    menu_bg="rgba(248, 250, 252, 248)",
    menu_border="rgba(15, 23, 42, 55)",
    tooltip_bg="rgba(248, 250, 252, 248)",
    tooltip_border="rgba(15, 23, 42, 55)",
    control_bg="rgba(248, 250, 252, 235)",
    control_border="rgba(15, 23, 42, 45)",
    scrollbar_bg="rgba(15, 23, 42, 28)",
    scrollbar_handle="rgba(71, 85, 105, 110)",
    scrollbar_handle_hover="rgba(51, 65, 85, 165)",
    grip_rgb=(71, 85, 105),
    grip_alphas=(210, 155, 105),
    panel_rgb=(248, 250, 252, 235),
    text_rgb=(23, 32, 51, 255),
    muted_rgb=(71, 85, 105, 190),
    field_rgb=(255, 255, 255, 220),
    accent_rgb=(0, 120, 215, 190),
    border_rgb=(71, 85, 105, 110),
)

_THEMES = {THEME_DARK: _DARK, THEME_LIGHT: _LIGHT}
_current_theme = THEME_DARK
CHECK_ICON = (Path(__file__).resolve().parent / "check.svg").as_posix()


def normalize_theme(value: object) -> str:
    return THEME_LIGHT if str(value or "").strip().lower() == THEME_LIGHT else THEME_DARK


def current_theme() -> str:
    return _current_theme


def set_theme(mode: object) -> str:
    global _current_theme
    _current_theme = normalize_theme(mode)
    return _current_theme


def theme_colors(mode: object | None = None) -> ThemeColors:
    return _THEMES[normalize_theme(_current_theme if mode is None else mode)]


def _tooltip_style(c: ThemeColors) -> str:
    return f"""
QToolTip {{
  background: {c.tooltip_bg};
  color: {c.text};
  border: 1px solid {c.tooltip_border};
  border-radius: 6px;
  padding: 4px 8px;
  font-size: 12px;
}}
"""


def _menu_style(c: ThemeColors) -> str:
    return f"""
QMenu {{
  background: {c.menu_bg};
  border: 1px solid {c.menu_border};
  border-radius: 8px;
  padding: 5px;
}}
QMenu::item {{
  color: {c.text};
  padding: 6px 22px 6px 14px;
  border-radius: 5px;
  font-size: 12px;
}}
QMenu::item:selected {{
  background: {c.button_checked};
  color: #ffffff;
}}
QMenu::item:disabled {{
  color: {c.text_disabled};
}}
QMenu::separator {{
  height: 1px;
  background: {c.card_border};
  margin: 4px 6px;
}}
"""


def menu_style(mode: object | None = None) -> str:
    return _menu_style(theme_colors(mode))


def tooltip_style(mode: object | None = None) -> str:
    return _tooltip_style(theme_colors(mode))


def ctrl_style(mode: object | None = None) -> str:
    c = theme_colors(mode)
    return f"""
#ctrl,#overlayCtrl,#regCtrl {{
  background: {c.control_bg};
  border: 1px solid {c.control_border};
  border-radius: 6px;
}}
QLabel {{
  color: {c.text};
  background: transparent;
  font-size: 12px;
}}
QLabel#dragHandle {{
  background: transparent;
  border: none;
}}
QPushButton {{
  background: {c.button_bg};
  color: {c.text};
  border: 1px solid {c.card_border};
  border-radius: 4px;
  padding: 2px 8px;
  font-size: 12px;
}}
QPushButton:hover {{
  background: {c.button_hover};
  border-color: {c.field_border};
}}
QPushButton:pressed {{
  background: {c.button_pressed};
}}
QPushButton:checked {{
  background: {c.button_checked};
  border-color: {c.button_checked_border};
  font-weight: 600;
}}
{tooltip_style(c.mode)}
"""


def scrollbar_style(mode: object | None = None) -> str:
    c = theme_colors(mode)
    return f"""
QScrollBar:vertical {{
  background: {c.scrollbar_bg};
  width: 10px;
  margin: 2px;
  border-radius: 4px;
}}
QScrollBar::handle:vertical {{
  background: {c.scrollbar_handle};
  min-height: 28px;
  border-radius: 4px;
}}
QScrollBar::handle:vertical:hover {{
  background: {c.scrollbar_handle_hover};
}}
QScrollBar::handle:vertical:disabled {{
  background: {c.card_border};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
  height: 0;
  width: 0;
}}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
  background: transparent;
}}
"""


def _common_controls(c: ThemeColors) -> str:
    return f"""
QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QComboBox, QListWidget, QTableWidget {{
  background: {c.field_bg};
  color: {c.text};
  border: 1px solid {c.field_border};
  border-radius: 6px;
  selection-background-color: rgba(0, 150, 255, 140);
  selection-color: #ffffff;
  padding: 3px 6px;
}}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QSpinBox:focus, QComboBox:focus {{
  border: 1px solid {c.field_border_focus};
  background: {c.field_focus_bg};
}}
QPlainTextEdit {{
  font-family: Consolas, 'Cascadia Mono', 'Microsoft YaHei UI', monospace;
  font-size: 12px;
}}
QHeaderView::section {{
  background: {c.card_bg};
  color: {c.text};
  border: none;
  padding: 6px 8px;
  font-weight: 600;
  border-bottom: 1px solid {c.card_border};
}}
QTableWidget {{
  gridline-color: transparent;
  alternate-background-color: {c.card_bg};
}}
QTableWidget::item {{
  padding: 4px;
  border-bottom: 1px solid {c.card_border};
}}
QTableWidget::item:selected {{
  background: {c.button_checked};
  color: #ffffff;
}}
QListWidget::item {{
  padding: 4px 8px;
  border-radius: 4px;
}}
QListWidget::item:hover {{
  background: {c.card_bg};
}}
QListWidget::item:selected {{
  background: {c.button_checked};
  color: #ffffff;
}}
QComboBox {{
  padding: 3px 8px;
}}
QComboBox::drop-down {{
  border: none;
  width: 20px;
}}
QComboBox QAbstractItemView {{
  background: {c.dropdown_bg};
  color: {c.dropdown_fg};
  selection-background-color: {c.dropdown_selection_bg};
  selection-color: {c.dropdown_selection_fg};
  border: 1px solid {c.field_border};
  border-radius: 6px;
  padding: 4px;
}}
QPushButton {{
  background: {c.button_bg};
  color: {c.text};
  border: 1px solid {c.card_border};
  border-radius: 6px;
  padding: 5px 12px;
  font-size: 12px;
}}
QPushButton:hover {{
  background: {c.button_hover};
  border-color: {c.field_border};
}}
QPushButton:pressed {{
  background: {c.button_pressed};
}}
QPushButton:checked {{
  background: {c.button_checked};
  border-color: {c.button_checked_border};
}}
QPushButton:disabled {{
  color: {c.text_disabled};
  background: {c.card_bg};
  border-color: transparent;
}}
QCheckBox {{
  color: {c.text};
  spacing: 8px;
  background: transparent;
}}
QCheckBox::indicator {{
  width: 15px;
  height: 15px;
  border: 1px solid {c.field_border};
  border-radius: 4px;
  background: {c.field_bg};
}}
QCheckBox::indicator:hover {{
  border-color: {c.field_border_focus};
}}
QCheckBox::indicator:checked {{
  background: {c.button_checked};
  border-color: {c.button_checked_border};
  image: url({CHECK_ICON});
}}
QSpinBox::up-button, QSpinBox::down-button {{
  background: {c.button_bg};
  border: none;
  width: 16px;
}}
QSpinBox::up-button:hover, QSpinBox::down-button:hover {{
  background: {c.button_hover};
}}
"""


def float_panel_style(mode: object | None = None) -> str:
    c = theme_colors(mode)
    return f"""
#panel {{
  background: {c.panel_bg};
  border: 1px solid {c.panel_border};
  border-radius: 10px;
}}
QLabel {{
  color: {c.text};
  background: transparent;
}}
{_common_controls(c)}
{scrollbar_style(c.mode)}
{menu_style(c.mode)}
{tooltip_style(c.mode)}
"""


def settings_style(mode: object | None = None) -> str:
    c = theme_colors(mode)
    return f"""
QStackedWidget,
QStackedWidget > QWidget,
QScrollArea,
QScrollArea > QWidget,
QAbstractScrollArea::viewport {{
  background: transparent;
  border: none;
}}
#panel {{
  background: {c.settings_panel_bg};
  border: 1px solid {c.panel_border};
  border-radius: 12px;
}}
#titleBar {{
  background: transparent;
}}
#titleLabel {{
  color: {c.text};
  font-size: 15px;
  font-weight: 600;
  letter-spacing: 0.5px;
  background: transparent;
}}
#subtitle {{
  color: {c.text_subtle};
  font-size: 11px;
  background: transparent;
}}
#sideNav {{
  background: {c.card_bg};
  border: 1px solid {c.card_border};
  border-radius: 10px;
  padding: 6px;
}}
#sideNav QPushButton {{
  text-align: left;
  padding: 10px 14px;
  border-radius: 8px;
  background: transparent;
  color: {c.text_muted};
  border: none;
  font-size: 13px;
}}
#sideNav QPushButton:hover {{
  background: {c.button_hover};
  color: {c.text};
}}
#sideNav QPushButton:checked {{
  background: rgba(0, 140, 255, 75);
  color: #ffffff;
  border-left: 3px solid rgba(0, 180, 255, 240);
  border-top: 1px solid rgba(0, 150, 255, 90);
  border-right: 1px solid rgba(0, 150, 255, 90);
  border-bottom: 1px solid rgba(0, 150, 255, 90);
  font-weight: 600;
}}
#card {{
  background: {c.card_bg};
  border: 1px solid {c.card_border};
  border-radius: 10px;
}}
#cardTitle {{
  color: {c.text};
  font-size: 13px;
  font-weight: 600;
  background: transparent;
  padding: 2px 0 6px 0;
}}
#cardHint {{
  color: {c.text_subtle};
  font-size: 11px;
  background: transparent;
}}
#footer {{
  background: transparent;
  border-top: 1px solid {c.card_border};
}}
QLabel {{
  color: {c.text};
  background: transparent;
}}
QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QComboBox {{
  background: {c.field_bg};
  color: {c.text};
  border: 1px solid {c.field_border};
  border-radius: 6px;
  selection-background-color: rgba(0, 150, 255, 140);
  selection-color: #ffffff;
  padding: 5px 8px;
  min-height: 22px;
}}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QSpinBox:focus, QComboBox:focus {{
  border: 1px solid {c.field_border_focus};
  background: {c.field_focus_bg};
}}
QPlainTextEdit {{
  font-family: Consolas, 'Cascadia Mono', 'Microsoft YaHei UI', monospace;
  font-size: 12px;
  border-radius: 8px;
}}
QComboBox {{
  padding: 4px 8px;
}}
QComboBox::drop-down {{
  border: none;
  width: 20px;
}}
QComboBox QAbstractItemView {{
  background: {c.dropdown_bg};
  color: {c.dropdown_fg};
  selection-background-color: {c.dropdown_selection_bg};
  selection-color: {c.dropdown_selection_fg};
  border: 1px solid {c.field_border};
  border-radius: 6px;
  padding: 4px;
}}
QPushButton {{
  background: {c.button_bg};
  color: {c.text};
  border: 1px solid {c.card_border};
  border-radius: 6px;
  padding: 6px 14px;
  font-size: 12px;
}}
QPushButton:hover {{
  background: {c.button_hover};
  border-color: {c.field_border};
}}
QPushButton:pressed {{
  background: {c.button_pressed};
}}
QPushButton:checked {{
  background: {c.button_checked};
  border-color: {c.button_checked_border};
}}
QPushButton#primaryBtn {{
  background: rgba(0, 130, 255, 210);
  border: 1px solid rgba(0, 180, 255, 240);
  color: #ffffff;
  font-weight: 600;
  padding: 8px 22px;
  border-radius: 8px;
}}
QPushButton#primaryBtn:hover {{
  background: rgba(20, 150, 255, 235);
}}
QPushButton#primaryBtn:pressed {{
  background: rgba(0, 110, 220, 220);
}}
QPushButton#ghostBtn {{
  background: transparent;
  border: 1px solid {c.field_border};
  color: {c.text_muted};
}}
QPushButton#ghostBtn:hover {{
  background: {c.button_hover};
  border-color: {c.field_border_focus};
}}
QPushButton#closeBtn {{
  background: transparent;
  color: {c.text_muted};
  border: none;
  border-radius: 6px;
  font-size: 16px;
  padding: 2px 8px;
}}
QPushButton#closeBtn:hover {{
  background: rgba(255, 75, 75, 180);
  color: #ffffff;
}}
QCheckBox {{
  color: {c.text};
  spacing: 8px;
  background: transparent;
}}
QCheckBox::indicator {{
  width: 16px;
  height: 16px;
  border: 1px solid {c.field_border};
  border-radius: 4px;
  background: {c.field_bg};
}}
QCheckBox::indicator:hover {{
  border-color: {c.field_border_focus};
}}
QCheckBox::indicator:checked {{
  background: {c.button_checked};
  border-color: {c.button_checked_border};
  image: url({CHECK_ICON});
}}
QSpinBox::up-button, QSpinBox::down-button {{
  background: {c.button_bg};
  border: none;
  width: 16px;
}}
{scrollbar_style(c.mode)}
{menu_style(c.mode)}
{tooltip_style(c.mode)}
"""


def language_popup_style(mode: object | None = None) -> str:
    c = theme_colors(mode)
    return f"""
QWidget#langPopupContainer {{
  background: {c.panel_bg};
  border: 1px solid {c.panel_border};
  border-radius: 12px;
}}
QLabel#popupTitle {{
  color: {c.text_muted};
  font-size: 11px;
  font-weight: 600;
  padding-left: 2px;
}}
QPushButton#langItem {{
  background: transparent;
  border: 1px solid transparent;
  border-radius: 6px;
  color: {c.text_muted};
  font-size: 12px;
  text-align: left;
  padding: 4px 10px;
}}
QPushButton#langItem:hover {{
  background: {c.button_hover};
  color: {c.text};
}}
QPushButton#langItemActive {{
  background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
    stop:0 rgba(0, 160, 235, 210), stop:1 rgba(0, 115, 220, 230));
  border: 1px solid rgba(0, 170, 235, 150);
  border-radius: 6px;
  color: #ffffff;
  font-size: 12px;
  font-weight: bold;
  text-align: left;
  padding: 4px 10px;
}}
QPushButton#langItemActive:hover {{
  background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
    stop:0 rgba(0, 180, 245, 235), stop:1 rgba(0, 130, 240, 250));
}}
"""


def toast_style(mode: object | None = None) -> str:
    c = theme_colors(mode)
    return f"""
QLabel {{
  background: {c.tooltip_bg};
  color: {c.text};
  border: 1px solid rgba(0, 140, 230, 150);
  border-radius: 18px;
  padding: 8px 22px;
  font-size: 13px;
  font-weight: 600;
}}
"""


def message_box_style(mode: object | None = None) -> str:
    c = theme_colors(mode)
    return f"""
QMessageBox {{
  background: {c.panel_bg};
  color: {c.text};
}}
QMessageBox QLabel {{
  color: {c.text};
}}
QMessageBox QPushButton {{
  background: {c.button_bg};
  color: {c.text};
  border: 1px solid {c.field_border};
  border-radius: 6px;
  padding: 5px 14px;
}}
QMessageBox QPushButton:hover {{
  background: {c.button_hover};
}}
"""


def abstract_item_view_style(mode: object | None = None) -> str:
    """Qt 弹出式下拉列表是独立窗口，需要使用全局样式覆盖。"""
    c = theme_colors(mode)
    return f"""
QAbstractItemView {{
  background: {c.dropdown_bg};
  color: {c.dropdown_fg};
  selection-background-color: {c.dropdown_selection_bg};
  selection-color: {c.dropdown_selection_fg};
  border: 1px solid {c.field_border};
  border-radius: 6px;
  padding: 4px;
}}
QAbstractItemView::item {{
  color: {c.dropdown_fg};
  padding: 4px 8px;
}}
QAbstractItemView::item:selected {{
  background: {c.dropdown_selection_bg};
  color: {c.dropdown_selection_fg};
}}
"""


def application_style(mode: object | None = None) -> str:
    return (
        f"{menu_style(mode)}{tooltip_style(mode)}"
        f"{message_box_style(mode)}{abstract_item_view_style(mode)}"
    )


def drag_handle_style(mode: object | None = None) -> str:
    c = theme_colors(mode)
    rgb = ",".join(str(v) for v in c.grip_rgb)
    return (
        f"QLabel#dragHandle{{background:transparent;border:none;color:rgba({rgb},180);"
        f"font-size:15px;padding:0;}}"
        f"QLabel#dragHandle:hover{{color:{c.text};}}"
    )


def paint_size_grip(
    painter: QPainter,
    width: int,
    height: int,
    mode: object | None = None,
) -> None:
    c = theme_colors(mode)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    for i, alpha in enumerate(c.grip_alphas):
        off = 4 + i * 4
        pcolor = QColor(*c.grip_rgb, alpha)
        painter.setPen(QPen(pcolor, 1.6))
        painter.drawLine(width - 3, height - off, width - off, height - 3)


class CornerSizeGrip(QSizeGrip):
    """窗口右下角的可拖拽尺寸提示。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._theme = current_theme()
        self.setFixedSize(18, 18)
        self.setCursor(Qt.CursorShape.SizeFDiagCursor)
        self.setToolTip("拖动调整大小")

    def apply_theme(self, mode: object) -> None:
        self._theme = normalize_theme(mode)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        paint_size_grip(painter, self.width(), self.height(), self._theme)


def apply_frameless_float(widget: QWidget, *, tool: bool = True) -> None:
    """无边框置顶透明窗口，与翻译浮层保持一致。"""
    flags = Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint
    if tool:
        flags |= Qt.WindowType.Tool
    widget.setWindowFlags(flags)
    widget.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)


# 兼容旧调用者：这些常量固定代表深色主题；新代码应使用对应的函数。
MENU_STYLE = menu_style(THEME_DARK)
TOOLTIP_STYLE = tooltip_style(THEME_DARK)
CTRL_STYLE = ctrl_style(THEME_DARK)
SCROLLBAR_STYLE = scrollbar_style(THEME_DARK)
FLOAT_PANEL_STYLE = float_panel_style(THEME_DARK)
SETTINGS_STYLE = settings_style(THEME_DARK)
PANEL_QCOLOR = _DARK.qcolor(_DARK.panel_rgb)
TEXT_QCOLOR = _DARK.qcolor(_DARK.text_rgb)
MUTED_QCOLOR = _DARK.qcolor(_DARK.muted_rgb)
FIELD_QCOLOR = _DARK.qcolor(_DARK.field_rgb)
ACCENT_QCOLOR = _DARK.qcolor(_DARK.accent_rgb)
BORDER_QCOLOR = _DARK.qcolor(_DARK.border_rgb)
