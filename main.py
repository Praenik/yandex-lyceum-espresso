import sqlite3
import sys

from PyQt6 import uic
from PyQt6.QtWidgets import (
    QApplication,
    QDialog,
    QMainWindow,
    QMessageBox,
    QTableWidgetItem,
)

DB_NAME = "coffee.sqlite"


class AddEditCoffeeForm(QDialog):
    def __init__(self, coffee_id=None, parent=None):
        super().__init__(parent)
        uic.loadUi("addEditCoffeeForm.ui", self)

        self.coffee_id = coffee_id

        self.saveButton.clicked.connect(self.save_data)
        self.cancelButton.clicked.connect(self.reject)

        if self.coffee_id is None:
            self.setWindowTitle("Добавление записи")
            self.titleLabel.setText("Добавление новой записи")
        else:
            self.setWindowTitle("Редактирование записи")
            self.titleLabel.setText("Редактирование записи")
            self.load_coffee()

    def load_coffee(self):
        with sqlite3.connect(DB_NAME) as con:
            cur = con.cursor()
            result = cur.execute(
                "SELECT * FROM coffee WHERE id = ?",
                (self.coffee_id,),
            ).fetchone()

        self.sortNameEdit.setText(result[1])
        self.roastComboBox.setCurrentText(result[2])
        self.typeComboBox.setCurrentText(result[3])
        self.tasteEdit.setPlainText(result[4])
        self.priceSpinBox.setValue(result[5])
        self.volumeSpinBox.setValue(result[6])

    def save_data(self):
        sort_name = self.sortNameEdit.text().strip()
        roast_degree = self.roastComboBox.currentText()
        ground_or_beans = self.typeComboBox.currentText()
        taste_description = self.tasteEdit.toPlainText().strip()
        price = self.priceSpinBox.value()
        package_volume = self.volumeSpinBox.value()

        if not sort_name:
            QMessageBox.warning(self, "Ошибка", "Введите название сорта")
            return

        if not taste_description:
            QMessageBox.warning(self, "Ошибка", "Введите описание вкуса")
            return

        with sqlite3.connect(DB_NAME) as con:
            cur = con.cursor()

            if self.coffee_id is None:
                cur.execute(
                    """
                    INSERT INTO coffee(sort_name,
                                       roast_degree,
                                       ground_or_beans,
                                       taste_description,
                                       price,
                                       package_volume)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        sort_name,
                        roast_degree,
                        ground_or_beans,
                        taste_description,
                        price,
                        package_volume,
                    ),
                )
            else:
                cur.execute(
                    """
                    UPDATE coffee
                    SET sort_name         = ?,
                        roast_degree      = ?,
                        ground_or_beans   = ?,
                        taste_description = ?,
                        price             = ?,
                        package_volume    = ?
                    WHERE id = ?
                    """,
                    (
                        sort_name,
                        roast_degree,
                        ground_or_beans,
                        taste_description,
                        price,
                        package_volume,
                        self.coffee_id,
                    ),
                )

            con.commit()

        self.accept()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("main.ui", self)

        self.reloadButton.clicked.connect(self.load_data)
        self.addButton.clicked.connect(self.open_add_form)
        self.editButton.clicked.connect(self.open_edit_form)
        self.coffeeTable.cellDoubleClicked.connect(self.open_edit_form_from_table)

        self.load_data()

    def load_data(self):
        with sqlite3.connect(DB_NAME) as con:
            cur = con.cursor()
            result = cur.execute("SELECT * FROM coffee").fetchall()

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

    def open_add_form(self):
        form = AddEditCoffeeForm(parent=self)
        if form.exec():
            self.load_data()

    def open_edit_form(self):
        current_row = self.coffeeTable.currentRow()

        if current_row == -1:
            QMessageBox.warning(self, "Ошибка", "Выберите запись для редактирования")
            return

        coffee_id = int(self.coffeeTable.item(current_row, 0).text())
        form = AddEditCoffeeForm(coffee_id, self)

        if form.exec():
            self.load_data()

    def open_edit_form_from_table(self, row, column):
        coffee_id = int(self.coffeeTable.item(row, 0).text())
        form = AddEditCoffeeForm(coffee_id, self)

        if form.exec():
            self.load_data()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
