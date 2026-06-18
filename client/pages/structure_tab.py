from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QStackedWidget, QTableWidget, QTableWidgetItem, QPushButton,
    QSplitter, QGroupBox, QHeaderView, QMessageBox,
    QFrame, QMenu
)
from PyQt6.QtCore import Qt
from ..api_client import APIClient
from ..dialogs.material_dialog import MaterialDialog
from ..dialogs.labor_dialog import LaborDialog


def format_number(value):
    """Форматировать число: убрать .00 если целое"""
    if value == int(value):
        return str(int(value))
    return f"{value:.2f}"


def format_currency(value):
    """Форматировать валюту: убрать .00 если целое"""
    if value == int(value):
        return f"{int(value):,} ₽".replace(",", " ")
    return f"{value:,.2f} ₽".replace(",", " ")


class StructureTab(QWidget):
    """Вкладка "Структура работ" объекта (с редактированием)"""
    
    def __init__(self, object_id: int):
        super().__init__()
        self.object_id = object_id
        self.api = APIClient()
        self.structure_data = []
        self.current_section_index = 0
        self.current_subsection_index = 0
        self.init_ui()
        self.load_structure()
    
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        
        # Заголовок
        title = QLabel('Структура работ')
        title.setStyleSheet('font-size: 16px; font-weight: bold; color: #2196F3;')
        layout.addWidget(title)
        
        # Кнопки разделов
        self.sections_buttons_layout = QHBoxLayout()
        self.sections_buttons_layout.setSpacing(5)
        self.sections_buttons = []
        layout.addLayout(self.sections_buttons_layout)
        
        # Контент разделов
        self.sections_stack = QStackedWidget()
        self.sections_stack.setStyleSheet("""
            QStackedWidget {
                background-color: #2a2a3e;
                border: 1px solid #3a3a5c;
                border-radius: 6px;
            }
        """)
        layout.addWidget(self.sections_stack, 1)
        
        self.setLayout(layout)
    
    def load_structure(self):
        """Загрузить структуру объекта"""
        try:
            self.structure_data = self.api.get_object_structure(self.object_id)
            self.populate_sections()
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Не удалось загрузить структуру:\n{str(e)}')
    
    def populate_sections(self):
        """Заполнить кнопки разделов и стек"""
        for btn in self.sections_buttons:
            btn.deleteLater()
        self.sections_buttons.clear()
        
        while self.sections_stack.count() > 0:
            widget = self.sections_stack.widget(0)
            self.sections_stack.removeWidget(widget)
            widget.deleteLater()
        
        for idx, section in enumerate(self.structure_data):
            btn = QPushButton(section['name'])
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, i=idx: self.on_section_clicked(i))
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #1e1e2e;
                    color: #cccccc;
                    padding: 10px 20px;
                    border-radius: 4px;
                    border: none;
                    font-size: 13px;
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
            self.sections_buttons.append(btn)
            self.sections_buttons_layout.addWidget(btn)
            
            section_widget = self.create_section_widget(section)
            self.sections_stack.addWidget(section_widget)
        
        if self.sections_buttons:
            self.sections_buttons[0].setChecked(True)
    
    def on_section_clicked(self, index: int):
        """Обработчик клика на кнопку раздела"""
        self.sections_stack.setCurrentIndex(index)
        for i, btn in enumerate(self.sections_buttons):
            if i != index:
                btn.setChecked(False)
    
    def create_section_widget(self, section: dict) -> QWidget:
        """Создать виджет раздела"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        cost_label = QLabel(f"Общая стоимость раздела: {format_currency(section.get('total', 0))}")
        cost_label.setStyleSheet('font-size: 14px; font-weight: bold; color: #FF9800;')
        layout.addWidget(cost_label)
        
        subsections_buttons_layout = QHBoxLayout()
        subsections_buttons_layout.setSpacing(5)
        
        subsections_stack = QStackedWidget()
        subsection_buttons_list = []
        
        for idx, subsection in enumerate(section.get('subsections', [])):
            btn = QPushButton(subsection['name'])
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, s=subsections_stack, i=idx, buttons=subsection_buttons_list: self.on_subsection_clicked(s, i, buttons))
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #1e1e2e;
                    color: #cccccc;
                    padding: 8px 15px;
                    border-radius: 4px;
                    border: none;
                    font-size: 12px;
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
            subsection_buttons_list.append(btn)
            subsections_buttons_layout.addWidget(btn)
            
            subsection_widget = self.create_subsection_widget(subsection, section['id'])
            subsections_stack.addWidget(subsection_widget)
        
        if subsection_buttons_list:
            subsection_buttons_list[0].setChecked(True)
        
        layout.addLayout(subsections_buttons_layout)
        layout.addWidget(subsections_stack, 1)
        
        widget.setLayout(layout)
        return widget
    
    def on_subsection_clicked(self, stack, index, buttons):
        """Обработчик клика на кнопку подраздела"""
        stack.setCurrentIndex(index)
        for i, btn in enumerate(buttons):
            if i != index:
                btn.setChecked(False)
    
    def create_subsection_widget(self, subsection: dict, section_id: int) -> QWidget:
        """Создать виджет подраздела с таблицами"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        title = QLabel(subsection['name'])
        title.setStyleSheet('font-size: 14px; font-weight: bold; color: #2196F3;')
        layout.addWidget(title)
        
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        materials_group = self.create_materials_table(subsection, section_id)
        splitter.addWidget(materials_group)
        
        labor_group = self.create_labor_table(subsection, section_id)
        splitter.addWidget(labor_group)
        
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)
        
        layout.addWidget(splitter)
        
        brigade_btn = QPushButton('Показать бригаду')
        brigade_btn.setFixedHeight(35)
        brigade_btn.clicked.connect(lambda: self.toggle_brigade(subsection))
        layout.addWidget(brigade_btn)
        
        total_label = QLabel(
            f"Итого: {format_currency(subsection.get('grand_total', 0))} "
            f"(Материалы: {format_currency(subsection.get('materials_total', 0))}, "
            f"Трудозатраты: {format_currency(subsection.get('labor_total', 0))}, "
            f"Длительность: {subsection.get('duration_days', 0)} дн.)"
        )
        total_label.setStyleSheet('font-size: 13px; font-weight: bold; color: #4CAF50;')
        layout.addWidget(total_label)
        
        widget.setLayout(layout)
        return widget
    
    def create_materials_table(self, subsection: dict, section_id: int) -> QGroupBox:
        """Создать таблицу материалов"""
        count = len(subsection.get('materials', []))
        group = QGroupBox(f"Материалы ({count})")
        group.setStyleSheet("""
            QGroupBox {
                background-color: #2a2a3e;
                border: 1px solid #3a3a5c;
                border-radius: 6px;
                padding: 10px;
                margin-top: 10px;
                font-weight: bold;
                color: #2196F3;
            }
            QGroupBox::title {
                color: #2196F3;
            }
        """)
        layout = QVBoxLayout()
        
        # Кнопка "Добавить"
        add_btn = QPushButton('➕ Добавить материал')
        add_btn.setStyleSheet('padding: 8px; font-size: 12px;')
        add_btn.clicked.connect(lambda: self.add_material(subsection, section_id))
        layout.addWidget(add_btn)
        
        # Таблица: ID, Название, Ед., Кол-во, Цена, Сумма (КАК В ТРУДОЗАТРАТАХ)
        table = QTableWidget()
        table.setColumnCount(6)
        table.setHorizontalHeaderLabels(['ID', 'Название', 'Ед.', 'Кол-во', 'Цена', 'Сумма'])
        
        materials = subsection.get('materials', [])
        table.setRowCount(len(materials))
        
        for row, mat in enumerate(materials):
            # ID (скрыт)
            table.setItem(row, 0, QTableWidgetItem(str(mat.get('id', ''))))
            
            # Название с tooltip
            name_item = QTableWidgetItem(mat.get('name', ''))
            name_item.setToolTip(mat.get('name', ''))
            table.setItem(row, 1, name_item)
            
            # Единица
            unit_item = QTableWidgetItem(mat.get('unit', ''))
            table.setItem(row, 2, unit_item)
            
            # Кол-во
            qty = mat.get('quantity', 0)
            qty_item = QTableWidgetItem(format_number(qty))
            table.setItem(row, 3, qty_item)
            
            # Цена за единицу
            price = mat.get('unit_price', 0)
            price_item = QTableWidgetItem(format_currency(price))
            table.setItem(row, 4, price_item)
            
            # Сумма
            total = mat.get('total', qty * price)
            total_item = QTableWidgetItem(format_currency(total))
            table.setItem(row, 5, total_item)
        
        # Скрываем колонку с ID
        table.setColumnHidden(0, True)
        
        # Включаем перенос текста
        table.setWordWrap(True)
        table.resizeRowsToContents()
        
        # Настройка заголовков
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.verticalHeader().setVisible(False)
        
        # Контекстное меню
        table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        table.customContextMenuRequested.connect(lambda pos, t=table, s=subsection: self.show_material_context_menu(pos, t, s))
        
        # Стили с приятным цветом выделения
        table.setStyleSheet("""
            QTableWidget {
                background-color: #2a2a3e;
                color: #ffffff;
                border: 1px solid #3a3a5c;
                gridline-color: #3a3a5c;
            }
            QTableWidget::item {
                padding: 5px;
                background-color: #2a2a3e;
                color: #ffffff;
            }
            QTableWidget::item:selected {
                background-color: #3a3a5c;
                color: white;
            }
            QHeaderView::section {
                background-color: #353550;
                color: #ffffff;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
        """)
        
        layout.addWidget(table)
        group.setLayout(layout)
        
        return group

    
    def create_labor_table(self, subsection: dict, section_id: int) -> QGroupBox:
        """Создать таблицу трудозатрат"""
        count = len(subsection.get('labor', []))
        group = QGroupBox(f"Трудозатраты ({count})")
        group.setStyleSheet("""
            QGroupBox {
                background-color: #2a2a3e;
                border: 1px solid #3a3a5c;
                border-radius: 6px;
                padding: 10px;
                margin-top: 10px;
                font-weight: bold;
                color: #2196F3;
            }
            QGroupBox::title {
                color: #2196F3;
            }
        """)
        layout = QVBoxLayout()
        
        # Кнопка "Добавить"
        add_btn = QPushButton('➕ Добавить трудозатраты')
        add_btn.setStyleSheet('padding: 8px; font-size: 12px;')
        add_btn.clicked.connect(lambda: self.add_labor(subsection, section_id))
        layout.addWidget(add_btn)
        
        # Таблица: ID, Название, Ед., Кол-во, Цена, Сумма
        table = QTableWidget()
        table.setColumnCount(6)
        table.setHorizontalHeaderLabels(['ID', 'Название', 'Ед.', 'Кол-во', 'Цена', 'Сумма'])
        
        labor_items = subsection.get('labor', [])
        table.setRowCount(len(labor_items))
        
        for row, labor in enumerate(labor_items):
            # ID (скрыт)
            table.setItem(row, 0, QTableWidgetItem(str(labor.get('id', ''))))
            
            # Название с tooltip
            name_item = QTableWidgetItem(labor.get('name', ''))
            name_item.setToolTip(labor.get('name', ''))
            table.setItem(row, 1, name_item)
            
            # Единица измерения
            unit_item = QTableWidgetItem(labor.get('unit', ''))
            table.setItem(row, 2, unit_item)
            
            # Количество
            hours = labor.get('hours', 0)
            hours_item = QTableWidgetItem(format_number(hours))
            table.setItem(row, 3, hours_item)
            
            # Цена (ставка)
            rate = labor.get('hourly_rate', 0)
            rate_item = QTableWidgetItem(format_currency(rate))
            table.setItem(row, 4, rate_item)
            
            # Сумма
            total = labor.get('total', hours * rate)
            total_item = QTableWidgetItem(format_currency(total))
            table.setItem(row, 5, total_item)
        
        # Скрываем колонку с ID
        table.setColumnHidden(0, True)
        
        # Включаем перенос текста
        table.setWordWrap(True)
        table.resizeRowsToContents()
        
        # Настройка заголовков
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.verticalHeader().setVisible(False)
        
        # Контекстное меню
        table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        table.customContextMenuRequested.connect(lambda pos, t=table, s=subsection: self.show_labor_context_menu(pos, t, s))
        
        # Стили с приятным цветом выделения
        table.setStyleSheet("""
            QTableWidget {
                background-color: #2a2a3e;
                color: #ffffff;
                border: 1px solid #3a3a5c;
                gridline-color: #3a3a5c;
            }
            QTableWidget::item {
                padding: 5px;
                background-color: #2a2a3e;
                color: #ffffff;
            }
            QTableWidget::item:selected {
                background-color: #3a3a5c;
                color: white;
            }
            QHeaderView::section {
                background-color: #353550;
                color: #ffffff;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
        """)
        
        layout.addWidget(table)
        group.setLayout(layout)
        
        return group
    
    def show_material_context_menu(self, pos, table, subsection):
        """Показать контекстное меню для материалов"""
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #2a2a3e;
                border: 1px solid #3a3a5c;
                color: #ffffff;
            }
            QMenu::item {
                padding: 8px 20px;
                color: #ffffff;
            }
            QMenu::item:selected {
                background-color: #2196F3;
                color: white;
            }
        """)
        
        edit_action = menu.addAction('✏️ Редактировать')
        delete_action = menu.addAction('🗑️ Удалить')
        
        action = menu.exec(table.viewport().mapToGlobal(pos))
        
        if action == edit_action:
            self.edit_material(table, subsection)
        elif action == delete_action:
            self.delete_material(table, subsection)
    
    def show_labor_context_menu(self, pos, table, subsection):
        """Показать контекстное меню для трудозатрат"""
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #2a2a3e;
                border: 1px solid #3a3a5c;
                color: #ffffff;
            }
            QMenu::item {
                padding: 8px 20px;
                color: #ffffff;
            }
            QMenu::item:selected {
                background-color: #2196F3;
                color: white;
            }
        """)
        
        edit_action = menu.addAction('✏️ Редактировать')
        delete_action = menu.addAction('🗑️ Удалить')
        
        action = menu.exec(table.viewport().mapToGlobal(pos))
        
        if action == edit_action:
            self.edit_labor(table, subsection)
        elif action == delete_action:
            self.delete_labor(table, subsection)
    
    def add_material(self, subsection: dict, section_id: int):
        """Добавить материал"""
        dialog = MaterialDialog(self, title="Добавить материал")
        if dialog.exec() == 1:
            if dialog.validate():
                try:
                    data = dialog.get_data()
                    material_data = {
                        'object_id': self.object_id,
                        'subsection_id': subsection['id'],
                        'custom_name': data['name'],
                        'quantity': data['quantity'],
                        'unit_price': data['unit_price']
                    }
                    self.api.create_material(material_data)
                    QMessageBox.information(self, 'Успех', 'Материал добавлен')
                    self.load_structure()
                except Exception as e:
                    QMessageBox.critical(self, 'Ошибка', f'Не удалось добавить материал:\n{str(e)}')
    
    def edit_material(self, table, subsection: dict):
        """Редактировать материал"""
        selected_rows = table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, 'Внимание', 'Выберите материал для редактирования')
            return
        
        row = selected_rows[0].row()
        material_id = int(table.item(row, 0).text())
        
        material = next((m for m in subsection['materials'] if m['id'] == material_id), None)
        if not material:
            QMessageBox.warning(self, 'Ошибка', 'Материал не найден')
            return
        
        dialog = MaterialDialog(self, material_data={
            'name': material['name'],
            'quantity': material['quantity'],
            'unit': material['unit'],
            'unit_price': material['unit_price']
        }, title="Редактировать материал")
        
        if dialog.exec() == 1:
            if dialog.validate():
                try:
                    data = dialog.get_data()
                    update_data = {
                        'custom_name': data['name'],
                        'quantity': data['quantity'],
                        'unit_price': data['unit_price']
                    }
                    self.api.update_material(material_id, update_data)
                    QMessageBox.information(self, 'Успех', 'Материал обновлён')
                    self.load_structure()
                except Exception as e:
                    QMessageBox.critical(self, 'Ошибка', f'Не удалось обновить материал:\n{str(e)}')
    
    def delete_material(self, table, subsection: dict):
        """Удалить материал"""
        selected_rows = table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, 'Внимание', 'Выберите материал для удаления')
            return
        
        reply = QMessageBox.question(
            self, 'Подтверждение',
            'Вы уверены, что хотите удалить этот материал?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            row = selected_rows[0].row()
            material_id = int(table.item(row, 0).text())
            
            try:
                self.api.delete_material(material_id)
                QMessageBox.information(self, 'Успех', 'Материал удалён')
                self.load_structure()
            except Exception as e:
                QMessageBox.critical(self, 'Ошибка', f'Не удалось удалить материал:\n{str(e)}')
    
    def add_labor(self, subsection: dict, section_id: int):
        """Добавить трудозатраты"""
        dialog = LaborDialog(self, title="Добавить трудозатраты")
        if dialog.exec() == 1:
            if dialog.validate():
                try:
                    data = dialog.get_data()
                    labor_data = {
                        'object_id': self.object_id,
                        'subsection_id': subsection['id'],
                        'custom_name': data['name'],
                        'hours': data['hours'],
                        'hourly_rate': data['hourly_rate'],
                        'unit': data['unit']  # ← ДОБАВИТЬ ЭТУ СТРОКУ
                    }
                    self.api.create_labor(labor_data)
                    QMessageBox.information(self, 'Успех', 'Трудозатраты добавлены')
                    self.load_structure()
                except Exception as e:
                    QMessageBox.critical(self, 'Ошибка', f'Не удалось добавить трудозатраты:\n{str(e)}')
    
    def edit_labor(self, table, subsection: dict):
        """Редактировать трудозатраты"""
        selected_rows = table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, 'Внимание', 'Выберите трудозатраты для редактирования')
            return
        
        row = selected_rows[0].row()
        labor_id = int(table.item(row, 0).text())
        
        labor = next((l for l in subsection['labor'] if l['id'] == labor_id), None)
        if not labor:
            QMessageBox.warning(self, 'Ошибка', 'Трудозатраты не найдены')
            return
        
        dialog = LaborDialog(self, labor_data={
            'name': labor['name'],
            'hours': labor['hours'],
            'hourly_rate': labor['hourly_rate'],
            'unit': labor.get('unit', '')  # ← ПРОВЕРИТЬ, ЧТО ПЕРЕДАЁТСЯ
        }, title="Редактировать трудозатраты")
        
        if dialog.exec() == 1:
            if dialog.validate():
                try:
                    data = dialog.get_data()
                    update_data = {
                        'custom_name': data['name'],
                        'hours': data['hours'],
                        'hourly_rate': data['hourly_rate'],
                        'unit': data['unit']  # ← ДОБАВИТЬ ЭТУ СТРОКУ
                    }
                    self.api.update_labor(labor_id, update_data)
                    QMessageBox.information(self, 'Успех', 'Трудозатраты обновлены')
                    self.load_structure()
                except Exception as e:
                    QMessageBox.critical(self, 'Ошибка', f'Не удалось обновить трудозатраты:\n{str(e)}')
    
    def delete_labor(self, table, subsection: dict):
        """Удалить трудозатраты"""
        selected_rows = table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, 'Внимание', 'Выберите трудозатраты для удаления')
            return
        
        reply = QMessageBox.question(
            self, 'Подтверждение',
            'Вы уверены, что хотите удалить эти трудозатраты?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            row = selected_rows[0].row()
            labor_id = int(table.item(row, 0).text())
            
            try:
                self.api.delete_labor(labor_id)
                QMessageBox.information(self, 'Успех', 'Трудозатраты удалены')
                self.load_structure()
            except Exception as e:
                QMessageBox.critical(self, 'Ошибка', f'Не удалось удалить трудозатраты:\n{str(e)}')
    
    def toggle_brigade(self, subsection: dict):
        """Показать информацию о бригаде"""
        QMessageBox.information(
            self,
            'Бригада',
            f"Подраздел: {subsection['name']}\n\n"
            f"Здесь будет список рабочих.\n"
            f"(Функционал в разработке)"
        )