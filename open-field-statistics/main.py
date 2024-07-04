import sys
import inspect

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QStyleFactory,
    QVBoxLayout, QHBoxLayout, QGridLayout, QStackedLayout, QSpacerItem,
    QWidget, QLabel, QStackedWidget
)
from PyQt6.QtGui import QIcon, QAction

from recording import Recording
from analysis import Analysis
from app_info import Info
from settings import Settings


class MainWindow(QMainWindow):
    def __init__(self, app):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        super().__init__()

        self.app = app  #???

        self.setWindowTitle('Open Field Statistics')
        self.setWindowIcon(QIcon('logo.ico'))

        # screen = app.primaryScreen().size()
        # self.setMaximumSize(screen)
        self.setGeometry(100, 100, 100, 100)

        # self.setVariables()

        self.settings = Settings(self)

        self.analysis = Analysis(self)
        self.recording = Recording(self)
        # self.info = Info(self)

        self.setMenu()
        self.setLayouts()

    # def setVariables(self):
        # self.mapSide = min(self.height(), self.width()/2) * 2/3

    def setMenu(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        menu = self.menuBar()

        recordingAction = QAction('Recording', self)
        recordingAction.triggered.connect(
            lambda _checked, widget=self.recording:
                self.generalLayout.setCurrentWidget(widget))
        menu.addAction(recordingAction)

        self.analysis.setAnalysisMenu(menu)

        settingsAction = QAction('Settings', self)
        settingsAction.triggered.connect(self.settings.openSettingsDialog)
        menu.addAction(settingsAction)

        infoAction = QAction('Info', self)
        infoAction.triggered.connect(lambda: Info(self))
        menu.addAction(infoAction)

    def setLayouts(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        self.generalLayout = QStackedWidget(self)

        self.generalLayout.addWidget(self.recording)
        self.generalLayout.addWidget(self.analysis.singleAnalysisWidget)
        self.generalLayout.addWidget(self.analysis.multipleAnalysisWidget)
        # self.generalLayout.addWidget(self.info)

        self.setCentralWidget(self.generalLayout)

    def closeEvent(self, event):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        self.settings.saveRecentSettings()

    # def resizeEvent(self, e):
    #     # try:
    #         availableHeight = self.height() \
    #             - sum([self.controlLayout.rowMinimumHeight(row)
    #                     for row in [0, 1, 4, 5]])
    #         print(self.controlLayout.rowMinimumHeight(5))
    #         availableWidth = 600 #self.width() - (self.tableWidth()
    #                               # + self.controlLayout.columnMinimumWidth(0))
    #         self.mapSide = (s := min(availableHeight, availableWidth)) \
    #                         - (s % self.numLasers)
    #         self.drawMap()
    #     except AttributeError:
    #         raise


if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyle(QStyleFactory.create('Fusion'))
    window = MainWindow(app)
    window.show()
    sys.exit(app.exec())
