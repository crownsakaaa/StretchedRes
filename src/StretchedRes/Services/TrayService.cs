using System.Drawing;
using System.Windows;
using System.Windows.Forms;
using StretchedRes.ViewModels;

namespace StretchedRes.Services
{
    /// <summary>
    /// System tray presence using the built-in WinForms NotifyIcon — no NuGet package.
    /// Owns the tray icon, its context menu (presets, native reset, exit), and the
    /// minimize-to-tray handoff so the app disappears from the taskbar while staying alive.
    /// </summary>
    public static class TrayService
    {
        #region Fields & State

        private static NotifyIcon? _icon;
        private static MainViewModel? _vm;
        private static Window? _owner;

        #endregion

        #region Public API

        /// <summary>
        /// True while the tray icon exists — lets the View distinguish an X-click
        /// (park in tray) from a real exit through the tray menu.
        /// </summary>
        public static bool IsIconAlive => _icon != null;

        /// <summary>
        /// Creates the tray icon and context menu bound to the main view model.
        /// </summary>
        public static void Initialize(Window owner, MainViewModel vm)
        {
            if (_icon != null) return;

            _owner = owner;
            _vm = vm;

            _icon = new NotifyIcon
            {
                Icon = CreateGlyph(),
                Text = $"Stretched Resolution Tool — {vm.StatusMessage}",
                Visible = true,
                ContextMenuStrip = BuildMenu()
            };
            _icon.DoubleClick += (_, _) => RestoreFromTray();
        }

        /// <summary>
        /// Hides the window entirely — out of the taskbar and alt-tab — leaving only
        /// the tray icon behind.
        /// </summary>
        public static void MinimizeToTray()
        {
            if (_owner == null) return;
            _owner.Hide();
        }

        /// <summary>
        /// Brings the window back on screen and focused.
        /// </summary>
        public static void RestoreFromTray()
        {
            if (_owner == null) return;

            _owner.Show();
            // Qualified: System.Windows.Forms is referenced here too, making the bare name ambiguous.
            _owner.WindowState = System.Windows.WindowState.Normal;
            _owner.Activate();
        }

        /// <summary>
        /// Refreshes the hover tooltip with the live status line.
        /// </summary>
        public static void UpdateTooltip(string text)
        {
            if (_icon != null) _icon.Text = text.Length > 63 ? text[..63] : text;
        }

        /// <summary>
        /// Removes the tray icon. Called on real application exit.
        /// </summary>
        public static void Dispose()
        {
            if (_icon == null) return;

            _icon.Visible = false;
            _icon.Dispose();
            _icon = null;
            _owner = null;
            _vm = null;
        }

        #endregion

        #region Menu Construction

        private static ContextMenuStrip BuildMenu()
        {
            var vm = _vm!;
            var menu = new ContextMenuStrip();

            menu.Items.Add("Open", null, (_, _) => RestoreFromTray());
            menu.Items.Add(new ToolStripSeparator());

            foreach (var preset in vm.Presets)
            {
                var param = preset.CommandParam;
                menu.Items.Add(
                    $"{preset.Label}   ({preset.AspectRatio})",
                    null, (_, _) => vm.ApplyPresetCommand.Execute(param));
            }

            menu.Items.Add(new ToolStripSeparator());
            menu.Items.Add(
                $"Restore Native ({DisplayService.NativeResolution.Width}×{DisplayService.NativeResolution.Height})",
                null, (_, _) => vm.ResetCommand.Execute(null));

            menu.Items.Add(new ToolStripSeparator());
            menu.Items.Add("Exit", null, (_, _) =>
            {
                Dispose();
                System.Windows.Application.Current.Shutdown();
            });

            return menu;
        }

        #endregion

        #region Helpers

        // ponytail: generated 16px glyph instead of shipping an .ico asset; swap for a real
        // embedded icon when branding matters (add <ApplicationIcon> to the csproj).
        private static Icon CreateGlyph()
        {
            using var bmp = new Bitmap(16, 16);
            using (var g = Graphics.FromImage(bmp))
            {
                g.Clear(Color.FromArgb(0x1E, 0x1E, 0x1E));
                using var accent = new SolidBrush(Color.FromArgb(0x60, 0xCD, 0xFF));
                g.FillRectangle(accent, 1, 6, 14, 4);
            }
            return Icon.FromHandle(bmp.GetHicon());
        }

        #endregion
    }
}
