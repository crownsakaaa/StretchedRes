# Changelog

All notable changes to StretchDesk will be documented in this file.

This project adheres to [Semantic Versioning](https://semver.org/).

---

## [1.0.0-beta.1] — 2026-10-10

### 🎉 First Beta Release

> **Status:** Public Beta — Ready for community testing.

### ✨ Features

- **Multi-Monitor Display Discovery**
  - Enumerate all active desktop adapters and monitors via Win32 `EnumDisplayDevicesW`.
  - Auto-detect primary display, active resolution, and refresh rate.
  - Query driver-validated display modes with `EnumDisplaySettingsExW`.

- **Resolution Presets & Custom Resolution**
  - Quick-apply presets: `1280×960 (4:3)`, `1440×1080 (4:3)`, `1024×768 (4:3)`, `1280×1024 (5:4)`, `1920×1080 (16:9)`, `2560×1440 (16:9)`.
  - Custom width/height input with automatic aspect ratio calculation.
  - Pre-apply driver validation using `CDS_TEST` flag.
  - Refresh rate selector filtered by hardware-supported modes only.

- **Failsafe Recovery & Automatic Revert**
  - Automatic baseline snapshot of all display configurations at startup.
  - 15-second countdown dialog after resolution changes — auto-reverts if user doesn't confirm.
  - Unrecovered session detection with 1-click restore banner on next launch.
  - CLI emergency restore: `stretchdesk --restore` (no GUI required).

- **GPU Detection & Scaling Guide**
  - Auto-detect active GPU vendor (NVIDIA GeForce, AMD Radeon, Intel Arc/Iris).
  - Built-in step-by-step GPU scaling instructions for all three major vendors.

- **Named Profiles & Persistence**
  - Save custom resolution/refresh rate configurations per monitor as named profiles.
  - Profiles appear in preset dropdown for quick switching.
  - Atomic JSON file persistence with automatic corruption recovery (`.corrupt.bak`).

- **User Preferences**
  - Configurable auto-revert toggle and countdown timer (5–120s).
  - Persistent preferences (last display, last profile) restored on app launch.
  - System diagnostics export (sanitized, no personal data).

- **Modern Dark UI**
  - Windows 10/11 Fluent-inspired dark theme with Segoe UI typography.
  - Sky blue accent color system, card-based layout, smooth tab navigation.

### 🏗️ Technical

- Built with Python 3.11+ and PySide6 (Qt6).
- Win32 API via `ctypes` — zero external native dependencies.
- PyInstaller spec for standalone `.exe` packaging (~44MB).
- 23 unit & integration tests (all passing).

### ⚠️ Known Limitations (Beta)

- GPU scaling configuration must still be done manually through vendor control panels — StretchDesk provides guidance only.
- Games like Valorant may enforce their own viewport scaling regardless of desktop resolution.
- PyInstaller builds may trigger false-positive antivirus warnings on some engines.
- No auto-update mechanism yet.
- No multi-language / i18n support yet.

---

[1.0.0-beta.1]: https://github.com/stretchdesk/stretchdesk/releases/tag/v1.0.0-beta.1
