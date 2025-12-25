import os

from PySide2.QtCore import Qt, Signal, QSize, QRect
from PySide2.QtWidgets import (QTreeWidget, QAbstractItemView, QTreeWidgetItem,
                               QApplication, QLineEdit, QTreeWidgetItemIterator, QWidget,
                               QVBoxLayout, QListWidget, QListView, QListWidgetItem, QLabel,
                               QHBoxLayout, QCheckBox)
from PySide2.QtGui import QPixmap, QImage, QFont, QColor

from . import config
from . import utils


class TreeWidget(QTreeWidget):
    """
    Makes the Tree View and populates it with a dictionary
    :param data: dict
    :param expandedCategory: str
    """

    def __init__(self, data, expandedCategory=None, parent=None):
        super(TreeWidget, self).__init__(parent=parent)
        self.data = data
        self.expandedCategory = expandedCategory or None

        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.headerItem().setHidden(True)
        self.setMinimumSize(150, 210)

        self.populateTree()
        self.itemCollapsed.connect(self.collapseAllCategories)
        self.itemExpanded.connect(self.expandAllCategories)
        self.itemClicked.connect(self.onItemClicked)

    def populateTree(self):
        """Populate tree widget with the global dictionary"""

        self.clear()

        categories = sorted(self.data.keys())
        for category in categories:
            categoryItem = QTreeWidgetItem(self.invisibleRootItem())
            categoryItem.setText(0, category)

            # Get characters from category
            chars = sorted(self.data[category], key=lambda name: name.lower())

            for char in chars:
                characterItem = QTreeWidgetItem(categoryItem)
                characterItem.setText(0, char)

            if category == self.expandedCategory:
                categoryItem.setExpanded(True)
            else:
                categoryItem.setExpanded(False)

    def collapseAllCategories(self):
        """ Collapse all in the categories by shift clicking when collapsing a single category. """
        if QApplication.keyboardModifiers() == Qt.ShiftModifier:
            self.collapseAll()

    def expandAllCategories(self):
        """ Expand all in the categories by shift clicking when collapsing a single category. """
        if QApplication.keyboardModifiers() == Qt.ShiftModifier:
            root = self.invisibleRootItem()
            for i in range(root.childCount()):
                root.child(i).setExpanded(True)

    def onItemClicked(self, item, column):
        print(f"Current selected item is {item.text(column)}")


class QSearchLineEdit(QLineEdit):
    def __init__(self, treeWidget, parent=None):
        '''Creates a QLineEdit that finds matches over items in a QTreeWidget
            :param treeWidget: QTreeWidget
            :param resetExpandedStateAfterSearch: bool
        '''
        super(QSearchLineEdit, self).__init__(parent=parent)
        self.setTreeWidget(treeWidget)

        self.setPlaceholderText("Search")
        self.textChanged.connect(self.search)

    def setTreeWidget(self, treeWidget):
        self.treeWidget = treeWidget

    def search(self, searchText):
        '''Searches for a matching phrase in a QTreeWidget, shows matching items and hides irrelevant items
            :param searchText: str
        '''
        # https://doc.qt.io/qtforpython-5/PySide2/QtWidgets/QTreeWidgetItemIterator.html
        iterator = QTreeWidgetItemIterator(self.treeWidget, flags=QTreeWidgetItemIterator.Selectable)
        if searchText:
            while iterator.value():
                # QListItemWidget
                item = iterator.value()
                if searchText.lower() in item.text(0).lower():
                    item.setHidden(False)
                    parentItem = item.parent()
                    if parentItem:
                        parentItem.setHidden(False)
                        parentItem.setExpanded(True)
                else:
                    item.setHidden(True)
                iterator += 1
        else:
            for item in iterator:
                item.value().setHidden(False)

            self.treeWidget.collapseAll()


class SearchableTreeWidget(QWidget):
    itemClicked = Signal(QTreeWidgetItem, int)

    def __init__(self, data=None, parent=None):
        super().__init__(parent=parent)
        self.data = data if data else {}
        self.initUI()

    def initUI(self):
        mainLayout = QVBoxLayout()
        mainLayout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(mainLayout)
        self.treeWidget = TreeWidget(data=self.data)
        self.searchLineEdit = QSearchLineEdit(self.treeWidget)
        mainLayout.addWidget(self.searchLineEdit)
        mainLayout.addWidget(self.treeWidget)

        self.treeWidget.itemClicked.connect(self.treeWidgetItemClicked)

    def treeWidgetItemClicked(self, item, column):
        self.itemClicked.emit(item, column)

    def getSelected(self):
        return self.treeWidget.selectedItems()

    def getSelectedText(self):
        # single selection
        if self.getSelected():
            return self.getSelected()[0].text(0)
        else:
            return str()

    def setSelectedItem(self, itemText):
        items = self.treeWidget.findItems(itemText, Qt.MatchExactly | Qt.MatchRecursive)
        if items:
            item = items[0]
            # Expand parent items if necessary
            parent = item.parent()
            while parent:
                self.treeWidget.expandItem(parent)
                parent = parent.parent()
            self.treeWidget.setCurrentItem(item)


