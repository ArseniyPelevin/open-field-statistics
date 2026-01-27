import inspect

from color_style import ColorStyle
from PyQt6.QtCore import QAbstractTableModel, Qt, QTimer
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import QAbstractItemView, QHeaderView, QTableView


class TableModel(QAbstractTableModel):

    def __init__(self, data, window):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        super().__init__()

        self._data = data
        self.window = window

    def data(self, index, role):

        numStatParam = len(self.window.settings.params['statParams'])

        if role == Qt.ItemDataRole.DisplayRole:
            value = self._data.iloc[index.row(), index.column()]
            return str(value)

        if role == Qt.ItemDataRole.BackgroundRole:
            color = (255, 255, 255)  # Default white
            zone = self._data.columns[index.column()]
            # Overlap of colored zone and gray even block
            if index.column() != 0 and (index.row() // numStatParam) % 2 == 1:
                color = ColorStyle.zoneColorsGray[zone]
            # Colored zone
            elif index.column() != 0:
                color = (*ColorStyle.zoneColors[zone], 80)
            # Gray even block
            elif (index.row() // numStatParam) % 2 == 1:
                color = (200, 200, 200, 120)
            return QColor(*color)

    def rowCount(self, index):
        return self._data.shape[0]

    def columnCount(self, index):
        return self._data.shape[1]

    def headerData(self, section, orientation, role):

        # Section is the index of the column/row.
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                zone = self._data.columns[section]
                # In table header display 'Zone n' instead of just 'n'
                if zone != 'Whole_field':
                    zone = f'Zone {zone}'
                return zone

            if orientation == Qt.Orientation.Vertical:
                # Makeshift for multi header
                return f'{self._data.index[section][0]}, {self._data.index[section][1]}'

    def updateData(self, data):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        self.beginResetModel()
        self._data = data
        self.endResetModel()


class TableView(QTableView):
    def __init__(self, analysis, app):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        super().__init__()

        self.analysis = analysis
        self.window = analysis.window
        self.app = app

        data = self.analysis.stat.dummy_data
        data = self.renameStatisticsHeaders(data)
        self.model = TableModel(data, self.window)
        self.setModel(self.model)

        self.setTable()

    def setTable(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        # Forbid user to touch anything in the table
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        self.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Fixed)

        # Set table headers
        self.verticalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents)

        self.setStyleSheet(ColorStyle.tableStyleSheet)

        # self.show()
        self.setFixedWidth(self.tableWidth())
        self.adjustSize()

    def tableWidth(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        self.app.processEvents()
        self.app.processEvents()
        tableWidth = self.verticalHeader().width() + \
                      self.horizontalHeader().length() + \
                      self.frameWidth() * 2
        if self.verticalScrollBar().isVisible():
            tableWidth += self.verticalScrollBar().width()

        return tableWidth

    # def tableHeight(self):
    #     print(__class__.__name__, inspect.currentframe().f_code.co_name)
    #     tableHeight = self.verticalHeader().length() + \
    #                   self.horizontalHeader().height() + \
    #                   self.frameWidth() * 2
    #     return tableHeight

    def renameStatisticsHeaders(self, data):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        start = self.analysis.time.timeParams['startSelected']
        end = self.analysis.time.timeParams['endSelected']
        selected_header_data = f'Selected_time ({start}-{end})'
        selected_header_table = f'Selected_time\n({start}-{end})'

        return (data
                .rename(index={'time': 'Time (s)',
                               'dist_total': 'Distance-total (cm)',
                               'dist_amb': 'Distance-ambulatory (cm)',
                               'velocity': 'Velocity (cm/s)',
                               'rearing_n': 'Rearings number',
                               'rearing_time': 'Rearings time (s)',
                               selected_header_data: selected_header_table
                               }
                        )
                )

    def fillTable(self, data=None):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        ''' Fill table with statistics '''

        if data is None:
            data = self.analysis.stat.get_data()
        data = self.renameStatisticsHeaders(data)
        self.model.updateData(data)

        # Up to 4 zone columns - adjust window to table size
        if self.analysis.map.numZones < 5:
            # Adjust table width to contents
            self.setFixedWidth(self.tableWidth())

            # Adjust window width to table
            self.app.processEvents()
            self.window.adjustSize()
            # Defer a second resize to allow layout hints to refresh
            QTimer.singleShot(0, self.window.adjustSize)
        # More than 4 zone columns - scroll close to the end of the table
        else:
            bar = self.horizontalScrollBar()
            header = self.horizontalHeader()
            half_col = header.sectionSize(0) // 2
            bar.setValue(bar.maximum() - half_col)
