"""High-level Windows display management service.

Handles display enumeration, mode validation, safe testing, application,
and restoration of display configurations using Windows API.
"""

from __future__ import annotations

import ctypes
import logging
from typing import Any, Dict, List, Optional, Tuple

from stretchdesk.models.display_mode import DisplayInfo, DisplayMode, DisplaySnapshot
from stretchdesk.services.windows_api import (
    CDS_RESET,
    CDS_TEST,
    CDS_UPDATEREGISTRY,
    DEVMODEW,
    DISP_CHANGE_MESSAGES,
    DISP_CHANGE_SUCCESSFUL,
    DISPLAY_DEVICE_ATTACHED_TO_DESKTOP,
    DISPLAY_DEVICE_PRIMARY_DEVICE,
    DISPLAY_DEVICEW,
    DM_BITSPERPEL,
    DM_DISPLAYFLAGS,
    DM_DISPLAYFREQUENCY,
    DM_PELSHEIGHT,
    DM_PELSWIDTH,
    ENUM_CURRENT_SETTINGS,
    get_user32,
)

logger = logging.getLogger(__name__)


class DisplayServiceError(Exception):
    """Base exception for display service errors."""
    pass


class DisplayModeChangeError(DisplayServiceError):
    """Exception raised when applying or testing a display mode fails."""

    def __init__(self, code: int, message: str):
        super().__init__(f"Display mode change failed with code {code}: {message}")
        self.code = code
        self.message = message


