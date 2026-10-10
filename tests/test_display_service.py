"""Unit and mocked integration tests for DisplayService and Windows API interactions."""

import ctypes
from typing import Dict, List, Optional
import pytest

from stretchdesk.models.display_mode import DisplayInfo, DisplayMode
from stretchdesk.services.display_service import (
    DisplayModeChangeError,
    DisplayService,
)
from stretchdesk.services.windows_api import (
    CDS_TEST,
    CDS_UPDATEREGISTRY,
    DISP_CHANGE_BADMODE,
    DISP_CHANGE_FAILED,
    DISP_CHANGE_SUCCESSFUL,
    DISPLAY_DEVICE_ATTACHED_TO_DESKTOP,
    DISPLAY_DEVICE_PRIMARY_DEVICE,
    ENUM_CURRENT_SETTINGS,
)


class MockWin32DisplayAPI:
    """Mock implementation of user32 display functions for deterministic unit testing."""

    def __init__(self) -> None:
        self.devices = [
            {
                "name": "\\\\.\\DISPLAY1",
                "string": "NVIDIA GeForce RTX 4070",
                "monitor": "ROG Swift PG259QN",
                "state": DISPLAY_DEVICE_ATTACHED_TO_DESKTOP | DISPLAY_DEVICE_PRIMARY_DEVICE,
                "current": DisplayMode(1920, 1080, 240, 32, 0),
                "modes": [
                    DisplayMode(1920, 1080, 240, 32, 0),
                    DisplayMode(1920, 1080, 144, 32, 0),
                    DisplayMode(1920, 1080, 60, 32, 0),
                    DisplayMode(1440, 1080, 240, 32, 0),
                    DisplayMode(1280, 960, 240, 32, 0),
                    DisplayMode(1280, 960, 144, 32, 0),
                    # Duplicate mode to test deduplication
                    DisplayMode(1280, 960, 144, 32, 0),
                    # 16-bit mode to test color depth filtering
                    DisplayMode(1024, 768, 60, 16, 0),
                ],
            },
            {
                "name": "\\\\.\\DISPLAY2",
                "string": "NVIDIA GeForce RTX 4070",
                "monitor": "Dell UltraSharp 24",
                "state": DISPLAY_DEVICE_ATTACHED_TO_DESKTOP,
                "current": DisplayMode(1920, 1080, 60, 32, 0),
                "modes": [
                    DisplayMode(1920, 1080, 60, 32, 0),
                    DisplayMode(1280, 720, 60, 32, 0),
                ],
            },
        ]
        self.apply_return_code = DISP_CHANGE_SUCCESSFUL
        self.test_return_code = DISP_CHANGE_SUCCESSFUL
        self.call_history: List[tuple] = []

    def EnumDisplayDevicesW(self, lpDevice, iDevNum, lpDisplayDevice, dwFlags) -> bool:
        if lpDevice is None:
            # Enumerate adapters
            if iDevNum < len(self.devices):
                dev = self.devices[iDevNum]
                lpDisplayDevice.contents.DeviceName = dev["name"]
                lpDisplayDevice.contents.DeviceString = dev["string"]
                lpDisplayDevice.contents.StateFlags = dev["state"]
                return True
            return False
        else:
            # Enumerate monitors on adapter
            target_name = str(lpDevice)
            for dev in self.devices:
                if dev["name"] == target_name and iDevNum == 0:
                    lpDisplayDevice.contents.DeviceString = dev["monitor"]
                    return True
            return False

    def EnumDisplaySettingsExW(self, lpszDeviceName, iModeNum, lpDevMode, dwFlags) -> bool:
        target_name = str(lpszDeviceName)
        dev = next((d for d in self.devices if d["name"] == target_name), None)
        if not dev:
            return False

        if iModeNum == ENUM_CURRENT_SETTINGS:
            cur = dev["current"]
            lpDevMode.contents.dmPelsWidth = cur.width
            lpDevMode.contents.dmPelsHeight = cur.height
            lpDevMode.contents.dmDisplayFrequency = cur.refresh_rate
            lpDevMode.contents.dmBitsPerPel = cur.bits_per_pel
            lpDevMode.contents.u2.dmDisplayFlags = cur.display_flags
            return True

        if 0 <= iModeNum < len(dev["modes"]):
            mode = dev["modes"][iModeNum]
            lpDevMode.contents.dmPelsWidth = mode.width
            lpDevMode.contents.dmPelsHeight = mode.height
            lpDevMode.contents.dmDisplayFrequency = mode.refresh_rate
            lpDevMode.contents.dmBitsPerPel = mode.bits_per_pel
            lpDevMode.contents.u2.dmDisplayFlags = mode.display_flags
            return True

        return False

    def ChangeDisplaySettingsExW(self, lpszDeviceName, lpDevMode, hwnd, dwflags, lParam) -> int:
        self.call_history.append((lpszDeviceName, dwflags))
        if dwflags & CDS_TEST:
            return self.test_return_code
        return self.apply_return_code


