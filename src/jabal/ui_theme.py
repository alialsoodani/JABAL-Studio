"""JABAL Studio widget theme and small layout helpers."""
from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import QComboBox, QFrame, QHBoxLayout, QLabel, QListView, QPushButton, QVBoxLayout, QWidget

COLORS = {
    "canvas": "#0B141C", "surface": "#14232E", "raised": "#1C303D",
    "field": "#10202B", "border": "#365063", "text": "#F5F1E9",
    "muted": "#B5C4CD", "accent": "#D8B672", "accent_text": "#111B22",
    "disabled": "#82919A", "focus": "#F7D99B",
    "recording_surface": "#38232B", "recording_border": "#87505B",
    "recording_text": "#FAD9DE", "recording_dot": "#FF8490",
}

STYLE = f"""
QWidget {{ color:{COLORS['text']}; font-size:16px; }}
QMainWindow, QDialog, QWidget#root {{ background:{COLORS['canvas']}; }}
QLabel {{ background:transparent; }}
QFrame#card {{ background:{COLORS['surface']}; border:1px solid {COLORS['border']}; border-radius:14px; }}
QFrame#subcard {{ background:{COLORS['raised']}; border:1px solid {COLORS['border']}; border-radius:10px; }}
QFrame#strip {{ background:{COLORS['field']}; border-radius:9px; }}
QFrame#recordingBadge {{ background:{COLORS['recording_surface']}; border:1px solid {COLORS['recording_border']}; border-radius:9px; }}
QLabel#recordingDot {{ background:{COLORS['recording_dot']}; border-radius:5px; }}
QLabel#recordingLabel, QLabel#recordingElapsed {{ color:{COLORS['recording_text']}; font-weight:600; }}
QLabel#brand {{ font-size:23px; font-weight:700; color:{COLORS['accent']}; }}
QLabel#title {{ font-size:21px; font-weight:700; }}
QLabel#section {{ font-size:17px; font-weight:700; }}
QLabel#muted {{ color:{COLORS['muted']}; font-size:14px; }}
QLabel#mini {{ color:{COLORS['muted']}; font-size:13px; }}
QLabel#metric {{ font-size:17px; font-weight:700; }}
QLabel#step {{ color:{COLORS['muted']}; font-size:14px; }}
QLabel#stepActive {{ background:{COLORS['raised']}; color:{COLORS['accent']}; border-radius:6px; font-weight:700; font-size:14px; padding:4px; }}
QLabel#stepDone {{ color:#A5DDC1; font-size:14px; }}
QWidget#soundWorkspace, QWidget#calibrationHelp {{ background:{COLORS['canvas']}; border:0; }}
QScrollArea#soundScroll, QWidget#soundFields {{ background:{COLORS['surface']}; border:0; }}
QPushButton#segment:checked {{ background:{COLORS['accent']}; color:{COLORS['accent_text']}; font-weight:700; }}
QPushButton {{ background:{COLORS['raised']}; border:1px solid {COLORS['border']}; border-radius:9px; padding:4px 13px; min-height:24px; }}
QPushButton:hover {{ background:#294756; }}
QPushButton#primary, QPushButton#pasteAIReply {{ background:{COLORS['accent']}; color:{COLORS['accent_text']}; border:1px solid {COLORS['accent']}; font-weight:700; }}
QPushButton#primary:disabled, QPushButton#pasteAIReply:disabled {{ background:#273844; color:{COLORS['disabled']}; border-color:#344653; }}
QPushButton#quiet {{ background:transparent; }}
QPushButton#helpLink {{ background:transparent; color:{COLORS['accent']}; border:1px solid transparent; padding:0 5px; min-height:0; font-size:14px; }}
QPushButton#helpLink:hover {{ background:{COLORS['raised']}; }}
QPushButton:disabled {{ background:#1B2A34; color:{COLORS['disabled']}; border-color:#344653; }}
QPushButton:focus, QComboBox:focus, QLineEdit:focus, QSpinBox:focus, QPlainTextEdit:focus, QTextEdit:focus {{ border:2px solid {COLORS['focus']}; }}
QPushButton#helpLink:focus {{ border:1px solid {COLORS['focus']}; }}
QComboBox, QLineEdit, QSpinBox, QDoubleSpinBox, QPlainTextEdit, QTextEdit {{ background:{COLORS['field']}; border:1px solid {COLORS['border']}; border-radius:8px; padding:6px 9px; min-height:27px; selection-background-color:{COLORS['accent']}; }}
QSpinBox, QDoubleSpinBox {{ padding:1px 4px; min-height:20px; font-size:14px; }}
QComboBox:disabled, QLineEdit:disabled, QSpinBox:disabled {{ color:{COLORS['disabled']}; }}
QWidget#soundFields QComboBox {{ min-height:0; padding:3px 9px; }}
QComboBox[studioPopup="true"] {{ combobox-popup:0; }}
QListView#studioChoices {{ background:{COLORS['field']}; border:1px solid {COLORS['border']}; outline:0; }}
QListView#studioChoices::item {{ padding:4px 10px; }}
QListView#studioChoices::item:selected {{ background:{COLORS['accent']}; color:{COLORS['accent_text']}; }}
QListView#studioChoices::item:disabled {{ background:{COLORS['field']}; color:{COLORS['muted']}; }}
QLabel#copyStatus {{ color:#A5DDC1; }}
QSlider#eqBand::groove:vertical {{ width:5px; background:{COLORS['border']}; border-radius:2px; }}
QSlider#eqBand::handle:vertical {{ height:15px; margin:0 -6px; border-radius:7px; background:{COLORS['accent']}; }}
QSlider::groove:horizontal {{ height:6px; background:#46606D; border-radius:3px; }}
QSlider::sub-page:horizontal {{ background:{COLORS['accent']}; border-radius:3px; }}
QSlider[fillFromRight="true"]::sub-page:horizontal {{ background:#46606D; border-radius:3px; }}
QSlider[fillFromRight="true"]::add-page:horizontal {{ background:{COLORS['accent']}; border-radius:3px; }}
QSlider::handle:horizontal {{ background:#F4D99D; width:17px; margin:-6px 0; border-radius:8px; }}
QSlider:disabled::handle:horizontal {{ background:{COLORS['disabled']}; }}
QProgressBar {{ background:{COLORS['field']}; border:1px solid {COLORS['border']}; border-radius:4px; text-align:center; }}
QProgressBar::chunk {{ background:{COLORS['accent']}; }}
QCheckBox {{ spacing:8px; }}
QCheckBox::indicator {{ width:17px; height:17px; }}
QTabWidget::pane {{ background:{COLORS['surface']}; border:1px solid {COLORS['border']}; border-radius:10px; }}
QTabBar::tab {{ background:{COLORS['raised']}; padding:9px 18px; margin:2px; border-radius:7px; }}
QTabBar::tab:selected {{ background:{COLORS['accent']}; color:{COLORS['accent_text']}; }}
QTabWidget#calibrationTabs QTabBar::tab {{ padding:4px 12px; }}
QTabWidget#calibrationTabs QTabBar::tab:disabled {{ color:{COLORS['disabled']}; }}
QMenu#aiReplyMenu {{ background:{COLORS['field']}; border:1px solid {COLORS['border']}; padding:4px; }}
QMenu#aiReplyMenu::item {{ padding:4px 18px; }}
QMenu#aiReplyMenu::item:selected {{ background:{COLORS['raised']}; }}
QMenu#aiReplyMenu::item:disabled {{ color:{COLORS['disabled']}; }}
QMenu#aiReplyMenu::separator {{ height:1px; background:{COLORS['border']}; margin:3px 7px; }}
QTableWidget#aiChanges, QTableWidget#aiMeasurements {{
    background:{COLORS['field']}; alternate-background-color:{COLORS['surface']};
    border:1px solid {COLORS['border']};
    selection-background-color:{COLORS['accent']}; selection-color:{COLORS['accent_text']};
}}
QTableWidget#aiChanges::item, QTableWidget#aiMeasurements::item {{ padding:2px 9px; }}
QTableWidget#aiChanges QHeaderView::section, QTableWidget#aiMeasurements QHeaderView::section {{
    background:{COLORS['raised']}; color:{COLORS['text']}; padding:2px 8px; border:0;
    border-bottom:1px solid {COLORS['border']}; font-weight:600;
}}
QScrollBar:vertical {{ background:{COLORS['field']}; width:9px; border:0; }}
QScrollBar::handle:vertical {{ background:{COLORS['border']}; border-radius:4px; min-height:20px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height:0; }}
QScrollBar:horizontal {{ background:{COLORS['field']}; height:9px; border:0; }}
QScrollBar::handle:horizontal {{ background:{COLORS['border']}; border-radius:4px; min-width:20px; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width:0; }}
"""


