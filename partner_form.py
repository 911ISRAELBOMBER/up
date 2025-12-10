from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QComboBox, QPushButton, QMessageBox
)
from PyQt6.QtGui import QIcon, QFont
from PyQt6.QtCore import Qt
from db import SessionLocal
from models import Partner

class PartnerForm(QDialog):
    def __init__(self, partner_id=None, parent=None):
        super().__init__(parent)
        self.partner_id = partner_id
        self.setWindowTitle("Редактирование партнёра" if partner_id else "Добавление партнёра")
        self.setWindowIcon(QIcon("resources/logo.png"))
        self.setModal(True)
        self.setMinimumWidth(500)
        self.setup_ui()

        if partner_id:
            self.load_partner_data()

    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(12)

        # Наименование
        layout.addWidget(QLabel("Наименование партнёра:"))
        self.name_edit = QLineEdit()
        layout.addWidget(self.name_edit)

        # Тип партнёра
        layout.addWidget(QLabel("Тип партнёра:"))
        self.type_combo = QComboBox()
        self.type_combo.addItems(["ЗАО", "ООО", "ПАО", "ОАО"])
        layout.addWidget(self.type_combo)

        # ИНН (12 цифр, уникальный)
        layout.addWidget(QLabel("ИНН (12 цифр):"))
        self.inn_edit = QLineEdit()
        self.inn_edit.setPlaceholderText("Например: 123456789012")
        layout.addWidget(self.inn_edit)

        # Рейтинг
        layout.addWidget(QLabel("Рейтинг (целое ≥ 0):"))
        self.rating_edit = QLineEdit()
        self.rating_edit.setPlaceholderText("Например: 7")
        layout.addWidget(self.rating_edit)

        # Юридический адрес
        layout.addWidget(QLabel("Юридический адрес:"))
        self.address_edit = QLineEdit()
        layout.addWidget(self.address_edit)

        # ФИО директора
        layout.addWidget(QLabel("ФИО директора:"))
        self.director_edit = QLineEdit()
        layout.addWidget(self.director_edit)

        # Телефон
        layout.addWidget(QLabel("Телефон:"))
        self.phone_edit = QLineEdit()
        layout.addWidget(self.phone_edit)

        # Email
        layout.addWidget(QLabel("Email:"))
        self.email_edit = QLineEdit()
        layout.addWidget(self.email_edit)

        # Кнопки
        button_layout = QHBoxLayout()
        self.save_btn = QPushButton("Сохранить")
        self.cancel_btn = QPushButton("Отмена")

        button_style = """
            QPushButton {
                background-color: #F4E8D3;
                color: black;
                border-radius: 6px;
                padding: 6px 12px;
                font-family: "Segoe UI";
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #67BA80;
                color: white;
            }
        """
        self.save_btn.setStyleSheet(button_style)
        self.cancel_btn.setStyleSheet(button_style)

        button_layout.addWidget(self.save_btn)
        button_layout.addWidget(self.cancel_btn)
        layout.addLayout(button_layout)

        self.setLayout(layout)
        self.setStyleSheet("font-family: 'Segoe UI'; background-color: #FFFFFF;")

        # Сигналы
        self.save_btn.clicked.connect(self.save_partner)
        self.cancel_btn.clicked.connect(self.reject)

    def load_partner_data(self):
        """Загрузка данных партнёра из БД (включая ИНН)."""
        session = SessionLocal()
        try:
            partner = session.query(Partner).filter(Partner.id == self.partner_id).first()
            if partner:
                self.name_edit.setText(partner.name)
                self.type_combo.setCurrentText(partner.partner_type)
                self.inn_edit.setText(partner.inn)
                self.inn_edit.setEnabled(False)  # ИНН нельзя менять при редактировании
                self.rating_edit.setText(str(partner.rating))
                self.address_edit.setText(partner.address or "")
                self.director_edit.setText(partner.director_fio)
                self.phone_edit.setText(partner.phone or "")
                self.email_edit.setText(partner.email or "")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить данные партнёра:\n{str(e)}")
        finally:
            session.close()

    def validate_input(self):
        """Валидация всех полей, включая ИНН."""
        name = self.name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "Ошибка ввода", "Поле «Наименование партнёра» обязательно.")
            return False

        inn = self.inn_edit.text().strip()
        if not inn:
            QMessageBox.warning(self, "Ошибка ввода", "Поле «ИНН» обязательно.")
            return False
        if not inn.isdigit() or len(inn) != 12:
            QMessageBox.warning(self, "Ошибка ввода", "ИНН должен содержать ровно 12 цифр.")
            return False

        try:
            rating = int(self.rating_edit.text())
            if rating < 0:
                raise ValueError
        except ValueError:
            QMessageBox.warning(self, "Ошибка ввода", "Рейтинг должен быть целым неотрицательным числом.")
            return False

        return True

    def save_partner(self):
        """Сохранение (добавление или обновление) партнёра с ИНН."""
        if not self.validate_input():
            return

        session = SessionLocal()
        try:
            inn = self.inn_edit.text().strip()

            # Проверка уникальности ИНН (если добавление)
            if not self.partner_id:
                existing = session.query(Partner).filter(Partner.inn == inn).first()
                if existing:
                    QMessageBox.warning(self, "Ошибка", "Партнёр с таким ИНН уже существует.")
                    return

            if self.partner_id:
                # Редактирование (ИНН уже зафиксирован)
                partner = session.query(Partner).filter(Partner.id == self.partner_id).first()
                if not partner:
                    raise Exception("Партнёр не найден")
                partner.name = self.name_edit.text().strip()
                partner.partner_type = self.type_combo.currentText()
                partner.rating = int(self.rating_edit.text())
                partner.address = self.address_edit.text().strip()
                partner.director_fio = self.director_edit.text().strip()
                partner.phone = self.phone_edit.text().strip() or None
                partner.email = self.email_edit.text().strip() or None
                # ИНН не меняется при редактировании
            else:
                # Добавление
                partner = Partner(
                    name=self.name_edit.text().strip(),
                    partner_type=self.type_combo.currentText(),
                    inn=inn,
                    rating=int(self.rating_edit.text()),
                    address=self.address_edit.text().strip(),
                    director_fio=self.director_edit.text().strip(),
                    phone=self.phone_edit.text().strip() or None,
                    email=self.email_edit.text().strip() or None
                )
                session.add(partner)

            session.commit()
            self.accept()

        except Exception as e:
            session.rollback()
            QMessageBox.critical(self, "Ошибка сохранения", f"Не удалось сохранить данные:\n{str(e)}")
        finally:
            session.close()