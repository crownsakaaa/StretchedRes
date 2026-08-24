namespace StretchedRes.Models
{
    /// <summary>
    /// Represents a display resolution mode as reported by the GPU driver.
    /// </summary>
    public class DisplayResolution
    {
        public int Width { get; set; }
        public int Height { get; set; }
        public int RefreshRate { get; set; }
        public int BitsPerPixel { get; set; }

        /// <summary>
        /// Computed aspect ratio label (e.g. "4:3", "16:9").
        /// </summary>
        public string AspectRatio
        {
            get => CalculateAspectRatio(Width, Height);
            set { }
        }

        /// <summary>
        /// Friendly display string for UI binding.
        /// </summary>
        public string DisplayText
        {
            get => $"{Width} × {Height}  @{RefreshRate}Hz  ({AspectRatio})";
            set { }
        }

        /// <summary>
        /// Short label without refresh rate, used for preset buttons.
        /// </summary>
        public string ShortLabel
        {
            get => $"{Width}×{Height}";
            set { }
        }

        public override bool Equals(object? obj)
        {
            if (obj is DisplayResolution other)
                return Width == other.Width && Height == other.Height && RefreshRate == other.RefreshRate;
            return false;
        }

        public override int GetHashCode() => HashCode.Combine(Width, Height, RefreshRate);

        public override string ToString() => DisplayText;

        private static string CalculateAspectRatio(int w, int h)
        {
            if (w <= 0 || h <= 0) return "--";

            int gcd = Gcd(w, h);
            int rw = w / gcd;
            int rh = h / gcd;

            return (rw, rh) switch
            {
                (16, 9)  => "16:9",
                (16, 10) => "16:10",
                (4, 3)   => "4:3",
                (5, 4)   => "5:4",
                (5, 3)   => "5:3",
                (3, 2)   => "3:2",
                (21, 9)  => "21:9",
                (32, 9)  => "32:9",
                _ => MapKnownRatio(w, h) ?? $"{rw}:{rh}"
            };
        }

        private static string? MapKnownRatio(int w, int h)
        {
            double ratio = (double)w / h;
            if (Math.Abs(ratio - 16.0 / 9) < 0.02)  return "~16:9";
            if (Math.Abs(ratio - 16.0 / 10) < 0.02) return "~16:10";
            if (Math.Abs(ratio - 4.0 / 3) < 0.02)   return "~4:3";
            if (Math.Abs(ratio - 5.0 / 4) < 0.02)   return "~5:4";
            if (Math.Abs(ratio - 21.0 / 9) < 0.02)  return "~21:9";
            return null;
        }

        private static int Gcd(int a, int b) => b == 0 ? a : Gcd(b, a % b);
    }
}
