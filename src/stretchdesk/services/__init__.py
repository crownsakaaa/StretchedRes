"""Services package for StretchDesk."""

from stretchdesk.services.display_service import (
    DisplayModeChangeError,
    DisplayService,
    DisplayServiceError,
)
from stretchdesk.services.gpu_detection import GPUDetectionService, GPUInfo, GPUVendor
from stretchdesk.services.recovery_service import RecoveryService
from stretchdesk.services.scaling_guide import GUIDES, VendorScalingGuide, get_vendor_guide

__all__ = [
    "DisplayModeChangeError",
    "DisplayService",
    "DisplayServiceError",
    "GPUDetectionService",
    "GPUInfo",
    "GPUVendor",
    "RecoveryService",
    "GUIDES",
    "VendorScalingGuide",
    "get_vendor_guide",
]
