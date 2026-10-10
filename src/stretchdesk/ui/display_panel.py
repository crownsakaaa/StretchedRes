"""Main display control panel widget for StretchDesk."""

from __future__ import annotations

import logging
from typing import List, Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from stretchdesk.models.display_mode import (
    STANDARD_PRESETS,
    DisplayInfo,
    DisplayMode,
    ResolutionPreset,
    calculate_aspect_ratio,
)
from stretchdesk.services.display_service import DisplayModeChangeError, DisplayService
from stretchdesk.services.recovery_service import RecoveryService
from stretchdesk.storage.settings_store import ProfileConfig, SettingsStore

logger = logging.getLogger(__name__)


class DisplayPanel(QWidget):
    """Central display configuration panel."""

    status_message = Signal(str, str)  # (message, level: "info" | "warning" | "error" | "success")

    def __init__(
        self,
        display_service: DisplayService,
        recovery_service: RecoveryService,
        settings_store: SettingsStore,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.display_service = display_service
        self.recovery_service = recovery_service
        self.settings_store = settings_store

        self.displays: List[DisplayInfo] = []
        self.current_display: Optional[DisplayInfo] = None

        self._init_ui()
        self.reload_displays()

    def _init_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(16)

        # 1. Display Selector Bar
        selector_group = QGroupBox("Select Display")
        selector_layout = QHBoxLayout(selector_group)
        selector_layout.setSpacing(10)

        self.combo_displays = QComboBox()
        self.combo_displays.currentIndexChanged.connect(self._on_display_selected)
        selector_layout.addWidget(self.combo_displays, stretch=1)

        self.btn_refresh_displays = QPushButton("Refresh Displays")
        self.btn_refresh_displays.clicked.connect(self.reload_displays)
        selector_layout.addWidget(self.btn_refresh_displays)

        layout.addWidget(selector_group)

        # 2. Current Status Card
        status_group = QGroupBox("Current Display Configuration")
        status_layout = QGridLayout(status_group)
        status_layout.setHorizontalSpacing(24)
        status_layout.setVerticalSpacing(8)

        lbl_curr_res_title = QLabel("Active Resolution:")
        lbl_curr_res_title.setObjectName("subheading")
        self.lbl_curr_res = QLabel("—")
        self.lbl_curr_res.setObjectName("statusValue")

        lbl_curr_hz_title = QLabel("Refresh Rate:")
        lbl_curr_hz_title.setObjectName("subheading")
        self.lbl_curr_hz = QLabel("—")
        self.lbl_curr_hz.setObjectName("statusValue")

        lbl_curr_ratio_title = QLabel("Aspect Ratio:")
        lbl_curr_ratio_title.setObjectName("subheading")
        self.lbl_curr_ratio = QLabel("—")
        self.lbl_curr_ratio.setObjectName("statusValue")

        lbl_baseline_title = QLabel("Baseline Saved:")
        lbl_baseline_title.setObjectName("subheading")
        self.lbl_baseline = QLabel("—")
        self.lbl_baseline.setObjectName("statusValue")

        status_layout.addWidget(lbl_curr_res_title, 0, 0)
        status_layout.addWidget(self.lbl_curr_res, 1, 0)

        status_layout.addWidget(lbl_curr_hz_title, 0, 1)
        status_layout.addWidget(self.lbl_curr_hz, 1, 1)

        status_layout.addWidget(lbl_curr_ratio_title, 0, 2)
        status_layout.addWidget(self.lbl_curr_ratio, 1, 2)

        status_layout.addWidget(lbl_baseline_title, 0, 3)
        status_layout.addWidget(self.lbl_baseline, 1, 3)

        layout.addWidget(status_group)

        # 3. Target Resolution & Preset Section
        target_group = QGroupBox("Target Resolution & Refresh Rate")
        target_layout = QVBoxLayout(target_group)
        target_layout.setSpacing(12)

        # Presets selector
        preset_row = QHBoxLayout()
        preset_row.addWidget(QLabel("Preset / Profile:"))
        self.combo_presets = QComboBox()
        self.populate_presets()
        self.combo_presets.currentIndexChanged.connect(self._on_preset_changed)
        preset_row.addWidget(self.combo_presets, stretch=1)
        target_layout.addLayout(preset_row)

        # Custom inputs (hidden by default)
        self.custom_frame = QFrame()
        custom_layout = QHBoxLayout(self.custom_frame)
        custom_layout.setContentsMargins(0, 0, 0, 0)
        custom_layout.setSpacing(8)

        custom_layout.addWidget(QLabel("Width:"))
        self.spin_width = QSpinBox()
        self.spin_width.setRange(640, 7680)
        self.spin_width.setValue(1280)
        self.spin_width.valueChanged.connect(self._on_dimensions_changed)
        custom_layout.addWidget(self.spin_width)

        custom_layout.addWidget(QLabel("Height:"))
        self.spin_height = QSpinBox()
        self.spin_height.setRange(480, 4320)
        self.spin_height.setValue(960)
        self.spin_height.valueChanged.connect(self._on_dimensions_changed)
        custom_layout.addWidget(self.spin_height)

        self.lbl_custom_ratio = QLabel("(4:3)")
        custom_layout.addWidget(self.lbl_custom_ratio)
        custom_layout.addStretch()

        self.custom_frame.setVisible(False)
        target_layout.addWidget(self.custom_frame)

        # Refresh Rate row
        hz_row = QHBoxLayout()
        hz_row.addWidget(QLabel("Refresh Rate:"))
        self.combo_hz = QComboBox()
        self.combo_hz.setMinimumWidth(180)
        hz_row.addWidget(self.combo_hz)

        self.lbl_mode_validation = QLabel("Driver Status: Ready")
        self.lbl_mode_validation.setStyleSheet("color: #38bdf8; font-weight: 500;")
        hz_row.addWidget(self.lbl_mode_validation)
        hz_row.addStretch()
        target_layout.addLayout(hz_row)

        layout.addWidget(target_group)

        # 4. Action Buttons Bar
        btn_bar = QHBoxLayout()
        btn_bar.setSpacing(12)

        self.btn_apply = QPushButton("Apply Resolution")
        self.btn_apply.setObjectName("primaryAction")
        self.btn_apply.clicked.connect(self._on_apply_clicked)
        btn_bar.addWidget(self.btn_apply)

        self.btn_test = QPushButton("Test Mode Only")
        self.btn_test.clicked.connect(self._on_test_clicked)
        btn_bar.addWidget(self.btn_test)

        btn_bar.addStretch()

        self.btn_restore = QPushButton("Restore Baseline Display")
        self.btn_restore.setObjectName("dangerAction")
        self.btn_restore.clicked.connect(self._on_restore_clicked)
        btn_bar.addWidget(self.btn_restore)

        layout.addLayout(btn_bar)
        layout.addStretch()

    def populate_presets(self) -> None:
        """Populate preset dropdown with standard resolutions and user-saved profiles."""
        self.combo_presets.blockSignals(True)
        self.combo_presets.clear()
        self.combo_presets.addItem("Select a preset...", None)

        for preset in STANDARD_PRESETS:
            self.combo_presets.addItem(preset.label, preset)

        # Include saved user profiles if available
        settings = self.settings_store.load()
        if settings.profiles:
            for prof_name, prof_data in settings.profiles.items():
                p = ProfileConfig.from_dict(prof_data)
                self.combo_presets.addItem(f"⭐ Profile: {p.name} ({p.width}x{p.height} @ {p.refresh_rate}Hz)", p)

        self.combo_presets.addItem("Custom Resolution...", "custom")
        self.combo_presets.blockSignals(False)

    def reload_displays(self) -> None:
        """Enumerate displays and refresh UI state."""
        try:
            self.displays = self.display_service.get_displays()
        except Exception as e:
            logger.error("Failed to query displays: %s", e)
            self.status_message.emit(f"Failed to query displays: {e}", "error")
            return

        self.combo_displays.clear()
        if not self.displays:
            self.combo_displays.addItem("No active displays found", None)
            self.current_display = None
            self._update_current_status_ui()
            self.status_message.emit("No active desktop displays detected.", "warning")
            return

        # Ensure initial snapshot is captured for safety baseline
        self.recovery_service.ensure_initial_snapshot()

        settings = self.settings_store.load()
        selected_idx = 0
        for i, d in enumerate(self.displays):
            self.combo_displays.addItem(d.friendly_name, d)
            if settings.last_device and d.device_name == settings.last_device:
                selected_idx = i
            elif not settings.last_device and d.is_primary:
                selected_idx = i

        self.combo_displays.setCurrentIndex(selected_idx)
        self.status_message.emit(f"Discovered {len(self.displays)} active monitor(s).", "info")

    def _on_display_selected(self, index: int) -> None:
        if index < 0 or not self.displays:
            self.current_display = None
        else:
            self.current_display = self.combo_displays.currentData()

        self._update_current_status_ui()
        self._update_supported_presets_and_hz()

    def _update_current_status_ui(self) -> None:
        if not self.current_display or not self.current_display.current_mode:
            self.lbl_curr_res.setText("—")
            self.lbl_curr_hz.setText("—")
            self.lbl_curr_ratio.setText("—")
            self.lbl_baseline.setText("—")
            return

        mode = self.current_display.current_mode
        self.lbl_curr_res.setText(mode.resolution_str)
        self.lbl_curr_hz.setText(f"{mode.refresh_rate} Hz")
        self.lbl_curr_ratio.setText(mode.aspect_ratio)

        baseline_mode = self.recovery_service.get_initial_mode_for_device(self.current_display.device_name)
        if baseline_mode:
            self.lbl_baseline.setText(f"{baseline_mode.resolution_str} @ {baseline_mode.refresh_rate}Hz")
        else:
            self.lbl_baseline.setText("Active Mode")

    def _on_preset_changed(self, index: int) -> None:
        data = self.combo_presets.currentData()
        preferred_hz = None
        if data == "custom":
            self.custom_frame.setVisible(True)
        elif isinstance(data, ResolutionPreset):
            self.custom_frame.setVisible(False)
            self.spin_width.blockSignals(True)
            self.spin_height.blockSignals(True)
            self.spin_width.setValue(data.width)
            self.spin_height.setValue(data.height)
            self.spin_width.blockSignals(False)
            self.spin_height.blockSignals(False)
        elif isinstance(data, ProfileConfig):
            self.custom_frame.setVisible(False)
            self.spin_width.blockSignals(True)
            self.spin_height.blockSignals(True)
            self.spin_width.setValue(data.width)
            self.spin_height.setValue(data.height)
            self.spin_width.blockSignals(False)
            self.spin_height.blockSignals(False)
            preferred_hz = data.refresh_rate
        else:
            self.custom_frame.setVisible(False)

        self._update_hz_combo(preferred_hz=preferred_hz)

    def _on_dimensions_changed(self) -> None:
        w = self.spin_width.value()
        h = self.spin_height.value()
        self.lbl_custom_ratio.setText(f"({calculate_aspect_ratio(w, h)})")
        self._update_hz_combo()

    def _update_supported_presets_and_hz(self) -> None:
        """Filter and update preset availability based on display driver support and saved preferences."""
        if not self.current_display:
            return

        settings = self.settings_store.load()
        target_idx = 1

        # Check if saved last preset or profile exists
        if settings.last_preset_name:
            for i in range(1, self.combo_presets.count()):
                preset_data = self.combo_presets.itemData(i)
                if isinstance(preset_data, ResolutionPreset) and preset_data.name == settings.last_preset_name:
                    target_idx = i
                    break
                elif isinstance(preset_data, ProfileConfig) and preset_data.name == settings.last_preset_name:
                    target_idx = i
                    break
        else:
            # Default select the first popular 4:3 preset (1280x960) if supported, else first preset
            for i in range(1, self.combo_presets.count()):
                preset_data = self.combo_presets.itemData(i)
                if isinstance(preset_data, ResolutionPreset) and preset_data.name == "1280x960":
                    target_idx = i
                    break

        self.combo_presets.setCurrentIndex(target_idx)
        self._update_hz_combo()

    def _get_target_dimensions(self) -> tuple[int, int]:
        data = self.combo_presets.currentData()
        if isinstance(data, (ResolutionPreset, ProfileConfig)):
            return data.width, data.height
        return self.spin_width.value(), self.spin_height.value()

    def _update_hz_combo(self, preferred_hz: Optional[int] = None) -> None:
        self.combo_hz.clear()
        if not self.current_display:
            return

        w, h = self._get_target_dimensions()
        rates = self.current_display.get_refresh_rates_for(w, h)

        if not rates:
            # Mode not directly enumerated in driver list
            self.combo_hz.addItem("Custom/Native (60Hz)", 60)
            self.lbl_mode_validation.setText("Mode not in standard driver list — Testing required")
            self.lbl_mode_validation.setStyleSheet("color: #f59e0b; font-weight: 500;")
            return

        # Populate supported rates
        current_hz = self.current_display.current_mode.refresh_rate if self.current_display.current_mode else 60
        target_hz = preferred_hz if preferred_hz is not None else current_hz
        selected_idx = 0

        for idx, hz in enumerate(rates):
            tag = " (Recommended)" if hz == rates[0] else ""
            self.combo_hz.addItem(f"{hz} Hz{tag}", hz)
            if hz == target_hz:
                selected_idx = idx

        # Default to target or matching current refresh rate
        self.combo_hz.setCurrentIndex(selected_idx)
        self.lbl_mode_validation.setText(f"Driver Verified: {len(rates)} supported refresh rate(s)")
        self.lbl_mode_validation.setStyleSheet("color: #10b981; font-weight: 500;")

    def _get_selected_mode(self) -> Optional[DisplayMode]:
        if not self.current_display:
            return None

        w, h = self._get_target_dimensions()
        hz = self.combo_hz.currentData()
        if hz is None:
            hz = 60

        # Preserve bpp from current mode or 32
        bpp = self.current_display.current_mode.bits_per_pel if self.current_display.current_mode else 32
        flags = self.current_display.current_mode.display_flags if self.current_display.current_mode else 0

        return DisplayMode(
            width=w,
            height=h,
            refresh_rate=int(hz),
            bits_per_pel=bpp,
            display_flags=flags,
        )

    def _on_test_clicked(self) -> None:
        if not self.current_display:
            QMessageBox.warning(self, "No Display", "Please select a display first.")
            return

        mode = self._get_selected_mode()
        if not mode:
            return

        is_valid, code, msg = self.display_service.test_mode(self.current_display.device_name, mode)
        if is_valid:
            QMessageBox.information(
                self,
                "Mode Test Succeeded",
                f"The display driver validated the mode:\n\n{mode.display_label}\n\nReturn code: {code} ({msg})",
            )
            self.status_message.emit(f"Mode validated: {mode.display_label}", "success")
        else:
            QMessageBox.critical(
                self,
                "Mode Test Failed",
                f"The requested mode is NOT supported by the display hardware/driver:\n\n{mode.display_label}\n\nError {code}: {msg}",
            )
            self.status_message.emit(f"Validation failed ({code}): {msg}", "error")

    def _on_apply_clicked(self) -> None:
        if not self.current_display:
            QMessageBox.warning(self, "No Display", "Please select a display first.")
            return

        mode = self._get_selected_mode()
        if not mode:
            return

        settings = self.settings_store.load()
        device_name = self.current_display.device_name

        # Ensure baseline is recorded before changing
        self.recovery_service.ensure_initial_snapshot()

        try:
            # Apply the mode
            self.display_service.apply_mode(device_name, mode, save_to_registry=True)
            self.status_message.emit(f"Applied resolution {mode.display_label}", "success")

            # Update current status
            self.current_display.current_mode = mode
            self._update_current_status_ui()

            # Persist last used preferences
            settings.last_device = device_name
            current_data = self.combo_presets.currentData()
            if isinstance(current_data, (ResolutionPreset, ProfileConfig)):
                settings.last_preset_name = current_data.name
            self.settings_store.save(settings)

        except DisplayModeChangeError as e:
            QMessageBox.critical(
                self,
                "Failed to Apply Resolution",
                f"The display driver rejected the requested mode:\n\n{mode.display_label}\n\n{e.message} (Code {e.code})",
            )
            self.status_message.emit(f"Failed to apply mode: {e.message}", "error")
        except Exception as e:
            QMessageBox.critical(
                self,
                "Unexpected Error",
                f"An unexpected error occurred while changing resolution:\n\n{e}",
            )
            self.status_message.emit(f"Error: {e}", "error")

    def _on_restore_clicked(self) -> None:
        if not self.current_display:
            return

        reply = QMessageBox.question(
            self,
            "Restore Baseline Display",
            f"Restore {self.current_display.friendly_name} to its original startup resolution?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if reply == QMessageBox.Yes:
            success, msg = self.recovery_service.restore_single_device(self.current_display.device_name)
            if success:
                self.status_message.emit("Successfully restored display to baseline resolution.", "success")
            else:
                self.status_message.emit(f"Restore failed: {msg}", "error")
            self.reload_displays()
