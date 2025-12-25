import sys

from PySide2.QtWidgets import (QWidget, QVBoxLayout, QSplitter, QMainWindow, QLabel, QFrame,
                               QHBoxLayout, QGroupBox, QRadioButton, QLineEdit, QPushButton, QScrollArea, QCheckBox,
                               QSlider, QToolButton, QButtonGroup, QTableWidget, QHeaderView, QAbstractItemView,
                               QAbstractScrollArea, QTableWidgetItem, QComboBox, QListWidgetItem, QMenu, QMessageBox,
                               QInputDialog, QApplication)
from PySide2.QtCore import Qt, QSize, QSettings, QPoint
from PySide2.QtGui import QIcon


class UI(QMainWindow):
    def __init__(self):
        super(UI,self).__init__()
        self.initUI()

    def initUI(self):
        self.setCentralWidget(QWidget())
        self.setWindowTitle("Pose Library")

        self.iconViewFrame = QFrame()
        self.iconViewLayout = QVBoxLayout()
        self.centralWidget().setLayout(self.iconViewLayout)
        self.iconViewLayout.setContentsMargins(0,0,0,0)
        self.iconViewFrame.setParent(self.iconViewLayout)

        self.sortOptionsHLayout = QHBoxLayout()
        self.sortOptionsHLayout.setContentsMargins(0, 0, 0, 0)
        self.iconViewLayout.addLayout(self.sortOptionsHLayout)

        self.sortByLabel = QLabel('Sort by:')
        self.sortOptionsHLayout.addWidget(self.sortByLabel)

        SORTING_OPTIONS = {
            'Name (A-Z)': {'key': 'name', 'reverse': False},
            'Name (Z-A)': {'key': 'name', 'reverse': True},
            'Date Created (oldest first)': {'key': 'cDate', 'reverse': False},
            'Date Created (newest first)': {'key': 'cDate', 'reverse': True},
            'Date Modified (oldest first)': {'key': 'mDate', 'reverse': False},
            'Date Modified (newest first)': {'key': 'mDate', 'reverse': True}
        }

        self.sortOptionsComboBox = QComboBox()
        self.sortOptionsComboBox.addItems(SORTING_OPTIONS)
        self.sortOptionsHLayout.addWidget(self.sortOptionsComboBox)

        self.resize(400, 200)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    qt_app = UI()
    qt_app.show()
    sys.exit(app.exec_())