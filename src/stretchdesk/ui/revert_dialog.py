"""Safety confirmation dialog with automatic countdown timer.

Prevents users from getting locked into unsupported or out-of-range display modes.
"""

from __future__ import annotations

from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
)

from stretchdesk.models.display_mode import DisplayMode


class RevertCountdownDialog(QDialog):
    """Modal countdown dialog that prompts the user to confirm display resolution changes."""

    def __init__(
        self,
        mode: DisplayMode,
        timeout_seconds: int = 15,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Confirm Display Settings")
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
        self.setModal(True)
        self.setFixedSize(440, 230)

        self.timeout_total = timeout_seconds
        self.seconds_remaining = timeout_seconds
        self.confirmed = False

        self._init_ui(mode)

        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._on_tick)
        self._timer.start()

    def _init_ui(self, mode: DisplayMode) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(14)
        layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel("Keep New Display Resolution?")
        title.setObjectName("heading")
        layout.addWidget(title)

        desc = QLabel(
            f"Active Mode: <b>{mode.display_label}</b><br><br>"
            "If your screen is flickering, out of range, or distorted, "
            "StretchDesk will automatically restore previous settings when the timer expires."
        )
        desc.setWordWrap(True)
        layout.addWidget(desc)

        self.timer_label = QLabel(f"Reverting automatically in {self.seconds_remaining} seconds...")
        self.timer_label.setStyleSheet("color: #f59e0b; font-weight: bold;")
        layout.addWidget(self.timer_label)

        self.progress = QProgressBar()
        self.progress.setRange(0, self.timeout_total)
        self.progress.setValue(self.seconds_remaining)
        self.progress.setTextVisible(False)
        self.progress.setStyleSheet(
            "QProgressBar { background-color: #2d333b; border-radius: 4px; height: 8px; }"
            "QProgressBar::chunk { background-color: #0284c7; border-radius: 4px; }"
        )
        layout.addWidget(self.progress)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)

        self.btn_keep = QPushButton("Keep Changes")
        self.btn_keep.setObjectName("primaryAction")
        self.btn_keep.clicked.connect(self._on_keep)

        self.btn_revert = QPushButton(f"Revert Now ({self.seconds_remaining}s)")
        self.btn_revert.setObjectName("dangerAction")
        self.btn_revert.clicked.connect(self._on_revert)

        btn_layout.addWidget(self.btn_keep)
        btn_layout.addWidget(self.btn_revert)
        layout.addLayout(btn_layout)

    def _on_tick(self) -> None:
        self.seconds_remaining -= 1
        self.progress.setValue(self.seconds_remaining)
        self.timer_label.setText(f"Reverting automatically in {self.seconds_remaining} seconds...")
        self.btn_revert.setText(f"Revert Now ({self.seconds_remaining}s)")

        if self.seconds_remaining <= 0:
            self._timer.stop()
            self.confirmed = False
            self.reject()

    def _on_keep(self) -> None:
        self._timer.stop()
        self.confirmed = True
        self.accept()

    def _on_revert(self) -> None:
        self._timer.stop()
        self.confirmed = False
        self.reject()

    def closeEvent(self, event) -> None:
        self._timer.stop()
        super().closeEvent(event)
