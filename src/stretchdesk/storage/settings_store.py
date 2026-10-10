"""Persistent settings and state store for StretchDesk.

Manages application preferences, user profiles, and original display snapshots.
Uses atomic file writes and graceful corruption recovery.
"""

from __future__ import annotations

import json
import logging
import os
import shutil
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class ProfileConfig:
    """Named profile configuration."""

    name: str
    target_device: str
    width: int
    height: int
    refresh_rate: int
    description: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> ProfileConfig:
        return cls(
            name=str(data.get("name", "Default")),
            target_device=str(data.get("target_device", "")),
            width=int(data.get("width", 1280)),
            height=int(data.get("height", 960)),
            refresh_rate=int(data.get("refresh_rate", 60)),
            description=str(data.get("description", "")),
        )


@dataclass
class AppSettings:
    """User preferences and persistent state."""

    revert_timeout_seconds: int = 15
    auto_revert_enabled: bool = True
    last_device: Optional[str] = None
    last_preset_name: Optional[str] = None
    original_snapshots: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    profiles: Dict[str, Dict[str, Any]] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "revert_timeout_seconds": self.revert_timeout_seconds,
            "auto_revert_enabled": self.auto_revert_enabled,
            "last_device": self.last_device,
            "last_preset_name": self.last_preset_name,
            "original_snapshots": self.original_snapshots,
            "profiles": self.profiles,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> AppSettings:
        timeout = int(data.get("revert_timeout_seconds", 15))
        if timeout < 5 or timeout > 120:
            timeout = 15

        return cls(
            revert_timeout_seconds=timeout,
            auto_revert_enabled=bool(data.get("auto_revert_enabled", True)),
            last_device=data.get("last_device"),
            last_preset_name=data.get("last_preset_name"),
            original_snapshots=data.get("original_snapshots", {}),
            profiles=data.get("profiles", {}),
        )


class SettingsStore:
    """Safe persistent storage manager."""

    def __init__(self, config_dir: Optional[Path] = None) -> None:
        if config_dir is None:
            appdata = os.environ.get("APPDATA")
            if appdata:
                self.config_dir = Path(appdata) / "StretchDesk"
            else:
                self.config_dir = Path.home() / ".stretchdesk"
        else:
            self.config_dir = config_dir

        self.config_file = self.config_dir / "settings.json"
        self._settings: Optional[AppSettings] = None

    def _ensure_dir(self) -> None:
        self.config_dir.mkdir(parents=True, exist_ok=True)

    def load(self) -> AppSettings:
        """Load settings from disk with fallback to defaults on corruption."""
        if self._settings is not None:
            return self._settings

        if not self.config_file.exists():
            self._settings = AppSettings()
            return self._settings

        try:
            with open(self.config_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict):
                raise ValueError("Settings root must be a JSON object")
            self._settings = AppSettings.from_dict(data)
            logger.info("Successfully loaded settings from %s", self.config_file)
        except Exception as e:
            logger.warning("Failed to parse settings file (%s), recovering with defaults: %s", self.config_file, e)
            # Create a backup of the corrupted file for safety
            try:
                backup = self.config_file.with_suffix(".corrupt.bak")
                shutil.copy2(self.config_file, backup)
            except Exception:
                pass
            self._settings = AppSettings()

        return self._settings

    def save(self, settings: Optional[AppSettings] = None) -> None:
        """Save settings to disk using atomic rename."""
        if settings is not None:
            self._settings = settings
        elif self._settings is None:
            self._settings = AppSettings()

        self._ensure_dir()
        data = self._settings.to_dict()

        # Atomic write: write to temp file in same directory, then rename
        temp_file = self.config_file.with_suffix(".tmp")
        try:
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            os.replace(temp_file, self.config_file)
            logger.info("Saved settings to %s", self.config_file)
        except Exception as e:
            logger.error("Failed to save settings: %s", e)
            if temp_file.exists():
                try:
                    temp_file.unlink()
                except Exception:
                    pass
            raise

    def get_original_snapshot(self) -> Optional[Dict[str, Any]]:
        """Retrieve the persisted original display configuration snapshot if one exists."""
        settings = self.load()
        return settings.original_snapshots.get("startup")

    def save_original_snapshot(self, snapshot_dict: Dict[str, Any]) -> None:
        """Persist the initial display configuration before any resolution modifications."""
        settings = self.load()
        # Only save if not already captured
        if "startup" not in settings.original_snapshots:
            settings.original_snapshots["startup"] = snapshot_dict
            self.save(settings)
            logger.info("Persisted startup display snapshot for crash recovery")

    def clear_original_snapshot(self) -> None:
        """Clear the persisted snapshot after restoring successfully."""
        settings = self.load()
        if "startup" in settings.original_snapshots:
            del settings.original_snapshots["startup"]
            self.save(settings)
            logger.info("Cleared startup display snapshot")
