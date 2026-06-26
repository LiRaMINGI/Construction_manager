from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QDoubleSpinBox, QPushButton,
    QFormLayout
)
from PyQt6.QtCore import Qt


class LaborDialog(QDialog):
    """Диалог добавления/редактирования трудозатрат"""

    def __init__(self, parent=None, labor_data=None, title="Добавить трудозатраты"):
        super().__init__(parent)
        self.labor_data = labor_data
        self.setWindowTitle(title)
        self.setFixedSize(350, 280)  # УМЕНЬШИЛ

        # Тёмные стили для диалога
        self.setStyleSheet("""
            QDialog {
                background-color: #1e1e2e;
            }
            QLabel {
                color: #ffffff;
                font-size: 13px;
            }
            QLineEdit, QDoubleSpinBox {
                background-color: #2a2a3e;
                border: 1px solid #3a3a5c;
                border-radius: 4px;
                padding: 6px;
                color: #ffffff;
                font-size: 12px;
            }
            QLineEdit:focus, QDoubleSpinBox:focus {
                border: 2px solid #2196F3;
            }
            QPushButton {
                padding: 8px 15px;
                font-size: 12px;
            }
        """)

        self.init_ui()

        if labor_data:
            self.fill_data(labor_data)

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(15, 15, 15, 15)

        # Заголовок
        title = QLabel('👷 Трудозатраты')
        title.setStyleSheet('font-size: 16px; font-weight: bold; color: #4CAF50;')
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Форма ввода
        form_layout = QFormLayout()
        form_layout.setSpacing(8)
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        # Название работы
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText('Укладка кирпича')
        self.name_input.setFixedHeight(30)
        form_layout.addRow('Название:', self.name_input)

        # Количество (часы)
        self.quantity_input = QDoubleSpinBox()
        self.quantity_input.setDecimals(2)
        self.quantity_input.setRange(0, 99999)
        self.quantity_input.setFixedHeight(30)
        form_layout.addRow('Кол-во:', self.quantity_input)

        # Единица измерения
        self.unit_input = QLineEdit()
        self.unit_input.setPlaceholderText('м², м³, чел-ч')
        self.unit_input.setFixedHeight(30)
        form_layout.addRow('Единица:', self.unit_input)

        # Цена за единицу (ставка)
        self.price_input = QDoubleSpinBox()
        self.price_input.setDecimals(2)
        self.price_input.setRange(0, 9999999)
        self.price_input.setSuffix(' ₽')
        self.price_input.setFixedHeight(30)
        form_layout.addRow('Цена:', self.price_input)

        layout.addLayout(form_layout)

        # Кнопки - ГОРИЗОНТАЛЬНО
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(8)

        save_btn = QPushButton('💾 Сохранить')
        save_btn.clicked.connect(self.accept)
        buttons_layout.addWidget(save_btn)

        cancel_btn = QPushButton('❌ Отмена')
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #3a3a5c;
            }
            QPushButton:hover {
                background-color: #4a4a6c;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_btn)

        layout.addLayout(buttons_layout)

        self.setLayout(layout)

    def fill_data(self, data: dict):
        """Заполнить поля данными"""
        self.name_input.setText(data.get('name', ''))
        self.quantity_input.setValue(data.get('hours', 0))
        self.unit_input.setText(data.get('unit', ''))
        self.price_input.setValue(data.get('hourly_rate', 0))

    def get_data(self) -> dict:
        """Получить данные из формы"""
        return {
            'name': self.name_input.text().strip(),
            'hours': self.quantity_input.value(),
            'hourly_rate': self.price_input.value(),
            'unit': self.unit_input.text().strip()
        }

    def validate(self) -> bool:
        """Проверить валидность данных"""
        data = self.get_data()
        if not data['name']:
            return False
        if data['hours'] <= 0:
            return False
        if data['hourly_rate'] <= 0:
            return False
        return True