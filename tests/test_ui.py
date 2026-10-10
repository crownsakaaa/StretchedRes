"""GUI tests using PySide6 in offscreen mode."""

import os
from pathlib import Path
import pytest

# Ensure Qt runs offscreen for testing
os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PySide6.QtWidgets import QApplication

from stretchdesk.models.display_mode import ResolutionPreset
from stretchdesk.services.display_service import DisplayService
from stretchdesk.services.gpu_detection import GPUInfo, GPUVendor
from stretchdesk.storage.settings_store import SettingsStore
from stretchdesk.ui.main_window import MainWindow
from stretchdesk.ui.scaling_guide_dialog import ScalingGuideDialog
from tests.test_display_service import MockWin32DisplayAPI


@pytest.fixture(scope="session")
def qapp():
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


def test_main_window_initialization(qapp, tmp_path: Path) -> None:
    mock_api = MockWin32DisplayAPI()
    display_service = DisplayService(win_api=mock_api)
    store = SettingsStore(config_dir=tmp_path)
    gpu_info = GPUInfo(name="NVIDIA GeForce RTX 4070", vendor=GPUVendor.NVIDIA)

    window = MainWindow(
        display_service=display_service,
        settings_store=store,
        gpu_info=gpu_info,
    )

    assert "StretchDesk" in window.windowTitle()
    assert window.display_panel.combo_displays.count() == 2

    # Check current status labels
    assert window.display_panel.lbl_curr_res.text() == "1920x1080"
    assert "240 Hz" in window.display_panel.lbl_curr_hz.text()

    # Change preset to 1280x960
    combo_presets = window.display_panel.combo_presets
    idx_960 = -1
    for i in range(combo_presets.count()):
        data = combo_presets.itemData(i)
        if isinstance(data, ResolutionPreset) and data.name == "1280x960":
            idx_960 = i
            break
    assert idx_960 >= 0
    combo_presets.setCurrentIndex(idx_960)

    # Refresh rates for 1280x960 should be populated (240Hz, 144Hz)
    combo_hz = window.display_panel.combo_hz
    assert combo_hz.count() == 2
    assert "240 Hz" in combo_hz.itemText(0)


def test_scaling_guide_dialog(qapp) -> None:
    gpu_info = GPUInfo(name="NVIDIA GeForce RTX 4070", vendor=GPUVendor.NVIDIA)
    dlg = ScalingGuideDialog(detected_gpu=gpu_info)
    assert dlg.vendor_combo.currentText() == "NVIDIA (GeForce)"
    html = dlg.guide_view.toHtml()
    assert "NVIDIA Control Panel" in html
    assert "Display Recovery" in html
    assert "--restore" in html


def test_user_profiles_in_preset_dropdown(qapp, tmp_path: Path) -> None:
    mock_api = MockWin32DisplayAPI()
    display_service = DisplayService(win_api=mock_api)
    store = SettingsStore(config_dir=tmp_path)

    # Save a profile first
    settings = store.load()
    settings.profiles["Valorant Custom"] = {
        "name": "Valorant Custom",
        "target_device": "\\\\.\\DISPLAY1",
        "width": 1440,
        "height": 1080,
        "refresh_rate": 240,
        "description": "Custom stretched",
    }
    store.save(settings)

    gpu_info = GPUInfo(name="NVIDIA GeForce RTX 4070", vendor=GPUVendor.NVIDIA)
    window = MainWindow(display_service=display_service, settings_store=store, gpu_info=gpu_info)

    combo = window.display_panel.combo_presets
    profile_items = [combo.itemText(i) for i in range(combo.count()) if "Profile: Valorant Custom" in combo.itemText(i)]
    assert len(profile_items) == 1

    # Select the profile
    idx = [i for i in range(combo.count()) if "Profile: Valorant Custom" in combo.itemText(i)][0]
    combo.setCurrentIndex(idx)

    # Mode dimensions should be 1440x1080
    w, h = window.display_panel._get_target_dimensions()
    assert w == 1440
    assert h == 1080
    assert window.display_panel.combo_hz.currentData() == 240


def test_persistent_preferences_restore(qapp, tmp_path: Path) -> None:
    mock_api = MockWin32DisplayAPI()
    display_service = DisplayService(win_api=mock_api)
    store = SettingsStore(config_dir=tmp_path)

    # Save preferences targeting DISPLAY2 and 1280x720
    settings = store.load()
    settings.last_device = "\\\\.\\DISPLAY2"
    settings.last_preset_name = "1280x720"
    store.save(settings)

    gpu_info = GPUInfo(name="NVIDIA GeForce RTX 4070", vendor=GPUVendor.NVIDIA)
    window = MainWindow(display_service=display_service, settings_store=store, gpu_info=gpu_info)

    # Active display selected should be DISPLAY2
    current_disp = window.display_panel.current_display
    assert current_disp is not None
    assert current_disp.device_name == "\\\\.\\DISPLAY2"

