using System.Runtime.InteropServices;
using System.Windows;
using StretchedRes.Models;

namespace StretchedRes.Services
{
    /// <summary>
    /// High-performance display resolution controller using direct Win32 User32 APIs.
    /// Handles mode enumeration, dynamic switching, and native baseline recovery.
    /// </summary>
    public static class DisplayService
    {
        #region Win32 Constants

        private const int ENUM_CURRENT_SETTINGS = -1;
        private const int ENUM_REGISTRY_SETTINGS = -2;

        // ChangeDisplaySettings flags
        private const uint CDS_UPDATEREGISTRY = 0x00000001;
        private const uint CDS_TEST = 0x00000002;
        private const uint CDS_FULLSCREEN = 0x00000004;
        private const uint CDS_GLOBAL = 0x00000008;
        private const uint CDS_RESET = 0x40000000;

        // Return codes
        private const int DISP_CHANGE_SUCCESSFUL = 0;
        private const int DISP_CHANGE_RESTART = 1;
        private const int DISP_CHANGE_FAILED = -1;
        private const int DISP_CHANGE_BADMODE = -2;
        private const int DISP_CHANGE_NOTUPDATED = -3;
        private const int DISP_CHANGE_BADFLAGS = -4;
        private const int DISP_CHANGE_BADPARAM = -5;

        // DEVMODE field masks
        private const uint DM_PELSWIDTH = 0x00080000;
        private const uint DM_PELSHEIGHT = 0x00100000;
        private const uint DM_BITSPERPEL = 0x00040000;
        private const uint DM_DISPLAYFREQUENCY = 0x00400000;

        #endregion

        #region Win32 Structs

        [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
        private struct DEVMODE
        {
            [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 32)]
            public string dmDeviceName;

            public ushort dmSpecVersion;
            public ushort dmDriverVersion;
            public ushort dmSize;
            public ushort dmDriverExtra;
            public uint dmFields;

            public int dmPositionX;
            public int dmPositionY;
            public uint dmDisplayOrientation;
            public uint dmDisplayFixedOutput;

            public short dmColor;
            public short dmDuplex;
            public short dmYResolution;
            public short dmTTOption;
            public short dmCollate;

            [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 32)]
            public string dmFormName;

            public ushort dmLogPixels;
            public uint dmBitsPerPel;
            public uint dmPelsWidth;
            public uint dmPelsHeight;

            public uint dmDisplayFlags;
            public uint dmDisplayFrequency;

            public uint dmICMMethod;
            public uint dmICMIntent;
            public uint dmMediaType;
            public uint dmDitherType;
            public uint dmReserved1;
            public uint dmReserved2;
            public uint dmPanningWidth;
            public uint dmPanningHeight;
        }

        #endregion

        #region P/Invoke Declarations

        [DllImport("user32.dll", CharSet = CharSet.Unicode)]
        private static extern bool EnumDisplaySettingsW(
            string? lpszDeviceName,
            int iModeNum,
            ref DEVMODE lpDevMode);

        [DllImport("user32.dll", CharSet = CharSet.Unicode)]
        private static extern int ChangeDisplaySettingsExW(
            string? lpszDeviceName,
            ref DEVMODE lpDevMode,
            IntPtr hwnd,
            uint dwflags,
            IntPtr lParam);

        [DllImport("user32.dll", CharSet = CharSet.Unicode)]
        private static extern int ChangeDisplaySettingsExW(
            string? lpszDeviceName,
            IntPtr lpDevMode,
            IntPtr hwnd,
            uint dwflags,
            IntPtr lParam);

        #endregion

        #region Baseline State

        /// <summary>
        /// The native resolution captured when the application starts.
        /// Used as the definitive source of truth for "Reset to Native".
        /// </summary>
        public static DisplayResolution NativeResolution { get; }

        static DisplayService()
        {
            NativeResolution = GetCurrentResolution();
        }

        #endregion

        #region Public API

        /// <summary>
        /// Reads the active display resolution and refresh rate directly from OS.
        /// </summary>
        public static DisplayResolution GetCurrentResolution()
        {
            var dm = CreateDevMode();

            if (EnumDisplaySettingsW(null, ENUM_CURRENT_SETTINGS, ref dm))
            {
                return new DisplayResolution
                {
                    Width = (int)dm.dmPelsWidth,
                    Height = (int)dm.dmPelsHeight,
                    RefreshRate = (int)dm.dmDisplayFrequency,
                    BitsPerPixel = (int)dm.dmBitsPerPel
                };
            }

            return new DisplayResolution
            {
                Width = (int)SystemParameters.PrimaryScreenWidth,
                Height = (int)SystemParameters.PrimaryScreenHeight,
                RefreshRate = 60,
                BitsPerPixel = 32
            };
        }

        /// <summary>
        /// Enumerates all modes currently registered by display adapters and drivers.
        /// </summary>
        public static List<DisplayResolution> GetAvailableResolutions()
        {
            var resolutions = new List<DisplayResolution>();
            var dm = CreateDevMode();
            int modeIndex = 0;

            while (EnumDisplaySettingsW(null, modeIndex, ref dm))
            {
                if (dm.dmBitsPerPel >= 32)
                {
                    var res = new DisplayResolution
                    {
                        Width = (int)dm.dmPelsWidth,
                        Height = (int)dm.dmPelsHeight,
                        RefreshRate = (int)dm.dmDisplayFrequency,
                        BitsPerPixel = (int)dm.dmBitsPerPel
                    };

                    if (!resolutions.Any(r => r.Width == res.Width &&
                                              r.Height == res.Height &&
                                              r.RefreshRate == res.RefreshRate))
                    {
                        resolutions.Add(res);
                    }
                }

                modeIndex++;
                dm = CreateDevMode();
            }

            return resolutions
                .OrderByDescending(r => r.Width)
                .ThenByDescending(r => r.Height)
                .ThenByDescending(r => r.RefreshRate)
                .ToList();
        }

