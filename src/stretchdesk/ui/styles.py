"""Modern Windows 10/11 Fluent dark theme styling for StretchDesk."""

DARK_THEME_QSS = """
QMainWindow, QDialog {
    background-color: #1a1c1e;
    color: #e2e8f0;
}

QWidget {
    font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
    font-size: 13px;
    color: #e2e8f0;
}

/* Tabs */
QTabWidget::pane {
    border: 1px solid #33383f;
    background-color: #202327;
    border-radius: 8px;
    padding: 12px;
}

QTabBar::tab {
    background-color: #282c31;
    color: #94a3b8;
    border: 1px solid #33383f;
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    padding: 8px 16px;
    margin-right: 4px;
    font-weight: 500;
}

QTabBar::tab:selected {
    background-color: #202327;
    color: #38bdf8;
    border-color: #38bdf8;
    font-weight: 600;
}

QTabBar::tab:hover:!selected {
    background-color: #32373e;
    color: #f0f6fc;
}

/* GroupBox & Cards */
QGroupBox {
    background-color: #24272b;
    border: 1px solid #33383f;
    border-radius: 8px;
    margin-top: 14px;
    padding-top: 18px;
    padding-left: 14px;
    padding-right: 14px;
    padding-bottom: 14px;
    font-weight: 600;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 8px;
    color: #38bdf8;
    background-color: transparent;
}

/* CheckBox */
QCheckBox {
    color: #e2e8f0;
    spacing: 8px;
    font-weight: 500;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 1px solid #444c56;
    background-color: #22272e;
}

QCheckBox::indicator:hover {
    border-color: #38bdf8;
}

QCheckBox::indicator:checked {
    background-color: #0284c7;
    border-color: #38bdf8;
}

/* Buttons */
QPushButton {
    background-color: #2d333b;
    color: #f0f6fc;
    border: 1px solid #444c56;
    border-radius: 6px;
    padding: 7px 16px;
    font-weight: 500;
}

QPushButton:hover {
    background-color: #373e47;
    border-color: #768390;
}

QPushButton:pressed {
    background-color: #22272e;
}

QPushButton:disabled {
    background-color: #1c2128;
    color: #545d68;
    border-color: #2d333b;
}

/* Primary Action Button */
QPushButton#primaryAction {
    background-color: #0284c7;
    color: #ffffff;
    border: 1px solid #38bdf8;
    font-weight: 600;
    padding: 9px 20px;
}

QPushButton#primaryAction:hover {
    background-color: #0369a1;
    border-color: #7dd3fc;
}

QPushButton#primaryAction:pressed {
    background-color: #075985;
}

/* Danger / Restore Button */
QPushButton#dangerAction {
    background-color: #991b1b;
    color: #ffffff;
    border: 1px solid #f87171;
    font-weight: 600;
    padding: 9px 20px;
}

QPushButton#dangerAction:hover {
    background-color: #7f1d1d;
    border-color: #fca5a5;
}

/* Combobox */
QComboBox {
    background-color: #22272e;
    border: 1px solid #444c56;
    border-radius: 6px;
    padding: 6px 12px;
    color: #f0f6fc;
    min-height: 20px;
}

QComboBox:hover {
    border-color: #38bdf8;
}

QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 24px;
    border-left: 1px solid #33383f;
}

QComboBox QAbstractItemView {
    background-color: #22272e;
    color: #f0f6fc;
    border: 1px solid #444c56;
    selection-background-color: #0284c7;
    selection-color: #ffffff;
    padding: 4px;
}

/* SpinBox & LineEdit */
QSpinBox, QLineEdit {
    background-color: #22272e;
    border: 1px solid #444c56;
    border-radius: 6px;
    padding: 6px 10px;
    color: #f0f6fc;
}

QSpinBox:focus, QLineEdit:focus {
    border-color: #38bdf8;
}

/* ListWidget (Profiles) */
QListWidget {
    background-color: #1e2124;
    border: 1px solid #33383f;
    border-radius: 6px;
    color: #f0f6fc;
    padding: 4px;
}

QListWidget::item {
    padding: 8px 10px;
    border-radius: 4px;
    margin-bottom: 2px;
}

QListWidget::item:hover {
    background-color: #2d333b;
}

QListWidget::item:selected {
    background-color: #0284c7;
    color: #ffffff;
}

/* TextEdit / Preview / Browser */
QTextEdit, QTextBrowser {
    background-color: #1e2124;
    border: 1px solid #33383f;
    border-radius: 6px;
    color: #e2e8f0;
    padding: 8px;
}

/* Labels */
QLabel {
    color: #cbd5e1;
}

QLabel#heading {
    font-size: 17px;
    font-weight: 700;
    color: #ffffff;
}

QLabel#subheading {
    font-size: 12px;
    color: #94a3b8;
}

QLabel#badge {
    background-color: #0f2d4a;
    color: #38bdf8;
    border: 1px solid #0369a1;
    border-radius: 4px;
    padding: 3px 8px;
    font-size: 11px;
    font-weight: 600;
}

QLabel#statusValue {
    font-size: 14px;
    font-weight: 600;
    color: #f8fafc;
}

/* Status Bar */
QStatusBar {
    background-color: #16181a;
    color: #94a3b8;
    border-top: 1px solid #282c31;
}

/* Recovery Banner */
QFrame#recoveryBanner {
    background-color: #451a03;
    border: 1px solid #b45309;
    border-radius: 6px;
    padding: 8px 14px;
}

/* Scroll Area */
QScrollArea {
    border: none;
    background-color: transparent;
}
"""
