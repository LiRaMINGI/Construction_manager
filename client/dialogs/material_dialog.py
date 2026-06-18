from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QDoubleSpinBox, QPushButton, QMessageBox,
    QFormLayout
)
from PyQt6.QtCore import Qt


class MaterialDialog(QDialog):
    """Диалог добавления/редактирования материала"""
    
    def __init__(self, parent=None, material_data=None, title="Добавить материал"):
        super().__init__(parent)
        self.material_data = material_data
        self.setWindowTitle(title)
        self.setFixedSize(400, 300)
        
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
                padding: 8px;
                color: #ffffff;
                font-size: 13px;
            }
            QLineEdit:focus, QDoubleSpinBox:focus {
                border: 2px solid #2196F3;
            }
            QPushButton {
                padding: 10px;
                font-size: 13px;
            }
        """)
        
        self.init_ui()
        
        if material_data:
            self.fill_data(material_data)
    
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Заголовок
        title = QLabel('📦 Материал')
        title.setStyleSheet('font-size: 16px; font-weight: bold; color: #2196F3;')
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Форма ввода
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        # Название
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText('Например: Бетон М300')
        self.name_input.setMinimumHeight(35)
        form_layout.addRow('Название:', self.name_input)
        
        # Количество
        self.quantity_input = QDoubleSpinBox()
        self.quantity_input.setDecimals(2)
        self.quantity_input.setRange(0, 999999)
        self.quantity_input.setMinimumHeight(35)
        form_layout.addRow('Количество:', self.quantity_input)
        
        # Единица измерения
        self.unit_input = QLineEdit()
        self.unit_input.setPlaceholderText('м³, кг, шт...')
        self.unit_input.setMinimumHeight(35)
        form_layout.addRow('Единица:', self.unit_input)
        
        # Цена за единицу
        self.price_input = QDoubleSpinBox()
        self.price_input.setDecimals(2)
        self.price_input.setRange(0, 9999999)
        self.price_input.setSuffix(' ₽')
        self.price_input.setMinimumHeight(35)
        form_layout.addRow('Цена за ед.:', self.price_input)
        
        layout.addLayout(form_layout)
        
        # Кнопки
        buttons_layout = QHBoxLayout()
        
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
        self.quantity_input.setValue(data.get('quantity', 0))
        self.unit_input.setText(data.get('unit', ''))
        self.price_input.setValue(data.get('unit_price', 0))
    
    def get_data(self) -> dict:
        """Получить данные из формы"""
        return {
            'name': self.name_input.text().strip(),
            'quantity': self.quantity_input.value(),
            'unit': self.unit_input.text().strip(),
            'unit_price': self.price_input.value()
        }
    
    def validate(self) -> bool:
        """Проверить валидность данных"""
        data = self.get_data()
        if not data['name']:
            QMessageBox.warning(self, 'Ошибка', 'Введите название материала')
            return False
        if data['quantity'] <= 0:
            QMessageBox.warning(self, 'Ошибка', 'Количество должно быть больше 0')
            return False
        if data['unit_price'] <= 0:
            QMessageBox.warning(self, 'Ошибка', 'Цена должна быть больше 0')
            return False
        return True