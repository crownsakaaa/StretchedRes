using System.Globalization;
using System.Windows;
using System.Windows.Data;

namespace StretchedRes.Converters
{
    /// <summary>
    /// Converts a non-empty string to Visible, empty/null to Collapsed.
    /// Used for the status bar visibility.
    /// </summary>
    public class StringToVisibilityConverter : IValueConverter
    {
        public object Convert(object value, Type targetType, object parameter, CultureInfo culture)
        {
            return string.IsNullOrEmpty(value as string) ? Visibility.Collapsed : Visibility.Visible;
        }

        public object ConvertBack(object value, Type targetType, object parameter, CultureInfo culture)
        {
            throw new NotSupportedException();
        }
    }
}
