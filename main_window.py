from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QScrollArea, QFrame, QMessageBox
)
from PyQt6.QtGui import QPixmap, QIcon, QFont
from PyQt6.QtCore import Qt
from windows.partner_card import PartnerCard
from windows.partner_form import PartnerForm
from windows.sales_history import SalesHistoryWindow
from db import SessionLocal
from models import Partner, Sale, Product
from sqlalchemy import func
import os
from pathlib import Path


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Список партнёров")
        self.setWindowIcon(QIcon("resources/logo.png"))
        self.setMinimumSize(900, 600)
        self.selected_partner_id = None

        # Центральный виджет
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # Логотип
        logo_label = QLabel()
        BASE_DIR = Path(__file__).parent.parent  
        logo_path = BASE_DIR / "resources" / "logo.png"
        pixmap = QPixmap(str(logo_path))
        if not pixmap.isNull():
            scaled = pixmap.scaled(200, 60, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(scaled)
        logo_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        main_layout.addWidget(logo_label)

        # Заголовок
        title = QLabel("Мастер Пол")
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)

        # Список партнёров (в scroll area)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.content_widget = QWidget()
        self.list_layout = QVBoxLayout(self.content_widget)
        self.list_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.list_layout.setSpacing(12)
        scroll.setWidget(self.content_widget)
        main_layout.addWidget(scroll)

        # Нижнее меню
        button_layout = QHBoxLayout()
        self.btn_add = QPushButton("Добавить")
        self.btn_edit = QPushButton("Редактировать")
        self.btn_delete = QPushButton("Удалить")

        for btn in [self.btn_add, self.btn_edit, self.btn_delete]:
            btn.setFixedHeight(40)
            btn.setFont(QFont("Segoe UI", 11))

        self.btn_edit.setEnabled(False)
        self.btn_delete.setEnabled(False)

        button_layout.addWidget(self.btn_add)
        button_layout.addWidget(self.btn_edit)
        button_layout.addWidget(self.btn_delete)
        main_layout.addLayout(button_layout)

        # Стили
        self.setStyleSheet("""
            QMainWindow {
                background-color: #FFFFFF;
                font-family: "Segoe UI";
            }
            QPushButton {
                background-color: #F4E8D3;
                color: black;
                border-radius: 6px;
                padding: 8px 16px;
            }
            QPushButton:hover {
                background-color: #67BA80;
                color: white;
            }
            QPushButton:disabled {
                background-color: #E0E0E0;
                color: #888888;
            }
        """)

        # Сигналы
        self.btn_add.clicked.connect(self.open_add_form)
        self.btn_edit.clicked.connect(self.open_edit_form)
        self.btn_delete.clicked.connect(self.delete_partner)

        # Загрузка данных
        self.load_partners()

    def load_partners(self):
        # Очистка списка
        while self.list_layout.count():
            child = self.list_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        session = SessionLocal()
        try:
            partners = session.query(Partner).all()
            for p in partners:
                # Расчёт общей суммы продаж
                total = session.query(
                    func.sum(Sale.quantity * Product.min_price)
                ).join(Product, Sale.product_id == Product.id)\
                 .filter(Sale.partner_id == p.id).scalar() or 0

                total = int(total)

                # Расчёт скидки
                if total < 10000:
                    discount = 0
                elif total < 50000:
                    discount = 5
                elif total < 300000:
                    discount = 10
                else:
                    discount = 15

                # Данные для карточки
                partner_data = {
                    'id': p.id,
                    'partner_type': p.partner_type,
                    'name': p.name,
                    'director_fio': p.director_fio,
                    'phone': p.phone or "—",
                    'rating': p.rating,
                    'discount': discount
                }

                # Создание карточки
                card = PartnerCard(partner_data, self)
                card.setCursor(Qt.CursorShape.PointingHandCursor)

                # Выбор партнёра по клику
                card.mousePressEvent = lambda e, pid=p.id: self.select_partner(pid)
                # Открытие истории по двойному клику
                card.mouseDoubleClickEvent = lambda e, pid=p.id, pname=p.name: self.open_sales_history(pid, pname)

                self.list_layout.addWidget(card)

        finally:
            session.close()

    def select_partner(self, partner_id):
        self.selected_partner_id = partner_id
        self.btn_edit.setEnabled(True)
        self.btn_delete.setEnabled(True)

    def open_sales_history(self, partner_id, partner_name):
        self.sales_window = SalesHistoryWindow(partner_id, partner_name, self)
        self.sales_window.show()

    def open_add_form(self):
        form = PartnerForm()
        if form.exec():
            self.load_partners()

    def open_edit_form(self):
        if self.selected_partner_id:
            form = PartnerForm(partner_id=self.selected_partner_id)
            if form.exec():
                self.load_partners()

    def delete_partner(self):
        if not self.selected_partner_id:
            return

        reply = QMessageBox.warning(
            self, "Подтверждение удаления",
            "Вы уверены, что хотите удалить партнёра и всю его историю продаж?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            session = SessionLocal()
            try:
                partner = session.query(Partner).filter(Partner.id == self.selected_partner_id).first()
                if partner:
                    session.delete(partner)
                    session.commit()
                    self.selected_partner_id = None
                    self.btn_edit.setEnabled(False)
                    self.btn_delete.setEnabled(False)
                    self.load_partners()
            except Exception as e:
                session.rollback()
                QMessageBox.critical(self, "Ошибка", f"Не удалось удалить партнёра:\n{str(e)}")
            finally:
                session.close()