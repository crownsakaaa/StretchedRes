"""UI package for StretchDesk."""

from stretchdesk.ui.display_panel import DisplayPanel
from stretchdesk.ui.main_window import MainWindow
from stretchdesk.ui.revert_dialog import RevertCountdownDialog
from stretchdesk.ui.scaling_guide_dialog import ScalingGuideDialog
from stretchdesk.ui.settings_dialog import SettingsDialog
from stretchdesk.ui.styles import DARK_THEME_QSS

__all__ = [
    "DisplayPanel",
    "MainWindow",
    "RevertCountdownDialog",
    "ScalingGuideDialog",
    "SettingsDialog",
    "DARK_THEME_QSS",
]
