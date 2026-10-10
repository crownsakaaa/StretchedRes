"""Windows Display Configuration ctypes definitions and constants.

Provides low-level ctypes structures and function prototypes for:
- EnumDisplayDevicesW
- EnumDisplaySettingsExW
- ChangeDisplaySettingsExW
"""

from __future__ import annotations

import ctypes
from ctypes import wintypes
from typing import Dict

# Display change flags
CDS_UPDATEREGISTRY = 0x00000001
CDS_TEST = 0x00000002
CDS_FULLSCREEN = 0x00000004
CDS_GLOBAL = 0x00000008
CDS_SET_PRIMARY = 0x00000010
CDS_RESET = 0x40000000
CDS_NORESET = 0x10000000

# ChangeDisplaySettings return codes
DISP_CHANGE_SUCCESSFUL = 0
DISP_CHANGE_RESTART = 1
DISP_CHANGE_FAILED = -1
DISP_CHANGE_BADMODE = -2
DISP_CHANGE_NOTUPDATED = -3
DISP_CHANGE_BADFLAGS = -4
DISP_CHANGE_BADPARAM = -5
DISP_CHANGE_BADDUALVIEW = -6

DISP_CHANGE_MESSAGES: Dict[int, str] = {
    DISP_CHANGE_SUCCESSFUL: "The display settings change was successful.",
    DISP_CHANGE_RESTART: "The computer must be restarted for the graphics mode to work.",
    DISP_CHANGE_FAILED: "The display driver failed the specified graphics mode.",
    DISP_CHANGE_BADMODE: "The graphics mode is not supported by the display device.",
    DISP_CHANGE_NOTUPDATED: "Unable to write settings to the registry.",
    DISP_CHANGE_BADFLAGS: "Invalid flags were passed to ChangeDisplaySettings.",
    DISP_CHANGE_BADPARAM: "Invalid parameter passed to ChangeDisplaySettings.",
    DISP_CHANGE_BADDUALVIEW: "The settings change was unsuccessful because of DualView limitations.",
}

# Enum settings indices
ENUM_CURRENT_SETTINGS = -1
ENUM_REGISTRY_SETTINGS = -2

# DEVMODE fields masks
DM_BITSPERPEL = 0x00040000
DM_PELSWIDTH = 0x00080000
DM_PELSHEIGHT = 0x00100000
DM_DISPLAYFLAGS = 0x00200000
DM_DISPLAYFREQUENCY = 0x00400000

# DISPLAY_DEVICE StateFlags
DISPLAY_DEVICE_ATTACHED_TO_DESKTOP = 0x00000001
DISPLAY_DEVICE_MULTI_DRIVER = 0x00000002
DISPLAY_DEVICE_PRIMARY_DEVICE = 0x00000004
DISPLAY_DEVICE_MIRRORING_DRIVER = 0x00000008
DISPLAY_DEVICE_VGA_COMPATIBLE = 0x00000010
DISPLAY_DEVICE_REMOVABLE = 0x00000020
DISPLAY_DEVICE_ACC_DRIVER = 0x00000040
DISPLAY_DEVICE_MODESPRUNED = 0x08000000
DISPLAY_DEVICE_REMOTE = 0x04000000
DISPLAY_DEVICE_DISCONNECT = 0x02000000


class POINTL(ctypes.Structure):
    _fields_ = [
        ("x", wintypes.LONG),
        ("y", wintypes.LONG),
    ]


