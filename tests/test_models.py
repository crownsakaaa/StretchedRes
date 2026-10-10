"""Unit tests for StretchDesk data models and calculations."""

import pytest
from stretchdesk.models.display_mode import (
    DisplayInfo,
    DisplayMode,
    DisplaySnapshot,
    ResolutionPreset,
    STANDARD_PRESETS,
    calculate_aspect_ratio,
)


def test_calculate_aspect_ratio() -> None:
    assert calculate_aspect_ratio(1920, 1080) == "16:9"
    assert calculate_aspect_ratio(1280, 960) == "4:3"
    assert calculate_aspect_ratio(1024, 768) == "4:3"
    assert calculate_aspect_ratio(1440, 1080) == "4:3"
    assert calculate_aspect_ratio(1280, 1024) == "5:4"
    assert calculate_aspect_ratio(1680, 1050) == "16:10"
    assert calculate_aspect_ratio(2560, 1440) == "16:9"
    assert calculate_aspect_ratio(0, 1080) == "Unknown"


def test_display_mode_properties_and_serialization() -> None:
    mode = DisplayMode(width=1280, height=960, refresh_rate=144, bits_per_pel=32, display_flags=0)
    assert mode.resolution_str == "1280x960"
    assert mode.aspect_ratio == "4:3"
    assert "1280x960 @ 144Hz (4:3)" in mode.display_label

    data = mode.to_dict()
    assert data["width"] == 1280
    assert data["height"] == 960
    assert data["refresh_rate"] == 144

    restored = DisplayMode.from_dict(data)
    assert restored == mode


def test_display_info_helpers() -> None:
    modes = [
        DisplayMode(1920, 1080, 144),
        DisplayMode(1920, 1080, 60),
        DisplayMode(1280, 960, 144),
        DisplayMode(1280, 960, 120),
        DisplayMode(1024, 768, 60),
    ]
    info = DisplayInfo(
        device_name="\\\\.\\DISPLAY1",
        device_string="NVIDIA GeForce RTX 4070",
        monitor_name="ASUS ROG Swift",
        is_primary=True,
        current_mode=modes[0],
        available_modes=modes,
    )

    assert "(Primary)" in info.friendly_name
    supported_res = info.get_supported_resolutions()
    assert supported_res == [(1920, 1080), (1280, 960), (1024, 768)]

    rates_1080p = info.get_refresh_rates_for(1920, 1080)
    assert rates_1080p == [144, 60]

    rates_960p = info.get_refresh_rates_for(1280, 960)
    assert rates_960p == [144, 120]

    rates_unsupported = info.get_refresh_rates_for(800, 600)
    assert rates_unsupported == []

    # Find mode exact refresh rate
    m_exact = info.find_mode(1280, 960, 120)
    assert m_exact is not None
    assert m_exact.refresh_rate == 120

    # Find mode highest refresh rate fallback
    m_highest = info.find_mode(1280, 960)
    assert m_highest is not None
    assert m_highest.refresh_rate == 144


def test_display_snapshot_serialization() -> None:
    snapshot = DisplaySnapshot(
        timestamp="2026-10-10T12:00:00",
        reason="test_snapshot",
        displays={
            "\\\\.\\DISPLAY1": DisplayMode(1920, 1080, 144),
            "\\\\.\\DISPLAY2": DisplayMode(1280, 960, 60),
        },
    )

    data = snapshot.to_dict()
    restored = DisplaySnapshot.from_dict(data)

    assert restored.timestamp == snapshot.timestamp
    assert restored.reason == snapshot.reason
    assert len(restored.displays) == 2
    assert restored.displays["\\\\.\\DISPLAY1"].width == 1920
    assert restored.displays["\\\\.\\DISPLAY2"].height == 960


def test_standard_presets() -> None:
    assert len(STANDARD_PRESETS) >= 5
    names = [p.name for p in STANDARD_PRESETS]
    assert "1280x960" in names
    assert "1440x1080" in names
