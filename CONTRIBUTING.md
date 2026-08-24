# Contributing to Stretched Resolution Tool

Thanks for your interest in contributing! Here's how to get started.

## Development Setup

1. **Prerequisites**
   - Windows 10 or later
   - [.NET 9 SDK](https://dotnet.microsoft.com/download/dotnet/9.0)
   - Any code editor (VS Code, Visual Studio, Rider)

2. **Clone & Build**
   ```bash
   git clone https://github.com/YOUR_USERNAME/stretched-res-tool.git
   cd stretched-res-tool
   dotnet build src/StretchedRes
   ```

3. **Run**
   ```bash
   dotnet run --project src/StretchedRes
   ```

## Project Architecture

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for a detailed overview of the codebase structure and design decisions.

## How to Contribute

### Reporting Bugs

- Open a GitHub Issue with:
  - Steps to reproduce
  - Expected vs actual behavior
  - Your OS version, GPU model, and driver version
  - Screenshot if applicable

### Suggesting Features

- Open a GitHub Issue tagged `enhancement`
- Describe the use case and why it would help

### Submitting Code

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Make your changes
4. Test locally (build + run the app)
5. Commit with clear messages: `git commit -m "Add: new preset for 1152x864"`
6. Push and open a Pull Request

## Code Style

- Follow standard C# conventions
- Use XML doc comments (`///`) on public members
- Keep the MVVM separation: UI in XAML, logic in ViewModel/Services
- No NuGet packages unless absolutely necessary — keep it lightweight

## Important Notes

- **Don't break the P/Invoke layer** — The `DEVMODE` struct marshalling is precise. Changing field order or sizes will cause crashes.
- **Test resolution changes carefully** — Resolution switching affects the entire display. Always verify the "Reset to Native" button works before submitting changes.
- **Update CHANGELOG.md** — Add an entry for any user-facing change.

## License

By contributing, you agree that your contributions will be licensed under the [MIT License](LICENSE).