def test_display_service_enumeration() -> None:
    mock_api = MockWin32DisplayAPI()
    service = DisplayService(win_api=mock_api)

    displays = service.get_displays()
    assert len(displays) == 2

    disp1 = displays[0]
    assert disp1.device_name == "\\\\.\\DISPLAY1"
    assert disp1.is_primary is True
    assert disp1.monitor_name == "ROG Swift PG259QN"
    assert disp1.current_mode is not None
    assert disp1.current_mode.refresh_rate == 240

    # Ensure modes were deduplicated and 16-bit was filtered out
    modes = disp1.available_modes
    assert len(modes) == 6  # 1080p@240, 1080p@144, 1080p@60, 1440x1080@240, 1280x960@240, 1280x960@144 (minus duplicate)
    # Check deduplication
    count_960_144 = sum(1 for m in modes if m.width == 1280 and m.height == 960 and m.refresh_rate == 144)
    assert count_960_144 == 1
    # Check 16-bit excluded
    assert not any(m.bits_per_pel == 16 for m in modes)


def test_display_service_test_mode_success_and_failure() -> None:
    mock_api = MockWin32DisplayAPI()
    service = DisplayService(win_api=mock_api)

    mode = DisplayMode(1280, 960, 240)

    # Success case
    mock_api.test_return_code = DISP_CHANGE_SUCCESSFUL
    is_valid, code, msg = service.test_mode("\\\\.\\DISPLAY1", mode)
    assert is_valid is True
    assert code == DISP_CHANGE_SUCCESSFUL

    # Failure case: unsupported mode
    mock_api.test_return_code = DISP_CHANGE_BADMODE
    is_valid, code, msg = service.test_mode("\\\\.\\DISPLAY1", mode)
    assert is_valid is False
    assert code == DISP_CHANGE_BADMODE
    assert "not supported" in msg.lower()


def test_display_service_apply_mode_workflow() -> None:
    mock_api = MockWin32DisplayAPI()
    service = DisplayService(win_api=mock_api)
    mode = DisplayMode(1280, 960, 240)

    # Success apply
    code, msg = service.apply_mode("\\\\.\\DISPLAY1", mode, save_to_registry=True)
    assert code == DISP_CHANGE_SUCCESSFUL
    # Verify CDS_TEST was called before CDS_UPDATEREGISTRY
    flags_called = [call[1] for call in mock_api.call_history]
    assert flags_called == [CDS_TEST, CDS_UPDATEREGISTRY]

    # Test failure during test step raises exception
    mock_api.call_history.clear()
    mock_api.test_return_code = DISP_CHANGE_FAILED
    with pytest.raises(DisplayModeChangeError) as exc_info:
        service.apply_mode("\\\\.\\DISPLAY1", mode)
    assert exc_info.value.code == DISP_CHANGE_FAILED
    assert len(mock_api.call_history) == 1  # Only CDS_TEST was called, never reached apply step!


def test_display_service_snapshot_and_restore() -> None:
    mock_api = MockWin32DisplayAPI()
    service = DisplayService(win_api=mock_api)

    snapshot = service.create_snapshot(reason="test_baseline")
    assert len(snapshot.displays) == 2
    assert snapshot.displays["\\\\.\\DISPLAY1"].width == 1920

    results = service.restore_snapshot(snapshot)
    assert len(results) == 2
    assert results["\\\\.\\DISPLAY1"][0] is True
    assert results["\\\\.\\DISPLAY2"][0] is True
