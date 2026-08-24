# 🎮 Stretched Resolution Tool

> Created by **crownsska**

A modern, lightweight Windows desktop app for quickly switching your display to stretched resolutions — built for competitive FPS gamers (Valorant, CS2, etc.) who want that 4:3 / 5:4 stretched experience.

![Windows](https://img.shields.io/badge/platform-Windows-blue?logo=windows)
![.NET 9](https://img.shields.io/badge/.NET-9.0-purple?logo=dotnet)
![License](https://img.shields.io/badge/license-MIT-green)

<!-- TODO: Add screenshot here -->
<!-- ![Screenshot](docs/images/screenshot.png) -->

---

## ✨ Features

- **One-click presets** — Switch to popular stretched resolutions instantly:
  - 1280×960, 1440×1080, 1024×768 (4:3)
  - 1280×1024 (5:4)
  - 1680×1050 (16:10)
- **Custom resolution** — Enter any width × height and apply
- **Reset button** — Instantly revert to your native/default resolution
- **Global hotkeys** — `Ctrl+Alt+1`…`Ctrl+Alt+4` switch presets, `Ctrl+Alt+0` restores native — even while gaming
- **Remembers last resolution** — Re-applies automatically on next launch (`%APPDATA%\StretchedRes\settings.json`)
- **System tray** — Minimize or close to tray; control everything from the right-click menu without a taskbar presence
- **Toast feedback** — Small corner notification confirms every resolution change
- **Modern dark UI** — Windows 11 Fluent-inspired dark theme
- **Single .exe** — No installer needed, just run it
- **Zero external dependencies** — No NuGet packages, pure WPF + WinForms tray + Win32 interop

---

## ⌨️ Default Hotkeys

| Shortcut | Action |
|---|---|
| `Ctrl+Alt+1` | 1280 × 960 |
| `Ctrl+Alt+2` | 1440 × 1080 |
| `Ctrl+Alt+3` | 1280 × 1024 |
| `Ctrl+Alt+4` | 1680 × 1050 |
| `Ctrl+Alt+0` | Restore native |

Advanced: edit `%APPDATA%\StretchedRes\settings.json` to rebind keys to any resolution.

---

## ⚠️ How It Works (Important!)

This tool switches your display resolution using the Windows API (`ChangeDisplaySettingsEx`). It can **only switch to resolutions that your GPU driver already recognizes**.

**What this means:**
- ✅ If your GPU driver lists 1280×960, this tool can switch to it
- ❌ If 1280×960 is NOT in your driver's mode list, this tool **cannot** create it

**To add custom resolutions your driver doesn't list:**
1. **NVIDIA**: Open NVIDIA Control Panel → Display → Change Resolution → Customize → Create Custom Resolution
2. **AMD**: Open AMD Adrenalin → Display → Custom Resolutions → Create New
3. **Intel**: Open Intel Graphics Command Center → Display → Custom Resolutions

After adding the resolution in your GPU control panel, it will appear in this tool and you can one-click switch to it.

---

## 📦 Installation

### Option 1: Download Pre-built .exe

Download the latest `StretchedRes.exe` from the [Releases](../../releases) page. No installation needed — just run it.

### Option 2: Build from Source

**Requirements:**
- Windows 10 version 1903 or later (Windows 11 also works)
- [.NET 9 SDK](https://dotnet.microsoft.com/download/dotnet/9.0)

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/stretched-res-tool.git
cd stretched-res-tool

# Build
dotnet build src/StretchedRes

# Run
dotnet run --project src/StretchedRes
```

### Build a standalone .exe

```bash
dotnet publish src/StretchedRes -c Release -r win-x64 --self-contained -p:PublishSingleFile=true -o publish/
```

The output `StretchedRes.exe` will be in the `publish/` folder. This is a self-contained executable that doesn't require .NET to be installed on the target machine.

---

## 🏗️ Project Structure

```
├── StretchedRes.sln                    Solution file
├── src/StretchedRes/
│   ├── StretchedRes.csproj             Project configuration
│   ├── App.xaml(.cs)                   Application entry point
│   ├── MainWindow.xaml(.cs)            Main UI window
│   ├── Models/
│   │   └── DisplayResolution.cs        Resolution data model
│   ├── Services/
│   │   └── DisplayService.cs           Win32 P/Invoke for resolution switching
│   ├── ViewModels/
│   │   └── MainViewModel.cs            MVVM ViewModel
│   ├── Converters/
│   │   └── StringToVisibilityConverter.cs
│   └── Themes/
│       └── ModernTheme.xaml            Dark theme styles
├── docs/
│   ├── ARCHITECTURE.md                 Architecture & design decisions
│   └── CHANGELOG.md                    Version history
├── LICENSE                             MIT License
└── CONTRIBUTING.md                     Contribution guidelines
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for detailed design documentation.

---

## 🔧 Requirements

| Requirement | Details |
|---|---|
| **OS** | Windows 10 (1903+) or Windows 11 |
| **Runtime** | .NET 9 (included in self-contained build) |
| **Build** | .NET 9 SDK (for building from source) |
| **GPU** | Any GPU with working display driver |

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

## 🤝 Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.
