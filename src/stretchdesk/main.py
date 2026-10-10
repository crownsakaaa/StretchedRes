"""Application entry point for StretchDesk."""

from __future__ import annotations

import argparse
import logging
import os
import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from stretchdesk import __version__
from stretchdesk.services.display_service import DisplayService
from stretchdesk.services.recovery_service import RecoveryService
from stretchdesk.storage.settings_store import SettingsStore
from stretchdesk.ui.main_window import MainWindow
from stretchdesk.ui.styles import DARK_THEME_QSS


def setup_logging() -> None:
    """Configure structured logging for StretchDesk."""
    appdata = os.environ.get("APPDATA")
    if appdata:
        log_dir = Path(appdata) / "StretchDesk" / "logs"
    else:
        log_dir = Path.home() / ".stretchdesk" / "logs"

    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "stretchdesk.log"

    handlers: list[logging.Handler] = [logging.FileHandler(log_file, encoding="utf-8")]
    if sys.stdout is not None:
        handlers.append(logging.StreamHandler(sys.stdout))

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=handlers,
    )


def handle_cli_restore() -> int:
    """CLI emergency restore command: restores displays to startup baseline without GUI."""
    setup_logging()
    logger = logging.getLogger("stretchdesk.cli")
    logger.info("Executing emergency CLI display restoration...")
    display_service = DisplayService()
    settings_store = SettingsStore()
    recovery_service = RecoveryService(display_service, settings_store)

    results = recovery_service.restore_initial_displays()
    all_success = True
    for dev, (success, msg) in results.items():
        if success:
            logger.info("Restored %s successfully: %s", dev, msg)
        else:
            logger.error("Failed to restore %s: %s", dev, msg)
            all_success = False

    return 0 if all_success else 1


def main() -> int:
    """Main StretchDesk application runner."""
    parser = argparse.ArgumentParser(
        prog="stretchdesk",
        description="Windows Display Resolution & Scaling Configuration Assistant",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"StretchDesk {__version__}",
    )
    parser.add_argument(
        "--restore",
        action="store_true",
        help="Emergency CLI restore: restore displays to baseline startup settings and exit.",
    )

    args = parser.parse_args()

    if args.restore:
        return handle_cli_restore()

    setup_logging()
    logger = logging.getLogger("stretchdesk.main")
    logger.info("Starting StretchDesk v%s on Python %s", __version__, sys.version)

    # Enable High DPI scaling
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("StretchDesk")
    app.setApplicationVersion(__version__)
    app.setOrganizationName("StretchDesk")
    app.setStyleSheet(DARK_THEME_QSS)

    window = MainWindow()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
