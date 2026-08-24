using System.Collections.ObjectModel;
using System.ComponentModel;
using System.Runtime.CompilerServices;
using System.Windows.Input;
using StretchedRes.Models;
using StretchedRes.Services;

namespace StretchedRes.ViewModels
{
    /// <summary>
    /// ViewModel for Stretched Resolution Tool.
    /// Manages real-time display telemetry, preset profiles, global hotkeys, and execution logs.
    /// </summary>
    public class MainViewModel : INotifyPropertyChanged
    {
        #region Fields

        private DisplayResolution _currentResolution = null!;
        private string _statusMessage = "Ready";
        private bool _statusIsError;
        private bool _statusIsSuccess = true;
        private string _customWidth = "1280";
        private string _customHeight = "960";
        private string _customAspectRatio = "4:3";

        // Single settings instance shared by hotkey loading and last-resolution persistence,
        // so Save() never wipes unrelated fields.
        private readonly AppSettings _settings;

        // Default hotkey bindings: Ctrl+Alt+1..4 switch presets, Ctrl+Alt+0 resets to native.
        private static readonly (string Id, string Label, uint Modifiers, uint Key, int W, int H)[] DefaultHotkeys =
        {
            ("hk1", "1280 × 960",  HotkeyService.MOD_CONTROL | HotkeyService.MOD_ALT, 0x31, 1280, 960),
            ("hk2", "1440 × 1080", HotkeyService.MOD_CONTROL | HotkeyService.MOD_ALT, 0x32, 1440, 1080),
            ("hk3", "1280 × 1024", HotkeyService.MOD_CONTROL | HotkeyService.MOD_ALT, 0x33, 1280, 1024),
            ("hk4", "1680 × 1050", HotkeyService.MOD_CONTROL | HotkeyService.MOD_ALT, 0x34, 1680, 1050),
            ("hk0", "Native",      HotkeyService.MOD_CONTROL | HotkeyService.MOD_ALT, 0x30, 0, 0),
        };

        #endregion

        #region Constructor

        public MainViewModel()
        {
            ApplyPresetCommand = new RelayCommand<string>(ExecuteApplyPreset);
            ApplyCustomCommand = new RelayCommand(_ => ExecuteApplyCustom(), _ => CanApplyCustom());
            ResetCommand = new RelayCommand(_ => ExecuteReset());
            RefreshCommand = new RelayCommand(_ => ExecuteRefresh());

            Presets = new ObservableCollection<ResolutionPreset>
            {
                new("1280 × 960",  1280, 960,  "4:3",   "Most Popular · Wider Targets"),
                new("1440 × 1080", 1440, 1080, "4:3",   "HD Quality · Crisp Crosshair"),
                new("1280 × 1024", 1280, 1024, "5:4",   "Maximum Vertical Stretch"),
                new("1024 × 768",  1024, 768,  "4:3",   "Classic Esports Low-Res"),
                new("1680 × 1050", 1680, 1050, "16:10", "Subtle Stretch · Wide FOV"),
                new("1152 × 864",  1152, 864,  "4:3",   "Balanced Pixel Density"),
            };

            _settings = SettingsService.Load();

            ExecuteRefresh();
            UpdateCustomRatioPreview();
            AddLog($"App initialized. Native baseline: {NativeResolutionLabel}");

            RestoreLastResolution();
            LoadHotkeys();
        }

        /// <summary>
        /// Called by the View after the window handle exists — registers Win32 hotkeys.
        /// </summary>
        public void OnWindowLoaded()
        {
            RegisterHotkeys();
        }

        /// <summary>
        /// Called by the View on close — releases hotkeys so other apps can use them.
        /// </summary>
        public void OnWindowClosing()
        {
            HotkeyService.Shutdown();
        }

        #endregion

        #region Properties

        public DisplayResolution CurrentResolution
        {
            get => _currentResolution;
            set => SetProperty(ref _currentResolution, value);
        }

        public string NativeResolutionLabel =>
            $"{DisplayService.NativeResolution.Width} × {DisplayService.NativeResolution.Height} @ {DisplayService.NativeResolution.RefreshRate}Hz ({DisplayService.NativeResolution.AspectRatio})";

        public string ResetButtonLabel =>
            $"RESTORE NATIVE ({DisplayService.NativeResolution.Width}×{DisplayService.NativeResolution.Height})";

