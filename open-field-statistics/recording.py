import inspect

from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout, QSpacerItem, QGroupBox,
    QLabel, QLineEdit, QComboBox, QTableWidget, QPushButton,
    QWidget, QSizePolicy
)
from PyQt6.QtCore import Qt, QRegularExpression
from PyQt6.QtGui import QRegularExpressionValidator


class Recording(QWidget):
    def __init__(self, window):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        super().__init__()

        self.window = window

        # Initial number of recorded experiments
        self.numExperiments = 0
        self.experiments = []

    def setRecordingWidget(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        if not hasattr(self, 'recordingLayout'):
            self.setRecordingLayout()

        self.window.generalLayout.setCurrentWidget(self)

    def setRecordingLayout(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        self.recordingLayout = QVBoxLayout(self)

        self.recordingSettingsWidget = QWidget()
        self.recordingSettingsLayout = QGridLayout()
        self.recordingSettingsWidget.setLayout(self.recordingSettingsLayout)

        self.saveFolderLabel = QLabel('Destination folder for recordings')
        self.saveFolderLine = QLineEdit()
        self.saveFolderButton = QPushButton('Select')
        self.saveFolderButton.setFixedWidth(60)

        self.animalIdTemplateLabel = QLabel("Animal ID template")
        self.animalIdTemplateLine = QLineEdit()
        self.animalIdTemplateLine.returnPressed.connect(self.applyIdTemplate)

        self.periodRegularExpression = QRegularExpression('\d\d:[0-5]\d:[0-5]\d')
        self.periodValidator = QRegularExpressionValidator(self.periodRegularExpression)

        self.timeRegularExpression = QRegularExpression('([01]\d|2[0-3]):[0-5]\d:[0-5]\d')
        self.timeValidator = QRegularExpressionValidator(self.timeRegularExpression)

        self.timeWidgetsWidth = 100
        self.startAllLabel = QLabel("Start all at")
        self.startAllLabel.setFixedWidth(self.timeWidgetsWidth)
        self.startAllLine = QLineEdit() # If filled - disable all individual starts
        self.startAllLine.setInputMask('99:99:99;0')
        self.startAllLine.setValidator(self.timeValidator)
        self.startAllLine.setFixedWidth(self.timeWidgetsWidth)
        self.startAllLine.returnPressed.connect(self.applyStartAll)

        self.endAllBox = QComboBox()
        self.endAllBox.setFixedWidth(self.timeWidgetsWidth)
        self.endAllBox.addItems(['End all after', 'End all at'])
        self.endAllLine = QLineEdit()
        self.endAllLine.setInputMask('99:99:99;0')
        self.endAllLine.setValidator(self.periodValidator)
        self.endAllLine.setFixedWidth(self.timeWidgetsWidth)

        self.recordingSettingsLayout.addWidget(self.saveFolderLabel, 0, 0, 1, 2)
        self.recordingSettingsLayout.addWidget(self.saveFolderLine, 1, 0, 1, 2)
        self.recordingSettingsLayout.addWidget(self.saveFolderButton, 1, 2)

        # Add the spacer item to the layout, spanning multiple columns and rows
        self.recordingSettingsLayout.addItem(QSpacerItem(80, 0), 2, 0, 2, 1)
        self.recordingSettingsLayout.addWidget(self.animalIdTemplateLabel, 2, 1)
        self.recordingSettingsLayout.addWidget(self.animalIdTemplateLine, 3, 1)
        self.recordingSettingsLayout.addWidget(self.startAllLabel, 2, 2)
        self.recordingSettingsLayout.addWidget(self.startAllLine, 3, 2)
        self.recordingSettingsLayout.addWidget(self.endAllBox, 2, 3)
        self.recordingSettingsLayout.addWidget(self.endAllLine, 3, 3)

        self.recordingLayout.addWidget(self.recordingSettingsWidget)

        self.recordingLayout.addSpacing(30)

        self.addExperimentButton = QPushButton('Add experiment')
        self.addExperimentButton.setFixedWidth(100)
        self.addExperimentButton.clicked.connect(self.addExperiment)
        self.recordingLayout.addWidget(self.addExperimentButton,
                                       Qt.AlignmentFlag.AlignLeft)

        # Add first experiment group
        self.addExperiment()

        self.recordingLayout.addStretch()

    def addExperiment(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        newExperiment = Experiment(self)
        self.numExperiments += 1
        self.experiments.append(newExperiment)
        self.recordingLayout.insertWidget(3, newExperiment.experimentGroup)

    def applyIdTemplate(self):
        for experiment in self.experiments:
            experiment.animalIdLine.setText(self.animalIdTemplateLine.text())

    def applyStartAll(self):
        for experiment in self.experiments:
            experiment.startLine.setText(self.startAllLine.text())
            # experiment?? #!!!


class Experiment():
    def __init__(self, recording):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        self.recording = recording

        self.createNewExperimentGroup()

    def createNewExperimentGroup(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        self.experimentGroup = QGroupBox()
        self.groupLayout = QGridLayout(self.experimentGroup)

        self.comLabel = QLabel('COM port')
        self.comComboBox = QComboBox()
        self.comComboBox.setFixedWidth(80)
        self.animalIdLabel = QLabel('Animal ID')
        self.animalIdLine = QLineEdit() #self.recording.animalIdTemplate)

        self.startLabel = QLabel("Start at:")
        self.startLabel.setFixedWidth(self.recording.timeWidgetsWidth)
        self.startLine = QLineEdit()
        self.startLine.setInputMask('99:99:99;0')
        self.startLine.setValidator(self.recording.timeValidator)
        self.startLine.setFixedWidth(self.recording.timeWidgetsWidth)

        self.endBox = QComboBox()
        self.endBox.addItems(['End after', 'End at'])
        self.endBox.setFixedWidth(self.recording.timeWidgetsWidth)
        self.endLine = QLineEdit()
        self.endLine.setInputMask('99:99:99;0')
        self.endLine.setValidator(self.recording.periodValidator)
        self.endLine.setFixedWidth(self.recording.timeWidgetsWidth)

        self.groupLayout.addWidget(self.comLabel, 0, 0)
        self.groupLayout.addWidget(self.comComboBox, 1, 0)
        self.groupLayout.addWidget(self.animalIdLabel, 0, 1)
        self.groupLayout.addWidget(self.animalIdLine, 1, 1)
        self.groupLayout.addWidget(self.startLabel, 0, 2)
        self.groupLayout.addWidget(self.startLine, 1, 2)
        self.groupLayout.addWidget(self.endBox, 0, 3)
        self.groupLayout.addWidget(self.endLine, 1, 3)
