"""Data models representing displays, display modes, and resolution snapshots."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


def calculate_aspect_ratio(width: int, height: int) -> str:
    """Calculate the simplified aspect ratio string (e.g. '4:3', '16:9')."""
    if width <= 0 or height <= 0:
        return "Unknown"
    gcd = math.gcd(width, height)
    simplified_w = width // gcd
    simplified_h = height // gcd

    # Standard aspect ratio mappings for close approximations (like 16:10 vs 8:5)
    if (simplified_w, simplified_h) in {(4, 3), (16, 9), (16, 10), (5, 4), (21, 9), (32, 9)}:
        return f"{simplified_w}:{simplified_h}"
    
    # Common standard aspect approximations
    ratio = width / height
    if abs(ratio - (4 / 3)) < 0.02:
        return "4:3"
    elif abs(ratio - (16 / 9)) < 0.02:
        return "16:9"
    elif abs(ratio - (16 / 10)) < 0.02:
        return "16:10"
    elif abs(ratio - (5 / 4)) < 0.02:
        return "5:4"

    return f"{simplified_w}:{simplified_h}"


@dataclass(frozen=True)
class DisplayMode:
    """Represents a discrete display resolution and refresh rate mode."""

    width: int
    height: int
    refresh_rate: int
    bits_per_pel: int = 32
    display_flags: int = 0

    @property
    def resolution_str(self) -> str:
        return f"{self.width}x{self.height}"

    @property
    def aspect_ratio(self) -> str:
        return calculate_aspect_ratio(self.width, self.height)

    @property
    def display_label(self) -> str:
        return f"{self.width}x{self.height} @ {self.refresh_rate}Hz ({self.aspect_ratio})"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "width": self.width,
            "height": self.height,
            "refresh_rate": self.refresh_rate,
            "bits_per_pel": self.bits_per_pel,
            "display_flags": self.display_flags,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> DisplayMode:
        return cls(
            width=int(data.get("width", 0)),
            height=int(data.get("height", 0)),
            refresh_rate=int(data.get("refresh_rate", 60)),
            bits_per_pel=int(data.get("bits_per_pel", 32)),
            display_flags=int(data.get("display_flags", 0)),
        )


@dataclass
class DisplayInfo:
    """Represents an active display device and its available video modes."""

    device_name: str          # e.g., \\.\DISPLAY1
    device_string: str        # e.g., NVIDIA GeForce RTX 3070
    monitor_name: str         # e.g., Generic PnP Monitor
    is_primary: bool
    current_mode: Optional[DisplayMode] = None
    available_modes: List[DisplayMode] = field(default_factory=list)

    @property
    def friendly_name(self) -> str:
        primary_tag = " (Primary)" if self.is_primary else ""
        return f"{self.device_name}: {self.monitor_name or self.device_string}{primary_tag}"

    def get_supported_resolutions(self) -> List[tuple[int, int]]:
        """Returns unique (width, height) tuples sorted descending by resolution."""
        resolutions = sorted(
            list({(m.width, m.height) for m in self.available_modes}),
            key=lambda r: (r[0] * r[1], r[0], r[1]),
            reverse=True,
        )
        return resolutions

    def get_refresh_rates_for(self, width: int, height: int) -> List[int]:
        """Returns available refresh rates for a given resolution, sorted descending."""
        rates = sorted(
            list({m.refresh_rate for m in self.available_modes if m.width == width and m.height == height}),
            reverse=True,
        )
        return rates

    def find_mode(self, width: int, height: int, refresh_rate: Optional[int] = None) -> Optional[DisplayMode]:
        """Find a matching supported DisplayMode. If refresh_rate is None, finds the highest refresh rate."""
        matching = [m for m in self.available_modes if m.width == width and m.height == height]
        if not matching:
            return None
        if refresh_rate is not None:
            for m in matching:
                if m.refresh_rate == refresh_rate:
                    return m
        # Return mode with highest refresh rate
        return max(matching, key=lambda m: m.refresh_rate)


@dataclass
class DisplaySnapshot:
    """Snapshot of active display configurations across all monitors."""

    timestamp: str
    reason: str
    displays: Dict[str, DisplayMode] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp": self.timestamp,
            "reason": self.reason,
            "displays": {dev: mode.to_dict() for dev, mode in self.displays.items()},
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> DisplaySnapshot:
        displays = {}
        for dev, mode_data in data.get("displays", {}).items():
            displays[dev] = DisplayMode.from_dict(mode_data)
        return cls(
            timestamp=data.get("timestamp", ""),
            reason=data.get("reason", "unknown"),
            displays=displays,
        )


@dataclass(frozen=True)
class ResolutionPreset:
    """Predefined resolution preset commonly used for competitive gaming / stretch aspect ratios."""

    name: str
    width: int
    height: int
    description: str

    @property
    def aspect_ratio(self) -> str:
        return calculate_aspect_ratio(self.width, self.height)

    @property
    def label(self) -> str:
        return f"{self.name} - {self.width}x{self.height} ({self.aspect_ratio}) [{self.description}]"


STANDARD_PRESETS: List[ResolutionPreset] = [
    ResolutionPreset("1280x960", 1280, 960, "Classic 4:3 competitive preset"),
    ResolutionPreset("1440x1080", 1440, 1080, "High-detail 4:3 stretched (ideal for 1080p native)"),
    ResolutionPreset("1024x768", 1024, 768, "Legacy 4:3 max FPS preset"),
    ResolutionPreset("1280x1024", 1280, 1024, "5:4 stretched preset"),
    ResolutionPreset("1600x1200", 1600, 1200, "High-res 4:3 stretched (ideal for 1440p+ native)"),
    ResolutionPreset("1920x1440", 1920, 1440, "Ultra 4:3 stretched (ideal for 1440p/4K native)"),
    ResolutionPreset("1280x720", 1280, 720, "16:9 720p performance preset"),
    ResolutionPreset("1600x900", 1600, 900, "16:9 balanced performance preset"),
]