class IconViewListWidgetItem(QWidget):
    # need state and pose name to release this signal
    favouriteChecked = Signal(str, bool)

    def __init__(self, poseName, poseData, width=256, height=256):
        super(IconViewListWidgetItem, self).__init__()
        self.initData(poseName, poseData)
        self.initAsset()
        self.initSize(width, height)
        self.initUI()

    def initData(self, poseName, poseData):
        self.poseName = poseName
        self.poseData = poseData
        imageFile = self.poseData.get("imgFile")
        self.imagePath = imageFile if os.path.exists(imageFile) else os.path.join(config.ICON_DIR, "noImage.jpg")
        self.isPoseFavourite = self.poseData.get("favourite", False)

    def initAsset(self):
        self.image = QImage(QImage(self.imagePath))

    def initSize(self, width, height):
        self.width = width
        self.height = height
        self.marginWidth = 5
        self.favoritesCheckBoxHeight = int(width * 0.1)
        self.poseLabelHeight = int(height * 0.1)
        # Desired size for the QLabel
        self.imageWidth = self.width
        self.imageHeight = self.height - 2 * self.marginWidth - self.poseLabelHeight - self.favoritesCheckBoxHeight

    def initUI(self):
        self.overallLayout = QVBoxLayout()
        self.overallLayout.setContentsMargins(0, self.marginWidth, 0, self.marginWidth)
        self.overallLayout.setSpacing(0)
        self.overallLayout.setAlignment(Qt.AlignTop)
        self.iconsHorizontalLayout = QHBoxLayout()
        self.favoritesCheckBox = QCheckBox()
        self.favoritesCheckBox.setChecked(self.isPoseFavourite)
        self.favoritesCheckBox.stateChanged.connect(self.onFavouriteChecked)
        # if poseData.get('inFavorites'):
        #     self.favoritesCheckBox.setChecked(True)
        self.favoritesCheckBox.setLayoutDirection(Qt.RightToLeft)
        self.iconsHorizontalLayout.setAlignment(Qt.AlignVCenter)
        self.iconsHorizontalLayout.addWidget(self.favoritesCheckBox)
        self.overallLayout.addLayout(self.iconsHorizontalLayout)
        # self.favoritesCheckBox.setStyleSheet("background-color: blue;")

        self.poseImageLabel = QLabel(self)
        # self.poseImageLabel.setMinimumSize(self.imageWidth, self.imageHeight)
        self.setImage()
        # self.poseImageLabel.setStyleSheet("background-color: yellow;")
        self.overallLayout.addWidget(self.poseImageLabel)

        self.poseInfoVerticalLayout = QVBoxLayout()
        self.poseLabel = QLabel(self.poseName)
        self.poseLabel.setAlignment(Qt.AlignCenter)
        self.poseLabel.setWordWrap(True)
        labelFont = QFont()
        labelFont.setBold(True)
        self.poseLabel.setFont(labelFont)
        self.poseLabel.setFixedHeight(self.poseLabelHeight)

        # self.poseLabel.setStyleSheet("background-color: blue;")
        self.poseInfoVerticalLayout.addWidget(self.poseLabel)

        self.overallLayout.addLayout(self.poseInfoVerticalLayout)

        self.loadStyleSheet()
        self.setLayout(self.overallLayout)

    def loadStyleSheet(self):
        checked = os.path.join(config.ICON_DIR, "like_checked.png").replace("\\", "/")
        unchecked = os.path.join(config.ICON_DIR, "like_unchecked.png").replace("\\", "/")

        style_sheet = (
            f'QCheckBox::indicator {{ width: {self.favoritesCheckBoxHeight}px; '
            f'height: {self.favoritesCheckBoxHeight}px; }}'

            f'QCheckBox::indicator:checked {{image: url({checked}); }}'
            f'QCheckBox::indicator:unchecked {{image: url({unchecked}); }}'
        )

        self.favoritesCheckBox.setStyleSheet(style_sheet)
        # self.setStyleSheet("background-color: red;")

    def setImage(self):
        # Calculate the scale factor
        scale_factor = max(self.imageWidth / self.image.width(), self.imageHeight / self.image.height())
        # print(scale_factor)
        # print(self.image.width())
        # print(self.image.height())
        # print(self.imageWidth)
        # print(self.imageHeight)
        # Calculate the new size of the image
        new_width = int(self.image.width() * scale_factor)
        new_height = int(self.image.height() * scale_factor)

        # Scale the image
        scaled_image = self.image.scaled(new_width, new_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)

        # Calculate the rectangle for cropping the image
        crop_x = (new_width - self.imageWidth) // 2
        crop_y = (new_height - self.imageHeight) // 2
        crop_rect = QRect(crop_x, crop_y, self.imageWidth, self.imageHeight)
        # Crop the image
        cropped_image = scaled_image.copy(crop_rect)
        # Convert the cropped image to QPixmap and set it to QLabel
        pixmap = QPixmap.fromImage(cropped_image)
        self.poseImageLabel.setPixmap(pixmap)
        return cropped_image

    def resizeEvent(self, event):
        # Perform custom actions when the widget is resized
        new_size = event.size()
        self.initSize(new_size.width(), new_size.height())
        self.poseLabel.setFixedHeight(self.poseLabelHeight)
        self.loadStyleSheet()
        self.setImage()
        # Call the base class implementation
        super().resizeEvent(event)

    def onFavouriteChecked(self, *args):
        checked = self.favoritesCheckBox.isChecked()
        self.favouriteChecked.emit(self.poseName, checked)

    def isFavourite(self):
        return self.favoritesCheckBox.isChecked()

    def setFavourite(self, state):
        self.favoritesCheckBox.setChecked(state)

