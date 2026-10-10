# StretchDesk

![Version](https://img.shields.io/badge/version-1.0.0--beta.1-blue) ![Status](https://img.shields.io/badge/status-beta-orange) ![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11-brightgreen) ![Python](https://img.shields.io/badge/python-3.11%2B-yellow)

**Windows Display Resolution & Scaling Configuration Assistant**

StretchDesk is a lightweight, production-grade Windows desktop application built with Python 3 and PySide6 (Qt). Its purpose is to help competitive gamers and enthusiasts safely configure custom or lower display resolutions (e.g., 1280x960 4:3, 1440x1080 4:3, 1024x768) and assist with GPU scaling to achieve stretched output on supported monitor hardware and GPU display drivers.

---

## ⚡ Technical Distinction & Integrity Principles

1. **Resolution vs. Scaling vs. In-Game Rendering:**
   - Setting a Windows desktop resolution of 1280x960 changes the OS display buffer dimensions.
   - Whether the monitor stretches the image or shows black bars depends entirely on **GPU Scaling** or monitor hardware scaling configured in the GPU Control Panel (NVIDIA, AMD, or Intel).
   - Games (like *Valorant*) may enforce letterboxing, custom viewport scaling, or native 16:9 field-of-view limits regardless of Windows desktop settings.
2. **Zero Anticheat Interference:**
   - StretchDesk **does NOT inject DLLs, inspect process memory, hook DirectX/Vulkan/OpenGL graphics APIs, or modify game files**.
   - StretchDesk does **NOT** tamper with Vanguard, Easy Anti-Cheat, BattlEye, or Windows system drivers.
   - It operates purely through documented Win32 user-mode APIs (`EnumDisplaySettingsExW`, `ChangeDisplaySettingsExW`).
   - *Disclaimer:* No third-party tool can guarantee 100% false-positive immunity from anti-cheat systems. However, StretchDesk behaves strictly like standard Windows Display Settings.

---

## 🚀 Key Features

* **Display Discovery & Multi-Monitor Support:**
  - Enumerates all active desktop display adapters and monitors via `EnumDisplayDevicesW`.
  - Automatically identifies the primary display, current active resolution, and refresh rate.
  - Queries driver-validated display modes using `EnumDisplaySettingsExW`.
* **Safe Resolution Presets & Custom Resolution Validation:**
  - Quick presets: `1280x960 (4:3)`, `1440x1080 (4:3)`, `1024x768 (4:3)`, `1280x1024 (5:4)`, `1920x1080 (16:9)`, `2560x1440 (16:9)`.
  - Custom resolution inputs with aspect ratio calculation and pre-apply driver validation (`CDS_TEST`).
  - Refresh rate selector filters only modes supported by the active graphics driver—preventing out-of-range signals.
* **Failsafe Recovery & Revert Countdown:**
  - Automatic snapshot of baseline display configurations taken before any modification.
  - Interactive 15-second countdown dialog (`Keep Changes` vs `Revert`). If user confirmation is not received (e.g., black screen or out-of-range), settings automatically revert.
  - Unrecovered session detection: If the app crashes or restarts while a temporary mode is active, an alert banner offers 1-click restoration.
  - Dedicated CLI emergency restore: `stretchdesk --restore` restores desktop resolution without launching the GUI.
* **GPU Detection & Vendor-Specific Scaling Assistant:**
  - Detects active primary graphics adapter (NVIDIA GeForce, AMD Radeon, Intel Arc/Iris).
  - Built-in visual scaling guide with step-by-step instructions for NVIDIA Control Panel, AMD Software: Adrenalin Edition, and Intel Graphics Command Center.
* **Named Profiles & Preferences:**
  - Save custom resolution and refresh rate configurations per monitor.
  - Export sanitized system diagnostics report excluding personal information.
  - Atomic JSON file persistence with automatic corruption recovery (`.corrupt.bak`).

---

## 📦 Project Architecture

```
stretchdesk/
├── src/
│   └── stretchdesk/
│       ├── __init__.py              # Package version (1.0.0-beta.1)
│       ├── main.py                  # Entry point (CLI & GUI bootstrap)
│       ├── models/
│       │   └── display_mode.py      # DisplayMode, DisplayInfo, ResolutionPreset
│       ├── services/
│       │   ├── windows_api.py       # Win32 ctypes structures & user32 bindings
│       │   ├── display_service.py   # Mode enumeration, testing, & application
│       │   ├── gpu_detection.py     # GPU vendor & model detection
│       │   ├── recovery_service.py  # Baseline snapshots & failsafe rollback
│       │   └── scaling_guide.py     # Vendor guidance & official documentation
│       ├── storage/
│       │   └── settings_store.py    # Atomic settings & profile persistence
│       └── ui/
│           ├── styles.py            # Dark aesthetic QSS design system
│           ├── revert_dialog.py     # Safety countdown confirmation dialog
│           ├── scaling_guide_dialog.py # GPU scaling instructions modal
│           ├── settings_dialog.py   # Profiles & diagnostic export dialog
│           ├── display_panel.py     # Main controls, presets, & resolution grid
│           └── main_window.py       # Application shell & banner manager
├── tests/                           # 21 unit & integration test suites
│   ├── test_display_service.py
│   ├── test_gpu_detection.py
│   ├── test_models.py
│   ├── test_recovery_service.py
│   ├── test_settings_store.py
│   └── test_ui.py
├── pyproject.toml
├── stretchdesk.spec                 # PyInstaller standalone build configuration
├── prd.md
└── README.md
```

---

## 🛠️ Setup & Execution

### Prerequisites
* Windows 10 (x64) or Windows 11 (x64)
* Python 3.11, 3.12, or 3.13 (64-bit)

### Installation

```powershell
# Clone or navigate to the repository
cd d:\truesterch

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate

# Install dependencies in editable mode
pip install -e ".[dev]"
```

### Running the Application

```powershell
# Launch GUI
python -m stretchdesk.main

# Or using the console script
stretchdesk

# Emergency CLI Restore (reverts displays to original startup state without GUI)
stretchdesk --restore
```

---

## 🧪 Running Tests

Tests include unit verification of Windows DEVMODE structures, deduplication algorithms, atomic storage recovery, GPU detection heuristics, and headless PySide6 offscreen GUI testing:

```powershell
# Run full pytest suite
.venv\Scripts\pytest -v
```

---

## 📦 Building Standalone Executable (PyInstaller)

To build a standalone Windows 64-bit executable:

```powershell
.venv\Scripts\pyinstaller --clean stretchdesk.spec
```

The compiled binary will be placed at:
```
dist/StretchDesk.exe
```

### Antivirus False-Positive Guidance
Because PyInstaller bundles a Python runtime and calls user32 display configuration functions, generic heuristics on some antivirus engines may flag freshly compiled binaries.
* StretchDesk is strictly signed-friendly and open-source.
* Never use obfuscation or packing techniques designed to evade detection.
* Submit false-positive reports directly to Microsoft Defender Security Intelligence or vendor portals if needed.
* In enterprise or restricted environments, run directly from Python source.

---

## 🖥️ GPU Scaling Guide for Stretched Output

Windows resolution controls only the internal pixel canvas. To stretch lower resolutions without horizontal black bars (pillarboxing), configure your GPU driver:

### 1. NVIDIA
1. Right-click desktop > **NVIDIA Control Panel**.
2. Go to **Display** > **Adjust desktop size and position**.
3. Under *Select a scaling mode*, choose **Full-screen**.
4. Under *Perform scaling on*, choose **GPU** (or Display).
5. Check *Override the scaling mode set by games and programs* and click **Apply**.

### 2. AMD Radeon
1. Right-click desktop > **AMD Software: Adrenalin Edition**.
2. Click **Settings** (gear icon) > **Display**.
3. Toggle **GPU Scaling** to **Enabled**.
4. Set **Scaling Mode** to **Full panel**.

### 3. Intel Graphics
1. Open **Intel Graphics Command Center**.
2. Go to **Display** > select your active screen.
3. Under **Scale**, select **Stretched** (or *Scale Full Screen*).

---

## 🛡️ Display Recovery Troubleshooting

If your monitor loses signal or turns black when changing resolutions:
1. **Automatic Revert:** Do not touch the keyboard or mouse for 15 seconds. StretchDesk automatically rolls back to your previous working mode.
2. **Key Combo Revert:** Press `Esc` or `Space` while the countdown dialog is active.
3. **Emergency CLI:** Open PowerShell / Command Prompt and run:
   ```powershell
   StretchDesk.exe --restore
   ```
4. **Windows Emergency Shortcut:** Press `Win + Ctrl + Shift + B` to restart the Windows graphics driver subsystem.
