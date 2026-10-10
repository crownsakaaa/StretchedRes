"""GPU Scaling Guidance Assistant.

Provides clear, vendor-specific guidance for configuring GPU/monitor scaling
in NVIDIA Control Panel, AMD Software, and Intel Graphics Command Center.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from stretchdesk.services.gpu_detection import GPUVendor


@dataclass
class ScalingModeDescription:
    mode_name: str
    summary: str
    effect_on_stretched: str


@dataclass
class VendorScalingGuide:
    vendor: GPUVendor
    app_name: str
    steps: List[str]
    modes: List[ScalingModeDescription]
    official_doc_url: str
    troubleshooting_notes: List[str]


GUIDES: Dict[GPUVendor, VendorScalingGuide] = {
    GPUVendor.NVIDIA: VendorScalingGuide(
        vendor=GPUVendor.NVIDIA,
        app_name="NVIDIA Control Panel",
        steps=[
            "Right-click on your Windows desktop and select 'NVIDIA Control Panel'.",
            "In the left navigation sidebar under 'Display', click 'Adjust desktop size and position'.",
            "Under 'Select a scaling mode', choose 'Full-screen'.",
            "Under 'Perform scaling on', select 'GPU' (or 'Display' if your monitor supports hardware scaling).",
            "Optionally check 'Override the scaling mode set by games and programs'.",
            "Click 'Apply' in the bottom-right corner to save the setting.",
        ],
        modes=[
            ScalingModeDescription(
                mode_name="Full-screen",
                summary="Stretches the image to cover the entire screen area.",
                effect_on_stretched="REQUIRED for stretched resolution. Removes black bars (pillarboxing) when running 4:3 or 5:4 resolutions.",
            ),
            ScalingModeDescription(
                mode_name="Aspect ratio",
                summary="Scales the image proportionally until it touches screen edges, preserving aspect ratio.",
                effect_on_stretched="Produces black bars on the left and right (black bars mode) on widescreen monitors.",
            ),
            ScalingModeDescription(
                mode_name="No scaling",
                summary="Displays image at exact 1:1 pixel mapping in the center of the display.",
                effect_on_stretched="Displays a small centered box with black bars on all four sides.",
            ),
        ],
        official_doc_url="https://www.nvidia.com/content/Control-Panel-Help/vLatest/en-us/mergedProjects/nvdsp/To_scale_the_desktop_using_the_NVIDIA_Control_Panel.htm",
        troubleshooting_notes=[
            "If 'Perform scaling on: GPU' is grayed out, try switching between DisplayPort and HDMI or update NVIDIA drivers.",
            "Make sure your monitor's internal OSD setting for Aspect Ratio is set to 'Full' or 'Wide'.",
        ],
    ),
    GPUVendor.AMD: VendorScalingGuide(
        vendor=GPUVendor.AMD,
        app_name="AMD Software: Adrenalin Edition",
        steps=[
            "Right-click on your Windows desktop and open 'AMD Software: Adrenalin Edition'.",
            "Click the gear icon (Settings) in the top-right corner, then choose the 'Display' tab.",
            "Toggle 'GPU Scaling' to 'Enabled'.",
            "Under 'Scaling Mode', select 'Full panel'.",
            "Ensure 'Integer Scaling' is disabled if you want smooth stretching.",
            "Settings are applied immediately.",
        ],
        modes=[
            ScalingModeDescription(
                mode_name="Full panel",
                summary="Fills the entire display with the rendered image.",
                effect_on_stretched="REQUIRED for stretched resolution. Eliminates black bars on non-native aspect ratios.",
            ),
            ScalingModeDescription(
                mode_name="Preserve aspect ratio",
                summary="Scales to fit the screen while keeping the original aspect ratio.",
                effect_on_stretched="Results in black bars on the sides when running 4:3 resolutions.",
            ),
            ScalingModeDescription(
                mode_name="Center",
                summary="Centers the lower resolution image with unscaled 1:1 pixels.",
                effect_on_stretched="Leaves black borders around the entire screen.",
            ),
        ],
        official_doc_url="https://www.amd.com/en/resources/support-articles/faqs/DH-032.html",
        troubleshooting_notes=[
            "If 'GPU Scaling' cannot be toggled on, verify that FreeSync or Virtual Super Resolution (VSR) settings do not conflict.",
            "Restart your PC if Adrenalin fails to retain the Full Panel state after a resolution change.",
        ],
    ),
    GPUVendor.INTEL: VendorScalingGuide(
        vendor=GPUVendor.INTEL,
        app_name="Intel Graphics Command Center",
        steps=[
            "Open the Start menu and launch 'Intel Graphics Command Center'.",
            "Navigate to the 'Display' section from the left sidebar.",
            "Select your active display from the top tabs.",
            "Under the 'Scale' dropdown, select 'Stretched' (or 'Scale Full Screen').",
            "If 'Scale' is grayed out, temporarily lower the desktop resolution to enable the dropdown.",
            "Apply the changes.",
        ],
        modes=[
            ScalingModeDescription(
                mode_name="Stretched / Scale Full Screen",
                summary="Stretches the image across the entire panel width and height.",
                effect_on_stretched="REQUIRED for stretched resolution. Removes horizontal black bars.",
            ),
            ScalingModeDescription(
                mode_name="Maintain Aspect Ratio",
                summary="Scales image while preserving its aspect ratio.",
                effect_on_stretched="Creates black bars on the sides for 4:3 resolutions.",
            ),
            ScalingModeDescription(
                mode_name="Center / Maintain Display Scaling",
                summary="Outputs image centered without scaling.",
                effect_on_stretched="Outputs a smaller box with black borders.",
            ),
        ],
        official_doc_url="https://www.intel.com/content/www/us/en/support/articles/000057404/graphics.html",
        troubleshooting_notes=[
            "On laptops with hybrid graphics (Optimus / Switchable graphics), the internal display is often controlled by Intel Graphics Command Center even if a dedicated GPU is installed.",
        ],
    ),
}


def get_vendor_guide(vendor: GPUVendor) -> VendorScalingGuide:
    """Retrieve the scaling guide for the given vendor, defaulting to NVIDIA if unknown."""
    if vendor in GUIDES:
        return GUIDES[vendor]
    return GUIDES[GPUVendor.NVIDIA]
