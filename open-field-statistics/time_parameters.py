import inspect

import numpy as np
from PyQt6.QtCore import QSignalBlocker, Qt, QVariantAnimation
from PyQt6.QtGui import QColor, QPalette
from PyQt6.QtWidgets import (
    QAbstractSpinBox,
    QDoubleSpinBox,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QToolTip,
)
from superqt import QRangeSlider


class TimeParameters:

    def __init__(self, analysis):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        self.analysis = analysis
        self.window = analysis.window

        # External time settings set manually be user in single analysis
        # or loaded from a parameters file.
        # In multiple analysis they are applied for all data files, where possible.
        # In single analysis they are applied as long as possible,
        # but the first incompatible data file deletes the conflicting parameter
        self.timeSettings = self.window.settings.timeSettings
        # Internal time parameters displayed in the GUI and used for data processing
        self.timeParams = {'startSelected': 0, 'endSelected': None, 'period': None}

        self.totalTime = 0

        self.setTimeWidgets()
        self.setTimeSignals()
        self.setTimeLayouts()

    def setTimeWidgets(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        self.periodLabel = QLabel('Time period every ')

        self.periodLine = DoubleSpinBox(alignment=Qt.AlignmentFlag.AlignRight)
        self.periodLine.setFixedWidth(60)
        self.periodLine.setDecimals(1)
        self.periodLine.setSuffix(' s')
        self.periodLine.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.periodLine.setCorrectionMode('max')
        self.periodLine.setKeyboardTracking(False)

        self.startSelectedLine = DoubleSpinBox(alignment=Qt.AlignmentFlag.AlignLeft)
        self.startSelectedLine.setFixedWidth(60)
        self.startSelectedLine.setDecimals(1)
        self.startSelectedLine.setSuffix(' s')
        self.startSelectedLine.setButtonSymbols(
            QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.startSelectedLine.setCorrectionMode('min')
        self.startSelectedLine.setKeyboardTracking(False)

        self.endSelectedLine = DoubleSpinBox(alignment=Qt.AlignmentFlag.AlignRight)
        self.endSelectedLine.setFixedWidth(60)
        self.endSelectedLine.setDecimals(1)
        self.endSelectedLine.setSuffix(' s')
        self.endSelectedLine.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.endSelectedLine.setCorrectionMode('max')
        self.endSelectedLine.setKeyboardTracking(False)

        self.timeRangeSlider = QRangeSlider(Qt.Orientation.Horizontal)

        self.selectedTimeLabel = QLabel()

        # Default LineEdit background will be needed for error warning
        self.defaultLineEditBackground = self.periodLine.palette().color(
                                         QPalette.ColorGroup.Active,
                                         QPalette.ColorRole.Base)

    def setTimeSignals(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        # Update period
        self.periodLine.editingFinished.connect(self.checkPeriod)

        # Update time range from text
        self.startSelectedLine.editingFinished.connect(self.checkStartSelected)
        self.endSelectedLine.editingFinished.connect(self.checkEndSelected)

        # Update time range from slider
        self.timeRangeSlider.valueChanged.connect(self.sliderUpdateSelectedTime)
        self.timeRangeSlider.sliderReleased.connect(self.updateSelectedTime)

    def setTimeLayouts(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        self.timeGroup = QGroupBox()
        self.timeLayout = QGridLayout(self.timeGroup)

        self.timeRangeLayout = QGridLayout()
        self.timeRangeLayout.addWidget(self.startSelectedLine, 0, 0,
                                       Qt.AlignmentFlag.AlignLeft)
        self.timeRangeLayout.addWidget(self.selectedTimeLabel, 0, 1,
                                       Qt.AlignmentFlag.AlignCenter)
        self.timeRangeLayout.addWidget(self.endSelectedLine, 0, 2,
                                       Qt.AlignmentFlag.AlignRight)
        self.timeRangeLayout.addWidget(self.timeRangeSlider, 1, 0, 1, 3,
                                       Qt.AlignmentFlag.AlignBottom)

        self.periodLayout = QHBoxLayout()
        self.periodLayout.addWidget(self.periodLabel,
                                    alignment=Qt.AlignmentFlag.AlignRight)
        self.periodLayout.addWidget(self.periodLine,
                                    alignment=Qt.AlignmentFlag.AlignRight)

        self.timeLayout.addLayout(self.periodLayout, 0, 0, 1, 2,
                                  (Qt.AlignmentFlag.AlignRight |
                                   Qt.AlignmentFlag.AlignBottom))
        self.timeLayout.addLayout(self.timeRangeLayout, 1, 0, 1, 2,
                                  Qt.AlignmentFlag.AlignBottom)

        self.timeGroup.setDisabled(True)

    def checkDataToTimeParams(self, singleAnalysis):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        ''' Check that the new loaded data fit existing time parameters '''

        # Set local time parameters to global time settings
        self.timeParams['startSelected'] = self.timeSettings['startSelected']
        self.timeParams['endSelected'] = self.timeSettings['endSelected']
        self.timeParams['period'] = self.timeSettings['period']

        if singleAnalysis:
            if self.timeSettings['startSelected'] >= self.totalTime:
                self.timeParams['startSelected'] = 0
                self.timeSettings['startSelected'] = 0

            if self.timeSettings['endSelected'] is None or \
                self.timeSettings['endSelected'] > self.totalTime:
                self.timeParams['endSelected'] = self.totalTime
                self.timeSettings['endSelected'] = None

            self.selectedTime = (self.timeParams['endSelected'] -
                                 self.timeParams['startSelected'])

            if self.timeSettings['period'] is None or \
                self.timeSettings['period'] > self.selectedTime:
                self.timeParams['period'] = self.selectedTime
                self.timeSettings['period'] = None

        else: # Multiple analysis
            if self.timeSettings['startSelected'] >= self.totalTime:
                return 'error', 'Total time is shorter than the selected start'

            warning = []
            if self.timeSettings['endSelected'] is None:
                self.timeParams['endSelected'] = self.totalTime
            elif self.timeSettings['endSelected'] > self.totalTime:
                self.timeParams['endSelected'] = self.totalTime
                warning.append('Total time is shorter than the selected end.')

            self.selectedTime = (self.timeParams['endSelected'] -
                                 self.timeParams['startSelected'])

            if self.timeSettings['period'] is None:
                self.timeParams['period'] = self.selectedTime
            elif self.timeSettings['period'] > self.selectedTime:
                self.timeParams['period'] = self.selectedTime
                warning.append('Period is longer than the selected time.')

            if warning:
                return 'warning', ' '.join(warning)

    def loadTimeWidgets(self, enableTime=True):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        ''' Update time widgets based on loaded raw data '''

        # Safety if some time parameters are None
        _timeParams = self.timeParams.copy()
        for k, v in _timeParams.items():
            if v is None:
                _timeParams[k] = 0

        self.startSelectedLine.setRange(0., self.totalTime)
        self.startSelectedLine.setValue(_timeParams['startSelected'])
        self.endSelectedLine.setRange(0., self.totalTime)
        self.endSelectedLine.setValue(_timeParams['endSelected'])
        self.periodLine.setRange(1., self.totalTime)
        self.periodLine.setValue(_timeParams['period'])
        self.selectedTime = round(_timeParams['endSelected']
                                  - _timeParams['startSelected'], 1)
        self.selectedTimeLabel.setText(f'Selected time: {self.selectedTime} seconds')

        sliderStep = 0.1   # Step of selected time range slider in seconds

        with QSignalBlocker(self.timeRangeSlider):
            self.timeRangeSlider.setRange(0, self.totalTime / sliderStep)
            self.timeRangeSlider.setValue(
                [_timeParams['startSelected'] / sliderStep,
                 _timeParams['endSelected'] / sliderStep])

        if enableTime:
            self.timeGroup.setEnabled(True)

    def deleteTime(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        self.timeParams.update(dict.fromkeys(self.timeParams, 0))

        self.startSelectedLine.setValue(self.timeParams['startSelected'])
        self.endSelectedLine.setValue(self.timeParams['endSelected'])
        self.periodLine.setValue(self.timeParams['period'])

        self.selectedTimeLabel.setText('')

        with QSignalBlocker(self.timeRangeSlider):
            self.timeRangeSlider.setValue([self.timeRangeSlider.minimum(),
                                            self.timeRangeSlider.maximum()])

        self.timeGroup.setDisabled(True)

    def checkPeriod(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        period = self.periodLine.value()

        errorMessage = ('Period should be in the range:\n'
                         f'1 s ≤ period < {self.selectedTime} s')

        if period > self.selectedTime:
                self.errorWarning(self.periodLine, errorMessage)
                period = self.selectedTime

        self.updatePeriod(period)

    def checkStartSelected(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        start = self.startSelectedLine.value()

        errorMessage = ('Start time should be in the range:\n'
                         f"0 s ≤ start time < {self.timeParams['endSelected']} s")

        # Selected start > Selected end, back to initial value
        if start >= self.timeParams['endSelected']:
            self.errorWarning(self.startSelectedLine, errorMessage)
            start = self.timeParams['startSelected']
            self.startSelectedLine.setValue(start)

        self.updateSelectedTime(start, self.timeParams['endSelected'])

    def checkEndSelected(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        end = self.endSelectedLine.value()

        errorMessage = ('End time should be in the range:\n'
                         f"{self.timeParams['startSelected']} s < end time ≤ "
                         f"{self.totalTime} s")

        # Selected end < Selected start, back to previous value
        if end <= self.timeParams['startSelected']:
            self.errorWarning(self.endSelectedLine, errorMessage)
            end = self.timeParams['endSelected']
            self.endSelectedLine.setValue(end)

        self.updateSelectedTime(self.timeParams['startSelected'], end)

    def errorWarning(self, widget, errorMessage=''):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        ''' Flash red in the field with an error '''

        def updateColor(w):
            # Calculate weighted average with changing weight ratio
            nextColor = np.average(colors, axis=0, weights=(w, 1-w))
            nextColor = QColor(*nextColor.astype(int).tolist())

            palette.setColor(QPalette.Active, QPalette.Base, nextColor)
            widget.setPalette(palette)

        palette = QPalette()

        # Start from red and average it to the default background over a second
        defaultColor = self.defaultLineEditBackground
        warningColor = QColor(Qt.red)
        colors = np.zeros((2, 4))
        colors[0] = defaultColor.getRgb()
        colors[1] = warningColor.getRgb()

        # Variant animation over ratio between default and warning colors
        self.animation = QVariantAnimation()
        self.animation.setDuration(1000)
        self.animation.setStartValue(0.)
        self.animation.setEndValue(1.)

        self.animation.valueChanged.connect(updateColor)
        self.animation.start()

        # Show a tooltip explaining the error
        QToolTip.showText(self.window.mapToGlobal(widget.pos()), errorMessage, widget)

    def sliderUpdateSelectedTime(self, value):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        ''' Update path while Selected time slider is being moved '''

        start, end = [x/10 for x in value]

        # Update values in text editors based on slider. Block their signals
        with QSignalBlocker(self.startSelectedLine):
            self.startSelectedLine.setValue(start)
        with QSignalBlocker(self.endSelectedLine):
            self.endSelectedLine.setValue(end)

        self.analysis.map.updateMapPath(start, end)
        # Do not update SelectedTime values here while slider is being moved

    def updateSelectedTime(self, start=None, end=None):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        if start is None or end is None:
            start, end = self.timeRangeSlider.sliderPosition()
            start /= 10
            end /= 10

        self.timeParams['startSelected'] = start
        self.timeParams['endSelected'] = end
        self.timeSettings['startSelected'] = start
        # Setting endSelected to total time is probably not a deliberate selection.
        # Do not use the same endSelected for the next data file
        if end != self.totalTime:
            self.timeSettings['endSelected'] = end
        else:
            self.timeSettings['endSelected'] = None

        # Update slider values based on text editors
        self.timeRangeSlider.setValue([start*10, end*10])

        oldSelectedTime = self.selectedTime
        self.selectedTime = round(end - start, 1)
        self.selectedTimeLabel.setText(f'Selected time: {self.selectedTime} seconds')

        period = self.timeParams['period']
        if (period == oldSelectedTime or period > self.selectedTime):
            period = self.selectedTime
        self.updatePeriod(period)

    def updatePeriod(self, period):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        '''
        Selected time is split to periods of user-defined length in seconds.
        Statistics for each period (and in each zone) is shown in the table.
        '''

        self.periodLine.setValue(period)
        self.timeParams['period'] = period
        if period == self.selectedTime:
            self.timeSettings['period'] = None
        else:
            self.timeSettings['period'] = period

        self.analysis.table.fillTable()

class DoubleSpinBox(QDoubleSpinBox):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def fixup(self, text):
        if self.correctionMode == 'min':
            self.setValue(self.minimum())
        elif self.correctionMode == 'max':
            self.setValue(self.maximum())

    def setCorrectionMode(self, correctionMode):
        self.correctionMode = correctionMode

    def wheelEvent(self, event):
        event.ignore()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Up or event.key() == Qt.Key.Key_Down:
            event.ignore()
        else:
            super().keyPressEvent(event)
