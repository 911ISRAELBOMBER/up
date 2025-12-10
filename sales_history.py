from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QMessageBox
)
from PyQt6.QtGui import QIcon, QFont
from PyQt6.QtCore import Qt
from db import SessionLocal
from models import Sale, Product
from sqlalchemy import func

class SalesHistoryWindow(QWidget):
    def __init__(self, partner_id, partner_name, parent=None):
        super().__init__(parent)
        self.partner_id = partner_id
        self.partner_name = partner_name
        self.setWindowTitle(f"История продаж: {partner_name}")
        self.setWindowIcon(QIcon("resources/logo.png"))
        self.setMinimumSize(700, 500)
        self.setup_ui()
        self.load_sales_data()

    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)

        # Заголовок
        title = QLabel(f"История продаж: {self.partner_name}")
        title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Скидка (пока пусто, заполним после загрузки)
        self.discount_label = QLabel("Текущая скидка: —")
        self.discount_label.setFont(QFont("Segoe UI", 11))
        self.discount_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.discount_label)

        # Таблица продаж
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Наименование продукции", "Количество", "Дата продажи"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.table)

        # Кнопка "Назад"
        btn_layout = QHBoxLayout()
        self.back_btn = QPushButton("Назад")
        self.back_btn.setFixedHeight(40)
        self.back_btn.setFont(QFont("Segoe UI", 11))
        self.back_btn.setStyleSheet("""
            QPushButton {
                background-color: #67BA80;
                color: white;
                border-radius: 6px;
                padding: 8px 16px;
            }
            QPushButton:hover {
                background-color: #5aa870;
            }
        """)
        self.back_btn.clicked.connect(self.close)
        btn_layout.addStretch()
        btn_layout.addWidget(self.back_btn)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        self.setLayout(layout)
        self.setStyleSheet("background-color: #FFFFFF; font-family: 'Segoe UI';")

    def load_sales_data(self):
        session = SessionLocal()
        try:
            # Загружаем продажи и связанные продукты
            sales = session.query(Sale)\
                .join(Product, Sale.product_id == Product.id)\
                .filter(Sale.partner_id == self.partner_id)\
                .all()

            total_sum = 0
            self.table.setRowCount(len(sales))
            for i, sale in enumerate(sales):
                product = sale.product
                quantity = sale.quantity
                sale_date = sale.sale_date.strftime("%d.%m.%Y")
                min_price = product.min_price
                line_sum = quantity * min_price
                total_sum += line_sum

                self.table.setItem(i, 0, QTableWidgetItem(product.name))
                self.table.setItem(i, 1, QTableWidgetItem(str(quantity)))
                self.table.setItem(i, 2, QTableWidgetItem(sale_date))

            # Расчёт скидки
            if total_sum < 10000:
                discount = 0
            elif total_sum < 50000:
                discount = 5
            elif total_sum < 300000:
                discount = 10
            else:
                discount = 15

            self.discount_label.setText(f"Текущая скидка: {discount}% (сумма продаж: {int(total_sum):,} ₽)".replace(',', ' '))

            if not sales:
                self.table.setRowCount(1)
                self.table.setItem(0, 0, QTableWidgetItem("Нет данных"))
                self.table.setSpan(0, 0, 1, 3)
                self.table.item(0, 0).setTextAlignment(Qt.AlignmentFlag.AlignCenter)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить историю продаж:\n{str(e)}")
        finally:
            session.close()