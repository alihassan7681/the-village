# widgets/scroll_page.py

from PyQt5.QtWidgets import QScrollArea, QSizePolicy
from PyQt5.QtCore import Qt


class ScrollPage(QScrollArea):
    """Responsive scroll wrapper — content expands and scrolls on smaller windows."""

    def __init__(self, content_widget=None, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.setFrameShape(QScrollArea.NoFrame)
        self.setStyleSheet("background: transparent; border: none;")
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        if content_widget:
            self.set_content(content_widget)

    def set_content(self, widget):
        widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.MinimumExpanding)
        self.setWidget(widget)