class SettingsTypeCombo(QComboBox):
    """Keep settings choices fully visible on high-DPI Windows displays."""

    def __init__(self):
        super().__init__()
        self.setProperty("studioPopup", True)
        view = QListView()
        view.setObjectName("studioChoices")
        view.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setView(view)

    def showPopup(self):
        row_height = self.fontMetrics().height() + 12
        for index in range(self.count()):
            self.setItemData(index, QSize(0, row_height), Qt.SizeHintRole)
        view = self.view()
        view.setLayoutDirection(self.layoutDirection())
        view.setMinimumHeight(row_height * self.count() + 2 * view.frameWidth())
        super().showPopup()


def label(text: str, role: str | None = None, wrap: bool = False) -> QLabel:
    item = QLabel(text)
    if role:
        item.setObjectName(role)
    item.setWordWrap(wrap)
    return item


def help_button(text, action):
    button = QPushButton(text)
    button.setObjectName("helpLink")
    button.setAutoDefault(False)
    button.clicked.connect(action)
    return button


def card() -> tuple[QFrame, QVBoxLayout]:
    frame = QFrame()
    frame.setObjectName("card")
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(14, 10, 14, 10)
    layout.setSpacing(6)
    return frame, layout


def header(layout: QVBoxLayout, title: str, hint: str, action: QWidget | None = None) -> QLabel:
    row = QHBoxLayout()
    text = QVBoxLayout()
    text.setSpacing(1)
    text.addWidget(label(title, "section"))
    hint_label = label(hint, "muted", True)
    hint_label.setToolTip(hint)
    text.addWidget(hint_label)
    row.addLayout(text, 1)
    if action:
        row.addWidget(action)
    layout.addLayout(row)
    return hint_label
