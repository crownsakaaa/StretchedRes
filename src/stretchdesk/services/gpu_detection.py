"""GPU vendor detection service.

Identifies graphics hardware vendor (NVIDIA, AMD, Intel) in a safe, best-effort manner
without invasive system changes or external services.
"""

from __future__ import annotations

import enum
import logging
import re
import subprocess
from dataclasses import dataclass
from typing import List, Optional

logger = logging.getLogger(__name__)


class GPUVendor(enum.Enum):
    NVIDIA = "NVIDIA"
    AMD = "AMD"
    INTEL = "Intel"
    UNKNOWN = "Unknown"


@dataclass
class GPUInfo:
    """Information about an installed GPU device."""

    name: str
    vendor: GPUVendor
    driver_version: Optional[str] = None


class GPUDetectionService:
    """Detects GPU vendor from display adapter strings, registry, or WMI queries."""

    @staticmethod
    def classify_vendor_string(name: str) -> GPUVendor:
        """Classify vendor from device description name."""
        name_lower = name.lower()
        if "nvidia" in name_lower or "geforce" in name_lower or "quadro" in name_lower or "rtx" in name_lower:
            return GPUVendor.NVIDIA
        elif "amd" in name_lower or "radeon" in name_lower or "ati " in name_lower:
            return GPUVendor.AMD
        elif "intel" in name_lower or "arc " in name_lower or "iris" in name_lower or "uhd" in name_lower:
            return GPUVendor.INTEL
        return GPUVendor.UNKNOWN

    @classmethod
    def detect_gpus_from_adapters(cls, adapter_names: List[str]) -> List[GPUInfo]:
        """Detect GPUs given adapter strings from Display Devices."""
        gpus: List[GPUInfo] = []
        for name in adapter_names:
            if not name.strip():
                continue
            vendor = cls.classify_vendor_string(name)
            gpus.append(GPUInfo(name=name, vendor=vendor))
        return gpus

    @classmethod
    def detect_primary_gpu(cls, adapter_names: Optional[List[str]] = None) -> GPUInfo:
        """Best-effort detection of primary GPU.
        
        Tries provided adapter names first, then PowerShell WMI query, falling back to Unknown.
        """
        if adapter_names:
            detected = cls.detect_gpus_from_adapters(adapter_names)
            # Prioritize dedicated GPU vendors over unknown
            for gpu in detected:
                if gpu.vendor in (GPUVendor.NVIDIA, GPUVendor.AMD):
                    return gpu
            if detected:
                return detected[0]

        # Fallback: Query WMI via PowerShell without raising exceptions
        try:
            cmd = [
                "powershell.exe",
                "-NoProfile",
                "-Command",
                "Get-CimInstance Win32_VideoController | Select-Object -Property Name, DriverVersion | ConvertTo-Csv -NoTypeInformation",
            ]
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=4,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            if result.returncode == 0 and result.stdout:
                lines = [line.strip().strip('"') for line in result.stdout.strip().splitlines() if line.strip()]
                # Header is Name, DriverVersion
                for line in lines[1:]:
                    parts = [p.strip().strip('"') for p in line.split(",")]
                    if parts and parts[0]:
                        name = parts[0]
                        version = parts[1] if len(parts) > 1 else None
                        vendor = cls.classify_vendor_string(name)
                        if vendor != GPUVendor.UNKNOWN:
                            return GPUInfo(name=name, vendor=vendor, driver_version=version)
        except Exception as e:
            logger.debug("PowerShell GPU query encountered exception: %s", e)

        return GPUInfo(name="Generic Graphics Adapter", vendor=GPUVendor.UNKNOWN)
