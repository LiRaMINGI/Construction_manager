from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
    QTableWidgetItem, QPushButton, QLabel, QMessageBox,
    QHeaderView, QLineEdit
)
from PyQt6.QtCore import Qt
from ..api_client import APIClient


class ObjectsListPage(QWidget):
    """Страница списка объектов"""
    
    def __init__(self, on_object_double_click):
        super().__init__()
        self.api = APIClient()
        self.on_object_double_click = on_object_double_click
        self.current_objects = []
        self.init_ui()
        self.load_objects()
    
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Заголовок
        header = QLabel('📁 Управление объектами')
        header.setStyleSheet('font-size: 24px; font-weight: bold; color: #2196F3;')
        layout.addWidget(header)
        
        # Панель управления
        control_panel = QHBoxLayout()
        
        # Поиск
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('🔍 Поиск объекта...')
        self.search_input.setFixedWidth(300)
        self.search_input.setStyleSheet("""
            QLineEdit {
                padding: 8px 12px;
                font-size: 13px;
                border-radius: 6px;
                background-color: #2a2a3e;
                color: #ffffff;
                border: 1px solid #3a3a5c;
            }
            QLineEdit:focus {
                border: 2px solid #2196F3;
            }
        """)
        self.search_input.textChanged.connect(self.filter_objects)
        control_panel.addWidget(self.search_input)
        
        control_panel.addStretch()
        
        # Кнопки
        add_btn = QPushButton('➕ Добавить объект')
        add_btn.setStyleSheet('padding: 10px 20px; font-size: 13px;')
        add_btn.clicked.connect(self.add_object)
        control_panel.addWidget(add_btn)
        
        refresh_btn = QPushButton('🔄 Обновить')
        refresh_btn.setStyleSheet('padding: 10px 20px; font-size: 13px;')
        refresh_btn.clicked.connect(self.load_objects)
        control_panel.addWidget(refresh_btn)
        
        layout.addLayout(control_panel)
        
        # Таблица объектов
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            'ID', 'Название', 'Адрес', 'Статус', 
            'Общая пл.', 'Полезная пл.', 'Начало', 'Конец'
        ])
        
        # Стили таблицы (единообразные с материалами и трудозатратами)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #2a2a3e;
                color: #ffffff;
                border: 1px solid #3a3a5c;
                gridline-color: #3a3a5c;
            }
            QTableWidget::item {
                padding: 10px;
                background-color: #2a2a3e;
                color: #ffffff;
                min-height: 35px;
                border: none;  /* ← ДОБАВИТЬ */
            }
            QTableWidget::item:selected {
                background-color: #3a3a5c;
                color: white;
                border: none;  /* ← ДОБАВИТЬ */
            }
            QTableWidget::item:focus {
                border: none;  /* ← ДОБАВИТЬ - убирает пунктир */
                outline: none;  /* ← ДОБАВИТЬ */
            }
            QHeaderView::section {
                background-color: #353550;
                color: #ffffff;
                padding: 12px;
                border: none;
                font-weight: bold;
                font-size: 13px;
                min-height: 40px;
            }
        """)
        
        # Настройка таблицы
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        
        # Устанавливаем ширину колонок
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)  # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # Название
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)  # Адрес
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)  # Статус
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)  # Общая пл.
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)  # Полезная пл.
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)  # Начало
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.Fixed)  # Конец
        
        # Устанавливаем конкретные ширины
        self.table.setColumnWidth(0, 60)   # ID
        self.table.setColumnWidth(3, 100)  # Статус
        self.table.setColumnWidth(4, 110)  # Общая пл.
        self.table.setColumnWidth(5, 120)  # Полезная пл.
        self.table.setColumnWidth(6, 120)  # Начало
        self.table.setColumnWidth(7, 120)  # Конец
        
        # Высота строк
        self.table.verticalHeader().setDefaultSectionSize(45)
        self.table.verticalHeader().setVisible(False)  # Скрываем вертикальный заголовок
        
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.doubleClicked.connect(self.on_double_click)
        
        # Включаем подсказки при наведении
        self.table.setMouseTracking(True)
        self.table.cellEntered.connect(self.show_tooltip)
        
        layout.addWidget(self.table)
        
        self.setLayout(layout)
    
    def show_tooltip(self, row, column):
        """Показать tooltip при наведении на ячейку"""
        item = self.table.item(row, column)
        if item:
            self.table.setToolTip(item.text())
    
    def load_objects(self):
        """Загрузить объекты из API"""
        try:
            self.current_objects = self.api.get_objects()
            self.populate_table(self.current_objects)
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Не удалось загрузить объекты:\n{str(e)}')
    
    def populate_table(self, objects):
        """Заполнить таблицу объектами"""
        self.table.setRowCount(len(objects))
        
        for row, obj in enumerate(objects):
            # ID
            id_item = QTableWidgetItem(str(obj.get('id', '')))
            id_item.setToolTip(f'ID объекта: {obj.get("id", "")}')
            self.table.setItem(row, 0, id_item)
            
            # Название
            name_item = QTableWidgetItem(obj.get('name', ''))
            name_item.setToolTip(obj.get('name', ''))
            self.table.setItem(row, 1, name_item)
            
            # Адрес (с полным текстом в tooltip)
            address_item = QTableWidgetItem(obj.get('address', ''))
            address_item.setToolTip(obj.get('address', ''))
            self.table.setItem(row, 2, address_item)
            
            # Статус
            status_item = QTableWidgetItem(obj.get('status', ''))
            status_item.setToolTip(f'Статус: {obj.get("status", "")}')
            self.table.setItem(row, 3, status_item)
            
            # Общая площадь
            total_area_item = QTableWidgetItem(str(obj.get('total_area', '')))
            total_area_item.setToolTip(f'Общая площадь: {obj.get("total_area", "")} м²')
            self.table.setItem(row, 4, total_area_item)
            
            # Полезная площадь
            useful_area_item = QTableWidgetItem(str(obj.get('useful_area', '')))
            useful_area_item.setToolTip(f'Полезная площадь: {obj.get("useful_area", "")} м²')
            self.table.setItem(row, 5, useful_area_item)
            
            # Начало
            start_item = QTableWidgetItem(obj.get('start_date', ''))
            start_item.setToolTip(f'Начало работ: {obj.get("start_date", "")}')
            self.table.setItem(row, 6, start_item)
            
            # Конец
            end_item = QTableWidgetItem(obj.get('end_date', ''))
            end_item.setToolTip(f'Окончание работ: {obj.get("end_date", "")}')
            self.table.setItem(row, 7, end_item)
    
    def filter_objects(self, search_text: str):
        """Фильтрация объектов"""
        if not search_text:
            self.populate_table(self.current_objects)
            return
        
        filtered = [
            obj for obj in self.current_objects
            if search_text.lower() in obj.get('name', '').lower() or
               search_text.lower() in obj.get('address', '').lower()
        ]
        self.populate_table(filtered)
    
    def on_double_click(self):
        """Обработка двойного клика"""
        selected_rows = self.table.selectedItems()
        if not selected_rows:
            return
        
        row = selected_rows[0].row()
        obj_id = int(self.table.item(row, 0).text())
        obj = next((o for o in self.current_objects if o.get('id') == obj_id), None)
        
        if obj:
            self.on_object_double_click(obj)
    
    def add_object(self):
        """Добавить объект (заглушка)"""
        QMessageBox.information(self, 'Инфо', 'Форма добавления объекта будет в следующем шаге')