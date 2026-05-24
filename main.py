import sqlite3
import sys

from PyQt6 import uic
from PyQt6.QtWidgets import QApplication, QMainWindow, QMessageBox, QTableWidgetItem


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("main.ui", self)
        self.reloadButton.clicked.connect(self.load_data)

    def load_data(self):
        con = sqlite3.connect("coffee.sqlite")
        cur = con.cursor()
        result = cur.execute("SELECT * FROM coffee").fetchall()
        con.close()

        headers = [
            "ID",
            "Название сорта",
            "Степень обжарки",
            "Молотый / в зернах",
            "Описание вкуса",
            "Цена",
            "Объем упаковки",
        ]

        self.coffeeTable.setColumnCount(len(headers))
        self.coffeeTable.setHorizontalHeaderLabels(headers)
        self.coffeeTable.setRowCount(len(result))

        for i, row in enumerate(result):
            for j, value in enumerate(row):
                self.coffeeTable.setItem(i, j, QTableWidgetItem(str(value)))

        self.coffeeTable.resizeColumnsToContents()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
