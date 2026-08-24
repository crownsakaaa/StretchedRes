using System.Windows;
using System.Windows.Input;
using StretchedRes.Services;
using StretchedRes.ViewModels;

namespace StretchedRes
{
    public partial class MainWindow : Window
    {
        private bool _initialized;

        public MainWindow()
        {
            InitializeComponent();
            Loaded += MainWindow_Loaded;
            StateChanged += MainWindow_StateChanged;
            Closing += MainWindow_Closing;
        }

        /// <summary>
        /// Registers global hotkeys, starts watchers, and creates the tray icon.
        /// </summary>
        private void MainWindow_Loaded(object sender, RoutedEventArgs e)
        {
            if (_initialized) return;
            _initialized = true;

            HotkeyService.Initialize(
                new System.Windows.Interop.WindowInteropHelper(this).Handle);

            if (DataContext is MainViewModel vm)
            {
                vm.OnWindowLoaded();
                TrayService.Initialize(this, vm);
            }
        }

        /// <summary>
        /// Minimizing parks the window in the tray instead of the taskbar.
        /// </summary>
        private void MainWindow_StateChanged(object? sender, EventArgs e)
        {
            if (WindowState == WindowState.Minimized)
            {
                TrayService.MinimizeToTray();
            }
        }

        private void MainWindow_Closing(object? sender, System.ComponentModel.CancelEventArgs e)
        {
            // The X button parks the app in the tray; real exit goes through the tray
            // menu, which disposes the icon before shutting the application down.
            if (TrayService.IsIconAlive)
            {
                e.Cancel = true;
                TrayService.MinimizeToTray();
                return;
            }

            (DataContext as MainViewModel)?.OnWindowClosing();
        }

        /// <summary>
        /// Enables dragging the window via the custom title bar.
        /// </summary>
        private void TitleBar_MouseLeftButtonDown(object sender, MouseButtonEventArgs e)
        {
            if (e.ClickCount == 2)
            {
                // Double-click toggles maximize
                WindowState = WindowState == WindowState.Maximized
                    ? WindowState.Normal
                    : WindowState.Maximized;
            }
            else
            {
                DragMove();
            }
        }

        private void MinimizeButton_Click(object sender, RoutedEventArgs e)
        {
            WindowState = WindowState.Minimized;
        }

        private void CloseButton_Click(object sender, RoutedEventArgs e)
        {
            Close();
        }
    }
}
