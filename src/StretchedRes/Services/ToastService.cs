using System.Windows;
using System.Windows.Controls;
using System.Windows.Media;
using System.Windows.Media.Animation;
using System.Windows.Threading;

namespace StretchedRes.Services
{
    /// <summary>
    /// Lightweight corner toast for resolution-switch feedback. A custom borderless
    /// topmost window styled from ModernTheme resources — deliberately avoids the
    /// Win32 toast APIs, which require Start Menu shortcut / app identity registration.
    /// </summary>
    public static class ToastService
    {
        #region Configuration

        private const int FadeInMs = 150;
        private const int HoldMs = 2200;
        private const int FadeOutMs = 400;

        #endregion

        #region Fields & State

        private static Window? _toast;
        private static TextBlock? _message;
        private static Border? _dot;
        private static DispatcherTimer? _holdTimer;

        #endregion

        #region Public API

        /// <summary>
        /// Shows (or re-purposes) the singleton toast in the bottom-right corner.
        /// Must be called from the UI thread.
        /// </summary>
        public static void Show(string message, bool isError)
        {
            EnsureToast();

            _message!.Text = message;
            _dot!.Background = (Brush)Application.Current.FindResource(isError ? "BrushError" : "BrushSuccess");

            _toast!.Show();
            Position();

            _toast.BeginAnimation(UIElement.OpacityProperty,
                new DoubleAnimation(0, 1, TimeSpan.FromMilliseconds(FadeInMs)));

            _holdTimer!.Stop();
            _holdTimer.Start();
        }

        #endregion

        #region Construction & Layout

        private static void EnsureToast()
        {
            if (_toast != null) return;

            _message = new TextBlock
            {
                FontSize = 12,
                FontWeight = FontWeights.SemiBold,
                Foreground = (Brush)Application.Current.FindResource("BrushTextPrimary"),
                TextTrimming = TextTrimming.CharacterEllipsis,
                MaxWidth = 280,
                VerticalAlignment = VerticalAlignment.Center
            };

            _dot = new Border
            {
                Width = 8,
                Height = 8,
                CornerRadius = new CornerRadius(4),
                Margin = new Thickness(0, 0, 10, 0),
                VerticalAlignment = VerticalAlignment.Center
            };

            var row = new StackPanel { Orientation = Orientation.Horizontal };
            row.Children.Add(_dot);
            row.Children.Add(_message);

            _toast = new Window
            {
                WindowStyle = WindowStyle.None,
                ResizeMode = ResizeMode.NoResize,
                ShowInTaskbar = false,
                ShowActivated = false,
                Topmost = true,
                AllowsTransparency = true,
                SizeToContent = SizeToContent.WidthAndHeight,
                Background = Brushes.Transparent,
                Content = new Border
                {
                    Background = (Brush)Application.Current.FindResource("BrushAcrylicSurface"),
                    BorderBrush = (Brush)Application.Current.FindResource("BrushBorderSubtle"),
                    BorderThickness = new Thickness(1),
                    CornerRadius = new CornerRadius(8),
                    Padding = new Thickness(14, 10, 14, 10),
                    Child = row
                }
            };

            _holdTimer = new DispatcherTimer { Interval = TimeSpan.FromMilliseconds(HoldMs) };
            _holdTimer.Tick += FadeOut;
        }

        // Deferred one layout pass so SizeToContent has produced real dimensions.
        private static void Position()
        {
            var work = SystemParameters.WorkArea;
            _toast!.Dispatcher.BeginInvoke(DispatcherPriority.Loaded, () =>
            {
                _toast.Left = work.Right - _toast.ActualWidth - 16;
                _toast.Top = work.Bottom - _toast.ActualHeight - 16;
            });
        }

        #endregion

        #region Dismissal

        private static void FadeOut(object? sender, EventArgs e)
        {
            _holdTimer!.Stop();

            var fadeOut = new DoubleAnimation(1, 0, TimeSpan.FromMilliseconds(FadeOutMs));
            fadeOut.Completed += (_, _) => _toast?.Hide();
            _toast?.BeginAnimation(UIElement.OpacityProperty, fadeOut);
        }

        #endregion
    }
}
