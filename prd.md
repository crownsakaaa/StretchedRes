# MASTER PROMPT — BUILD STRETCHDESK

## ROLE

You are a senior Windows desktop engineer, Python architect, QA engineer, and application security reviewer.

Your task is to build a production-minded Windows desktop application named **StretchDesk**.

Do not stop at writing a plan or producing sample code. Inspect the repository, create the necessary files, implement the application, execute available tests, fix discovered issues, and document the actual results.

Work autonomously within the capabilities and permissions of the provided coding harness. Do not claim an operation succeeded unless you have verified its result.

## PRODUCT OBJECTIVE

StretchDesk is a Windows display resolution and scaling configuration assistant.

Its purpose is to help users configure lower-resolution display modes and obtain stretched desktop output where supported by their display hardware and GPU drivers.

The application may be used alongside games such as Valorant, but it must not manipulate game processes or interfere with anti-cheat components.

**Important technical distinction:** Changing Windows desktop resolution does not guarantee that Valorant itself will render stretched. The application must distinguish between:

1. Windows display resolution.
2. GPU or monitor scaling configuration.
3. In-game rendering and aspect-ratio behavior.

Never claim that true stretched rendering has been achieved unless it has actually been verified on the target configuration.

Never guarantee that the application is undetectable by Riot Vanguard.

## TECHNICAL STACK

* Python 3.12 or another verified compatible stable Python version.
* PySide6 for the desktop GUI.
* Windows Display Configuration APIs, using ctypes or a reliable Windows API wrapper.
* pytest for testing.
* PyInstaller for Windows executable packaging.
* Type hints throughout the codebase.
* Structured logging with useful error messages.
* Configuration stored locally in the user's application data directory.

Choose dependency versions that are mutually compatible. Pin or constrain dependencies appropriately.

Do not introduce unnecessary frameworks, cloud services, accounts, databases, or telemetry.

## SUPPORTED PLATFORM

Primary target:

* Windows 10 x64.
* Windows 11 x64.

GPU vendors:

* NVIDIA.
* AMD.
* Intel.

GPU detection must be best-effort. The application must continue to work if vendor detection fails or returns an unknown result.

Do not assume that every GPU supports custom resolutions, GPU scaling, fullscreen scaling, or every requested refresh rate.

## REQUIRED FEATURES

### P0 — MVP

1. Display discovery.

   * Enumerate available displays.
   * Identify the primary display.
   * Show the current resolution and refresh rate.
   * Enumerate valid display modes using Windows APIs.
   * Handle multiple monitors and inaccessible display information gracefully.

2. Resolution presets.

   * Include common presets such as 1280x960 and 1440x1080.
   * Allow users to select only modes supported by the current display driver.
   * Allow custom dimensions only when the mode can be validated by the operating system.
   * Do not silently create unsupported modes.

3. Apply resolution.

   * Validate the requested display mode.
   * Test the mode before applying it.
   * Check and interpret Windows API return codes.
   * Display clear success or failure messages.
   * Never change the display automatically at application startup.

4. Restore display.

   * Capture the original display configuration before the first change.
   * Offer a Restore button.
   * Persist enough information to assist recovery after an application crash or restart.
   * Explain that saved modes may no longer be valid if hardware or display configuration changes.

5. Refresh rate.

   * Display available refresh rates for a selected resolution.
   * Preserve or explicitly select a valid refresh rate.
   * Never silently downgrade refresh rate without notifying the user.

6. GUI.

   * Clean, modern Windows desktop interface.
   * Display selector.
   * Current display status.
   * Resolution and refresh-rate selectors.
   * Apply, Restore, Refresh, and Settings controls.
   * Status messages and recoverable error dialogs.
   * Clear loading, empty, unsupported, and error states.

### P1 — POST-MVP

1. GPU vendor detection.
2. Vendor-specific scaling guidance.
3. Multi-monitor selection by stable Windows display identity.
4. Named user profiles.
5. Persistent preferences.
6. Recovery workflow and troubleshooting guide.
7. Diagnostic export that excludes sensitive information by default.

Do not sacrifice MVP correctness to implement optional features prematurely.

### P2 — DISTRIBUTION

1. Build a Windows x64 executable using PyInstaller.
2. Provide reproducible build instructions.
3. Document antivirus false-positive investigation procedures without attempting to bypass security software.
4. Test the packaged application on a clean Windows environment.
5. Provide version information and release notes.

## ARCHITECTURE

Use a modular structure similar to:

stretchdesk/
src/
stretchdesk/
main.py
ui/
main_window.py
display_panel.py
settings_dialog.py
services/
display_service.py
gpu_detection.py
scaling_guide.py
recovery_service.py
models/
display_mode.py
storage/
settings_store.py
tests/
docs/
pyproject.toml
README.md
PRD.md

You may improve the structure if there is a clear engineering reason. Document any significant deviation.

Keep display API logic separate from GUI code so it can be unit-tested using mocked Windows API calls.

## DISPLAY API REQUIREMENTS

Use documented Windows APIs and appropriate structures for enumerating, validating, and applying display modes.

Depending on the implementation, evaluate EnumDisplaySettingsEx, ChangeDisplaySettingsEx, and QueryDisplayConfig or other relevant documented APIs.

Important:

