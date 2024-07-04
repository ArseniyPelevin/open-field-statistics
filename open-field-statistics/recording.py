import inspect

from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout, QSpacerItem,
    QWidget
)

class Recording(QWidget):
    def __init__(self, window):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        super().__init__()

        self.window = window
