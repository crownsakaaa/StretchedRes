# Changelog

All notable changes to **Stretched Resolution Tool** are documented in this file.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

---

## [1.2.1] — 2026-08-24

### Removed
- **Game Auto-Detection**: the auto-switch feature that watched for the VALORANT process (and its toggle checkbox) has been removed entirely — not just disabled. Rationale: stretched resolution should only be active while inside a match, never in the lobby, so switching must stay under manual user control via hotkeys/presets. Additionally, continuously polling for the game process was judged an unnecessary anti-cheat (Vanguard) risk surface; read-only or not, it's safer to have no code observing the game process at all. Manual switching (hotkeys, preset buttons, custom resolution) is unaffected.

---

## [1.2.0] — 2026-08-24

### Added
- **Global Hotkeys**: `Ctrl+Alt+1`–`Ctrl+Alt+4` switch popular presets, `Ctrl+Alt+0` restores native — works anywhere, even when the app is parked in the tray. Registered via Win32 `RegisterHotKey` (no keystroke hooks); custom bindings load from `settings.json`.
- **Game Auto-Detection**: polls for the `VALORANT` process every 3 s and automatically applies your saved resolution on launch, restoring native when the game exits. Read-only process enumeration only — no injection, safe alongside Vanguard. Toggleable via checkbox, preference persisted.
- **Persistent Last Resolution**: the last successfully applied resolution is stored in `%APPDATA%\StretchedRes\settings.json` and silently re-applied on next launch.
- **System Tray Icon**: minimizing or clicking ✕ parks the app in the tray (gone from taskbar/alt-tab); right-click menu offers Open, all six presets, native restore, and Exit.
- **Toast Notifications**: small themed toast in the bottom-right corner confirms every resolution change — green dot on success, red on failure.

---

## [1.1.0] — 2026-08-22

### Fixed & Improved
- **Direct Multi-Pass Resolution Switching**:
  - Removed premature driver mode validation that blocked custom resolutions (like `1080×1080`).
  - Added multi-pass switching: attempts full parameter switch, flexible refresh rate fallback, and direct Win32 application.
- **Reliable Native Reset**:
  - Captured immutable `NativeResolution` baseline upon initial application startup.
  - "Restore Native" button now explicitly switches back to the exact pre-launch width, height, and refresh rate.
- **Complete UI Redesign (Tactical Esports Aesthetic)**:
  - Replaced generic bubbly cards and emoji placeholders with razor-sharp, dark matte esports styling (Valorant / Tactical UI inspired).
  - Active display telemetry card with live status pills (`[ 144 HZ ]`, `[ 16:9 NATIVE ]`, `[ ONLINE ]`).
  - Dynamic aspect ratio calculation indicator for custom inputs.
  - Integrated live status telemetry line showing exact Win32 call results.

---

## [1.0.0] — 2026-08-22

### Added
- **Project scaffolding**: WPF project targeting .NET 9 with MVVM architecture
- **P/Invoke display service**: `EnumDisplaySettingsW` and `ChangeDisplaySettingsExW` integration via `user32.dll`
- **Preset resolution buttons**: Quick-switch buttons for common stretched resolutions
- **Single-file publish**: Configured for self-contained `.exe` output
- **Documentation**: ARCHITECTURE.md, CHANGELOG.md, README.md, LICENSE (MIT), CONTRIBUTING.md