        /// <summary>
        /// Switches display resolution. Attempts direct driver switch even if the
        /// mode is not in the standard pre-enumerated table (utilizing GPU/OS scaling).
        /// </summary>
        public static (bool Success, string Message) SetResolution(int width, int height, int? targetHz = null)
        {
            if (width < 320 || height < 200 || width > 7680 || height > 4320)
            {
                return (false, $"Invalid dimensions: {width}×{height}.");
            }

            var current = GetCurrentResolution();
            var available = GetAvailableResolutions();

            // Find best matching refresh rate if not specified
            int hz = targetHz ?? 0;
            if (hz <= 0)
            {
                var match = available
                    .Where(r => r.Width == width && r.Height == height)
                    .OrderByDescending(r => r.RefreshRate)
                    .FirstOrDefault();

                hz = match?.RefreshRate ?? current.RefreshRate;
            }

            int bpp = current.BitsPerPixel > 0 ? current.BitsPerPixel : 32;

            // Attempt 1: Full params (Width + Height + Hz + 32bpp)
            var dm = CreateDevMode();
            dm.dmPelsWidth = (uint)width;
            dm.dmPelsHeight = (uint)height;
            dm.dmDisplayFrequency = (uint)hz;
            dm.dmBitsPerPel = (uint)bpp;
            dm.dmFields = DM_PELSWIDTH | DM_PELSHEIGHT | DM_DISPLAYFREQUENCY | DM_BITSPERPEL;

            int testResult = ChangeDisplaySettingsExW(null, ref dm, IntPtr.Zero, CDS_TEST, IntPtr.Zero);
            if (testResult == DISP_CHANGE_SUCCESSFUL)
            {
                int applyResult = ChangeDisplaySettingsExW(null, ref dm, IntPtr.Zero, CDS_UPDATEREGISTRY, IntPtr.Zero);
                if (applyResult == DISP_CHANGE_SUCCESSFUL)
                {
                    return (true, $"Applied {width}×{height} @ {hz}Hz");
                }
            }

            // Attempt 2: Without explicit Hz restriction (let driver/scaler choose)
            var dmFlexible = CreateDevMode();
            dmFlexible.dmPelsWidth = (uint)width;
            dmFlexible.dmPelsHeight = (uint)height;
            dmFlexible.dmBitsPerPel = (uint)bpp;
            dmFlexible.dmFields = DM_PELSWIDTH | DM_PELSHEIGHT | DM_BITSPERPEL;

            testResult = ChangeDisplaySettingsExW(null, ref dmFlexible, IntPtr.Zero, CDS_TEST, IntPtr.Zero);
            if (testResult == DISP_CHANGE_SUCCESSFUL)
            {
                int applyResult = ChangeDisplaySettingsExW(null, ref dmFlexible, IntPtr.Zero, CDS_UPDATEREGISTRY, IntPtr.Zero);
                if (applyResult == DISP_CHANGE_SUCCESSFUL)
                {
                    var updated = GetCurrentResolution();
                    return (true, $"Applied {width}×{height} @ {updated.RefreshRate}Hz");
                }
            }

            // Attempt 3: Direct application without prior CDS_TEST (some drivers fail test but accept apply)
            int directResult = ChangeDisplaySettingsExW(null, ref dm, IntPtr.Zero, CDS_UPDATEREGISTRY, IntPtr.Zero);
            if (directResult == DISP_CHANGE_SUCCESSFUL)
            {
                return (true, $"Applied {width}×{height} @ {hz}Hz");
            }

            // If all failed, give a clean technical reason
            return (false, $"Driver rejected {width}×{height}: {GetErrorMessage(directResult)}.");
        }

        /// <summary>
        /// Explicitly restores the screen to the native resolution captured at startup.
        /// </summary>
        public static (bool Success, string Message) ResetToDefault()
        {
            var native = NativeResolution;
            if (native.Width > 0 && native.Height > 0)
            {
                return SetResolution(native.Width, native.Height, native.RefreshRate);
            }

            // Fallback to Win32 reset
            int result = ChangeDisplaySettingsExW(null, IntPtr.Zero, IntPtr.Zero, 0, IntPtr.Zero);
            return result == DISP_CHANGE_SUCCESSFUL
                ? (true, "Restored default display configuration")
                : (false, $"Reset error: {GetErrorMessage(result)}");
        }

        #endregion

        #region Helpers

        private static DEVMODE CreateDevMode()
        {
            var dm = new DEVMODE();
            dm.dmSize = (ushort)Marshal.SizeOf(typeof(DEVMODE));
            dm.dmDeviceName = string.Empty;
            dm.dmFormName = string.Empty;
            return dm;
        }

        private static string GetErrorMessage(int code) => code switch
        {
            DISP_CHANGE_RESTART => "System restart required",
            DISP_CHANGE_FAILED => "Display driver rejected mode",
            DISP_CHANGE_BADMODE => "Mode not supported by hardware/scaler",
            DISP_CHANGE_NOTUPDATED => "Unable to write display registry",
            DISP_CHANGE_BADFLAGS => "Invalid parameters",
            DISP_CHANGE_BADPARAM => "Invalid DEVMODE configuration",
            _ => $"Win32 error code {code}"
        };

        #endregion
    }
}