class _DUMMYUNIONNAME(ctypes.Union):
    class _DUMMYSTRUCTNAME(ctypes.Structure):
        _fields_ = [
            ("dmOrientation", wintypes.SHORT),
            ("dmPaperSize", wintypes.SHORT),
            ("dmPaperLength", wintypes.SHORT),
            ("dmPaperWidth", wintypes.SHORT),
            ("dmScale", wintypes.SHORT),
            ("dmCopies", wintypes.SHORT),
            ("dmDefaultSource", wintypes.SHORT),
            ("dmPrintQuality", wintypes.SHORT),
        ]

    class _DISPLAYSTRUCT(ctypes.Structure):
        _fields_ = [
            ("dmPosition", POINTL),
            ("dmDisplayOrientation", wintypes.DWORD),
            ("dmDisplayFixedOutput", wintypes.DWORD),
        ]

    _anonymous_ = ["d"]
    _fields_ = [
        ("s", _DUMMYSTRUCTNAME),
        ("d", _DISPLAYSTRUCT),
    ]


class _DUMMYUNIONNAME2(ctypes.Union):
    _fields_ = [
        ("dmDisplayFlags", wintypes.DWORD),
        ("dmNup", wintypes.DWORD),
    ]


class DEVMODEW(ctypes.Structure):
    _anonymous_ = ["u1", "u2"]
    _fields_ = [
        ("dmDeviceName", wintypes.WCHAR * 32),
        ("dmSpecVersion", wintypes.WORD),
        ("dmDriverVersion", wintypes.WORD),
        ("dmSize", wintypes.WORD),
        ("dmDriverExtra", wintypes.WORD),
        ("dmFields", wintypes.DWORD),
        ("u1", _DUMMYUNIONNAME),
        ("dmColor", wintypes.SHORT),
        ("dmDuplex", wintypes.SHORT),
        ("dmYResolution", wintypes.SHORT),
        ("dmTTOption", wintypes.SHORT),
        ("dmCollate", wintypes.SHORT),
        ("dmFormName", wintypes.WCHAR * 32),
        ("dmLogPixels", wintypes.WORD),
        ("dmBitsPerPel", wintypes.DWORD),
        ("dmPelsWidth", wintypes.DWORD),
        ("dmPelsHeight", wintypes.DWORD),
        ("u2", _DUMMYUNIONNAME2),
        ("dmDisplayFrequency", wintypes.DWORD),
        ("dmICMMethod", wintypes.DWORD),
        ("dmICMIntent", wintypes.DWORD),
        ("dmMediaType", wintypes.DWORD),
        ("dmDitherType", wintypes.DWORD),
        ("dmReserved1", wintypes.DWORD),
        ("dmReserved2", wintypes.DWORD),
        ("dmPanningWidth", wintypes.DWORD),
        ("dmPanningHeight", wintypes.DWORD),
    ]


class DISPLAY_DEVICEW(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD),
        ("DeviceName", wintypes.WCHAR * 32),
        ("DeviceString", wintypes.WCHAR * 128),
        ("StateFlags", wintypes.DWORD),
        ("DeviceID", wintypes.WCHAR * 128),
        ("DeviceKey", wintypes.WCHAR * 128),
    ]


def get_user32() -> ctypes.WinDLL:
    """Return the user32.dll instance with function argument & return types configured."""
    user32 = ctypes.windll.user32

    # EnumDisplayDevicesW
    user32.EnumDisplayDevicesW.argtypes = [
        wintypes.LPCWSTR,
        wintypes.DWORD,
        ctypes.POINTER(DISPLAY_DEVICEW),
        wintypes.DWORD,
    ]
    user32.EnumDisplayDevicesW.restype = wintypes.BOOL

    # EnumDisplaySettingsExW
    user32.EnumDisplaySettingsExW.argtypes = [
        wintypes.LPCWSTR,
        wintypes.DWORD,
        ctypes.POINTER(DEVMODEW),
        wintypes.DWORD,
    ]
    user32.EnumDisplaySettingsExW.restype = wintypes.BOOL

    # ChangeDisplaySettingsExW
    user32.ChangeDisplaySettingsExW.argtypes = [
        wintypes.LPCWSTR,
        ctypes.POINTER(DEVMODEW),
        wintypes.HWND,
        wintypes.DWORD,
        wintypes.LPVOID,
    ]
    user32.ChangeDisplaySettingsExW.restype = wintypes.LONG

    return user32
