using System.IO;
using System.Text.Json;
using System.Text.Json.Serialization;
using StretchedRes.Models;

namespace StretchedRes.Services
{
    /// <summary>
    /// Persisted user settings, stored as JSON in %APPDATA%\StretchedRes\settings.json.
    /// </summary>
    public class AppSettings
    {
        public int LastWidth { get; set; }
        public int LastHeight { get; set; }
        public List<HotkeyBinding> Hotkeys { get; set; } = new();

        [JsonIgnore]
        public bool HasLastResolution => LastWidth > 0 && LastHeight > 0;
    }

    /// <summary>
    /// Loads and saves application settings to a local JSON file.
    /// </summary>
    public static class SettingsService
    {
        private static readonly string SettingsDir =
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "StretchedRes");

        private static readonly string SettingsPath = Path.Combine(SettingsDir, "settings.json");

        private static readonly JsonSerializerOptions SerializerOptions = new()
        {
            WriteIndented = true
        };

        public static AppSettings Load()
        {
            try
            {
                if (File.Exists(SettingsPath))
                {
                    var json = File.ReadAllText(SettingsPath);
                    return JsonSerializer.Deserialize<AppSettings>(json, SerializerOptions) ?? new AppSettings();
                }
            }
            catch
            {
                // Corrupt or unreadable settings fall back to defaults.
            }

            return new AppSettings();
        }

        public static void Save(AppSettings settings)
        {
            try
            {
                Directory.CreateDirectory(SettingsDir);
                File.WriteAllText(SettingsPath, JsonSerializer.Serialize(settings, SerializerOptions));
            }
            catch
            {
                // Saving is best-effort; never crash the app over persistence failure.
            }
        }
    }
}
