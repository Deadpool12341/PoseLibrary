import os
import importlib
from collections import defaultdict
import sys
import maya.cmds as mc
from maya import OpenMayaUI as omui
from shiboken2 import wrapInstance

from PySide2.QtWidgets import (QWidget, QVBoxLayout, QSplitter, QMainWindow, QLabel, QFrame,
                               QHBoxLayout, QGroupBox, QRadioButton, QLineEdit, QPushButton, QScrollArea, QCheckBox,
                               QSlider, QToolButton, QButtonGroup, QTableWidget, QHeaderView, QAbstractItemView,
                               QAbstractScrollArea, QTableWidgetItem, QComboBox, QListWidgetItem, QMenu, QMessageBox,
                               QInputDialog,QApplication)
from PySide2.QtCore import Qt, QSize, QSettings, QPoint
from PySide2.QtGui import QIcon
from . import utils
from . import widgets
from . import config
from . import lib


importlib.reload(utils)
importlib.reload(widgets)
importlib.reload(lib)
importlib.reload(config)


def getMayaMainWindow():
    mayaMainWindowPtr = omui.MQtUtil.mainWindow()
    return wrapInstance(int(mayaMainWindowPtr), QMainWindow)


class PoseLibraryUI(QMainWindow):
    def __init__(self):
        super(PoseLibraryUI, self).__init__(parent=getMayaMainWindow())
        self.initSize()
        self.initData()
        self.initUI()
        self.initUIFunctions()
        self.readSettings()

    def initData(self):
        self.nameCompany = "Williams Wang"
        self.nameProduct = "Pose Library"
        settingsPath = os.path.join(config.DOCUMENT_DIR, self.nameProduct, "settings.ini")
        self.generalSettings = QSettings(self.nameCompany, self.nameProduct)
        self.userSettings = QSettings(settingsPath, QSettings.IniFormat)
        self.charDict = utils.folder_structure_to_dictionary()
        # favourite poses per character
        self.favouritePosesDict = defaultdict(list)
        # poses Data per character
        self.masterPosesDataDict = {}
        # pose data used for blending
        # from src pose data
        self.srcPoseData = {}
        # blend to dst pose data
        self.dstPoseData = {}

    def initSize(self):
        self.poseIconSize = QSize(256, 256)
        self.charSelectionWidgetWidth = 150
        self.manipulatePoseSetWidgetWidth = 300

    def initUI(self):
        """
        Create the widgets for the UI
        """

        self.setCentralWidget(QWidget())
        self.setWindowTitle("Pose Library")

        self.mainLayout = QHBoxLayout()
        self.centralWidget().setLayout(self.mainLayout)
        self.mainSplitter = QSplitter()

        self.mainLayout.addWidget(self.mainSplitter)

        self.mainSplitter.setOrientation(Qt.Horizontal)

        # Character Selection Widget
        self.charSelectionWidget = QWidget(self.mainSplitter)
        self.charSelectionWidget.setMinimumWidth(self.charSelectionWidgetWidth)
        # self.mainSplitter.addWidget(self.charSelectionWidget)
        self.mainSplitter.setCollapsible(0, True)
        self.charSelectionVLayout = QVBoxLayout()
        self.charSelectionWidget.setLayout(self.charSelectionVLayout)
        self.charSelectionVLayout.setContentsMargins(0, 0, 0, 0)

        self.charLabel = QLabel('Characters')
        self.charLabel.setFrameStyle(QFrame.Shape.StyledPanel)
        self.charSelectionVLayout.addWidget(self.charLabel)
        self.charTreeWidget = widgets.SearchableTreeWidget(data=self.charDict)
        self.charSelectionVLayout.addWidget(self.charTreeWidget)

        # Saved Pose Data Widget
        self.savedPoseDataWidget = QWidget(self.mainSplitter)
        self.savedPoseDataVLayout = QVBoxLayout()
        self.savedPoseDataWidget.setLayout(self.savedPoseDataVLayout)
        self.savedPoseDataVLayout.setContentsMargins(0, 0, 0, 0)
        self.savedPoseDataVLayout.setAlignment(Qt.AlignTop)
        self.poseLabel = QLabel('Saved Pose Data')
        self.poseLabel.setFrameStyle(QFrame.Shape.StyledPanel)
        self.savedPoseDataVLayout.addWidget(self.poseLabel)

        # Filter View Layout
        self.filterViewOptionsHLayout = QHBoxLayout()
        self.filterViewOptionsHLayout.setContentsMargins(0, 0, 0, 0)
        self.savedPoseDataVLayout.addLayout(self.filterViewOptionsHLayout)

        # Filter Options Group
        self.filtersGroupBox = QGroupBox()
        self.filtersGroupBox.setTitle('Filter By:')
        self.filterOptionsHLayout = QHBoxLayout()
        self.filterOptionsHLayout.setContentsMargins(0, 0, 0, 0)
        self.filterOptionsHLayout.setAlignment(Qt.AlignLeft)
        self.filterOptionsHLayout.setSpacing(5)
        self.filtersGroupBox.setLayout(self.filterOptionsHLayout)

        def createToolButton(iconPath="", text=""):
            toolButton = QToolButton()
            icon = QIcon(iconPath)
            toolButton.setIcon(icon)
            toolButton.setAutoRaise(True)
            toolButton.setCheckable(True)
            toolButton.setFixedWidth(80)
            toolButton.setIconSize(QSize(40, 40))
            toolButton.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
            toolButton.setText(text)
            return toolButton

        self.favouritesToolButton = createToolButton(os.path.join(config.ICON_DIR, "like_filled.png"), "Favourites")

        self.bodyPoseToolButton = createToolButton(os.path.join(config.ICON_DIR, "bodyPose.png"), "Body")

        self.handPoseToolButton = createToolButton(os.path.join(config.ICON_DIR, "handPose.png"), "Hand")

        self.facePoseToolButton = createToolButton(os.path.join(config.ICON_DIR, "faceExpression.png"), "Face")

        self.filterOptionsHLayout.addWidget(self.favouritesToolButton)
        self.filterOptionsHLayout.addWidget(self.bodyPoseToolButton)
        self.filterOptionsHLayout.addWidget(self.handPoseToolButton)
        self.filterOptionsHLayout.addWidget(self.facePoseToolButton)

        self.filterViewOptionsHLayout.addWidget(self.filtersGroupBox)

        # View Mode Group
        self.viewModeGroupBox = QGroupBox('View Mode')
        self.filterViewOptionsHLayout.addWidget(self.viewModeGroupBox)
        self.viewModeHLayout = QHBoxLayout()
        self.viewModeHLayout.setAlignment(Qt.AlignLeft)
        self.viewModeHLayout.setContentsMargins(0, 0, 0, 0)
        self.viewModeGroupBox.setLayout(self.viewModeHLayout)
        self.viewModeButtonGroup = QButtonGroup()
        self.listViewToolButton = createToolButton(os.path.join(config.ICON_DIR, "listView.png"), "List View")
        self.iconViewToolButton = createToolButton(os.path.join(config.ICON_DIR, "iconView.png"), "Icon View")
        # make two buttons exlusive to each other
        self.viewModeButtonGroup.addButton(self.listViewToolButton)
        self.viewModeButtonGroup.addButton(self.iconViewToolButton)
        self.listViewToolButton.setChecked(True)

        self.viewModeHLayout.addWidget(self.listViewToolButton)
        self.viewModeHLayout.addWidget(self.iconViewToolButton)

        # List View Tab
        self.listViewFrame = QFrame()
        self.listViewHLayout = QHBoxLayout()
        self.listViewHLayout.setContentsMargins(0, 0, 0, 0)
        self.listViewFrame.setLayout(self.listViewHLayout)

        self.poseListTableWidget = QTableWidget()
        self.poseListTableWidget.setColumnCount(5)
        poseListTableHeaders = ['Name', 'Type', 'Object Count', 'Date Modified', 'Size']
        self.poseListTableWidget.setHorizontalHeaderLabels(poseListTableHeaders)
        self.poseListTableWidget.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        # self.poseListTableWidget.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.poseListTableWidget.horizontalHeader().setStretchLastSection(True)
        # self.poseListTableWidget.horizontalHeader().setCascadingSectionResizes(True)
        # self.poseListTableWidget.horizontalHeader().setMinimumSectionSize(300)
        self.poseListTableWidget.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.poseListTableWidget.setSizeAdjustPolicy(QAbstractScrollArea.AdjustToContents)
        self.poseListTableWidget.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.poseListTableWidget.setSelectionMode(QAbstractItemView.SingleSelection)
        self.poseListTableWidget.setSortingEnabled(True)
        self.listViewHLayout.addWidget(self.poseListTableWidget)

        # Icon View Tab
        self.iconViewFrame = QFrame()
        self.iconViewLayout = QVBoxLayout()
        self.iconViewLayout.setContentsMargins(0, 0, 0, 0)
        self.iconViewFrame.setLayout(self.iconViewLayout)

        self.sortOptionsHLayout = QHBoxLayout()
        self.sortOptionsHLayout.setContentsMargins(0, 0, 0, 0)
        self.iconViewLayout.addLayout(self.sortOptionsHLayout)

        self.sortByLabel = QLabel('Sort by:')
        self.sortOptionsHLayout.addWidget(self.sortByLabel)

        self.sortOptionsComboBox = QComboBox()
        self.sortOptionsComboBox.addItems(config.SORTING_OPTIONS)
        self.sortOptionsHLayout.addWidget(self.sortOptionsComboBox)

        # Set Icon list Widget
        self.poseIconsListWidget = widgets.IconViewListWidget()
        self.poseIconsListWidget.setContextMenuPolicy(Qt.CustomContextMenu)
        self.iconViewLayout.addWidget(self.poseIconsListWidget)
        self.savedPoseDataVLayout.addWidget(self.iconViewFrame)

        # set the layout to list view by default
        self.iconViewFrame.hide()

        self.savedPoseDataVLayout.addWidget(self.listViewFrame)

        # Pose Management Widget
        self.manipulatePoseSetOptionsWidget = QWidget(self.mainSplitter)
        self.manipulatePoseSetOptionsWidget.setMinimumWidth(self.manipulatePoseSetWidgetWidth)
        self.manipulateDataInnerVerticalLayout = QVBoxLayout(self.manipulatePoseSetOptionsWidget)
        self.manipulateDataInnerVerticalLayout.setContentsMargins(0, 0, 0, 0)
        self.dataToManipulateLabel = QLabel("Pose Management")
        self.dataToManipulateLabel.setFrameStyle(QFrame.Shape.StyledPanel)
        self.manipulateDataInnerVerticalLayout.addWidget(self.dataToManipulateLabel)
        # self.manipulateDataInnerVerticalLayout.setAlignment(Qt.AlignTop)
        """Scroll Area"""
        self.poseOptionsScrollArea = QScrollArea()
        self.poseOptionsScrollArea.setWidgetResizable(True)
        self.manipulateDataInnerVerticalLayout.addWidget(self.poseOptionsScrollArea)
        self.scrollAreaWidgetContents = QWidget()
        self.poseOptionsScrollArea.setWidget(self.scrollAreaWidgetContents)
        self.scrollAreaInnerVerticalLayout = QVBoxLayout(self.scrollAreaWidgetContents)
        # self.scrollAreaWidgetContents.setLayout(self.scrollAreaInnerVerticalLayout)
        self.scrollAreaInnerVerticalLayout.setContentsMargins(5, 5, 7, 5)
        self.scrollAreaInnerVerticalLayout.setAlignment(Qt.AlignTop)

        self.poseContentsGroupBox = QGroupBox()
        self.poseContentsGroupBox.setTitle('Create / Overwrite Options:')
        self.poseContentsInnerVerticalLayout = QVBoxLayout()
        self.poseContentsGroupBox.setLayout(self.poseContentsInnerVerticalLayout)
        self.scrollAreaInnerVerticalLayout.addWidget(self.poseContentsGroupBox)
        self.whatToStoreVerticalLayout = QVBoxLayout()
        self.whatToStoreVerticalLayout.setSpacing(7)
        self.whatToStoreLabel = QLabel('Save:')
        self.whatToStoreVerticalLayout.addWidget(self.whatToStoreLabel)
        self.storeAllControlsRadioButton = QRadioButton('All Controls')
        self.whatToStoreVerticalLayout.addWidget(self.storeAllControlsRadioButton)
        self.storeSelectedControlsRadioButton = QRadioButton('Selected Controls')
        self.storeAllControlsRadioButton.setChecked(True)
        self.whatToStoreVerticalLayout.addWidget(self.storeSelectedControlsRadioButton)
        self.poseContentsInnerVerticalLayout.addLayout(self.whatToStoreVerticalLayout)
        self.poseContentsInnerVerticalLayout.setAlignment(Qt.AlignTop)

        self.thumbnailVertialLayout = QVBoxLayout()
        self.createThumbnailCheckbox = QCheckBox("Use Current view for pose thumbnail")
        self.createThumbnailCheckbox.setChecked(True)
        self.thumbnailVertialLayout.addSpacing(10)
        self.thumbnailVertialLayout.addWidget(self.createThumbnailCheckbox)
        self.poseContentsInnerVerticalLayout.addLayout(self.thumbnailVertialLayout)

        self.poseNameVerticalLayout = QVBoxLayout()
        self.poseNameVerticalLayout.setContentsMargins(0, 0, 0, 0)
        self.poseNameVerticalLayout.setSpacing(10)
        self.poseNameLabel = QLabel('Pose Name:')
        self.poseNameVerticalLayout.addWidget(self.poseNameLabel)
        self.poseNameLineEdit = QLineEdit()
        self.poseNameLineEdit.setClearButtonEnabled(True)
        self.poseNameVerticalLayout.addWidget(self.poseNameLineEdit)
        self.poseContentsInnerVerticalLayout.addLayout(self.poseNameVerticalLayout)
        self.createOverwritePosePushButton = QPushButton('Create / Overwrite')
        self.poseContentsInnerVerticalLayout.addWidget(self.createOverwritePosePushButton)

        self.applyPoseGroupBox = QGroupBox()
        self.applyPoseGroupBox.setTitle('Apply Options')
        self.scrollAreaInnerVerticalLayout.addWidget(self.applyPoseGroupBox)
        self.applyPoseVerticalLayout = QVBoxLayout()
        self.applyPoseVerticalLayout.setContentsMargins(5, 5, 5, 5)
        self.applyPoseGroupBox.setLayout(self.applyPoseVerticalLayout)
        self.applyPoseVerticalLayout.setAlignment(Qt.AlignTop)

        self.applyPoseOptionsVerticalLayout = QVBoxLayout()
        self.applyPoseOptionsVerticalLayout.setContentsMargins(0, 8, 0, 8)
        self.applyPoseOptionsVerticalLayout.setSpacing(7)
        self.applyToEverythingRadioButton = QRadioButton('All Controls')
        self.applyToEverythingRadioButton.setChecked(True)
        self.applyPoseOptionsVerticalLayout.addWidget(self.applyToEverythingRadioButton)
        self.applyToSelectedControlsRadioButton = QRadioButton('Selected Controls')
        self.applyPoseOptionsVerticalLayout.addWidget(self.applyToSelectedControlsRadioButton)

        self.excludeRootMainCtrlsCheckBox = QCheckBox("Exclude Root and Main Controls")
        self.keyControlsCheckBox = QCheckBox("Key Posed Controls")

        self.interactiveBlendLabel = QLabel("Interactive Blend:")
        self.interactiveBlendSlider = QSlider(Qt.Horizontal)
        self.interactiveBlendSlider.setMinimum(0)
        self.interactiveBlendSlider.setMaximum(100)
        self.interactiveBlendSlider.setValue(0)

        self.applyPoseBtn = QPushButton("Apply")
        self.applyPoseOptionsVerticalLayout.addWidget(self.excludeRootMainCtrlsCheckBox)
        self.applyPoseOptionsVerticalLayout.addWidget(self.keyControlsCheckBox)
        self.applyPoseOptionsVerticalLayout.addSpacing(10)
        self.applyPoseOptionsVerticalLayout.addWidget(self.interactiveBlendLabel)
        self.applyPoseOptionsVerticalLayout.addWidget(self.interactiveBlendSlider)
        self.applyPoseOptionsVerticalLayout.addSpacing(10)
        self.applyPoseOptionsVerticalLayout.addWidget(self.applyPoseBtn)

        self.applyPoseVerticalLayout.addLayout(self.applyPoseOptionsVerticalLayout)

    def initUIFunctions(self):
        self.charTreeWidget.itemClicked.connect(self.updatePoseView)
        self.viewModeButtonGroup.buttonClicked.connect(self.switchViewMode)
        self.createOverwritePosePushButton.clicked.connect(self.createOverwritePose)
        # implement pose in Tablewidget and IconListWidget
        self.poseListTableWidget.itemSelectionChanged.connect(self.onPoseSelectionChanged)
        self.poseListTableWidget.itemDoubleClicked.connect(self.applyPose)
        self.poseIconsListWidget.itemSelectionChanged.connect(self.onPoseSelectionChanged)
        self.poseIconsListWidget.itemDoubleClicked.connect(self.applyPose)
        # rightclick menu
        self.poseIconsListWidget.customContextMenuRequested.connect(self.showPoseMenu)
        # filter by favourite and particular selection
        self.favouritesToolButton.clicked.connect(self.filterPoseView)
        self.bodyPoseToolButton.clicked.connect(self.filterPoseView)
        self.handPoseToolButton.clicked.connect(self.filterPoseView)
        self.facePoseToolButton.clicked.connect(self.filterPoseView)
        # motion blend
        self.sortOptionsComboBox.currentIndexChanged.connect(self.updatePoseView)
        self.interactiveBlendSlider.valueChanged.connect(self.poseBlend)
        # apply pose
        self.applyPoseBtn.clicked.connect(self.applyPose)

    def getSelectedCharDirectory(self):
        selectedItem = self.charTreeWidget.getSelected()
        if not selectedItem:
            return
        selectedChar = selectedItem[0].text(0)
        parent = selectedItem[0].parent()
        if not parent:
            return
        parent = selectedItem[0].parent().text(0)
        charDirectory = os.path.join(config.PROJECT_ROOT, parent, selectedChar)
        return charDirectory

    def switchViewMode(self, button):
        self.updatePoseView()

    def updatePoseView(self, *args):
        """
        The function is to update Table List Viewport
        Args:
            *args:
        Returns:
        """
        selectedChar = self.charTreeWidget.getSelectedText()
        charDirectory = self.getSelectedCharDirectory()
        validPoseFiles = utils.getValidPoseFiles(os.listdir(charDirectory))
        selectedPoseName = self.getSelectedPoseName()
        print("selectedPoseName:" + selectedPoseName)
        posesDataDict = {} # key:poseName, value:{poseName,poseType,fullPath ,imgFile ,cDate ,mDate ,size}

        # get pose information
        for file in validPoseFiles:
            fullPosePath = os.path.join(charDirectory, file)
            poseFileInfo = utils.getPoseFileInformation(fullPosePath)
            poseName = poseFileInfo.get("poseName")

            if poseName in self.favouritePosesDict.get(selectedChar, []):
                poseFileInfo["favourite"] = True
            else:
                poseFileInfo["favourite"] = False

            poseFileInfo["objectCount"] = len(lib.readPoseData(fullPosePath).keys())

            posesDataDict[poseName] = poseFileInfo

        # collect masterPosesDataDict
        self.masterPosesDataDict[selectedChar] = posesDataDict

        #  hide and show view when viwport changed
        if self.listViewToolButton.isChecked():
            self.iconViewFrame.hide()
            self.listViewFrame.show()
            self.populateListView(posesDataDict, selectedPoseName)
        elif self.iconViewToolButton.isChecked():
            self.listViewFrame.hide()
            self.iconViewFrame.show()
            self.populateIconView(posesDataDict, selectedPoseName)

        self.filterPoseView()


    def filterPoseView(self):
        """
        filter by hand ,body and face, each of them exclusive
        Returns:
        """
        selectedChar = self.charTreeWidget.getSelectedText()
        favouriteChecked = self.favouritesToolButton.isChecked()
        handChecked = self.handPoseToolButton.isChecked()
        bodyChecked = self.bodyPoseToolButton.isChecked()
        faceChecked = self.facePoseToolButton.isChecked()

        favouritePoses = self.favouritePosesDict.get(selectedChar, [])
        posesDataDict = self.masterPosesDataDict.get(selectedChar)

        # update icon view
        if self.iconViewToolButton.isChecked():
            itemCount = self.poseIconsListWidget.count()
            for index in range(itemCount):
                item = self.poseIconsListWidget.item(index)
                widget = self.poseIconsListWidget.itemWidget(item)
                poseType = posesDataDict.get(widget.poseName).get("poseType")
                isFavourite = widget.poseName in favouritePoses

                # Visibility logic
                showItem = True
                if favouriteChecked and not isFavourite:
                    showItem = False
                if bodyChecked and poseType != "Body":
                    showItem = False
                if handChecked and poseType != "Hand":
                    showItem = False
                if faceChecked and poseType != "Face":
                    showItem = False

                item.setHidden(not showItem)

        if self.listViewToolButton.isChecked():
            # update list view
            itemCount = self.poseListTableWidget.rowCount()
            for index in range(itemCount):
                item = self.poseListTableWidget.item(index, 0)
                poseType = posesDataDict.get(item.text()).get("poseType")
                isFavourite = item.text() in favouritePoses
                # Visibility logic
                showRow = True
                if favouriteChecked and not isFavourite:
                    showRow = False
                if bodyChecked and poseType != "Body":
                    showRow = False
                if handChecked and poseType != "Hand":
                    showRow = False
                if faceChecked and poseType != "Face":
                    showRow = False

                if showRow:
                    self.poseListTableWidget.showRow(index)
                else:
                    self.poseListTableWidget.hideRow(index)

    #
    def showPoseMenu(self, position):
        item = self.poseIconsListWidget.itemAt(position)
        if item:
            menu = QMenu()
            revealAction = menu.addAction("Reveal in Explorer")
            menu.addSeparator()
            renameAction = menu.addAction("Rename Pose")
            menu.addSeparator()
            deleteAction = menu.addAction("Delete Pose")
            action = menu.exec_(self.poseIconsListWidget.viewport().mapToGlobal(position))
            if action == deleteAction:
                self.deletePose(item)
            elif action == renameAction:
                self.renamePose(item)
            elif action == revealAction:
                self.revealPose(item)

    def deletePose(self, item):
        widget = self.poseIconsListWidget.itemWidget(item)
        poseData = widget.poseData
        poseName = widget.poseName
        # Confirmation dialog
        reply = QMessageBox.question(
            self,
            "Confirm Deletion",
            f"Are you sure you want to delete '{poseName}'?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            filePath = poseData.get("fullPath")
            imgPath = poseData.get("imgFile")
            if filePath:
                utils.deleteFile(filePath)
            if imgPath:
                utils.deleteFile(imgPath)

        self.poseIconsListWidget.takeItem(self.poseIconsListWidget.row(item))

        # self.updatePoseView()

    def renamePose(self, item):
        widget = self.poseIconsListWidget.itemWidget(item)
        poseData = widget.poseData
        poseName = widget.poseName
        # get all the poses
        allPosesName = list(self.masterPosesDataDict.get(self.charTreeWidget.getSelectedText()).keys())
        newName, ok = QInputDialog.getText(self, "Rename Item", "Enter new name:", text="")
        # ignore cases: windows Explorere is not case-senstive
        if newName.lower() in (name.lower() for name in allPosesName):
            mc.warning(f"A pose with the name '{newName}' already exists")
            return

        if ok and newName:
            filePath = poseData.get("fullPath")
            imgPath = poseData.get("imgFile")
            if filePath:
                utils.renameFile(filePath, newName)
            if imgPath:
                utils.renameFile(imgPath, newName)
            widget.poseLabel.setText(newName)
            # update favourite poses
            favouritePoses = self.favouritePosesDict.get(self.charTreeWidget.getSelectedText(), [])
            if poseName in favouritePoses:
                # Find the index of the pose to replace
                index = favouritePoses.index(poseName)
                favouritePoses[index] = newName

        self.updatePoseView()

    def revealPose(self, item):
        widget = self.poseIconsListWidget.itemWidget(item)
        poseData = widget.poseData
        filePath = poseData.get("fullPath", "")
        utils.revealFile(filePath)

    def populateListView(self, posesDataDict, selectedPoseName=None):
        """
        populate poses data to the table list viewport
        Args:
            posesDataDict: dictionary{key:poseName, value:{poseName,poseType,fullPath ,imgFile ,cDate ,mDate ,size}}
            selectedPoseName: None at first, record the selected PoseName after first selection

        Returns:

        """
        allPoses = list(posesDataDict.keys())
        rowCount = len(allPoses)
        self.poseListTableWidget.setRowCount(rowCount)
        """
        If you want to set several items of a particular row (say, by calling in a loop), 
        you may want to turn off sorting before doing so, and turn it back on afterwards; 
        this will allow you to use the same row argument for all items in the same row (i.e. will not move the row).
        https://doc.qt.io/qtforpython-5/PySide2/QtWidgets/QTableWidget.html#PySide2.QtWidgets.PySide2.QtWidgets.QTableWidget.setItem
        """
        self.poseListTableWidget.setSortingEnabled(False)
        for poseName, poseInfo in posesDataDict.items():
            rowPosition = allPoses.index(poseName)
            # fill pose name
            poseNameItem = QTableWidgetItem(poseName)
            self.poseListTableWidget.setItem(rowPosition, 0, poseNameItem)

            # fill pose type
            poseTypeItem = QTableWidgetItem(poseInfo["poseType"])
            poseTypeItem.setTextAlignment(Qt.AlignCenter)
            self.poseListTableWidget.setItem(rowPosition, 1, poseTypeItem)

            # fill pose object count
            objectCountItem = QTableWidgetItem(str(poseInfo["objectCount"]))
            objectCountItem.setTextAlignment(Qt.AlignCenter)
            self.poseListTableWidget.setItem(rowPosition, 2, objectCountItem)

            # fill file size
            sizeItem = QTableWidgetItem(poseInfo['size'])
            sizeItem.setTextAlignment(Qt.AlignCenter)
            self.poseListTableWidget.setItem(rowPosition, 3, sizeItem)

            # fill modified time
            dateModifiedItem = QTableWidgetItem(poseInfo['mDate'])
            dateModifiedItem.setTextAlignment(Qt.AlignCenter)
            self.poseListTableWidget.setItem(rowPosition, 4, dateModifiedItem)
            # set current selection
            if selectedPoseName and selectedPoseName == poseName:
                self.poseListTableWidget.selectRow(rowPosition)
                self.onPoseSelectionChanged()

        # sort
        self.poseListTableWidget.setSortingEnabled(True)

        # resize contents to fit horizontal header
        self.poseListTableWidget.horizontalHeader().resizeSections(QHeaderView.ResizeToContents)
        # normally you do not have to call this function
        # self.poseListTableWidget.horizontalHeader().resizeSections()

    def populateIconView(self, posesDataDict, selectedPoseName=None):
        """
        same as populate listview
        Args:
            posesDataDict: dictionary{key:poseName, value:{poseName,poseType,fullPath ,imgFile ,cDate ,mDate ,size}}
            selectedPoseName:

        Returns:

        """
        # hide the widget so it avoids flicker
        self.poseIconsListWidget.hide()
        self.poseIconsListWidget.clear()
        sortedPosesDataDict = self.sortPoses(posesDataDict)
        for poseName, poseInfo in sortedPosesDataDict.items():
            item = QListWidgetItem(self.poseIconsListWidget)
            customWidget = widgets.IconViewListWidgetItem(poseName, poseInfo)
            customWidget.favouriteChecked.connect(self.updateFavouritePosesDict)
            item.setSizeHint(self.poseIconSize)
            self.poseIconsListWidget.addItem(item)
            self.poseIconsListWidget.setItemWidget(item, customWidget)
            # set current selection
            if selectedPoseName and selectedPoseName == poseName:
                item.setSelected(True)
                self.onPoseSelectionChanged()

        self.poseIconsListWidget.show()

    def sortPoses(self, posesDataDict):
        """
        sort poses by posename and time
        Args:
            posesDataDict: Dictionary{ key:poseName, value:{poseName ,poseType ,fullPath ,imgFile ,cDate ,mDate ,size}}

        Returns:
        """
        idx = self.sortOptionsComboBox.currentIndex()
        # Reorder dictionary based on keys in descending alphabetical order
        if idx == 0:
            # A -> Z
            sortedPosesDataDict = {k: posesDataDict[k] for k in sorted(posesDataDict.keys(), reverse=False)}
        elif idx == 1:
            # Z -> A
            sortedPosesDataDict = {k: posesDataDict[k] for k in sorted(posesDataDict.keys(), reverse=True)}
        elif idx == 2:
            # cDate ascending
            sortedPosesDataDict = {
                k: v for k, v in sorted(posesDataDict.items(), key=lambda item: item[1].get("cDate", ""), reverse=False)
            }
        elif idx == 3:
            # cDate descending
            sortedPosesDataDict = {
                k: v for k, v in sorted(posesDataDict.items(), key=lambda item: item[1].get("cDate", ""), reverse=True)
            }
        elif idx == 4:
            # mDate ascending
            sortedPosesDataDict = {
                k: v for k, v in sorted(posesDataDict.items(), key=lambda item: item[1].get("mDate", ""), reverse=False)
            }
        elif idx == 5:
            sortedPosesDataDict = {
                k: v for k, v in sorted(posesDataDict.items(), key=lambda item: item[1].get("mDate", ""), reverse=True)
            }
        else:
            sortedPosesDataDict = posesDataDict
        return sortedPosesDataDict

    def onPoseSelectionChanged(self):
        """
        get both pose data , current and selected
        Returns:
        """
        # concept
        self.interactiveBlendSlider.blockSignals(True)
        # Set the slider value
        self.interactiveBlendSlider.setValue(0)
        self.interactiveBlendSlider.blockSignals(False)
        # get selected pose data from file path
        poseName = self.getSelectedPoseName()
        if not poseName:
            return
        self.poseNameLineEdit.setText(poseName)
        filepath = os.path.join(self.getSelectedCharDirectory(), f"{poseName}.pose")
        self.dstPoseData = lib.readPoseData(filepath)
        # get current pose data: with namespace
        for control in lib.getControls():
            self.srcPoseData[control] = mc.xform(control, query=True, matrix=True, objectSpace=True)


    def getSelectedPoseName(self):
        """
        get selected pose name by visbility of two viewport
        Returns:
        """
        # if self.viewModeButtonGroup.checkedButton() == self.listViewToolButton:
        # elif self.viewModeButtonGroup.checkedButton() == self.iconViewToolButton:
        if self.listViewFrame.isVisible():
            selectedPoseItem = self.poseListTableWidget.selectedItems()
            if selectedPoseItem:
                return selectedPoseItem[0].text()
        elif self.iconViewFrame.isVisible():
            selectedPoseItem = self.poseIconsListWidget.selectedItems()
            if selectedPoseItem:
                # return an item in IconViewListWidget
                return self.poseIconsListWidget.itemWidget(selectedPoseItem[0]).poseLabel.text()
        return ""

    def createOverwritePose(self):
        """
        replace the current pose to the user choosed pose
        Returns:
        """
        if not self.getSelectedCharDirectory():
            mc.warning("Please specify the character in the tree view for the pose!")
            return
        controls = []
        if self.storeAllControlsRadioButton.isChecked():
            controls = lib.getControls()
        elif self.storeSelectedControlsRadioButton.isChecked():
            controls = lib.getControls(selection=True)
        if not controls:
            mc.warning("There are no controls specified for the pose!")
            return

        poseData = lib.getPoseData(controls=controls)
        poseName = self.poseNameLineEdit.text()
        if not poseName:
            mc.warning("Please provide a name for the pose!")
            return
        filepath = os.path.join(self.getSelectedCharDirectory(), f"{poseName}.pose")
        lib.writePoseData(filepath, poseData)
        print(f"Save '{poseName}' pose data to {filepath}")
        if self.createThumbnailCheckbox.isChecked():
            lib.createThumbnailFromCurrentView(poseName, self.getSelectedCharDirectory(), fileType="jpg")
        self.updatePoseView()

    def poseBlend(self, value):
        """
        blend between current pose to select pose
        Args:
            value: the value in QSlider
        Returns:
        """
        # print(value)
        if self.srcPoseData and self.dstPoseData:
            lib.poseBlend(self.srcPoseData, self.dstPoseData, value)

    def applyPose(self):
        """
        get the pose by text in lineedit, than read pose data from config.PROJECT_ROOT
        Returns:
        """
        poseName = self.poseNameLineEdit.text()
        if not poseName:
            return
        filepath = os.path.join(self.getSelectedCharDirectory(), f"{poseName}.pose")
        poseData = lib.readPoseData(filepath)

        if self.applyToSelectedControlsRadioButton.isChecked():
            controls = lib.getControls(selection=True)
        else:
            # apply to all
            controls = None
        excludeRootMainControls = self.excludeRootMainCtrlsCheckBox.isChecked()
        keyPosedControls = self.keyControlsCheckBox.isChecked()
        lib.applyPose(poseData, selectedControls=controls,
                      excludeRootMainControls=excludeRootMainControls,
                      keyPosedControls=keyPosedControls)

    def updateFavouritePosesDict(self, poseName, state):
        """
        add pose to favourite pose dictionary
        Args:
            poseName: choosen pose in widget
            state: bool, the pose is in the favourite dict or not
        Returns:
        """
        selectedChar = self.charTreeWidget.getSelectedText()
        # if state = True ,add the posename in favouritePosesDict, if state = False ,remove it
        if state:
            if poseName not in self.favouritePosesDict[selectedChar]:
                self.favouritePosesDict[selectedChar].append(poseName)
        else:
            if poseName in self.favouritePosesDict[selectedChar]:
                self.favouritePosesDict[selectedChar].remove(poseName)
        print(self.favouritePosesDict)


    def readSettings(self):
        """
        read data in config.DOCUMENT_DIR
        Returns:
        """
        pos = self.generalSettings.value("win_pos", defaultValue=QPoint(200, 200))
        size = self.generalSettings.value("win_size", defaultValue=QSize(1200, 750))
        splitterSizes = self.generalSettings.value("splitter_sizes", defaultValue=[150, 750, 350])
        self.mainSplitter.setSizes([int(size) for size in splitterSizes])
        self.move(pos)
        self.resize(size)

        self.userSettings.beginGroup("Characters")
        selectedChar = self.userSettings.value("selectedCharacter", defaultValue="", type=str)
        self.charTreeWidget.setSelectedItem(selectedChar)
        self.userSettings.endGroup()

        self.userSettings.beginGroup("FilterViewOptions")
        listViewChecked = self.userSettings.value("listView", defaultValue=True, type=bool)
        iconViewChecked = self.userSettings.value("iconView", defaultValue=False, type=bool)
        self.listViewToolButton.setChecked(listViewChecked)
        self.iconViewToolButton.setChecked(iconViewChecked)
        self.userSettings.endGroup()

        self.userSettings.beginGroup("Favourite")
        for childKey in self.userSettings.childKeys():
            favouritePoses = self.userSettings.value(childKey)
            self.favouritePosesDict[childKey] = favouritePoses if favouritePoses else []
        self.userSettings.endGroup()

        self.updatePoseView()

    def writeSettings(self):
        """
        write settings by QSettings in general and customize path
        Returns:
        """
        self.generalSettings.setValue("splitter_sizes", self.mainSplitter.sizes())
        self.generalSettings.setValue('win_pos', self.pos())
        self.generalSettings.setValue('win_size', self.size())

        # clear previous settings
        self.userSettings.clear()
        # Writes any unsaved changes to permanent storage,
        # and reloads any settings that have been changed in the meantime by another application.
        # self.userSettings.sync()

        self.userSettings.beginGroup("Characters")
        selectedItem = self.charTreeWidget.getSelected()
        selectedChar = selectedItem[0].text(0) if selectedItem else ""
        self.userSettings.setValue("selectedCharacter", selectedChar)
        self.userSettings.endGroup()

        self.userSettings.beginGroup("FilterViewOptions")
        self.userSettings.setValue("listView", self.listViewToolButton.isChecked())
        self.userSettings.setValue("iconView", self.iconViewToolButton.isChecked())
        self.userSettings.endGroup()

        # write out favouritePoses Dictionary
        self.userSettings.beginGroup("Favourite")
        for character, favouritePoses in self.favouritePosesDict.items():
            self.userSettings.setValue(f"{character}", favouritePoses)
        self.userSettings.endGroup()
        # self.userSettings.sync()

    def closeEvent(self, event):
        super().closeEvent(event)
        self.writeSettings()


def openUI():

    global win
    try:
        win.close()
    except Exception as e:
        print(e)

    win = PoseLibraryUI()
    win.show()
    return win

