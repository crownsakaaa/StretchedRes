"""Unit tests for SettingsStore and persistence resilience."""

import json
from pathlib import Path
import pytest
from stretchdesk.storage.settings_store import AppSettings, ProfileConfig, SettingsStore


def test_settings_store_defaults_and_save_load(tmp_path: Path) -> None:
    store = SettingsStore(config_dir=tmp_path)
    settings = store.load()

    assert settings.auto_revert_enabled is True
    assert settings.revert_timeout_seconds == 15

    # Modify and save
    settings.revert_timeout_seconds = 25
    settings.last_preset_name = "1280x960"
    store.save(settings)

    # Reload fresh instance
    new_store = SettingsStore(config_dir=tmp_path)
    reloaded = new_store.load()
    assert reloaded.revert_timeout_seconds == 25
    assert reloaded.last_preset_name == "1280x960"


def test_settings_store_corruption_recovery(tmp_path: Path) -> None:
    store = SettingsStore(config_dir=tmp_path)
    config_file = tmp_path / "settings.json"

    # Write corrupt JSON to file
    tmp_path.mkdir(parents=True, exist_ok=True)
    with open(config_file, "w", encoding="utf-8") as f:
        f.write("{this is not valid json!;;;")

    # Store should recover gracefully with defaults and create a .corrupt.bak
    settings = store.load()
    assert settings.auto_revert_enabled is True
    assert settings.revert_timeout_seconds == 15
    assert (tmp_path / "settings.corrupt.bak").exists()


def test_settings_store_snapshot_lifecycle(tmp_path: Path) -> None:
    store = SettingsStore(config_dir=tmp_path)
    assert store.get_original_snapshot() is None

    sample_snapshot = {
        "timestamp": "2026-10-10T12:00:00",
        "reason": "startup",
        "displays": {
            "\\\\.\\DISPLAY1": {"width": 1920, "height": 1080, "refresh_rate": 144, "bits_per_pel": 32, "display_flags": 0}
        },
    }

    store.save_original_snapshot(sample_snapshot)
    assert store.get_original_snapshot() is not None
    assert store.get_original_snapshot()["displays"]["\\\\.\\DISPLAY1"]["width"] == 1920

    # Ensure duplicate save does not overwrite original baseline
    modified_snapshot = dict(sample_snapshot)
    modified_snapshot["reason"] = "overwrite_attempt"
    store.save_original_snapshot(modified_snapshot)
    assert store.get_original_snapshot()["reason"] == "startup"

    store.clear_original_snapshot()
    assert store.get_original_snapshot() is None


def test_profile_config_roundtrip() -> None:
    profile = ProfileConfig(
        name="Valorant Pro",
        target_device="\\\\.\\DISPLAY1",
        width=1280,
        height=960,
        refresh_rate=240,
        description="Competitive mode",
    )
    data = profile.to_dict()
    restored = ProfileConfig.from_dict(data)
    assert restored == profile