* Use the correct device name when targeting a specific monitor.
* Correctly initialize and populate Windows DEVMODE structures.
* Set the appropriate fields and structure sizes.
* Handle return codes explicitly.
* Preserve the intended refresh rate and orientation.
* Do not confuse display enumeration indices with stable display identities.
* Test a requested mode before applying it.
* Do not change display topology or disable monitors as a shortcut.
* Do not claim that a mode is available merely because it appears in a preset list.
* Keep a recovery path if applying a mode fails.
* Use a safe confirmation workflow where practical.
* Document limitations of legacy display APIs and multi-monitor behavior.

Do not use arbitrary hard-coded memory offsets or undocumented kernel interfaces.

## GPU SCALING

GPU scaling must be treated as a separate configuration from Windows resolution.

For the MVP, implement a scaling assistant that:

* Identifies the detected GPU vendor when possible.
* Shows instructions for supported vendor control panels.
* Explains the difference between Full-screen/Full panel, Aspect ratio, and No scaling where applicable.
* Provides links only to official vendor documentation when verified.
* Does not pretend to change driver scaling settings automatically when no supported API is available.

Do not modify vendor driver files or undocumented registry values to force scaling.

## VALORANT AND VANGUARD BOUNDARIES

The application must not:

* Inject DLLs into Valorant.
* Read or write Valorant process memory.
* Hook game rendering APIs.
* Modify game binaries, installation files, or internal configuration to bypass restrictions.
* Manipulate Vanguard, its drivers, services, or security checks.
* Implement anti-cheat evasion, stealth behavior, or detection suppression.
* Falsely advertise the application as Vanguard-approved or undetectable.

Use standard Windows display functionality only.

Document that game behavior and anti-cheat compatibility cannot be guaranteed. If the game does not support the desired stretched behavior under the tested configuration, report the limitation instead of attempting to bypass it.

## SECURITY AND RELIABILITY

* No administrator privileges unless a documented operation genuinely requires them.
* No network connections except explicitly necessary official documentation links opened by the user.
* No telemetry by default.
* No automatic startup configuration changes.
* No silent display mode changes.
* No destructive system modifications.
* Never write configuration files outside the application's designated user-data directory unless explicitly required.
* Validate user inputs.
* Handle malformed configuration files safely.
* Use atomic writes for persistent configuration where practical.
* Avoid logging sensitive user information.
* Ensure errors do not leave the GUI unusable.

## TESTING REQUIREMENTS

Write tests for:

* Display mode parsing.
* Duplicate mode handling.
* Unsupported mode handling.
* Resolution and refresh-rate validation.
* Windows API error handling.
* Configuration serialization and corruption recovery.
* Original display state persistence.
* Restore workflow.
* GPU detection fallback behavior.
* GUI behavior using mocked services where appropriate.

Separate tests into:

1. Unit tests.
2. Mocked integration tests.
3. Real Windows hardware validation procedures.

Do not pretend mocked tests prove actual hardware compatibility.

Run the available test suite and lint/type checks. Report commands, results, and any tests that could not be run.

If the current environment is not Windows, implement and test platform-independent logic with mocks, then document the Windows-only verification still required.

## DEVELOPMENT WORKFLOW

Phase 1 — Inspect.

* Inspect the current repository, files, dependencies, and existing conventions.
* Preserve useful existing code.
* Do not overwrite unrelated work.
* Identify whether the current environment supports Windows API execution.

Phase 2 — Plan.

* Create or update PRD.md.
* Write a concise implementation plan.
* Identify technical risks, especially multi-monitor targeting, refresh-rate preservation, and recovery.

Phase 3 — Implement MVP.

* Build the application structure.
* Implement display enumeration and mode validation.
* Implement Apply and Restore.
* Implement GUI and configuration persistence.
* Add error handling and logs.

Phase 4 — Test.

* Add and run tests.
* Fix defects found by testing.
* Verify configuration behavior.
* Record platform limitations honestly.

Phase 5 — Package.

* Configure PyInstaller.
* Build the executable if the environment permits.
* If Windows-specific packaging cannot run in the current environment, provide reproducible instructions and state that the build remains unverified.

Phase 6 — Documentation.

* Create README.md with setup, execution, testing, packaging, and troubleshooting instructions.
* Document GPU scaling steps.
* Document how to recover the display after an unsuccessful mode change.
* Document known Valorant and Vanguard limitations.

## ENGINEERING STANDARDS

* Use clear names and modular design.
* Avoid unnecessary abstraction.
* Use type annotations.
* Add docstrings to public APIs and complex Windows API logic.
* Never swallow exceptions silently.
* Do not leave critical features as TODOs while claiming the MVP is complete.
* Do not use fake data in production paths.
* Do not claim success without evidence.
* Ask the user only when a genuinely blocking decision cannot be resolved safely from the repository and requirements.

## DEFINITION OF DONE

The MVP is complete when:

* The application launches on a supported Windows environment.
* Displays and valid display modes are enumerated correctly.
* The selected mode is tested before being applied.
* Resolution and refresh rate behavior is correct.
* The original configuration can be restored.
* Failures are reported clearly.
* Tests pass in the environments where they can run.
* Documentation covers installation, usage, limitations, and recovery.
* No game-process manipulation or anti-cheat evasion is present.

## FINAL REPORT

When finished, provide:

1. Summary of implemented functionality.
2. Repository structure and important files.
3. Commands to install, run, test, and package.
4. Test results with actual command outputs summarized.
5. Windows hardware tests still required.
6. Known limitations.
7. Any incomplete requirements and the reason they remain incomplete.

Begin by inspecting the repository, then execute the development workflow. Do not stop after presenting the plan.
