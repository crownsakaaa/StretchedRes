"""Unit tests for RecoveryService and baseline restoration."""

from pathlib import Path
from stretchdesk.models.display_mode import DisplayMode
from stretchdesk.services.display_service import DisplayService
from stretchdesk.services.recovery_service import RecoveryService
from stretchdesk.storage.settings_store import SettingsStore
from tests.test_display_service import MockWin32DisplayAPI


def test_recovery_service_initial_snapshot(tmp_path: Path) -> None:
    mock_api = MockWin32DisplayAPI()
    display_service = DisplayService(win_api=mock_api)
    store = SettingsStore(config_dir=tmp_path)
    recovery = RecoveryService(display_service, store)

    assert recovery.has_unrecovered_session() is False

    # First call captures baseline and persists it
    snapshot = recovery.ensure_initial_snapshot()
    assert len(snapshot.displays) == 2
    assert recovery.has_unrecovered_session() is True

    # Mode lookup for device
    mode1 = recovery.get_initial_mode_for_device("\\\\.\\DISPLAY1")
    assert mode1 is not None
    assert mode1.width == 1920
    assert mode1.refresh_rate == 240


def test_recovery_service_restore_workflow(tmp_path: Path) -> None:
    mock_api = MockWin32DisplayAPI()
    display_service = DisplayService(win_api=mock_api)
    store = SettingsStore(config_dir=tmp_path)
    recovery = RecoveryService(display_service, store)

    # Capture initial
    recovery.ensure_initial_snapshot()

    # Restore single device
    success, msg = recovery.restore_single_device("\\\\.\\DISPLAY1")
    assert success is True

    # Restore all displays
    results = recovery.restore_initial_displays()
    assert all(ok for ok, _ in results.values())

    # After full restoration, unrecovered flag should be cleared
    assert recovery.has_unrecovered_session() is False
