using System.Runtime.InteropServices;
using System.Windows.Interop;

namespace StretchedRes.Services
{
    /// <summary>
    /// Global hotkey manager using Win32 RegisterHotKey / UnregisterHotKey.
    /// Intercepts WM_HOTKEY messages via WPF HwndSource message pump.
    /// </summary>
    public static class HotkeyService
    {
        #region Win32 Constants

        public const int WM_HOTKEY = 0x0312;

        public const uint MOD_ALT = 0x0001;
        public const uint MOD_CONTROL = 0x0002;
        public const uint MOD_SHIFT = 0x0004;
        public const uint MOD_WIN = 0x0008;
        public const uint MOD_NOREPEAT = 0x4000;

        #endregion

        #region P/Invoke Declarations

        [DllImport("user32.dll", SetLastError = true)]
        private static extern bool RegisterHotKey(IntPtr hWnd, int id, uint fsModifiers, uint vk);

        [DllImport("user32.dll", SetLastError = true)]
        private static extern bool UnregisterHotKey(IntPtr hWnd, int id);

        #endregion

        #region Fields & State

        private static IntPtr _windowHandle;
        private static HwndSource? _hwndSource;
        private static int _nextId = 1;
        private static readonly Dictionary<int, Action> _registeredCallbacks = new();
        private static readonly object _lock = new();

        #endregion

        #region Public API

        /// <summary>
        /// Initializes the hotkey service by hooking into the window's Win32 message loop.
        /// </summary>
        public static void Initialize(IntPtr windowHandle)
        {
            lock (_lock)
            {
                if (_windowHandle != IntPtr.Zero && _hwndSource != null)
                {
                    UnregisterAll();
                    _hwndSource.RemoveHook(WndProcHook);
                    _hwndSource = null;
                }

                _windowHandle = windowHandle;
                _hwndSource = HwndSource.FromHwnd(windowHandle);
                _hwndSource?.AddHook(WndProcHook);
            }
        }

        /// <summary>
        /// Registers a global hotkey with a given modifier, virtual key code, and callback action.
        /// Returns the assigned hotkey ID if successful, or -1 if registration failed.
        /// </summary>
        public static int Register(uint modifiers, uint virtualKey, Action callback)
        {
            lock (_lock)
            {
                if (_windowHandle == IntPtr.Zero)
                {
                    return -1;
                }

                int id = _nextId++;
                uint fullModifiers = modifiers | MOD_NOREPEAT;

                bool registered = RegisterHotKey(_windowHandle, id, fullModifiers, virtualKey);
                if (registered)
                {
                    _registeredCallbacks[id] = callback;
                    return id;
                }

                return -1;
            }
        }

        /// <summary>
        /// Unregisters a single hotkey by its registered ID.
        /// </summary>
        public static bool Unregister(int id)
        {
            lock (_lock)
            {
                if (_windowHandle == IntPtr.Zero || !_registeredCallbacks.ContainsKey(id))
                {
                    return false;
                }

                bool result = UnregisterHotKey(_windowHandle, id);
                _registeredCallbacks.Remove(id);
                return result;
            }
        }

        /// <summary>
        /// Unregisters all active hotkeys registered by this service.
        /// </summary>
        public static void UnregisterAll()
        {
            lock (_lock)
            {
                if (_windowHandle == IntPtr.Zero) return;

                foreach (var id in _registeredCallbacks.Keys)
                {
                    UnregisterHotKey(_windowHandle, id);
                }

                _registeredCallbacks.Clear();
            }
        }

        /// <summary>
        /// Cleans up hooks and unregisters all hotkeys.
        /// </summary>
        public static void Shutdown()
        {
            lock (_lock)
            {
                UnregisterAll();

                if (_hwndSource != null)
                {
                    _hwndSource.RemoveHook(WndProcHook);
                    _hwndSource = null;
                }

                _windowHandle = IntPtr.Zero;
            }
        }

        #endregion

        #region WndProc Hook

        private static IntPtr WndProcHook(IntPtr hwnd, int msg, IntPtr wParam, IntPtr lParam, ref bool handled)
        {
            if (msg == WM_HOTKEY)
            {
                int id = wParam.ToInt32();
                Action? callback = null;

                lock (_lock)
                {
                    _registeredCallbacks.TryGetValue(id, out callback);
                }

                if (callback != null)
                {
                    callback.Invoke();
                    handled = true;
                }
            }

            return IntPtr.Zero;
        }

        #endregion
    }
}