        public ObservableCollection<ResolutionPreset> Presets { get; }

        public ObservableCollection<string> ExecutionLogs { get; } = new();

        public ObservableCollection<HotkeyBinding> Hotkeys { get; } = new();

        public string StatusMessage
        {
            get => _statusMessage;
            set => SetProperty(ref _statusMessage, value);
        }

        public bool StatusIsError
        {
            get => _statusIsError;
            set => SetProperty(ref _statusIsError, value);
        }

        public bool StatusIsSuccess
        {
            get => _statusIsSuccess;
            set => SetProperty(ref _statusIsSuccess, value);
        }

        public string CustomWidth
        {
            get => _customWidth;
            set
            {
                if (SetProperty(ref _customWidth, value))
                {
                    UpdateCustomRatioPreview();
                    (ApplyCustomCommand as RelayCommand)?.RaiseCanExecuteChanged();
                }
            }
        }

        public string CustomHeight
        {
            get => _customHeight;
            set
            {
                if (SetProperty(ref _customHeight, value))
                {
                    UpdateCustomRatioPreview();
                    (ApplyCustomCommand as RelayCommand)?.RaiseCanExecuteChanged();
                }
            }
        }

        public string CustomAspectRatio
        {
            get => _customAspectRatio;
            set => SetProperty(ref _customAspectRatio, value);
        }

        #endregion

        #region Commands

        public ICommand ApplyPresetCommand { get; }
        public ICommand ApplyCustomCommand { get; }
        public ICommand ResetCommand { get; }
        public ICommand RefreshCommand { get; }

        #endregion

        #region Execution Logic

        private void ExecuteApplyPreset(string? param)
        {
            if (string.IsNullOrEmpty(param)) return;

            var parts = param.Split('x');
            if (parts.Length == 2 &&
                int.TryParse(parts[0], out int w) &&
                int.TryParse(parts[1], out int h))
            {
                Apply(w, h);
            }
        }

        private void ExecuteApplyCustom()
        {
            if (int.TryParse(CustomWidth, out int w) &&
                int.TryParse(CustomHeight, out int h))
            {
                Apply(w, h);
            }
        }

        private bool CanApplyCustom()
        {
            return int.TryParse(CustomWidth, out int w) && w >= 320 &&
                   int.TryParse(CustomHeight, out int h) && h >= 200;
        }

        private void ExecuteReset()
        {
            var (success, message) = DisplayService.ResetToDefault();
            SetStatus(message, !success);
            AddLog($"[RESET] {message}");
            ToastService.Show(message, !success);
            if (success)
            {
                PersistLast(DisplayService.NativeResolution.Width, DisplayService.NativeResolution.Height);
            }
            RefreshTelemetry();
        }

        private void PersistLast(int width, int height)
        {
            _settings.LastWidth = width;
            _settings.LastHeight = height;
            SettingsService.Save(_settings);
        }

        private void ExecuteRefresh()
        {
            RefreshTelemetry();
            SetStatus("Telemetry updated", false);
        }

        /// <summary>
        /// Re-applies the resolution remembered from the previous session, skipping
        /// when the display is already where the user left it.
        /// </summary>
        private void RestoreLastResolution()
        {
            if (!_settings.HasLastResolution) return;
            if (CurrentResolution.Width == _settings.LastWidth &&
                CurrentResolution.Height == _settings.LastHeight)
            {
                return;
            }

            var (success, message) = DisplayService.SetResolution(_settings.LastWidth, _settings.LastHeight);
            AddLog($"[STARTUP] Restored last session {_settings.LastWidth}×{_settings.LastHeight}: {message}");
            RefreshTelemetry();
        }

        private void Apply(int width, int height)
        {
            var (success, message) = DisplayService.SetResolution(width, height);
            SetStatus(message, !success);
            AddLog($"[SET {width}x{height}] {message}");
            ToastService.Show(message, !success);
            if (success)
            {
                PersistLast(width, height);
            }
            RefreshTelemetry();
        }

        private void RefreshTelemetry()
        {
            CurrentResolution = DisplayService.GetCurrentResolution();
            OnPropertyChanged(nameof(ResetButtonLabel));
        }

