from PySide2.QtWidgets import QApplication, QPushButton, QWidget, QVBoxLayout

app = QApplication([])

window = QWidget()
layout = QVBoxLayout(window)
layout.setContentsMargins(0, 0, 0, 0)
button = QPushButton("Click MeClick MeClick MeClick Me ")
button.setStyleSheet("""
    QPushButton {
        background-color: #3498db;
        color: white;
        margin-left: 5px;
        border-radius: 10px;
        border-style: solid;
        border-color: red;
        border-width: 5px;
        padding: 10px;
    }
    QPushButton:hover {
        background-color: black;
    }
    QPushButton:pressed {
        background-color: #1c5985;
    }
""")

layout.addWidget(button)
window.show()
app.exec_()
