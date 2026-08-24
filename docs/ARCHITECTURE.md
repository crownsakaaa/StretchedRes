# Architecture — Stretched Resolution Tool

## Overview

This is a native Windows desktop application built with **C# / WPF (.NET 9)**. It allows gamers to quickly switch their display resolution to "stretched" aspect ratios (4:3, 5:4, etc.) commonly used in competitive FPS games like Valorant.

## Architecture Pattern: MVVM

The app follows the **Model-View-ViewModel (MVVM)** pattern, the standard for WPF applications:

```
┌─────────────────────────────────────────────────────┐
│                    VIEW (XAML)                       │
│  MainWindow.xaml                                    │
│  ┌───────────┐ ┌──────────┐ ┌───────────────────┐  │
│  │  Preset   │ │  Custom  │ │  Available Modes  │  │
│  │  Buttons  │ │  Input   │ │  List             │  │
│  └─────┬─────┘ └────┬─────┘ └─────────┬─────────┘  │
│        │             │                 │            │
│ ───────┼─────────────┼─────────────────┼─────────── │
│        ▼             ▼                 ▼            │
│             ┌──────────────────┐                    │
│             │   VIEWMODEL      │                    │
│             │  MainViewModel   │                    │
│             │                  │                    │
│             │  • Properties    │  ◄─── INotifyPropertyChanged
│             │  • Commands      │  ◄─── ICommand (RelayCommand)
│             └────────┬─────────┘                    │
│                      │                              │
│ ─────────────────────┼───────────────────────────── │
│                      ▼                              │
│             ┌──────────────────┐                    │
│             │   SERVICE        │                    │
│             │  DisplayService  │                    │
│             │                  │                    │
│             │  P/Invoke:       │                    │
│             │  • user32.dll    │                    │
│             └────────┬─────────┘                    │
│                      │                              │
│                      ▼                              │
│             ┌──────────────────┐                    │
│             │   Win32 API      │                    │
│             │  (OS / GPU       │                    │
│             │   Driver)        │                    │
│             └──────────────────┘                    │
└─────────────────────────────────────────────────────┘
```

### Why MVVM?

1. **WPF's data binding system is designed for it** — XAML bindings, commands, and converters map directly to ViewModel properties
2. **Separation of concerns** — UI layout (XAML) is completely separate from logic (C#), making each independently testable
3. **No third-party framework needed** — We implement `INotifyPropertyChanged` and `RelayCommand` ourselves to keep dependencies at zero

## Project Structure

```
src/StretchedRes/
├── App.xaml(.cs)               Entry point, resource loading
├── MainWindow.xaml(.cs)        Main UI, title bar, tray/minimize lifecycle handlers
├── Models/
│   ├── DisplayResolution.cs    POCO: width, height, refresh rate, aspect ratio
│   └── HotkeyBinding.cs        Hotkey shortcut → target resolution mapping
├── Services/
│   ├── DisplayService.cs       P/Invoke layer (EnumDisplaySettings, ChangeDisplaySettingsEx)
│   ├── HotkeyService.cs        P/Invoke layer (RegisterHotKey/UnregisterHotKey + WndProc hook)
│   ├── SettingsService.cs      JSON persistence (%APPDATA%/StretchedRes/settings.json)
│   ├── TrayService.cs          WinForms NotifyIcon wrapper + tray context menu
│   └── ToastService.cs         Corner toast window for switch feedback
├── ViewModels/
│   └── MainViewModel.cs        MVVM ViewModel + RelayCommand + ResolutionPreset
├── Converters/
│   └── StringToVisibilityConverter.cs   XAML value converter
└── Themes/
    └── ModernTheme.xaml         Dark theme resource dictionary
```

## Key Design Decisions

### 1. Static DisplayService (no DI)

The `DisplayService` is a static class rather than an injected dependency. Rationale:
- This is a single-purpose tool, not a large application
- The Win32 API calls are inherently global (they affect the system display)
- Adding a DI container for one service would be over-engineering

### 2. P/Invoke Approach

We call `user32.dll` directly via `[DllImport]` rather than using a wrapper library because:
- Only 2 functions are needed (`EnumDisplaySettingsW`, `ChangeDisplaySettingsExW`)
- Zero external dependencies — no NuGet packages required
- Full control over the marshalling of the `DEVMODE` struct

### 3. CDS_TEST Before CDS_UPDATEREGISTRY

Before applying a resolution change, we first call `ChangeDisplaySettingsExW` with the `CDS_TEST` flag. This validates that the mode is supported without actually changing anything. Only if the test passes do we apply with `CDS_UPDATEREGISTRY`.

### 4. Custom Window Chrome

The app uses `WindowStyle="None"` with `AllowsTransparency="True"` to remove the default Windows title bar and implement a custom dark-themed title bar. This gives full control over the app's visual appearance while still supporting drag, minimize, and close.

### 5. No Custom Resolution Creation

This tool deliberately does **not** attempt to create custom resolutions via registry hacks or driver APIs. Creating custom resolutions is a per-GPU-vendor operation (NVIDIA's `NvAPI`, AMD's `ADL`) and carries risk of display issues. Instead, we document that users should add custom resolutions via their GPU control panel, and this tool then picks them up via `EnumDisplaySettings`.

## Data Flow

1. **App starts** → `MainViewModel` constructor calls `DisplayService.GetCurrentResolution()` and `GetAvailableResolutions()`
2. **User clicks preset** → `ApplyPresetCommand` fires → parses "WxH" string → calls `DisplayService.SetResolution(w, h)`
3. **SetResolution** → finds best match (highest refresh rate) → `CDS_TEST` → `CDS_UPDATEREGISTRY` → returns result
4. **ViewModel** → updates `StatusMessage`, `StatusIsError/Success` → refreshes `CurrentResolution`
5. **XAML bindings** → auto-update UI via `INotifyPropertyChanged`

## Build & Publish

The `.csproj` is configured for single-file self-contained publish:

```bash
dotnet publish src/StretchedRes -c Release -r win-x64 --self-contained -p:PublishSingleFile=true -o publish/
```

This produces a single `.exe` (~60-80MB) that includes the .NET runtime and all dependencies. No installation of .NET is required on the target machine.
