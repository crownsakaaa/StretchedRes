"""Unit tests for GPU vendor detection and scaling guides."""

from stretchdesk.services.gpu_detection import GPUDetectionService, GPUVendor
from stretchdesk.services.scaling_guide import GUIDES, get_vendor_guide


def test_classify_vendor_string() -> None:
    assert GPUDetectionService.classify_vendor_string("NVIDIA GeForce RTX 4070 SUPER") == GPUVendor.NVIDIA
    assert GPUDetectionService.classify_vendor_string("NVIDIA RTX A4000") == GPUVendor.NVIDIA
    assert GPUDetectionService.classify_vendor_string("AMD Radeon RX 7800 XT") == GPUVendor.AMD
    assert GPUDetectionService.classify_vendor_string("Radeon RX 580 Series") == GPUVendor.AMD
    assert GPUDetectionService.classify_vendor_string("Intel(R) Arc(TM) A770 Graphics") == GPUVendor.INTEL
    assert GPUDetectionService.classify_vendor_string("Intel(R) UHD Graphics 770") == GPUVendor.INTEL
    assert GPUDetectionService.classify_vendor_string("Microsoft Basic Display Adapter") == GPUVendor.UNKNOWN


def test_detect_primary_gpu_from_adapters() -> None:
    adapters = ["Intel(R) UHD Graphics 770", "NVIDIA GeForce RTX 4080"]
    primary = GPUDetectionService.detect_primary_gpu(adapters)
    # Dedicated NVIDIA should be prioritized over Intel iGPU
    assert primary.vendor == GPUVendor.NVIDIA
    assert "RTX 4080" in primary.name


def test_detect_fallback_on_empty() -> None:
    primary = GPUDetectionService.detect_primary_gpu([])
    assert primary is not None
    assert isinstance(primary.vendor, GPUVendor)


def test_vendor_scaling_guides() -> None:
    nvidia_guide = get_vendor_guide(GPUVendor.NVIDIA)
    assert nvidia_guide.vendor == GPUVendor.NVIDIA
    assert "NVIDIA Control Panel" in nvidia_guide.app_name
    assert any("Full-screen" in m.mode_name for m in nvidia_guide.modes)

    amd_guide = get_vendor_guide(GPUVendor.AMD)
    assert amd_guide.vendor == GPUVendor.AMD
    assert "AMD Software" in amd_guide.app_name
    assert any("Full panel" in m.mode_name for m in amd_guide.modes)

    intel_guide = get_vendor_guide(GPUVendor.INTEL)
    assert intel_guide.vendor == GPUVendor.INTEL
    assert any("Stretched" in m.mode_name for m in intel_guide.modes)
