import os
import copy
import json
import inspect
import pandas as pd
import numpy as np

from PyQt6.QtWidgets import (QFileDialog, QMessageBox, QMenu, QWidget,
                             QLabel, QPushButton)
from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QFontMetrics, QAction


def load_source_data(file):
    """ Load raw data from a CSV file into a DataFrame """
    df = pd.read_csv(
        file,
        sep=None,   # Uses 'csv.Sniffer' for decimal separator,
        # needs python engine
        engine='python',
        # engine='c',  # Needs specified decimal separator
        # parse_dates=[0], date_format='%H:%M:%S.%f',
        names=['time', 'x1', 'x2', 'y1', 'y2', 'z'], header=0,
        index_col=0
        )
    # In case some rows have differring time format, infer format individually.
    # It will take 10 times more time, but won't cause an error
    try:
        df.index = pd.to_datetime(df.index, format='%H:%M:%S.%f')
    except ValueError:
        df.index = pd.to_datetime(df.index, format='mixed')

    return df


class File:
    def __init__(self, analysis):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        self.analysis = analysis
        self.window = analysis.window

        self.params = self.window.settings.params

        self.hasDataFile = False

        self.dataFilters = '''CSV (comma delimited) (*.csv)'''#;;
                              # Text (tab delimited) (*.txt);;
                              # Excel Workbook (*.xlsx)'''  #TODO

        self.setButtons()
        self.setFileMenu()

    def setButtons(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        self.fileButton = QPushButton('File')
        # self.fileButton.setFixedWidth(60)
        self.fileMmenu = QMenu(self.fileButton)

        self.fileNameLabel = QLabel()

        # This separate Save statistics button doubles
        # the Save statistics action from the file menu
        self.saveDataButton = QPushButton('Save statistics')
        # # self.saveDataButton.setFixedWidth(80)
        self.saveDataButton.setDisabled(True)

        self.fileButton.clicked.connect(self.fileMenuEvent)
        self.saveDataButton.clicked.connect(self.saveData)

    def setFileMenu(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        files = ['loadData', 'loadParams', 'saveData', 'saveParams', 'saveMap']
        items = ['caption', 'action', 'slot']
        self.fileItems = pd.DataFrame(index=files, columns=items)
        self.fileItems.loc[:, ['caption', 'slot']] = [
            ['Load raw data', self.loadData],
            ['Load parameters', self.loadParams],
            ['Save statistics', self.saveData],
            ['Save parameters', self.saveParams],
            ['Save map as image', self.saveMap]
            ]

        for file in files:
            # Create QAction objects
            self.fileItems.loc[file, 'action'] = QAction(
                self.fileItems.loc[file, 'caption'])

            # Set signals
            self.fileItems.loc[file, 'action'].triggered.connect(
                lambda _checked, file_=file: self.fileItems.loc[file_, 'slot']())

            # Add actions to fileMenu
            self.fileMmenu.addAction(self.fileItems.loc[file, 'action'])

        self.fileMmenu.insertSeparator(self.fileItems.loc['saveData', 'action'])

        # Do not allow to save output data before raw data were loaded
        self.fileItems.loc['saveData', 'action'].setDisabled(True)
        self.fileItems.loc['saveMap', 'action'].setDisabled(True)

    def fileMenuEvent(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        self.fileMmenu.exec(
            self.fileButton.mapToGlobal(QPoint(0, self.fileButton.height())))

    def selectSingleDataFile(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        # Check that the default folder exists
        if os.path.isdir(self.params['dirs']['loadData']):
            directory = self.params['dirs']['loadData']
        else:
            directory = None

        loadDataFile, _filter = QFileDialog.getOpenFileName(
            parent=self.window,
            caption=self.fileItems.loc['loadData', 'caption'],
            directory=directory,
            filter=self.dataFilters
            )
        # FileDialog was exited with cancel
        if not loadDataFile:
            return

        # Update default folder
        self.params['dirs']['loadData'] = os.path.dirname(loadDataFile)

        return loadDataFile

    def selectMultipleDataFiles(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        if not hasattr(self, 'multipleDataFiles'):
            self.multipleDataFiles = []

        # Check that the default folder exists
        if os.path.isdir(self.params['dirs']['loadData']):
            directory = self.params['dirs']['loadData']
        else:
            directory = None

        newMultipleDataFiles, _filter = QFileDialog.getOpenFileNames(
            parent=self.window,
            caption='Select raw data files',
            directory=directory,
            filter=self.dataFilters
            )
        # FileDialog was exited with cancel
        if not newMultipleDataFiles:
            return

        #TIP Do not update self.multipleDataFiles here.
        # The list in analysis.addDataLine could have been edited manually.
        # This list will be parsed from the text of analysis.addDataLine
        self.analysis.addDataLine.appendPlainText('\n'.join(newMultipleDataFiles))

        # Update default folder
        self.params['dirs']['loadData'] = os.path.dirname(newMultipleDataFiles[0])

    def loadData(self, loadDataFile=None, singleAnalysis=True):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        ''' Load raw data file, get statistics, update map and table '''

        # Open FileDialog if it is original 'Load raw data' call.
        # Do not open FileDialog for reloading the same data file for new params
        if not loadDataFile:
            loadDataFile = self.selectSingleDataFile()
            # FileDialog was exited with cancel
            if not loadDataFile:
                return

        if not os.path.isfile(loadDataFile):
            return 'error', 'Data file not found.'

        self.hasDataFile = True

        # Load raw data
        raw_df = load_source_data(loadDataFile)

        # Check if data correspond to field settings
        maxX, maxY = self.analysis.stat.check_data_to_field(raw_df)
        # Show warning message and abort if not
        if maxX or maxY:
            self.incorrectData(loadDataFile, maxX, maxY)
            self.hasDataFile = False
            return 'error', 'Data do not fit field parameters'

        # Reuse file name later to suggest name for output statistics file,
        # and to reload this data if they fit a new params file
        self.loadDataFile = loadDataFile

        self.analysis.stat.process_raw_data(raw_df)

        loadDataStatus = self.analysis.time.checkDataToTimeParams(singleAnalysis)

        # Get statistics
        self.analysis.stat.get_data()

        if singleAnalysis:
            # Update path on map
            self.analysis.map.updateMapPath(
                self.analysis.time.timeParams['startSelected'],
                self.analysis.time.timeParams['endSelected'])

            # Load time widgets
            self.analysis.time.loadTimeWidgets()

            # Fill the table
            self.analysis.table.fillTable()

            # After raw data were loaded, allow saving output data
            self.fileItems.loc['saveData', 'action'].setEnabled(True)
            # self.fileItems.loc['saveMap', 'action'].setEnabled(True) #TODO
            self.saveDataButton.setEnabled(True)

            self.updateDataFileNameLabel(loadDataFile)

        if not loadDataStatus:
            loadDataStatus = 'success', ''

        return loadDataStatus

    def incorrectData(self, file, maxX, maxY):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        file = os.path.basename(file)
        warningMessage = (f'Raw data in the file {file}\ndo not correspond to the '
                          + 'field parameters specified:\n\n')
        if maxX:
            warningMessage += (
                'Number of beams by the horizontal (X) axis'
                + f' is set to {self.params["numLasersX"]},\n'
                + f'but the loaded raw data contain X values up to {maxX}.\n\n')
        if maxY:
            warningMessage += (
                'Number of beams by the vertical (Y) axis'
                + f' is set to {self.params["numLasersY"]},\n'
                + f'but the loaded raw data contain Y values up to {maxY}.\n\n')
        warningMessage += 'Change beam parameters or load another raw data file.'

        QMessageBox.critical(self.window, 'Incorrect raw data', warningMessage)

    def updateDataFileNameLabel(self, loadDataFile):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        metrix = QFontMetrics(self.fileNameLabel.font())
        width = self.fileNameLabel.width() - 2;
        clippedDataFileName = metrix.elidedText(loadDataFile,
                                                Qt.TextElideMode.ElideMiddle, width)
        self.fileNameLabel.setText(clippedDataFileName)

    def deleteData(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        ''' If numLasers parameter was changed - reset zoneCoord '''

        self.updateDataFileNameLabel('')

        self.analysis.map.clearZoneCoord()
        self.analysis.map.deleteMapButtons()
        self.analysis.time.deleteTime()
        self.analysis.table.fillTable()

    def selectParamsFile(self, mode):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        # Check that the default folder exists
        if os.path.isdir(self.params['dirs']['params']):
            directory = self.params['dirs']['params']
        else:
            directory = None

        if mode == 'load':
            paramsFile, _filter = QFileDialog.getOpenFileName(
                parent=self.window,
                caption=self.fileItems.loc['loadParams', 'caption'],
                directory=directory,
                filter='JSON (*.json)'
                )
        elif mode == 'save':
            paramsFile, _filter = QFileDialog.getSaveFileName(
                parent=self.window,
                caption=self.fileItems.loc['saveParams', 'caption'],
                directory=directory,
                filter='JSON (*.json)'
                )
        # FileDialog was exited with cancel
        if not paramsFile:
            return self.params['dirs']['params']

        self.params['dirs']['params'] = os.path.dirname(paramsFile)

        return paramsFile

    def loadParams(self, loadParamsFile=None, singleAnalysis=True):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        # Params file was not provided in function call.
        # The call is from a button to select a file,
        # not from a lineEdit with a ready file name
        if not loadParamsFile:
            loadParamsFile = self.selectParamsFile('load')
            # FileDialog was exited with cancel
            if not loadParamsFile:
                return

        # Update default folder
        self.params['dirs']['params'] = os.path.dirname(loadParamsFile)

        with open(loadParamsFile, 'r', newline='') as file:
            params = json.load(file)

        # Save old field params to check if they have changed
        oldSettings = self.window.settings.params

        # Update settings
        self.window.settings.params.update(params['settings'])

        # Check if map and old data (if any) can be used with new parameters.
        #TIP If new field params differ from old field params - DISCARD DATA
        for param in ['numLasersX', 'numLasersY', 'boxSideX', 'boxSideY']:
            if params['settings'][param] != oldSettings[param]:
                self.analysis.map.clearZoneCoord()
                if singleAnalysis:
                    self.deleteData()
                    self.hasDataFile = False
                break

        # Update zoneCoord
        self.analysis.map.zoneCoord[:, :] = params['zoneCoord']

        # Update external time settings
        self.window.settings.timeSettings.update(params['timeParams'])
        # Update internal time parameters used for data processing.
        # Any time-incompatible data in both single and multiple analysis
        # will modify it to fit its total time
        self.analysis.time.timeParams.update(params['timeParams'])

        if singleAnalysis:
            # Delete data in any case, bring field and time params to defaults
            # according to the new settings
            # self.deleteData() #???

            # Implement zone map from new parameters
            self.analysis.map.loadMap()

            # Update time parameters and load back existing data (if appropriate)
            if self.hasDataFile:
                self.loadData(self.loadDataFile)
                return  # loadTimeWidgets and fillTable will be called
                        # from loadData() in this case

            # Set time widgets with time parameters without enabling editing
            self.analysis.time.loadTimeWidgets(enableTime=False)
            # Fill table with empty dataframe
            self.analysis.table.fillTable()

    def selectSaveFolder(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        #??? This function is suspiciously similar to settings.settingsDialog.selectFolder.
        # Should settings be rewritten to become a widget of stacked layout
        # rather than a dialog, that function can probably be used

        # Check that the default folder exists
        if os.path.isdir(self.params['dirs']['saveData']):
            directory = self.params['dirs']['saveData']
        else:
            directory = None

        saveFolder = QFileDialog.getExistingDirectory(
            parent=self.window,
            caption='Location of output statistics:',
            directory=directory,
            options=QFileDialog.ShowDirsOnly
            )
        # FileDialog was exited with cancel
        if not saveFolder:
            return self.params['dirs']['saveData']

        self.params['dirs']['saveData'] = saveFolder

        return saveFolder

    def saveData(self, _checked = False, singleAnalysis=True):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        # Take loadDataFile's name and drop file extension
        loadDataFileName = os.path.splitext(
                                    os.path.basename(self.loadDataFile))[0]

        # Check that the default folder exists
        if os.path.isdir(self.params['dirs']['saveData']):
            directory = self.params['dirs']['saveData']
        else:
            directory = ''

        path = os.path.join(directory, f'{loadDataFileName}_statistics')

        if singleAnalysis:
            saveDataFile, _filter = QFileDialog.getSaveFileName(
                parent=self.window,
                caption=self.fileItems.loc['saveData', 'caption'],
                directory=path,
                filter=self.dataFilters
                )
            # FileDialog was exited with cancel
            if not saveDataFile:
                return

            self.params['dirs']['saveData'] = os.path.dirname(saveDataFile)

        else:
            saveDataFile = path + '.csv'

        with open(saveDataFile, 'w+', newline='') as file:
            self.analysis.stat.data.to_csv(file,
                                         sep=self.params['separator'],
                                         decimal=self.params['decimal'])


    def saveParams(self, saveParamsFile=None):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        # File was not provided by sender
        # (as it is if called from Settings.saveRecentSettings)
        if not saveParamsFile:
            saveParamsFile = self.selectParamsFile('save')
            # FileDialog was exited with cancel
            if not saveParamsFile:
                return

        # Update default folder
        self.params['dirs']['params'] = os.path.dirname(saveParamsFile)

        params = {}
        # Save all settings EXCEPT default folders.
        # Default folders will automatically be saved to recent settings file,
        # but not as manually saved parameters
        params['settings'] = copy.deepcopy(
            {k: v for k, v in self.params.items() if k != 'dirs'})
        params['zoneCoord'] = self.analysis.map.zoneCoord.tolist()
        params['timeParams'] = self.analysis.time.timeParams.copy()

        with open(saveParamsFile, 'w+', newline='') as file:
            json.dump(params, file, indent='\t')

    def saveMap(self):
        pass  #TODO