#####################################################################
# this is a class to fill icons in List Widget, name Icon view list Widget
#####################################################################
class IconViewListWidget(QListWidget):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        # https://www.w3schools.com/css/css_boxmodel.asp, create it by css
        self.setStyleSheet("""
            QListWidget::item {
                background-color: #5c5c5c;
                border-width: 2px;
                border-color: #eeeee4;
                border-style: solid;
            }
            QListWidget::item:selected {
                background-color: #1e81b0;
            }
        """)
        self.setWrapping(True)
        # set icon view
        self.setViewMode(QListView.IconMode)
        self.setFlow(QListView.LeftToRight)
        self.setResizeMode(QListView.Adjust)
        # Improving Performance
        self.setUniformItemSizes(True)
        self.setDragEnabled(False)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.setSpacing(2)

    def wheelEvent(self, event):
        if event.modifiers() & Qt.ControlModifier:
            angle = event.angleDelta().y()
            # Most mouse types work in steps of 15 degrees, in which case the delta value is a multiple of 120
            scaleFactor = angle / 120.0
            self.scaleItem(1 + scaleFactor * 0.1)
            event.accept()
        else:
            super().wheelEvent(event)

    def scaleItem(self, scaleFactor):
        # get all the list items
        for index in range(self.count()):
            item = self.item(index)
            # get current item size hint
            currentSize = item.sizeHint()
            # print(currentSize)
            newSize = [int(currentSize.width() * scaleFactor), int(currentSize.height() * scaleFactor)]
            minIconSize = [32, 32]
            if newSize < minIconSize:
                newSize = minIconSize

            item.setSizeHint(QSize(newSize[0], newSize[1]))

        self.doItemsLayout()


if __name__ == "__main__":
    import sys

    app = QApplication(sys.argv)
    data = utils.folder_structure_to_dictionary()
    X = TreeWidget(data)
    # A = IconViewListWidgetItem(poseName="Swim Idle", poseData={
    #     "imgFile": ""})
    #
    # B = IconViewListWidgetItem(poseName="Combat Idle.pose", poseData={
    #     "imgFile": r"C:\Users\twang\Desktop\personal\scripts\pose_library\project_titan\npcs\Civilian\Combat Idle.jpg"})
    # X = IconViewListWidget()
    # item1 = QListWidgetItem(X)
    # item1.setSizeHint(QSize(256, 256))
    # X.addItem(item1)
    # X.setItemWidget(item1, A)
    #
    # item2 = QListWidgetItem(X)
    # item2.setSizeHint(QSize(256, 256))
    # X.addItem(item2)
    # X.setItemWidget(item2, B)

    X.show()
    # # Run the application event loop
    sys.exit(app.exec_())
