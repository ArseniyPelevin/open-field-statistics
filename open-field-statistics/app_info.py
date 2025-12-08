import inspect

from PyQt6.QtWidgets import QDialog, QLabel, QVBoxLayout


class Info(QDialog):
    def __init__(self, window):
        print(__name__, inspect.currentframe().f_code.co_name)

        super().__init__(window)

        self.window = window
        self.setWindowTitle('Info')

        information = '''
Description of this application.
Copyright (c) 2023 Arseniy Pelevin
'''

        self.layout = QVBoxLayout()
        message = QLabel(information)
        self.layout.addWidget(message)
        self.setLayout(self.layout)

        self.exec()
