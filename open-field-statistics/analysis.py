import inspect
import pandas as pd

from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout, QSpacerItem,
    QWidget, QLabel, QPushButton
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction

from file_menu import File
from data_processing import DataProcessing
from field_map import MapWidget
from time_parameters import TimeParameters
from output_table import TableView

class Analysis:
    def __init__(self, window):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        self.window = window

        self.file = File(self)
        self.map = MapWidget(self)
        # self.map.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Minimum)
        self.time = TimeParameters(self)
        self.stat = DataProcessing(self)
        self.table = TableView(self, self.window.app)

        self.singleAnalysisWidget = QWidget()
        self.multipleAnalysisWidget = QLabel()

        self.setSingleAnalysisLayouts()

    def setAnalysisMenu(self, menu):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        analysisMenu = menu.addMenu('Analysis')

        # Create QAction objects
        self.singleAnalysisAction = QAction('Analyse single file')
        self.multipleAnalysisAction = QAction('Analyse multiple files')

        # Set signals
        self.singleAnalysisAction.triggered.connect(
                lambda _checked, widget=self.singleAnalysisWidget:
                    self.window.generalLayout.setCurrentWidget(widget))
        self.multipleAnalysisAction.triggered.connect(
                lambda _checked, widget=self.multipleAnalysisWidget:
                    self.window.generalLayout.setCurrentWidget(widget))

        # Add actions to analysisMenu
        analysisMenu.addAction(self.singleAnalysisAction)
        analysisMenu.addAction(self.multipleAnalysisAction)

    def setSingleAnalysisLayouts(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        self.controlLayout = QGridLayout()
        self.controlLayout.addWidget(self.file.fileButton, 0, 0, 1, 1,
                                     Qt.AlignmentFlag.AlignLeft)
        self.controlLayout.addWidget(self.file.fileNameLabel, 0, 1, 1, 2)

        # Load map widgets to window's layout
        self.controlLayout.addWidget(self.map.addZoneBtn, 1, 1, 1, 1,
                                      Qt.AlignmentFlag.AlignRight)
        self.controlLayout.addLayout(self.map.areaBtnLayout, 2, 0, 1, 1,
                                      Qt.AlignmentFlag.AlignLeft)
        self.controlLayout.addWidget(self.map, 2, 1, 1, 1,
                                      Qt.AlignmentFlag.AlignLeft)
        self.controlLayout.addWidget(self.map.mapModeBox, 3, 1, 1, 1,
                                     Qt.AlignmentFlag.AlignRight)
        # self.controlLayout.addLayout(self.map.mapControlLayout, 1, 0, 1, 2)

        self.controlLayout.addWidget(self.time.timeGroup, 4, 0, 1, 2,
                                     Qt.AlignmentFlag.AlignBottom)

        # Add spacers
        self.controlLayout.addItem(QSpacerItem(0, 0), 0, 2, 5, 1)
        self.controlLayout.setColumnStretch(3, 1)
        # self.controlLayout.addItem(QSpacerItem(0, 0), 3, 0, 1, 2)
        self.controlLayout.setRowStretch(3, 1)

        self.dataLayout = QVBoxLayout()
        self.dataLayout.addWidget(self.table)
        self.dataLayout.addWidget(self.file.saveDataButton,
                                   alignment=(Qt.AlignmentFlag.AlignRight
                                              | Qt.AlignmentFlag.AlignBottom))

        self.singleAnalysisLayout = QHBoxLayout(self.singleAnalysisWidget)
        self.singleAnalysisLayout.addLayout(self.controlLayout)
        self.singleAnalysisLayout.addLayout(self.dataLayout)

        self.singleAnalysisWidget.setLayout(self.singleAnalysisLayout)