class DisplayService:
    """Service for discovering, validating, applying, and restoring Windows display modes."""

    def __init__(self, win_api: Optional[Any] = None) -> None:
        """Initialize DisplayService.
        
        Args:
            win_api: Optional WinDLL or mock object implementing EnumDisplayDevicesW,
                     EnumDisplaySettingsExW, and ChangeDisplaySettingsExW.
        """
        self._api = win_api if win_api is not None else get_user32()

    def get_displays(self) -> List[DisplayInfo]:
        """Enumerate all active displays currently attached to the Windows desktop."""
        displays: List[DisplayInfo] = []
        dev_index = 0

        while True:
            disp_dev = DISPLAY_DEVICEW()
            disp_dev.cb = ctypes.sizeof(DISPLAY_DEVICEW)

            has_dev = self._api.EnumDisplayDevicesW(None, dev_index, ctypes.pointer(disp_dev), 0)
            if not has_dev:
                break

            state = disp_dev.StateFlags
            is_attached = bool(state & DISPLAY_DEVICE_ATTACHED_TO_DESKTOP)
            is_primary = bool(state & DISPLAY_DEVICE_PRIMARY_DEVICE)

            if is_attached:
                device_name = disp_dev.DeviceName
                device_string = disp_dev.DeviceString

                # Attempt to retrieve the monitor's friendly name
                monitor_name = ""
                mon_dev = DISPLAY_DEVICEW()
                mon_dev.cb = ctypes.sizeof(DISPLAY_DEVICEW)
                if self._api.EnumDisplayDevicesW(device_name, 0, ctypes.pointer(mon_dev), 0):
                    monitor_name = mon_dev.DeviceString

                # Retrieve current mode
                current_mode = self.get_current_mode(device_name)

                # Retrieve supported modes
                available_modes = self.get_supported_modes(device_name)

                info = DisplayInfo(
                    device_name=device_name,
                    device_string=device_string,
                    monitor_name=monitor_name,
                    is_primary=is_primary,
                    current_mode=current_mode,
                    available_modes=available_modes,
                )
                displays.append(info)

            dev_index += 1

        logger.info("Discovered %d active desktop display(s)", len(displays))
        return displays

    def get_current_mode(self, device_name: str) -> Optional[DisplayMode]:
        """Retrieve the currently active display mode for the given device."""
        dm = DEVMODEW()
        dm.dmSize = ctypes.sizeof(DEVMODEW)

        success = self._api.EnumDisplaySettingsExW(
            device_name,
            ENUM_CURRENT_SETTINGS,
            ctypes.pointer(dm),
            0,
        )
        if not success:
            logger.warning("Failed to get current mode for %s", device_name)
            return None

        return DisplayMode(
            width=dm.dmPelsWidth,
            height=dm.dmPelsHeight,
            refresh_rate=dm.dmDisplayFrequency,
            bits_per_pel=dm.dmBitsPerPel,
            display_flags=dm.u2.dmDisplayFlags,
        )

    def get_supported_modes(self, device_name: str) -> List[DisplayMode]:
        """Enumerate all valid display modes supported by the driver for the given device."""
        modes: List[DisplayMode] = []
        seen = set()
        mode_index = 0

        while True:
            dm = DEVMODEW()
            dm.dmSize = ctypes.sizeof(DEVMODEW)

            success = self._api.EnumDisplaySettingsExW(
                device_name,
                mode_index,
                ctypes.pointer(dm),
                0,
            )
            if not success:
                break

            key = (dm.dmPelsWidth, dm.dmPelsHeight, dm.dmDisplayFrequency, dm.dmBitsPerPel)
            # Only consider standard 32-bit color modes or if no bpp specified
            if key not in seen and dm.dmBitsPerPel >= 32 and dm.dmPelsWidth > 0 and dm.dmPelsHeight > 0:
                seen.add(key)
                modes.append(
                    DisplayMode(
                        width=dm.dmPelsWidth,
                        height=dm.dmPelsHeight,
                        refresh_rate=dm.dmDisplayFrequency,
                        bits_per_pel=dm.dmBitsPerPel,
                        display_flags=dm.u2.dmDisplayFlags,
                    )
                )

            mode_index += 1

        # Sort descending by resolution then refresh rate
        modes.sort(key=lambda m: (m.width * m.height, m.width, m.height, m.refresh_rate), reverse=True)
        return modes

    def _build_devmode(self, mode: DisplayMode) -> DEVMODEW:
        """Construct and populate a DEVMODEW structure with required fields set."""
        dm = DEVMODEW()
        dm.dmSize = ctypes.sizeof(DEVMODEW)
        dm.dmPelsWidth = mode.width
        dm.dmPelsHeight = mode.height
        dm.dmDisplayFrequency = mode.refresh_rate
        dm.dmBitsPerPel = mode.bits_per_pel
        dm.u2.dmDisplayFlags = mode.display_flags
        dm.dmFields = DM_PELSWIDTH | DM_PELSHEIGHT | DM_DISPLAYFREQUENCY | DM_BITSPERPEL | DM_DISPLAYFLAGS
        return dm

    def test_mode(self, device_name: str, mode: DisplayMode) -> Tuple[bool, int, str]:
        """Test whether a requested mode is valid without actually switching resolution.
        
        Returns:
            Tuple of (is_valid, return_code, message)
        """
        dm = self._build_devmode(mode)
        result = self._api.ChangeDisplaySettingsExW(
            device_name,
            ctypes.pointer(dm),
            None,
            CDS_TEST,
            None,
        )

        msg = DISP_CHANGE_MESSAGES.get(result, f"Unknown return code ({result})")
        is_success = (result == DISP_CHANGE_SUCCESSFUL)
        if is_success:
            logger.info("Test mode %s on %s: SUCCESS", mode.display_label, device_name)
        else:
            logger.warning("Test mode %s on %s: FAILED (%d: %s)", mode.display_label, device_name, result, msg)

        return is_success, result, msg

    def apply_mode(
        self,
        device_name: str,
        mode: DisplayMode,
        save_to_registry: bool = True,
    ) -> Tuple[int, str]:
        """Apply a display mode to a specific device after pre-validating with CDS_TEST.
        
        Args:
            device_name: Windows device identifier (e.g. \\\\.\\DISPLAY1)
            mode: Requested DisplayMode
            save_to_registry: If True, uses CDS_UPDATEREGISTRY. If False, temporary change.
            
        Returns:
            Tuple of (return_code, message)
            
        Raises:
            DisplayModeChangeError: If the test or application fails.
        """
        # Step 1: Pre-test mode before applying
        is_valid, test_code, test_msg = self.test_mode(device_name, mode)
        if not is_valid:
            raise DisplayModeChangeError(test_code, f"Pre-apply validation failed: {test_msg}")

        # Step 2: Apply the mode
        dm = self._build_devmode(mode)
        flags = CDS_UPDATEREGISTRY if save_to_registry else 0

        result = self._api.ChangeDisplaySettingsExW(
            device_name,
            ctypes.pointer(dm),
            None,
            flags,
            None,
        )

        msg = DISP_CHANGE_MESSAGES.get(result, f"Unknown return code ({result})")
        if result != DISP_CHANGE_SUCCESSFUL:
            logger.error("Failed to apply mode %s to %s: %s (code %d)", mode.display_label, device_name, msg, result)
            raise DisplayModeChangeError(result, msg)

        logger.info("Successfully applied mode %s to %s (flags=%d)", mode.display_label, device_name, flags)
        return result, msg

    def restore_mode(self, device_name: str, mode: DisplayMode) -> Tuple[int, str]:
        """Restore a previously captured display mode."""
        logger.info("Restoring display %s to mode %s", device_name, mode.display_label)
        return self.apply_mode(device_name, mode, save_to_registry=True)

    def reset_display_to_registry(self, device_name: Optional[str] = None) -> Tuple[int, str]:
        """Reset display settings to the Windows registry configuration."""
        result = self._api.ChangeDisplaySettingsExW(
            device_name,
            None,
            None,
            0,
            None,
        )
        msg = DISP_CHANGE_MESSAGES.get(result, f"Unknown return code ({result})")
        if result != DISP_CHANGE_SUCCESSFUL:
            logger.warning("Reset display %s returned code %d: %s", device_name, result, msg)
        else:
            logger.info("Reset display %s successfully", device_name)
        return result, msg

    def create_snapshot(self, reason: str = "manual") -> DisplaySnapshot:
        """Capture a snapshot of the current mode for all active desktop displays."""
        import datetime

        displays = self.get_displays()
        modes: Dict[str, DisplayMode] = {}
        for d in displays:
            if d.current_mode is not None:
                modes[d.device_name] = d.current_mode

        snapshot = DisplaySnapshot(
            timestamp=datetime.datetime.now().isoformat(),
            reason=reason,
            displays=modes,
        )
        logger.info("Created display snapshot with %d monitor(s) (reason: %s)", len(modes), reason)
        return snapshot

    def restore_snapshot(self, snapshot: DisplaySnapshot) -> Dict[str, Tuple[bool, str]]:
        """Restore all displays recorded in a snapshot.
        
        Returns:
            Dictionary mapping device_name to (success, message).
        """
        results: Dict[str, Tuple[bool, str]] = {}
        for dev_name, mode in snapshot.displays.items():
            try:
                code, msg = self.restore_mode(dev_name, mode)
                results[dev_name] = (code == DISP_CHANGE_SUCCESSFUL, msg)
            except DisplayModeChangeError as e:
                results[dev_name] = (False, e.message)
            except Exception as e:
                results[dev_name] = (False, str(e))

        return results
