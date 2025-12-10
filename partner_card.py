from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt

class PartnerCard(QWidget):
    def __init__(self, partner_data, parent=None):
        super().__init__(parent)
        self.partner_id = partner_data['id']
        self.setup_ui(partner_data)

    def setup_ui(self, data):
        # Основной layout
        layout = QVBoxLayout()
        layout.setSpacing(4)
        layout.setContentsMargins(12, 10, 12, 10)

        # Первая строка: Тип | Наименование    Скидка: X%
        top_row = QHBoxLayout()
        top_row.setSpacing(0)

        type_name = f"{data['partner_type']} | {data['name']}"
        type_label = QLabel(type_name)
        type_label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        type_label.setAlignment(Qt.AlignmentFlag.AlignLeft)

        discount_label = QLabel(f"Скидка: {data['discount']}%")
        discount_label.setFont(QFont("Segoe UI", 10))
        discount_label.setAlignment(Qt.AlignmentFlag.AlignRight)

        top_row.addWidget(type_label, 8)      # 80% ширины
        top_row.addWidget(discount_label, 2)  # 20% ширины

        # Остальные строки
        fio_label = QLabel(data['director_fio'])
        fio_label.setFont(QFont("Segoe UI", 10))

        phone_label = QLabel(f"Телефон: {data['phone']}")
        phone_label.setFont(QFont("Segoe UI", 10))

        rating_label = QLabel(f"Рейтинг: {data['rating']}")
        rating_label.setFont(QFont("Segoe UI", 10))

        # Добавляем всё в layout
        layout.addLayout(top_row)
        layout.addWidget(fio_label)
        layout.addWidget(phone_label)
        layout.addWidget(rating_label)

        self.setLayout(layout)

        # Стиль карточки
        self.setStyleSheet("""
            PartnerCard {
                background-color: #FFFFFF;
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                padding: 8px;
            }
        """)