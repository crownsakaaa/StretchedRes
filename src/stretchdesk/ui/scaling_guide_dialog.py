"""GPU Scaling Assistant dialog with vendor instructions and Valorant boundaries."""

from __future__ import annotations

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from stretchdesk.services.gpu_detection import GPUInfo, GPUVendor
from stretchdesk.services.scaling_guide import GUIDES, VendorScalingGuide, get_vendor_guide


class ScalingGuideDialog(QDialog):
    """Interactive GPU scaling assistant dialog."""

    def __init__(self, detected_gpu: GPUInfo, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("GPU Scaling & Valorant Guide — StretchDesk")
        self.resize(680, 620)
        self.detected_gpu = detected_gpu

        self._init_ui()

    def _init_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(12)

        # Header with GPU detection
        header_frame = QFrame()
        header_frame.setStyleSheet("background-color: #24272b; border-radius: 8px; padding: 10px;")
        h_layout = QHBoxLayout(header_frame)

        gpu_title = QLabel("Detected Graphics Hardware:")
        gpu_title.setObjectName("heading")
        h_layout.addWidget(gpu_title)

        gpu_badge = QLabel(f"{self.detected_gpu.name} ({self.detected_gpu.vendor.value})")
        gpu_badge.setObjectName("badge")
        h_layout.addWidget(gpu_badge)
        h_layout.addStretch()

        # Vendor switcher combo
        h_layout.addWidget(QLabel("Guide:"))
        self.vendor_combo = QComboBox()
        self.vendor_combo.addItem("NVIDIA (GeForce)", GPUVendor.NVIDIA)
        self.vendor_combo.addItem("AMD (Radeon)", GPUVendor.AMD)
        self.vendor_combo.addItem("Intel (Arc / UHD)", GPUVendor.INTEL)

        # Select detected vendor by default
        index = self.vendor_combo.findData(self.detected_gpu.vendor)
        if index >= 0:
            self.vendor_combo.setCurrentIndex(index)
        else:
            self.vendor_combo.setCurrentIndex(0)

        self.vendor_combo.currentIndexChanged.connect(self._on_vendor_changed)
        h_layout.addWidget(self.vendor_combo)

        main_layout.addWidget(header_frame)

        # Scrollable content area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content_widget = QWidget()
        self.content_layout = QVBoxLayout(content_widget)
        self.content_layout.setSpacing(14)

        # Guide text browser
        self.guide_view = QTextBrowser()
        self.guide_view.setOpenExternalLinks(True)
        self.guide_view.setStyleSheet(
            "QTextBrowser { background-color: #1e2124; border: 1px solid #33383f; border-radius: 6px; padding: 12px; }"
        )
        self.content_layout.addWidget(self.guide_view)

        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)

        # Bottom buttons
        btn_layout = QHBoxLayout()
        self.btn_doc = QPushButton("Open Official Vendor Documentation")
        self.btn_doc.clicked.connect(self._open_vendor_doc)
        btn_layout.addWidget(self.btn_doc)

        btn_layout.addStretch()

        btn_close = QPushButton("Close")
        btn_close.clicked.connect(self.accept)
        btn_layout.addWidget(btn_close)

        main_layout.addLayout(btn_layout)

        self._refresh_guide()

    def _get_current_guide(self) -> VendorScalingGuide:
        vendor: GPUVendor = self.vendor_combo.currentData()
        return get_vendor_guide(vendor)

    def _on_vendor_changed(self) -> None:
        self._refresh_guide()

    def _refresh_guide(self) -> None:
        guide = self._get_current_guide()

        steps_html = "".join([f"<li><b>Step {i+1}:</b> {step}</li>" for i, step in enumerate(guide.steps)])
        modes_html = "".join(
            [
                f"<div style='margin-bottom: 8px;'>"
                f"<span style='color: #38bdf8; font-weight: bold;'>{m.mode_name}</span>: {m.summary}<br>"
                f"<span style='color: #10b981;'>&rarr; Effect: {m.effect_on_stretched}</span>"
                f"</div>"
                for m in guide.modes
            ]
        )
        trouble_html = "".join([f"<li>{note}</li>" for note in guide.troubleshooting_notes])

        html = f"""
        <div style="font-family: 'Segoe UI', sans-serif; line-height: 1.5; color: #e2e8f0;">
            <h2 style="color: #38bdf8; margin-top: 0;">How to Configure Stretched Scaling in {guide.app_name}</h2>
            <p>
                Changing the desktop resolution alone may result in black bars (pillarboxing) unless GPU or Display scaling
                is configured to stretch non-native aspect ratios to fit the entire panel.
            </p>

            <h3 style="color: #f1f5f9; border-bottom: 1px solid #33383f; padding-bottom: 4px;">Configuration Steps</h3>
            <ol style="padding-left: 20px;">
                {steps_html}
            </ol>

            <h3 style="color: #f1f5f9; border-bottom: 1px solid #33383f; padding-bottom: 4px;">Scaling Modes Explained</h3>
            {modes_html}

            <h3 style="color: #f1f5f9; border-bottom: 1px solid #33383f; padding-bottom: 4px;">Troubleshooting Tips</h3>
            <ul style="padding-left: 20px;">
                {trouble_html}
            </ul>

            <h3 style="color: #f1f5f9; border-bottom: 1px solid #33383f; padding-bottom: 4px;">Display Recovery & Emergency Rollback</h3>
            <div style="background-color: #172554; border: 1px solid #1d4ed8; border-radius: 6px; padding: 12px; margin-bottom: 12px;">
                <h4 style="color: #60a5fa; margin-top: 0;">Quick Recovery Options:</h4>
                <ul style="padding-left: 20px; margin-bottom: 0;">
                    <li><b>Within GUI:</b> Click the red <code>Restore Baseline Display</code> button at any time to return to your original startup resolution.</li>
                    <li><b>Graphics Driver Reset:</b> Press <kbd style="background:#334155; padding:2px 6px; border-radius:4px;">Win + Ctrl + Shift + B</kbd> to restart the Windows graphics subsystem if the screen flickers or freezes.</li>
                    <li><b>Emergency CLI Restore:</b> If you cannot see the desktop or the app is closed, press <kbd style="background:#334155; padding:2px 6px; border-radius:4px;">Win + R</kbd>, type <code>cmd</code>, and run:<br>
                    <code style="background: #0f172a; padding: 4px 8px; border-radius: 4px; display: inline-block; margin-top: 4px;">StretchDesk.exe --restore</code><br>
                    This restores all connected monitors to their startup baseline immediately without opening the GUI.</li>
                    <li><b>Safe Mode:</b> If hardware configuration changed while a custom mode was active, rebooting Windows into Safe Mode resets display settings to default.</li>
                </ul>
            </div>

            <div style="background-color: #2b1f14; border: 1px solid #b45309; border-radius: 6px; padding: 12px; margin-top: 14px;">
                <h4 style="color: #f59e0b; margin-top: 0;">Important Note: Valorant & Vanguard Boundaries</h4>
                <p style="margin-bottom: 0; font-size: 12px;">
                    StretchDesk uses standard Windows display configuration APIs only. It does <b>NOT</b> hook Valorant,
                    read game memory, or modify Riot Vanguard in any way.
                    <br><br>
                    Valorant intentionally locks in-game 3D camera FOV to a 16:9 aspect ratio. Setting a 4:3 stretched desktop resolution
                    stretches the UI, crosshair, and HUD elements, and when combined with GPU scaling in Fullscreen mode, provides
                    the stretched desktop experience without triggering anti-cheat alerts.
                </p>
            </div>
        </div>
        """
        self.guide_view.setHtml(html)

    def _open_vendor_doc(self) -> None:
        guide = self._get_current_guide()
        if guide.official_doc_url:
            QDesktopServices.openUrl(QUrl(guide.official_doc_url))
