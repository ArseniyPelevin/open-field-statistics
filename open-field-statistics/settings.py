import inspect
import json
import os

from PyQt6.QtCore import QSignalBlocker, QSize
from PyQt6.QtWidgets import (
    QCheckBox,
    QDoubleSpinBox,
    QFileDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QSpinBox,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

DEFAULT_FOLDER_TYPES = ('loadData', 'params', 'saveData', 'saveMap')
FIELD_PARAMETERS = ('numLasersX', 'numLasersY', 'boxSideX', 'boxSideY')
ALL_STAT_PARAMS = ('time', 'dist_total', 'dist_amb', 'velocity',
                   'rearing_n', 'rearing_time')
DEFAULT_SETTINGS = {
    # File parameters:
    'dirs': dict.fromkeys(DEFAULT_FOLDER_TYPES),

    # Field parameters:
    'numLasersX': 16,
    'numLasersY': 16,
    'boxSideX': 40.,      # Physical dimensions of the filed, cm
    'boxSideY': 40.,

    # Statistics parameters
    'statParams': list(ALL_STAT_PARAMS),

    # Analysis parameters
    'resamplingInterval': 0.3,
    'absenceFilter': 10.0,  # seconds
    'validityThreshold': 0.95,

    # Output parameters:
    'separator': ';',
    'decimal': ','
    }


class Settings:
    def __init__(self, window):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        self.window = window
        self.params = self.loadRecentSettings()
        self.timeSettings = {'startSelected': 0, 'endSelected': None, 'period': None}

        self.createSettingsWidget()

    def loadRecentSettings(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        if 'recent_settings.json' in os.listdir('temp'):
            path = os.path.join('temp', 'recent_settings.json')
            with open(path, newline='') as file:
                recentSettings = json.load(file)
        else:
            recentSettings = DEFAULT_SETTINGS.copy()

        return recentSettings

    def saveRecentSettings(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        path = os.path.join('temp', 'recent_settings.json')
        with open(path, 'w+', newline='') as file:
            json.dump(self.params, file, indent='\t')

    def createSettingsWidget(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        self.settingsWidget = QWidget()
        outerLayout = QHBoxLayout(self.settingsWidget)

        # Left selector: list of settings subsections
        selector = QListWidget()
        selector.setFixedWidth(200)

        # Right: stacked pages, one page per settings subsection
        pages = QStackedWidget()

        # Create pages using existing group-creation helpers
        page_files = QWidget()
        files_layout = QGridLayout(page_files)
        files_layout.addWidget(self.createFileGroup(), 0, 0)
        files_layout.setRowStretch(1, 1)

        page_field = QWidget()
        field_layout = QGridLayout(page_field)
        field_layout.addWidget(self.createFieldParametersGroup(), 0, 0)
        field_layout.setRowStretch(1, 1)
        field_layout.setColumnStretch(1, 1)

        page_analysis = QWidget()
        analysis_layout = QGridLayout(page_analysis)
        analysis_layout.addWidget(self.createAnalysisGroup(), 0, 0)
        analysis_layout.setRowStretch(1, 1)
        analysis_layout.setColumnStretch(1, 1)

        page_output = QWidget()
        output_layout = QGridLayout(page_output)
        output_layout.addWidget(self.createStatisticsGroup(), 0, 0)
        output_layout.addWidget(self.createOutputFormatGroup(), 1, 0)
        output_layout.setRowStretch(2, 1)
        output_layout.setColumnStretch(1, 1)

        pages.addWidget(page_files)
        pages.addWidget(page_field)
        pages.addWidget(page_analysis)
        pages.addWidget(page_output)

        # Populate selector with subsection captions
        for caption in ('Default folders',
                        'Field parameters',
                        'Analysis options',
                        'Output parameters'):
            item = QListWidgetItem(caption)
            item.setSizeHint(QSize(120, 25))
            selector.addItem(item)

        # Connect selector to stacked pages
        selector.currentRowChanged.connect(pages.setCurrentIndex)

        # Set initial page
        selector.setCurrentRow(0)
        pages.setCurrentIndex(0)

        # Assemble layouts: left selector + right pages
        outerLayout.addWidget(selector)
        outerLayout.addWidget(pages)

    def createFileGroup(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        fileGroup = QWidget()
        fileGroupLayout = QGridLayout(fileGroup)

        folders = DEFAULT_FOLDER_TYPES
        captions = [
            'Location of input raw data files:',
            'Location of saved parameters:',
            'Location of output statistics:',
            'Location of output map image:'
            ]
        self.folderItems = {}

        for i, folder in enumerate(folders):
            self.folderItems[folder] = {}

            # Set caption
            self.folderItems[folder]['caption'] = captions[i]

            # TODO
            if folder == 'saveMap':
                continue  # Not implemented

            # Create label
            self.folderItems[folder]['label'] = QLabel(
                self.folderItems[folder]['caption'])

            # Create LineEdit to write default folders path
            le = QLineEdit()
            if self.params['dirs'].get(folder):
                le.setText(self.params['dirs'][folder])
            self.folderItems[folder]['lineEdit'] = le

            # Create buttons to select default folders
            btn = QPushButton('...')
            btn.setFixedWidth(20)
            self.folderItems[folder]['button'] = btn

            # Set signals of LineEdit and button: update settings immediately
            le.editingFinished.connect(lambda folder_=folder, le_=le:
                self.params['dirs'].update({folder_: le_.text()}))
            btn.clicked.connect(lambda _checked=False, folder_=folder, le_=le:
                le_.setText(self.selectFolder(folder_)))

            # Add created widgets to fileGroupLayout
            lineNum = 2 * i
            fileGroupLayout.addWidget(self.folderItems[folder]['label'],
                                      lineNum, 0)
            fileGroupLayout.addWidget(self.folderItems[folder]['lineEdit'],
                                      lineNum + 1, 0)
            fileGroupLayout.addWidget(self.folderItems[folder]['button'],
                                      lineNum + 1, 1)

        return fileGroup

    def selectFolder(self, folder):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        # Check that the default folder is provided and exists
        if (self.params['dirs'][folder] and
            os.path.isdir(self.params['dirs'][folder])):
            directory = self.params['dirs'][folder]
        else:
            directory = None

        folderName = QFileDialog.getExistingDirectory(
            parent=self.window,
            caption=self.folderItems[folder]['caption'],
            directory=directory
        )
        if folderName:
            self.params['dirs'][folder] = folderName

        return self.params['dirs'][folder]

    def createFieldParametersGroup(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        fieldParametersGroup = QWidget()
        fieldParametersGroupLayout = QGridLayout(fieldParametersGroup)

        numLasersXLabel = QLabel('Number of beams by horizontal axis')
        numLasersX = QSpinBox()
        numLasersX.setRange(1, 999) #TODO Test 1
        numLasersX.setValue(self.params['numLasersX'])

        numLasersYLabel = QLabel('Number of beams by vertical axis')
        numLasersY = QSpinBox()
        numLasersY.setRange(1, 999)
        numLasersY.setValue(self.params['numLasersY'])

        boxSideXLabel = QLabel('Horizontal field size (cm)')
        boxSideX = QDoubleSpinBox()
        boxSideX.setRange(1., 999.)
        boxSideX.setDecimals(1)
        boxSideX.setSuffix(' cm')
        boxSideX.setValue(self.params['boxSideX'])

        boxSideYLabel = QLabel('Vertical field size (cm)')
        boxSideY = QDoubleSpinBox()
        boxSideY.setRange(1., 999.)
        boxSideY.setDecimals(1)
        boxSideY.setSuffix(' cm')
        boxSideY.setValue(self.params['boxSideY'])

        # Update field parameters on change
        numLasersX.valueChanged.connect(lambda val:
            self.updateFieldParameter('numLasersX', val))
        numLasersY.valueChanged.connect(lambda val:
            self.updateFieldParameter('numLasersY', val))
        boxSideX.valueChanged.connect(lambda val:
            self.updateFieldParameter('boxSideX', val))
        boxSideY.valueChanged.connect(lambda val:
            self.updateFieldParameter('boxSideY', val))

        fieldParametersGroupLayout.addWidget(numLasersXLabel, 0, 0)
        fieldParametersGroupLayout.addWidget(numLasersX, 0, 1)
        fieldParametersGroupLayout.addWidget(numLasersYLabel, 1, 0)
        fieldParametersGroupLayout.addWidget(numLasersY, 1, 1)
        fieldParametersGroupLayout.addWidget(boxSideXLabel, 2, 0)
        fieldParametersGroupLayout.addWidget(boxSideX, 2, 1)
        fieldParametersGroupLayout.addWidget(boxSideYLabel, 3, 0)
        fieldParametersGroupLayout.addWidget(boxSideY, 3, 1)

        return fieldParametersGroup

    def updateFieldParameter(self, parameter, value):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        # Apply field parameter and reload related objects
        self.params.update({parameter: value})

        # When field params changed, drop data, reload map and table
        self.window.analysis.file.hasDataFile = False
        self.window.analysis.file.deleteData()
        self.window.analysis.map.loadMap()
        self.window.analysis.table.fillTable()

    def createAnalysisGroup(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        analysisGroup = QWidget()
        analysisGroupLayout = QGridLayout(analysisGroup)

        resamplingIntervalLabel = QLabel('Resampling interval (s)')
        resamplingInterval = QDoubleSpinBox()
        resamplingInterval.setRange(0.1, 1.)
        resamplingInterval.setDecimals(2)
        resamplingInterval.setSingleStep(0.1)
        resamplingInterval.setSuffix(' s')
        resamplingInterval.setValue(self.params['resamplingInterval'])

        absenceFilterLabel = QLabel('Absence filter (s)')
        absenceFilter = QDoubleSpinBox()
        absenceFilter.setRange(0., 10.)
        absenceFilter.setDecimals(1)
        absenceFilter.setSingleStep(0.1)
        absenceFilter.setSuffix(' s')
        absenceFilter.setValue(self.params['absenceFilter'])
        absenceFilter.setDisabled(True)  # TEMP: disable until implemented

        valisityThresholdLabel = QLabel('Data validity threshold')
        valisityThreshold = QDoubleSpinBox()
        valisityThreshold.setRange(0., 1.)
        valisityThreshold.setDecimals(2)
        valisityThreshold.setSingleStep(0.01)
        valisityThreshold.setValue(self.params['validityThreshold'])
        valisityThreshold.setDisabled(True)  # TEMP: disable until implemented

        # Update analysis parameters on change
        resamplingInterval.valueChanged.connect(lambda val:
            self.params.update({'resamplingInterval': val}))
        absenceFilter.valueChanged.connect(lambda val:
            self.params.update({'absenceFilter': val}))
        valisityThreshold.valueChanged.connect(lambda val:
            self.params.update({'validityThreshold': val}))

        analysisGroupLayout.addWidget(resamplingIntervalLabel, 0, 0)
        analysisGroupLayout.addWidget(resamplingInterval, 0, 1)
        analysisGroupLayout.addWidget(absenceFilterLabel, 1, 0)
        analysisGroupLayout.addWidget(absenceFilter, 1, 1)
        analysisGroupLayout.addWidget(valisityThresholdLabel, 2, 0)
        analysisGroupLayout.addWidget(valisityThreshold, 2, 1)
        return analysisGroup

    def createStatisticsGroup(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        statisticsGroup = QGroupBox('Output statistics')
        statisticsGroupLayout = QVBoxLayout(statisticsGroup)

        stats = ALL_STAT_PARAMS
        statCaptions = [
            'Time',
            'Distance-total',
            'Distance-ambulatory',
            'Velocity',
            'Rearings number',
            'Rearings time'
            ]
        statCheckBoxes = {}

        for stat, caption in zip(stats, statCaptions, strict=False):
            cb = QCheckBox(caption)
            cb.setChecked(stat in self.params['statParams'])
            # Toggle stat: add/remove
            cb.toggled.connect(lambda checked, stat_=stat:
                self.toggleStat(checked, stat_))
            statisticsGroupLayout.addWidget(cb)
            statCheckBoxes[stat] = cb

        # TEMP: unscheck and inactivate 'Distance-ambulatory'
        with QSignalBlocker(statCheckBoxes['dist_amb']):
            statCheckBoxes['dist_amb'].setChecked(False)
        statCheckBoxes['dist_amb'].setDisabled(True)
        if 'dist_amb' in self.params['statParams']:
            self.params['statParams'].remove('dist_amb')

        # TEMP: unscheck and inactivate not validated
        # "Rearings number" and "Rearings time"
        with QSignalBlocker(statCheckBoxes['rearing_n']):
            statCheckBoxes['rearing_n'].setChecked(False)
        statCheckBoxes['rearing_n'].setDisabled(True)
        if 'rearing_n' in self.params['statParams']:
            self.params['statParams'].remove('rearing_n')

        with QSignalBlocker(statCheckBoxes['rearing_time']):
            statCheckBoxes['rearing_time'].setChecked(False)
        statCheckBoxes['rearing_time'].setDisabled(True)
        if 'rearing_time' in self.params['statParams']:
            self.params['statParams'].remove('rearing_time')
        return statisticsGroup

    def toggleStat(self, checked, stat):
        # Add if checked
        if checked and stat not in self.params['statParams']:
            self.params['statParams'].append(stat)
        # Remove if unchecked
        elif (not checked) and stat in self.params['statParams']:
            self.params['statParams'].remove(stat)
        # Keep ordering stable
        self.params['statParams'].sort(key=lambda i: ALL_STAT_PARAMS.index(i))
        self.window.analysis.table.fillTable()

    def createOutputFormatGroup(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        outputFormatGroup = QGroupBox('Output format')
        outputFormatGroupLayout = QGridLayout(outputFormatGroup)

        separatorLabel = QLabel('Output separator')
        separator = QLineEdit()
        separator.setMaxLength(1)
        separator.setFixedWidth(20)
        separator.setText(self.params.get('separator', ';'))

        decimalLabel = QLabel('Output decimal point')
        decimal = QLineEdit()
        decimal.setMaxLength(1)
        decimal.setFixedWidth(20)
        decimal.setText(self.params.get('decimal', ','))

        separator.textEdited.connect(lambda val:
            self.params.update({'separator': val}))
        decimal.textEdited.connect(lambda val:
            self.params.update({'decimal': val}))

        outputFormatGroupLayout.addWidget(separatorLabel, 0, 0)
        outputFormatGroupLayout.addWidget(separator, 0, 1)
        outputFormatGroupLayout.addWidget(decimalLabel, 1, 0)
        outputFormatGroupLayout.addWidget(decimal, 1, 1)

        return outputFormatGroup