        private void SetStatus(string message, bool isError)
        {
            StatusMessage = message;
            StatusIsError = isError;
            StatusIsSuccess = !isError;
            TrayService.UpdateTooltip($"Stretched Res Tool — {message}");
        }

        private void AddLog(string entry)
        {
            string timestamp = DateTime.Now.ToString("HH:mm:ss");
            ExecutionLogs.Insert(0, $"[{timestamp}] {entry}");
            if (ExecutionLogs.Count > 10)
            {
                ExecutionLogs.RemoveAt(ExecutionLogs.Count - 1);
            }
        }

        private void UpdateCustomRatioPreview()
        {
            if (int.TryParse(CustomWidth, out int w) && int.TryParse(CustomHeight, out int h) && w > 0 && h > 0)
            {
                int gcd = Gcd(w, h);
                int rw = w / gcd;
                int rh = h / gcd;
                CustomAspectRatio = $"{rw}:{rh}";
            }
            else
            {
                CustomAspectRatio = "--";
            }
        }

        private static int Gcd(int a, int b) => b == 0 ? a : Gcd(b, a % b);

        #endregion

        #region Hotkey Logic

        private void LoadHotkeys()
        {
            var bindings = _settings.Hotkeys.Count > 0
                ? _settings.Hotkeys
                : DefaultHotkeys.Select(d => new HotkeyBinding
                {
                    Id = d.Id,
                    Label = d.Label,
                    Modifiers = d.Modifiers,
                    VirtualKey = d.Key,
                    TargetWidth = d.W,
                    TargetHeight = d.H
                }).ToList();

            foreach (var binding in bindings)
            {
                Hotkeys.Add(binding);
            }
        }

        private void RegisterHotkeys()
        {
            foreach (var binding in Hotkeys)
            {
                int id = HotkeyService.Register(binding.Modifiers, binding.VirtualKey, () =>
                {
                    if (binding.IsReset)
                    {
                        ExecuteReset();
                    }
                    else
                    {
                        Apply(binding.TargetWidth, binding.TargetHeight);
                    }
                });

                if (id >= 0)
                {
                    AddLog($"[HOTKEY] Registered {binding.ShortcutLabel} → {binding.Label}");
                }
                else
                {
                    AddLog($"[HOTKEY] Failed to register {binding.ShortcutLabel} (in use by another app?)");
                }
            }
        }

        #endregion

        #region INotifyPropertyChanged

        public event PropertyChangedEventHandler? PropertyChanged;

        private void OnPropertyChanged([CallerMemberName] string? name = null)
        {
            PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(name));
        }

        private bool SetProperty<T>(ref T field, T value, [CallerMemberName] string? name = null)
        {
            if (EqualityComparer<T>.Default.Equals(field, value)) return false;
            field = value;
            OnPropertyChanged(name);
            return true;
        }

        #endregion
    }

    #region Supporting Types

    public record ResolutionPreset(
        string Label,
        int Width,
        int Height,
        string AspectRatio,
        string Description)
    {
        public string CommandParam => $"{Width}x{Height}";
    }

    public class RelayCommand : ICommand
    {
        private readonly Action<object?> _execute;
        private readonly Func<object?, bool>? _canExecute;

        public RelayCommand(Action<object?> execute, Func<object?, bool>? canExecute = null)
        {
            _execute = execute ?? throw new ArgumentNullException(nameof(execute));
            _canExecute = canExecute;
        }

        public event EventHandler? CanExecuteChanged;

        public bool CanExecute(object? parameter) => _canExecute?.Invoke(parameter) ?? true;
        public void Execute(object? parameter) => _execute(parameter);

        public void RaiseCanExecuteChanged() =>
            CanExecuteChanged?.Invoke(this, EventArgs.Empty);
    }

    public class RelayCommand<T> : ICommand
    {
        private readonly Action<T?> _execute;
        private readonly Func<T?, bool>? _canExecute;

        public RelayCommand(Action<T?> execute, Func<T?, bool>? canExecute = null)
        {
            _execute = execute ?? throw new ArgumentNullException(nameof(execute));
            _canExecute = canExecute;
        }

        public event EventHandler? CanExecuteChanged;

        public bool CanExecute(object? parameter) => _canExecute?.Invoke((T?)parameter) ?? true;
        public void Execute(object? parameter) => _execute((T?)parameter);
    }

    #endregion
}
