using System.Windows.Input;

namespace StretchedRes.Models
{
    /// <summary>
    /// Represents a single global hotkey binding that triggers a resolution switch.
    /// </summary>
    public class HotkeyBinding
    {
        public string Id { get; set; } = string.Empty;
        public string Label { get; set; } = string.Empty;
        public uint Modifiers { get; set; }
        public uint VirtualKey { get; set; }
        public int TargetWidth { get; set; }
        public int TargetHeight { get; set; }

        /// <summary>
        /// True when this binding restores the native resolution instead of a preset.
        /// </summary>
        public bool IsReset => TargetWidth == 0 && TargetHeight == 0;

        /// <summary>
        /// Human-readable shortcut label, e.g. "Ctrl + Alt + 1".
        /// </summary>
        public string ShortcutLabel
        {
            get
            {
                var parts = new List<string>();
                if ((Modifiers & Services.HotkeyService.MOD_CONTROL) != 0) parts.Add("Ctrl");
                if ((Modifiers & Services.HotkeyService.MOD_ALT) != 0) parts.Add("Alt");
                if ((Modifiers & Services.HotkeyService.MOD_SHIFT) != 0) parts.Add("Shift");
                if ((Modifiers & Services.HotkeyService.MOD_WIN) != 0) parts.Add("Win");
                parts.Add(KeyToString(VirtualKey));
                return string.Join(" + ", parts);
            }
        }

        private static string KeyToString(uint vk)
        {
            // Digits 0-9 and letters A-Z share ASCII codes with their virtual-key values.
            if (vk >= 0x30 && vk <= 0x39) return ((char)vk).ToString();
            if (vk >= 0x41 && vk <= 0x5A) return ((char)vk).ToString();

            return vk switch
            {
                0x70 => "F1", 0x71 => "F2", 0x72 => "F3", 0x73 => "F4",
                0x74 => "F5", 0x75 => "F6", 0x76 => "F7", 0x77 => "F8",
                0x78 => "F9", 0x79 => "F10", 0x7A => "F11", 0x7B => "F12",
                _ => $"0x{vk:X2}"
            };
        }
    }
}
