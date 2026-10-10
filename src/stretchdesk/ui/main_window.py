"""Main application window for StretchDesk."""

from __future__ import annotations

import logging
from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from stretchdesk import __version__
from stretchdesk.services.display_service import DisplayService
from stretchdesk.services.gpu_detection import GPUDetectionService, GPUInfo
from stretchdesk.services.recovery_service import RecoveryService
from stretchdesk.storage.settings_store import SettingsStore
from stretchdesk.ui.display_panel import DisplayPanel
from stretchdesk.ui.scaling_guide_dialog import ScalingGuideDialog
from stretchdesk.ui.settings_dialog import SettingsDialog
from stretchdesk.ui.styles import DARK_THEME_QSS

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    """Main StretchDesk application window."""

    def __init__(
        self,
        display_service: Optional[DisplayService] = None,
        settings_store: Optional[SettingsStore] = None,
        gpu_info: Optional[GPUInfo] = None,
    ) -> None:
        super().__init__()
        self.setWindowTitle(f"StretchDesk v{__version__} — Display & Scaling Assistant")
        self.resize(780, 580)
        self.setMinimumSize(700, 500)

        self.setStyleSheet(DARK_THEME_QSS)

        # Initialize core services
        self.display_service = display_service or DisplayService()
        self.settings_store = settings_store or SettingsStore()
        self.recovery_service = RecoveryService(self.display_service, self.settings_store)

        # Detect GPU
        if gpu_info is not None:
            self.gpu_info = gpu_info
        else:
            adapters = [d.device_string for d in self.display_service.get_displays() if d.device_string]
            self.gpu_info = GPUDetectionService.detect_primary_gpu(adapters)

        self._init_ui()
        self._check_unrecovered_session()

    def _init_ui(self) -> None:
        root_widget = QWidget()
        self.root_layout = QVBoxLayout(root_widget)
        self.root_layout.setContentsMargins(16, 14, 16, 10)
        self.root_layout.setSpacing(12)

        # Top Header Bar
        header_bar = QHBoxLayout()
        header_bar.setSpacing(12)

        title_label = QLabel("StretchDesk")
        title_label.setObjectName("heading")
        header_bar.addWidget(title_label)

        sub_label = QLabel("Display Resolution & Scaling Assistant")
        sub_label.setObjectName("subheading")
        header_bar.addWidget(sub_label)

        header_bar.addStretch()

        # GPU Badge
        self.lbl_gpu = QLabel(f"GPU: {self.gpu_info.name} ({self.gpu_info.vendor.value})")
        self.lbl_gpu.setObjectName("badge")
        header_bar.addWidget(self.lbl_gpu)

        # GPU Scaling Guide Button
        btn_scaling_guide = QPushButton("Scaling Guide & Valorant")
        btn_scaling_guide.clicked.connect(self._open_scaling_guide)
        header_bar.addWidget(btn_scaling_guide)

        # Settings & Profiles Button
        btn_settings = QPushButton("Settings && Profiles")
        btn_settings.clicked.connect(self._open_settings)
        header_bar.addWidget(btn_settings)

        self.root_layout.addLayout(header_bar)

        # Crash Recovery Alert Banner (Hidden by default)
        self.recovery_banner = QFrame()
        self.recovery_banner.setObjectName("recoveryBanner")
        banner_layout = QHBoxLayout(self.recovery_banner)
        banner_layout.setContentsMargins(10, 6, 10, 6)
        banner_layout.setSpacing(12)

        self.lbl_banner_msg = QLabel("A previous session did not restore its display settings.")
        self.lbl_banner_msg.setStyleSheet("color: #fcd34d; font-weight: 600;")
        banner_layout.addWidget(self.lbl_banner_msg)
        banner_layout.addStretch()

        btn_banner_restore = QPushButton("Restore Now")
        btn_banner_restore.setObjectName("primaryAction")
        btn_banner_restore.clicked.connect(self._restore_from_banner)
        banner_layout.addWidget(btn_banner_restore)

        btn_banner_dismiss = QPushButton("Dismiss")
        btn_banner_dismiss.clicked.connect(lambda: self.recovery_banner.setVisible(False))
        banner_layout.addWidget(btn_banner_dismiss)

        self.recovery_banner.setVisible(False)
        self.root_layout.addWidget(self.recovery_banner)

        # Central Display Panel
        self.display_panel = DisplayPanel(
            display_service=self.display_service,
            recovery_service=self.recovery_service,
            settings_store=self.settings_store,
            parent=self,
        )
        self.display_panel.status_message.connect(self._on_status_message)
        self.root_layout.addWidget(self.display_panel)

        self.setCentralWidget(root_widget)

        # Status Bar
        self.status_bar = QStatusBar()
        self.lbl_status = QLabel("Ready")
        self.status_bar.addWidget(self.lbl_status, 1)

        lbl_version = QLabel(f"v{__version__} (Win64)")
        lbl_version.setStyleSheet("color: #64748b; font-size: 11px;")
        self.status_bar.addPermanentWidget(lbl_version)
        self.setStatusBar(self.status_bar)

    def _check_unrecovered_session(self) -> None:
        if self.recovery_service.has_unrecovered_session():
            logger.warning("Discovered unrecovered display configuration from previous session")
            self.recovery_banner.setVisible(True)

    def _restore_from_banner(self) -> None:
        results = self.recovery_service.restore_initial_displays()
        self.recovery_banner.setVisible(False)
        self.display_panel.reload_displays()
        self._on_status_message("Baseline display configuration restored.", "success")

    def _open_scaling_guide(self) -> None:
        dlg = ScalingGuideDialog(self.gpu_info, parent=self)
        dlg.exec()

    def _open_settings(self) -> None:
        dlg = SettingsDialog(
            settings_store=self.settings_store,
            current_displays=self.display_panel.displays,
            detected_gpu=self.gpu_info,
            parent=self,
        )
        if dlg.exec():
            self.display_panel.populate_presets()

    def _on_status_message(self, message: str, level: str) -> None:
        colors = {
            "info": "#94a3b8",
            "warning": "#f59e0b",
            "error": "#ef4444",
            "success": "#10b981",
        }
        color = colors.get(level, "#cbd5e1")
        self.lbl_status.setText(message)
        self.lbl_status.setStyleSheet(f"color: {color}; font-weight: 500;")
