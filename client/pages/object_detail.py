from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QStackedWidget, QScrollArea, QFrame,
    QMessageBox, QLineEdit, QDateEdit, QComboBox
)
from PyQt6.QtCore import Qt, QDate
from ..api_client import APIClient
from .structure_tab import StructureTab

# Маппинг статусов: отображаемый текст → значение для API
STATUS_MAP = {
    'Активно': 'active',
    'Завершено': 'completed',
    'Заморожено': 'frozen'
}

# Обратный маппинг: значение API → отображаемый текст
STATUS_REVERSE_MAP = {v: k for k, v in STATUS_MAP.items()}


class ObjectDetailPage(QWidget):
    """Страница детальной информации об объекте"""

    def __init__(self, object_id: int, on_back):
        super().__init__()
        self.object_id = object_id
        self.on_back_callback = on_back
        self.api = APIClient()
        self.object_data = None
        self.is_editing = False
        self.init_ui()
        self.load_object_data()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Заголовок с кнопкой назад
        header_layout = QHBoxLayout()

        back_btn = QPushButton('← Назад')
        back_btn.setFixedWidth(120)
        back_btn.setFixedHeight(40)
        back_btn.setStyleSheet("""
            QPushButton {
                background-color: #1565C0;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #0D47A1;
            }
        """)
        back_btn.clicked.connect(self.on_back)
        header_layout.addWidget(back_btn)

        # РЕДАКТИРУЕМОЕ НАЗВАНИЕ ОБЪЕКТА
        self.title_input = QLineEdit()
        self.title_input.setStyleSheet("""
            QLineEdit {
                font-size: 24px;
                font-weight: bold;
                color: #2196F3;
                background-color: transparent;
                border: none;
                border-bottom: 2px solid transparent;
                padding: 5px;
            }
            QLineEdit:hover {
                border-bottom: 2px solid #3a3a5c;
            }
            QLineEdit:focus {
                border-bottom: 2px solid #2196F3;
                background-color: #2a2a3e;
            }
        """)
        self.title_input.setPlaceholderText('Загрузка...')
        header_layout.addWidget(self.title_input, 1)

        

        layout.addLayout(header_layout)

        # Скролл для контента
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        # Контент внутри скролла
        content_widget = QWidget()
        content_layout = QVBoxLayout()
        content_widget.setLayout(content_layout)

        # Фотогалерея (заглушка)
        gallery_frame = QFrame()
        gallery_frame.setStyleSheet("""
            QFrame {
                background-color: #2a2a3e;
                border-radius: 8px;
                border: 2px dashed #3a3a5c;
            }
        """)
        gallery_layout = QVBoxLayout()
        gallery_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        gallery_label = QLabel('📸 Фотогалерея\n(будет добавлена позже)')
        gallery_label.setStyleSheet('color: #666666; font-size: 14px;')
        gallery_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        gallery_layout.addWidget(gallery_label)

        gallery_frame.setLayout(gallery_layout)
        gallery_frame.setFixedHeight(120)
        content_layout.addWidget(gallery_frame)

        # Информация (редактируемая)
        info_card = self.create_info_card()
        content_layout.addWidget(info_card)

        # Карточки стоимости
        cost_layout = QHBoxLayout()
        cost_layout.setSpacing(12)

        materials_card = self.create_cost_card("📦 Материалы", "0 ₽", "#2196F3")
        self.materials_value = materials_card.findChild(QLabel, "cost_value")
        cost_layout.addWidget(materials_card, 1)

        labor_card = self.create_cost_card("👷 Трудозатраты", "0 ₽", "#4CAF50")
        self.labor_value = labor_card.findChild(QLabel, "cost_value")
        cost_layout.addWidget(labor_card, 1)

        total_card = self.create_cost_card("💰 Всего", "0 ₽", "#FF9800")
        self.total_value = total_card.findChild(QLabel, "cost_value")
        cost_layout.addWidget(total_card, 1)

        content_layout.addLayout(cost_layout)

        # Нижние кнопки
        self.bottom_buttons_layout = QHBoxLayout()
        self.bottom_buttons_layout.setSpacing(5)
        self.bottom_buttons = []
        content_layout.addLayout(self.bottom_buttons_layout)

        self.bottom_stack = QStackedWidget()
        self.bottom_stack.setStyleSheet("""
            QStackedWidget {
                background-color: #2a2a3e;
                border: 1px solid #3a3a5c;
                border-radius: 6px;
            }
        """)
        content_layout.addWidget(self.bottom_stack, 1)

        self.create_bottom_navigation()

        scroll.setWidget(content_widget)
        layout.addWidget(scroll)

        self.setLayout(layout)

    def create_info_card(self):
        """Создать редактируемую карточку информации"""
        info_card = QFrame()
        info_card.setStyleSheet("""
            QFrame {
                background-color: #2a2a3e;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        info_layout = QVBoxLayout()
        info_layout.setSpacing(8)

        # Заголовок с кнопкой редактирования
        header_layout = QHBoxLayout()
        title_label = QLabel('📋 Информация')
        title_label.setStyleSheet('color: #2196F3; font-size: 16px; font-weight: bold;')
        header_layout.addWidget(title_label)
        header_layout.addStretch()

        self.edit_btn = QPushButton('✏️ Редактировать')
        self.edit_btn.setStyleSheet("""
            QPushButton {
                background-color: #1565C0;
                color: white;
                padding: 5px 15px;
                border-radius: 4px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #0D47A1;
            }
        """)
        self.edit_btn.clicked.connect(self.toggle_edit_mode)
        header_layout.addWidget(self.edit_btn)

        info_layout.addLayout(header_layout)

        # Разделитель
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet('background-color: #3a3a5c;')
        line.setFixedHeight(1)
        info_layout.addWidget(line)

        # Поля информации
        self.info_widgets = {}
        self.info_inputs = {}

        info_fields = [
            ('address', 'Адрес:', 'text'),
            ('total_area', 'Общая площадь:', 'text'),
            ('useful_area', 'Полезная площадь:', 'text'),
            ('start_date', 'Начало:', 'date'),
            ('end_date', 'Окончание:', 'date'),
            ('status', 'Статус:', 'combo'),
        ]

        for field_id, label_text, field_type in info_fields:
            row_layout = QHBoxLayout()
            row_layout.setSpacing(10)

            label = QLabel(label_text)
            label.setStyleSheet('color: #aaaaaa; font-size: 13px; font-weight: bold;')
            label.setFixedWidth(140)
            row_layout.addWidget(label)

            # QLabel для режима просмотра
            value_label = QLabel('Загрузка...')
            value_label.setStyleSheet('color: #ffffff; font-size: 13px;')
            value_label.setWordWrap(True)
            self.info_widgets[field_id] = value_label
            row_layout.addWidget(value_label, 1)

            # Разные типы полей для редактирования
            if field_type == 'date':
                date_input = QDateEdit()
                date_input.setCalendarPopup(True)
                date_input.setDate(QDate.currentDate())
                date_input.setStyleSheet("""
                    QDateEdit {
                        background-color: #2a2a3e;
                        border: 1px solid #3a3a5c;
                        border-radius: 4px;
                        padding: 5px;
                        color: #ffffff;
                        min-width: 150px;
                    }
                """)
                date_input.setVisible(False)
                self.info_inputs[field_id] = date_input
                row_layout.addWidget(date_input, 1)
            elif field_type == 'combo':
                combo = QComboBox()
                combo.addItems(['Активно', 'Завершено', 'Заморожено'])
                combo.setStyleSheet("""
                    QComboBox {
                        background-color: #2a2a3e;
                        border: 1px solid #3a3a5c;
                        border-radius: 4px;
                        padding: 5px 10px;
                        color: #ffffff;
                        min-width: 150px;
                    }
                    QComboBox::drop-down {
                        border: none;
                        width: 25px;
                    }
                    QComboBox QAbstractItemView {
                        background-color: #2a2a3e;
                        border: 1px solid #3a3a5c;
                        color: #ffffff;
                        selection-background-color: #1565C0;
                    }
                """)
                combo.setVisible(False)
                self.info_inputs[field_id] = combo
                row_layout.addWidget(combo, 1)
            else:
                text_input = QLineEdit()
                text_input.setStyleSheet("""
                    QLineEdit {
                        background-color: #2a2a3e;
                        border: 1px solid #3a3a5c;
                        border-radius: 4px;
                        padding: 5px;
                        color: #ffffff;
                    }
                """)
                text_input.setVisible(False)
                self.info_inputs[field_id] = text_input
                row_layout.addWidget(text_input, 1)

            info_layout.addLayout(row_layout)

        # Кнопки сохранения/отмены
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()

        self.save_btn = QPushButton('💾 Сохранить')
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 8px 20px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.save_btn.setVisible(False)
        self.save_btn.clicked.connect(self.save_object_data)
        buttons_layout.addWidget(self.save_btn)

        self.cancel_btn = QPushButton('❌ Отмена')
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                padding: 8px 20px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
        """)
        self.cancel_btn.setVisible(False)
        self.cancel_btn.clicked.connect(self.cancel_edit)
        buttons_layout.addWidget(self.cancel_btn)

        info_layout.addLayout(buttons_layout)

        info_card.setLayout(info_layout)
        return info_card

    def create_cost_card(self, title: str, value: str, color: str) -> QFrame:
        """Создать карточку стоимости"""
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: #2a2a3e;
                border-radius: 8px;
                padding: 10px;
                border-left: 3px solid {color};
            }}
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(5)

        title_label = QLabel(title)
        title_label.setStyleSheet('color: #aaaaaa; font-size: 15px; font-weight: bold;')
        title_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(title_label)

        value_label = QLabel(value)
        value_label.setObjectName("cost_value")
        value_label.setStyleSheet(f'color: {color}; font-size: 18px; font-weight: bold;')
        value_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(value_label)

        card.setLayout(layout)
        return card

    def create_bottom_navigation(self):
        """Создать нижнюю навигацию"""
        pages = [
            ("Структура", lambda: StructureTab(object_id=self.object_id)),
            ("Материалы", lambda: self.create_placeholder("Материалы")),
            ("Трудозатраты", lambda: self.create_placeholder("Трудозатраты")),
            ("Задачи", lambda: self.create_placeholder("Задачи")),
            ("Фото", lambda: self.create_placeholder("Фото")),
            ("Документы", lambda: self.create_placeholder("Документы")),
            ("График", lambda: self.create_placeholder("График")),
        ]

        for idx, (name, widget_factory) in enumerate(pages):
            btn = QPushButton(name)
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, i=idx: self.on_bottom_button_clicked(i))
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #1e1e2e;
                    color: #cccccc;
                    padding: 10px 12px;
                    border-radius: 5px;
                    border: none;
                    font-size: 12px;
                    min-width: 90px;
                    max-width: 130px;
                }
                QPushButton:checked {
                    background-color: #3a3a5c;
                    color: #ffffff;
                    font-weight: bold;
                }
                QPushButton:hover:!checked {
                    background-color: #2c2c44;
                }
            """)
            self.bottom_buttons.append(btn)
            self.bottom_buttons_layout.addWidget(btn)

            page = widget_factory()
            self.bottom_stack.addWidget(page)

        if self.bottom_buttons:
            self.bottom_buttons[0].setChecked(True)

    def on_bottom_button_clicked(self, index: int):
        """Обработчик клика на нижнюю кнопку"""
        self.bottom_stack.setCurrentIndex(index)
        for i, btn in enumerate(self.bottom_buttons):
            if i != index:
                btn.setChecked(False)

    def create_placeholder(self, name: str) -> QWidget:
        """Создать заглушку для страницы"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        label = QLabel(f'🚧 Вкладка "{name}"\n(будет добавлена в следующем шаге)')
        label.setStyleSheet('color: #666666; font-size: 14px;')
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)

        widget.setLayout(layout)
        return widget

    def get_status_display(self, status_value: str) -> str:
        """Получить отображаемый текст статуса"""
        return STATUS_REVERSE_MAP.get(status_value, status_value)

    def get_status_color(self, status_value: str) -> str:
        """Получить цвет для статуса"""
        colors = {
            'active': '#4CAF50',
            'completed': '#2196F3',
            'frozen': '#FF9800'
        }
        return colors.get(status_value, '#aaaaaa')

    def load_object_data(self):
        """Загрузить данные объекта"""
        try:
            self.object_data = self.api.get_object(self.object_id)

            self.title_input.setText(self.object_data.get('name', 'Объект'))

            self.info_widgets['address'].setText(self.object_data.get('address', 'Не указан'))
            self.info_widgets['total_area'].setText(f"{self.object_data.get('total_area', 0)} м²")
            self.info_widgets['useful_area'].setText(f"{self.object_data.get('useful_area', 0)} м²")

            start_date = self.object_data.get('start_date')
            self.info_widgets['start_date'].setText(start_date if start_date else 'Не указана')

            end_date = self.object_data.get('end_date')
            self.info_widgets['end_date'].setText(end_date if end_date else 'Не указан')

            # Статус — показываем русское название
            status = self.object_data.get('status', 'active')
            status_display = self.get_status_display(status)
            status_color = self.get_status_color(status)
            self.info_widgets['status'].setText(status_display)
            self.info_widgets['status'].setStyleSheet(f'color: {status_color}; font-size: 13px; font-weight: bold;')

            self.load_cost_data()

        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Не удалось загрузить данные объекта:\n{str(e)}')

    def load_cost_data(self):
        """Загрузить данные о стоимости"""
        try:
            cost_data = self.api.get_object_total_cost(self.object_id)

            materials = float(cost_data.get('total_materials', 0))
            labor = float(cost_data.get('total_labor', 0))
            total = float(cost_data.get('grand_total', 0))

            if self.materials_value:
                self.materials_value.setText(f"{materials:,.2f} ₽".replace(",", " "))
            if self.labor_value:
                self.labor_value.setText(f"{labor:,.2f} ₽".replace(",", " "))
            if self.total_value:
                self.total_value.setText(f"{total:,.2f} ₽".replace(",", " "))

        except Exception:
            if self.materials_value:
                self.materials_value.setText("0 ₽")
            if self.labor_value:
                self.labor_value.setText("0 ₽")
            if self.total_value:
                self.total_value.setText("0 ₽")

    def toggle_edit_mode(self):
        """Переключить режим редактирования"""
        self.is_editing = not self.is_editing

        for field_id, widget in self.info_widgets.items():
            widget.setVisible(not self.is_editing)

        for field_id, widget in self.info_inputs.items():
            widget.setVisible(self.is_editing)
            if self.is_editing and self.object_data:
                if field_id == 'start_date':
                    date_str = self.object_data.get('start_date')
                    if date_str:
                        try:
                            date = QDate.fromString(date_str, 'yyyy-MM-dd')
                            if date.isValid():
                                widget.setDate(date)
                            else:
                                widget.setDate(QDate.currentDate())
                        except:
                            widget.setDate(QDate.currentDate())
                elif field_id == 'end_date':
                    date_str = self.object_data.get('end_date')
                    if date_str:
                        try:
                            date = QDate.fromString(date_str, 'yyyy-MM-dd')
                            if date.isValid():
                                widget.setDate(date)
                            else:
                                widget.setDate(QDate.currentDate())
                        except:
                            widget.setDate(QDate.currentDate())
                elif field_id in ('total_area', 'useful_area'):
                    text = self.info_widgets[field_id].text()
                    number_str = text.replace(' м²', '').replace('м²', '').replace('м2', '').replace(' m2', '').strip()
                    try:
                        widget.setText(str(float(number_str)))
                    except:
                        widget.setText('0')
                elif field_id == 'status':
                    status_value = self.object_data.get('status', 'active')
                    status_display = self.get_status_display(status_value)
                    index = widget.findText(status_display)
                    if index >= 0:
                        widget.setCurrentIndex(index)
                else:
                    widget.setText(str(self.info_widgets[field_id].text()))

        self.edit_btn.setVisible(not self.is_editing)
        self.save_btn.setVisible(self.is_editing)
        self.cancel_btn.setVisible(self.is_editing)

    def save_object_data(self):
        """Сохранить изменения"""
        try:
            total_area_text = self.info_inputs['total_area'].text().strip()
            useful_area_text = self.info_inputs['useful_area'].text().strip()

            total_area_text = total_area_text.replace('м²', '').replace('м2', '').replace(' m2', '').strip()
            useful_area_text = useful_area_text.replace('м²', '').replace('м2', '').replace(' m2', '').strip()

            total_area = float(total_area_text) if total_area_text else 0
            useful_area = float(useful_area_text) if useful_area_text else 0

            # Получаем значение статуса из QComboBox
            status_display = self.info_inputs['status'].currentText()
            status_value = STATUS_MAP.get(status_display, 'active')

            data = {
                'name': self.title_input.text().strip(),
                'address': self.info_inputs['address'].text(),
                'status': status_value,
                'total_area': total_area,
                'useful_area': useful_area,
                'start_date': self.info_inputs['start_date'].date().toString('yyyy-MM-dd'),
                'end_date': self.info_inputs['end_date'].date().toString('yyyy-MM-dd')
            }

            reply = QMessageBox.question(
                self, 'Подтверждение',
                'Сохранить изменения?',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                self.api.update_object(self.object_id, data)
                QMessageBox.information(self, 'Успех', 'Данные объекта обновлены')
                self.load_object_data()
                self.toggle_edit_mode()

        except ValueError as e:
            QMessageBox.critical(self, 'Ошибка', f'Неверный формат числа:\n{str(e)}')
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Не удалось сохранить:\n{str(e)}')

    def save_object_name(self):
        """Сохранить изменённое название объекта"""
        try:
            new_name = self.title_input.text().strip()
            if not new_name:
                QMessageBox.warning(self, 'Внимание', 'Название не может быть пустым')
                return

            data = {
                'name': new_name,
                'address': self.object_data.get('address', ''),
                'status': self.object_data.get('status', 'active'),
                'total_area': float(self.object_data.get('total_area', 0)),
                'useful_area': float(self.object_data.get('useful_area', 0)),
                'start_date': self.object_data.get('start_date'),
                'end_date': self.object_data.get('end_date')
            }

            self.api.update_object(self.object_id, data)
            QMessageBox.information(self, 'Успех', 'Название обновлено')
            self.load_object_data()

        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Не удалось сохранить:\n{str(e)}')

    def cancel_edit(self):
        """Отменить редактирование"""
        self.toggle_edit_mode()

    def on_back(self):
        """Вернуться назад"""
        self.on_back_callback()