"""Settings, profiles, and diagnostics export dialog."""

from __future__ import annotations

import datetime
import os
import platform
from typing import List, Optional

from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from stretchdesk.models.display_mode import DisplayInfo, DisplayMode
from stretchdesk.services.gpu_detection import GPUInfo
from stretchdesk.storage.settings_store import AppSettings, ProfileConfig, SettingsStore
from stretchdesk.ui.styles import DARK_THEME_QSS


class SettingsDialog(QDialog):
    """Application preferences, profile management, and diagnostics export."""

    def __init__(
        self,
        settings_store: SettingsStore,
        current_displays: List[DisplayInfo],
        detected_gpu: GPUInfo,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Settings & Profiles — StretchDesk")
        self.resize(560, 480)
        self.setStyleSheet(DARK_THEME_QSS)

        self.settings_store = settings_store
        self.current_displays = current_displays
        self.detected_gpu = detected_gpu
        self.settings = self.settings_store.load()

        self._init_ui()

    def _init_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(14)

        tabs = QTabWidget()

        # Tab 1: General Preferences
        pref_tab = QWidget()
        pref_layout = QVBoxLayout(pref_tab)
        pref_layout.setSpacing(12)

        safety_group = QGroupBox("Safety & Recovery")
        safety_form = QFormLayout(safety_group)
        safety_form.setSpacing(10)

        self.check_auto_revert = QCheckBox("Enable automatic revert countdown after resolution change")
        self.check_auto_revert.setChecked(self.settings.auto_revert_enabled)
        safety_form.addRow(self.check_auto_revert)

        self.spin_timeout = QSpinBox()
        self.spin_timeout.setRange(5, 120)
        self.spin_timeout.setSuffix(" seconds")
        self.spin_timeout.setValue(self.settings.revert_timeout_seconds)
        safety_form.addRow("Revert Countdown Timer:", self.spin_timeout)

        pref_layout.addWidget(safety_group)
        pref_layout.addStretch()
        tabs.addTab(pref_tab, "Preferences")

        # Tab 2: Named Profiles
        profile_tab = QWidget()
        profile_layout = QVBoxLayout(profile_tab)
        profile_layout.setSpacing(10)

        self.profile_list = QListWidget()
        self._populate_profiles()
        profile_layout.addWidget(self.profile_list)

        profile_btn_layout = QHBoxLayout()
        self.btn_save_current_profile = QPushButton("Save Current Active Mode as Profile...")
        self.btn_save_current_profile.clicked.connect(self._on_save_current_profile)

        self.btn_delete_profile = QPushButton("Delete Selected")
        self.btn_delete_profile.clicked.connect(self._on_delete_profile)

        profile_btn_layout.addWidget(self.btn_save_current_profile)
        profile_btn_layout.addWidget(self.btn_delete_profile)
        profile_layout.addLayout(profile_btn_layout)

        tabs.addTab(profile_tab, "Profiles")

        # Tab 3: Diagnostics Export
        diag_tab = QWidget()
        diag_layout = QVBoxLayout(diag_tab)
        diag_layout.setSpacing(10)

        diag_desc = QLabel("Diagnostic report containing hardware, display topology, and drivers (excludes sensitive personal data):")
        diag_desc.setWordWrap(True)
        diag_layout.addWidget(diag_desc)

        self.diag_preview = QTextEdit()
        self.diag_preview.setReadOnly(True)
        self.diag_preview.setPlainText(self._generate_diagnostic_report())
        diag_layout.addWidget(self.diag_preview)

        btn_export = QPushButton("Export Diagnostic Report (.txt)...")
        btn_export.setObjectName("primaryAction")
        btn_export.clicked.connect(self._on_export_diagnostic)
        diag_layout.addWidget(btn_export)

        tabs.addTab(diag_tab, "Diagnostics")

        main_layout.addWidget(tabs)

        # Bottom buttons
        bottom_layout = QHBoxLayout()
        bottom_layout.addStretch()

        btn_save = QPushButton("Save Settings")
        btn_save.setObjectName("primaryAction")
        btn_save.clicked.connect(self._on_save_settings)

        btn_cancel = QPushButton("Cancel")
        btn_cancel.clicked.connect(self.reject)

        bottom_layout.addWidget(btn_cancel)
        bottom_layout.addWidget(btn_save)
        main_layout.addLayout(bottom_layout)

    def _populate_profiles(self) -> None:
        self.profile_list.clear()
        for name, data in self.settings.profiles.items():
            p = ProfileConfig.from_dict(data)
            item = QListWidgetItem(f"[{p.name}] {p.width}x{p.height} @ {p.refresh_rate}Hz on {p.target_device}")
            item.setData(100, name)
            self.profile_list.addItem(item)

    def _on_save_current_profile(self) -> None:
        if not self.current_displays:
            QMessageBox.warning(self, "No Display", "No active displays detected.")
            return

        primary = next((d for d in self.current_displays if d.is_primary), self.current_displays[0])
        mode = primary.current_mode
        if not mode:
            QMessageBox.warning(self, "No Mode", "Could not retrieve current display mode.")
            return

        name, ok = QInputDialog.getText(
            self,
            "Save Profile",
            f"Enter profile name for {mode.width}x{mode.height} @ {mode.refresh_rate}Hz:",
            text=f"Profile {mode.resolution_str}",
        )
        if ok and name.strip():
            profile = ProfileConfig(
                name=name.strip(),
                target_device=primary.device_name,
                width=mode.width,
                height=mode.height,
                refresh_rate=mode.refresh_rate,
                description=f"Snapshot of {primary.friendly_name}",
            )
            self.settings.profiles[profile.name] = profile.to_dict()
            self._populate_profiles()

    def _on_delete_profile(self) -> None:
        item = self.profile_list.currentItem()
        if not item:
            return
        name = item.data(100)
        if name in self.settings.profiles:
            del self.settings.profiles[name]
            self._populate_profiles()

    def _generate_diagnostic_report(self) -> str:
        report = []
        report.append("=== STRETCHDESK SYSTEM DIAGNOSTIC REPORT ===")
        report.append(f"Generated At: {datetime.datetime.now().isoformat()}")
        report.append(f"Operating System: Windows {platform.release()} ({platform.version()} {platform.machine()})")
        report.append(f"Python Environment: {platform.python_implementation()} {platform.python_version()}")
        report.append(f"GPU Hardware: {self.detected_gpu.name} (Vendor: {self.detected_gpu.vendor.value})")
        if self.detected_gpu.driver_version:
            report.append(f"GPU Driver: {self.detected_gpu.driver_version}")
        report.append("")
        report.append(f"=== DETECTED DISPLAYS ({len(self.current_displays)}) ===")
        for d in self.current_displays:
            report.append(f"Device: {d.device_name}")
            report.append(f"  Friendly Name: {d.friendly_name}")
            report.append(f"  Primary: {d.is_primary}")
            if d.current_mode:
                report.append(f"  Active Mode: {d.current_mode.display_label}")
            report.append(f"  Supported Mode Count: {len(d.available_modes)}")
            # Sample of supported resolutions
            res_list = d.get_supported_resolutions()[:10]
            report.append(f"  Sample Resolutions: {res_list}")
            report.append("")
        report.append("=== END DIAGNOSTIC REPORT ===")
        return "\n".join(report)

    def _on_export_diagnostic(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Diagnostic Report",
            "StretchDesk_Diagnostic.txt",
            "Text Files (*.txt);;All Files (*)",
        )
        if path:
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(self._generate_diagnostic_report())
                QMessageBox.information(self, "Export Complete", f"Report saved to:\n{path}")
            except Exception as e:
                QMessageBox.critical(self, "Export Failed", f"Failed to save file: {e}")

    def _on_save_settings(self) -> None:
        self.settings.auto_revert_enabled = self.check_auto_revert.isChecked()
        self.settings.revert_timeout_seconds = self.spin_timeout.value()
        try:
            self.settings_store.save(self.settings)
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Save Error", f"Failed to save settings: {e}")
