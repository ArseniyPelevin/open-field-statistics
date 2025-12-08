import inspect
import os

from data_processing import DataProcessing
from field_map import MapWidget
from file_menu import File
from output_table import TableView
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSpacerItem,
    QVBoxLayout,
    QWidget,
)
from time_parameters import TimeParameters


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
        self.multipleAnalysisWidget = QWidget()

        # Create initially as the first page
        # self.setSingleAnalysisLayout()
        # self.setMultipleAnalysisLayout()

    def setAnalysisMenu(self, menu):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        analysisMenu = menu.addMenu('Analysis')

        # Create QAction objects
        self.singleAnalysisAction = QAction('Analyse single file')
        self.multipleAnalysisAction = QAction('Analyse multiple files')

        # Set signals
        self.singleAnalysisAction.triggered.connect(self.setSingleAnalysisWidget)
        self.multipleAnalysisAction.triggered.connect(self.setMultipleAnalysisWidget)

        # Add actions to analysisMenu
        analysisMenu.addAction(self.singleAnalysisAction)
        analysisMenu.addAction(self.multipleAnalysisAction)

    def setSingleAnalysisWidget(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        if not hasattr(self, 'singleAnalysisLayout'):
            self.setSingleAnalysisLayout()

        self.window.generalLayout.setCurrentWidget(self.singleAnalysisWidget)
        self.window.adjustSize()

    def setSingleAnalysisLayout(self):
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
        # self.controlLayout.addWidget(self.map.mapModeBox, 3, 1, 1, 1,
        #                              Qt.AlignmentFlag.AlignRight)
        # self.controlLayout.addLayout(self.map.mapControlLayout, 1, 0, 1, 2)

        self.controlLayout.addWidget(self.time.timeGroup, 4, 0, 1, 2,
                                     Qt.AlignmentFlag.AlignBottom)

        # Add spacers
        self.controlLayout.addItem(QSpacerItem(0, 0), 0, 2, 5, 1)
        self.controlLayout.setColumnStretch(3, 1)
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

    def setMultipleAnalysisWidget(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        if not hasattr(self, 'multipleAnalysisLayout'):
            self.setMultipleAnalysisLayout()

        self.window.generalLayout.setCurrentWidget(self.multipleAnalysisWidget)
        self.window.adjustSize()

    def setMultipleAnalysisLayout(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        self.loadParamsLabel = QLabel('Load parameters file:')
        self.loadParamsLine = QLineEdit()
        self.loadParamsLine.setText(self.window.settings.params['dirs']['params'])
        self.loadParamsButton = QPushButton('Select')
        self.loadParamsButton.clicked.connect(
            lambda: self.loadParamsLine.setText(self.file.selectParamsFile('load')))

        self.addDataLabel = QLabel('Add raw data files:')
        self.addDataLine = QPlainTextEdit()
        self.addDataLine.setMinimumHeight(160)
        self.addDataLine.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.addDataLine.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        textOption = self.addDataLine.document().defaultTextOption()
        textOption.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.addDataLine.document().setDefaultTextOption(textOption)
        self.addDataButton = QPushButton('Select')
        self.addDataButton.clicked.connect(self.file.selectMultipleDataFiles)

        self.outputFolderLabel = QLabel('Location of output statistics:')
        self.outputFolderLine = QLineEdit()
        self.outputFolderLine.setText(self.window.settings.params['dirs']['saveData'])
        self.outputFolderButton = QPushButton('Select')
        self.outputFolderButton.clicked.connect(
            lambda: self.outputFolderLine.setText(
                self.window.settings.selectFolder('saveData')))

        self.analyseButton = QPushButton('Analyse')
        self.analyseButton.setFixedWidth(60)
        self.analyseButton.clicked.connect(self.runMultipleAnalysis)

        self.numProcessedLabel = QLabel()

        self.outputStatusLabel = QLabel()
        self.outputStatusLabel.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.outputStatusScrollArea = QScrollArea()
        self.outputStatusScrollArea.setWidget(self.outputStatusLabel)
        self.outputStatusScrollArea.setMinimumHeight(160)
        self.outputStatusScrollArea.setWidgetResizable(True)
        self.outputStatusScrollArea.setVerticalScrollBarPolicy(
                Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        self.multipleAnalysisLayout = QGridLayout()
        self.multipleAnalysisLayout.addWidget(self.loadParamsLabel, 0, 0, 1, 2)
        self.multipleAnalysisLayout.addWidget(self.loadParamsLine, 1, 0, 1, 2)
        self.multipleAnalysisLayout.addWidget(self.loadParamsButton, 1, 2)

        self.multipleAnalysisLayout.addWidget(self.addDataLabel, 3, 0, 1, 2)
        self.multipleAnalysisLayout.addWidget(self.addDataLine, 4, 0, 1, 2)
        self.multipleAnalysisLayout.addWidget(self.addDataButton, 4, 2, 1, 1,
                                              Qt.AlignmentFlag.AlignTop)
        self.multipleAnalysisLayout.addWidget(self.outputFolderLabel, 5, 0, 1, 2)
        self.multipleAnalysisLayout.addWidget(self.outputFolderLine, 6, 0, 1, 2)
        self.multipleAnalysisLayout.addWidget(self.outputFolderButton, 6, 2)

        self.multipleAnalysisLayout.addItem(QSpacerItem(0, 30), 7, 0)
        self.multipleAnalysisLayout.addWidget(self.analyseButton, 8, 0, 1, 1,
                                              Qt.AlignmentFlag.AlignLeft)
        self.multipleAnalysisLayout.addWidget(self.numProcessedLabel, 8, 2, 1, 1,
                                              Qt.AlignmentFlag.AlignRight)
        self.multipleAnalysisLayout.addWidget(self.outputStatusScrollArea, 9, 0, 1, 3)

        self.multipleAnalysisLayout.setColumnMinimumWidth(0, 300)
        self.multipleAnalysisLayout.setColumnStretch(1, 1)
        self.multipleAnalysisLayout.setRowStretch(4, 1)
        self.multipleAnalysisLayout.setRowStretch(9, 1)

        self.multipleAnalysisWidget.setLayout(self.multipleAnalysisLayout)

    def runMultipleAnalysis(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        warningMessage = []
        # Check that parameters file exists
        if not os.path.isfile(self.loadParamsLine.text()):
            warningMessage.append('Parameters file not found.')
        # Check that output folder exists
        if not os.path.isdir(self.outputFolderLine.text()):
            warningMessage.append('Output folder not found.')
        # Show warnings if not, return
        if warningMessage:
            QMessageBox.critical(self.window, 'Incorrect paths',
                                 '\n'.join(warningMessage))
            return

        # Was already updates in settings.selectFolder,
        # but the line could have been edited manually
        self.window.settings.params['dirs']['saveData'] = self.outputFolderLine.text()

        self.outputStatusText = ''

        # Load parameters file
        self.file.loadParams(self.loadParamsLine.text(), singleAnalysis=False)

        self.statusIcons = {'loading': '\U0001F504', 'success': '\u2705',
                            'warning': '\u26A0', 'error': '\u274C'}

        self.file.multipleDataFiles = [file for file in
                                       self.addDataLine.toPlainText().split('\n')
                                       if file != '']
        maxNameLength = max(len(os.path.basename(name))
                            for name in self.file.multipleDataFiles)

        numProcessed = 0
        hasWarning = False
        self.numProcessedLabel.setText(
            f'{numProcessed}/{len(self.file.multipleDataFiles)}')

        for file in self.file.multipleDataFiles:
            # Show current file name processing
            self.outputStatusText += os.path.basename(file).ljust(maxNameLength) + \
                f'\t{self.statusIcons["loading"]}'
            self.outputStatusLabel.setText(self.outputStatusText)

            # Scroll to the bottom. Set timer to let contents update
            QTimer.singleShot(0, lambda:
                self.outputStatusScrollArea.verticalScrollBar().setValue(
                    self.outputStatusScrollArea.verticalScrollBar().maximum()))
            self.window.app.processEvents()

            loadDataStatus = self.file.loadData(file, singleAnalysis=False)

            if loadDataStatus[0] in ['success', 'warning']:
                self.file.saveData(singleAnalysis=False)

            self.time.timeParams.update(self.window.settings.timeSettings)

            numProcessed += 1
            self.numProcessedLabel.setText(
                f'{numProcessed}/{len(self.file.multipleDataFiles)}')

            # Update status icon
            self.outputStatusText = self.outputStatusText[:-1] + \
                f'{self.statusIcons[loadDataStatus[0]]} {loadDataStatus[1]}\n'
            self.outputStatusLabel.setText(self.outputStatusText)

            if loadDataStatus[0] == 'warning':
                hasWarning = True

        if hasWarning:
            QMessageBox.warning(self.window, 'Incomplete time',
                'Some data files provide time that is shorter '
                'than processing parameters (see completion status).\n\n'
                'Statistics for those files were still saved, '
                'but their time or periods may differ from what you expected.')
