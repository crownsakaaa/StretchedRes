"""Display recovery and safety workflow manager.

Tracks initial display state, provides crash-recovery checks, and handles
automatic revert timers to ensure users never get stuck on an invalid or black screen.
"""

from __future__ import annotations

import logging
from typing import Dict, Optional, Tuple

from stretchdesk.models.display_mode import DisplayInfo, DisplayMode, DisplaySnapshot
from stretchdesk.services.display_service import DisplayService
from stretchdesk.storage.settings_store import SettingsStore

logger = logging.getLogger(__name__)


class RecoveryService:
    """Coordinates snapshot capture, crash recovery, and display restoration."""

    def __init__(self, display_service: DisplayService, settings_store: SettingsStore) -> None:
        self.display_service = display_service
        self.settings_store = settings_store
        self._initial_snapshot: Optional[DisplaySnapshot] = None

    def ensure_initial_snapshot(self) -> DisplaySnapshot:
        """Capture the baseline display configuration if not already captured."""
        if self._initial_snapshot is None:
            # First check if there is an existing persistent snapshot from a prior run
            persisted = self.settings_store.get_original_snapshot()
            if persisted:
                try:
                    self._initial_snapshot = DisplaySnapshot.from_dict(persisted)
                    logger.info("Restored baseline snapshot from persistent store")
                except Exception as e:
                    logger.warning("Failed to decode persisted snapshot: %s", e)

            # If still None, capture current hardware state
            if self._initial_snapshot is None:
                self._initial_snapshot = self.display_service.create_snapshot(reason="startup_baseline")
                self.settings_store.save_original_snapshot(self._initial_snapshot.to_dict())

        return self._initial_snapshot

    def get_initial_mode_for_device(self, device_name: str) -> Optional[DisplayMode]:
        """Get the baseline mode recorded for a specific display device."""
        snapshot = self.ensure_initial_snapshot()
        return snapshot.displays.get(device_name)

    def has_unrecovered_session(self) -> bool:
        """Check if a previous session left a saved snapshot that was never restored."""
        return self.settings_store.get_original_snapshot() is not None

    def restore_initial_displays(self) -> Dict[str, Tuple[bool, str]]:
        """Restore all monitors to their captured baseline settings."""
        snapshot = self.ensure_initial_snapshot()
        logger.info("Executing recovery restoration for all displays")
        results = self.display_service.restore_snapshot(snapshot)
        # Clear persisted snapshot once restored
        all_ok = all(success for success, _ in results.values())
        if all_ok:
            self.settings_store.clear_original_snapshot()
            self._initial_snapshot = None
        return results

    def restore_single_device(self, device_name: str) -> Tuple[bool, str]:
        """Restore a single device to its initial baseline resolution."""
        mode = self.get_initial_mode_for_device(device_name)
        if mode is None:
            logger.warning("No initial baseline mode found for %s, resetting via registry", device_name)
            code, msg = self.display_service.reset_display_to_registry(device_name)
            return code == 0, msg

        try:
            code, msg = self.display_service.restore_mode(device_name, mode)
            return code == 0, msg
        except Exception as e:
            logger.error("Failed to restore %s: %s", device_name, e)
            return False, str(e)
