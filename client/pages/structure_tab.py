from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QStackedWidget, QTableWidget, QTableWidgetItem, QPushButton,
    QSplitter, QGroupBox, QHeaderView, QMessageBox, QMenu
)
from PyQt6.QtCore import Qt
from ..api_client import APIClient
from ..dialogs.material_dialog import MaterialDialog
from ..dialogs.labor_dialog import LaborDialog
from ..dialogs.fullscreen_table import FullscreenTableDialog


def format_number(value):
    if value == int(value):
        return str(int(value))
    return f"{value:.2f}"


def format_currency(value):
    if value == int(value):
        return f"{int(value):,} ₽".replace(",", " ")
    return f"{value:,.2f} ₽".replace(",", " ")


class StructureTab(QWidget):
    def __init__(self, object_id: int):
        super().__init__()
        self.object_id = object_id
        self.api = APIClient()
        self.structure_data = []
        self.init_ui()
        self.load_structure()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        title = QLabel('Структура работ')
        title.setStyleSheet('font-size: 16px; font-weight: bold; color: #2196F3;')
        layout.addWidget(title)

        self.sections_buttons_layout = QHBoxLayout()
        self.sections_buttons_layout.setSpacing(5)
        self.sections_buttons = []
        layout.addLayout(self.sections_buttons_layout)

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
        try:
            self.structure_data = self.api.get_object_structure(self.object_id)
            self.populate_sections()
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Не удалось загрузить структуру:\n{str(e)}')

    def populate_sections(self):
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
        self.sections_stack.setCurrentIndex(index)
        for i, btn in enumerate(self.sections_buttons):
            if i != index:
                btn.setChecked(False)

    def create_section_widget(self, section: dict) -> QWidget:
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
        stack.setCurrentIndex(index)
        for i, btn in enumerate(buttons):
            if i != index:
                btn.setChecked(False)

    def create_subsection_widget(self, subsection: dict, section_id: int) -> QWidget:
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

        layout.addWidget(splitter, 1)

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

        btn_layout = QHBoxLayout()
        add_btn = QPushButton('➕ Добавить')
        add_btn.setStyleSheet('padding: 8px; font-size: 12px;')
        add_btn.clicked.connect(lambda: self.add_material(subsection, section_id))
        btn_layout.addWidget(add_btn)
        btn_layout.addStretch()

        # ← ДОБАВИТЬ ЭТОТ БЛОК
        expand_btn = QPushButton('⛶')
        expand_btn.setFixedSize(30, 30)
        expand_btn.setToolTip('Развернуть на весь экран')
        expand_btn.setStyleSheet("""
            QPushButton {
                background-color: #1565C0;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 16px;
                font-weight: bold;
                padding: 0px;
            }
            QPushButton:hover {
                background-color: #0D47A1;
            }
        """)
        expand_btn.clicked.connect(lambda: self.open_fullscreen_materials(subsection))
        btn_layout.addWidget(expand_btn)

        layout.addLayout(btn_layout)

        table = QTableWidget()
        table.setColumnCount(6)
        table.setHorizontalHeaderLabels(['ID', 'Название', 'Ед.', 'Кол-во', 'Цена', 'Сумма'])

        materials = subsection.get('materials', [])
        table.setRowCount(len(materials))

        for row, mat in enumerate(materials):
            table.setItem(row, 0, QTableWidgetItem(str(mat.get('id', ''))))
            name_item = QTableWidgetItem(mat.get('name', ''))
            name_item.setToolTip(mat.get('name', ''))
            table.setItem(row, 1, name_item)
            table.setItem(row, 2, QTableWidgetItem(mat.get('unit', '')))
            qty = mat.get('quantity', 0)
            table.setItem(row, 3, QTableWidgetItem(format_number(qty)))
            price = mat.get('unit_price', 0)
            table.setItem(row, 4, QTableWidgetItem(format_currency(price)))
            total = mat.get('total', qty * price)
            table.setItem(row, 5, QTableWidgetItem(format_currency(total)))

        table.setColumnHidden(0, True)
        table.setWordWrap(True)
        table.resizeRowsToContents()
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.verticalHeader().setVisible(False)

        table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        table.customContextMenuRequested.connect(lambda pos, t=table, s=subsection: self.show_material_context_menu(pos, t, s))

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

        layout.addWidget(table, 1)
        group.setLayout(layout)
        return group

    def create_labor_table(self, subsection: dict, section_id: int) -> QGroupBox:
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

        btn_layout = QHBoxLayout()
        add_btn = QPushButton('➕ Добавить')
        add_btn.setStyleSheet('padding: 8px; font-size: 12px;')
        add_btn.clicked.connect(lambda: self.add_labor(subsection, section_id))
        btn_layout.addWidget(add_btn)
        btn_layout.addStretch()

        # ← ДОБАВИТЬ ЭТОТ БЛОК
        expand_btn = QPushButton('⛶')
        expand_btn.setFixedSize(30, 30)
        expand_btn.setToolTip('Развернуть на весь экран')
        expand_btn.setStyleSheet("""
            QPushButton {
                background-color: #1565C0;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 16px;
                font-weight: bold;
                padding: 0px;
            }
            QPushButton:hover {
                background-color: #0D47A1;
            }
        """)
        expand_btn.clicked.connect(lambda: self.open_fullscreen_labor(subsection))
        btn_layout.addWidget(expand_btn)

        layout.addLayout(btn_layout)

        table = QTableWidget()
        table.setColumnCount(6)
        table.setHorizontalHeaderLabels(['ID', 'Название', 'Ед.', 'Кол-во', 'Цена', 'Сумма'])

        labor_items = subsection.get('labor', [])
        table.setRowCount(len(labor_items))

        for row, labor in enumerate(labor_items):
            table.setItem(row, 0, QTableWidgetItem(str(labor.get('id', ''))))
            name_item = QTableWidgetItem(labor.get('name', ''))
            name_item.setToolTip(labor.get('name', ''))
            table.setItem(row, 1, name_item)
            table.setItem(row, 2, QTableWidgetItem(labor.get('unit', '')))
            hours = labor.get('hours', 0)
            table.setItem(row, 3, QTableWidgetItem(format_number(hours)))
            rate = labor.get('hourly_rate', 0)
            table.setItem(row, 4, QTableWidgetItem(format_currency(rate)))
            total = labor.get('total', hours * rate)
            table.setItem(row, 5, QTableWidgetItem(format_currency(total)))

        table.setColumnHidden(0, True)
        table.setWordWrap(True)
        table.resizeRowsToContents()
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.verticalHeader().setVisible(False)

        table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        table.customContextMenuRequested.connect(lambda pos, t=table, s=subsection: self.show_labor_context_menu(pos, t, s))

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

        layout.addWidget(table, 1)
        group.setLayout(layout)
        return group

    def show_material_context_menu(self, pos, table, subsection):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu { background-color: #2a2a3e; border: 1px solid #3a3a5c; color: #ffffff; }
            QMenu::item { padding: 8px 20px; color: #ffffff; }
            QMenu::item:selected { background-color: #2196F3; color: white; }
        """)
        edit_action = menu.addAction('✏️ Редактировать')
        delete_action = menu.addAction('🗑️ Удалить')
        action = menu.exec(table.viewport().mapToGlobal(pos))
        if action == edit_action:
            self.edit_material(table, subsection)
        elif action == delete_action:
            self.delete_material(table, subsection)

    def show_labor_context_menu(self, pos, table, subsection):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu { background-color: #2a2a3e; border: 1px solid #3a3a5c; color: #ffffff; }
            QMenu::item { padding: 8px 20px; color: #ffffff; }
            QMenu::item:selected { background-color: #2196F3; color: white; }
        """)
        edit_action = menu.addAction('✏️ Редактировать')
        delete_action = menu.addAction('🗑️ Удалить')
        action = menu.exec(table.viewport().mapToGlobal(pos))
        if action == edit_action:
            self.edit_labor(table, subsection)
        elif action == delete_action:
            self.delete_labor(table, subsection)

    def add_material(self, subsection: dict, section_id: int):
        dialog = MaterialDialog(self, title="Добавить материал")
        if dialog.exec() == 1 and dialog.validate():
            try:
                data = dialog.get_data()
                material_data = {
                    'object_id': self.object_id,
                    'subsection_id': subsection['id'],
                    'custom_name': data['name'],
                    'quantity': data['quantity'],
                    'unit_price': data['unit_price'],
                    'unit': data['unit']
                }
                self.api.create_material(material_data)
                QMessageBox.information(self, 'Успех', 'Материал добавлен')
                self.load_structure()
            except Exception as e:
                QMessageBox.critical(self, 'Ошибка', f'Не удалось добавить материал:\n{str(e)}')

    def edit_material(self, table, subsection: dict):
        selected_rows = table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, 'Внимание', 'Выберите материал для редактирования')
            return
        row = selected_rows[0].row()
        material_id = int(table.item(row, 0).text())
        material = next((m for m in subsection['materials'] if m.get('id') == material_id), None)
        if not material:
            QMessageBox.warning(self, 'Ошибка', 'Материал не найден')
            return
        dialog = MaterialDialog(self, material_data={
            'name': material.get('name', ''),
            'quantity': material.get('quantity', 0),
            'unit': material.get('unit', ''),
            'unit_price': material.get('unit_price', 0)
        }, title="Редактировать материал")
        if dialog.exec() == 1 and dialog.validate():
            try:
                data = dialog.get_data()
                update_data = {
                    'custom_name': data['name'],
                    'quantity': data['quantity'],
                    'unit_price': data['unit_price'],
                    'unit': data['unit']
                }
                self.api.update_material(material_id, update_data)
                QMessageBox.information(self, 'Успех', 'Материал обновлён')
                self.load_structure()
            except Exception as e:
                QMessageBox.critical(self, 'Ошибка', f'Не удалось обновить материал:\n{str(e)}')

    def delete_material(self, table, subsection: dict):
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
        dialog = LaborDialog(self, title="Добавить трудозатраты")
        if dialog.exec() == 1 and dialog.validate():
            try:
                data = dialog.get_data()
                labor_data = {
                    'object_id': self.object_id,
                    'subsection_id': subsection['id'],
                    'custom_name': data['name'],
                    'hours': data['hours'],
                    'hourly_rate': data['hourly_rate'],
                    'unit': data['unit']
                }
                self.api.create_labor(labor_data)
                QMessageBox.information(self, 'Успех', 'Трудозатраты добавлены')
                self.load_structure()
            except Exception as e:
                QMessageBox.critical(self, 'Ошибка', f'Не удалось добавить трудозатраты:\n{str(e)}')

    def edit_labor(self, table, subsection: dict):
        selected_rows = table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, 'Внимание', 'Выберите трудозатраты для редактирования')
            return
        row = selected_rows[0].row()
        labor_id = int(table.item(row, 0).text())
        labor = next((l for l in subsection['labor'] if l.get('id') == labor_id), None)
        if not labor:
            QMessageBox.warning(self, 'Ошибка', 'Трудозатраты не найдены')
            return
        dialog = LaborDialog(self, labor_data={
            'name': labor.get('name', ''),
            'hours': labor.get('hours', 0),
            'hourly_rate': labor.get('hourly_rate', 0),
            'unit': labor.get('unit', '')
        }, title="Редактировать трудозатраты")
        if dialog.exec() == 1 and dialog.validate():
            try:
                data = dialog.get_data()
                update_data = {
                    'custom_name': data['name'],
                    'hours': data['hours'],
                    'hourly_rate': data['hourly_rate'],
                    'unit': data['unit']
                }
                self.api.update_labor(labor_id, update_data)
                QMessageBox.information(self, 'Успех', 'Трудозатраты обновлены')
                self.load_structure()
            except Exception as e:
                QMessageBox.critical(self, 'Ошибка', f'Не удалось обновить трудозатраты:\n{str(e)}')

    def delete_labor(self, table, subsection: dict):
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
        QMessageBox.information(
            self,
            'Бригада',
            f"Подраздел: {subsection['name']}\n\n"
            f"Здесь будет список рабочих.\n"
            f"(Функционал в разработке)"
        )

    # ========== ПОЛНОЭКРАННЫЙ РЕЖИМ ==========

    def open_fullscreen_materials(self, subsection: dict):
        columns = ['Название', 'Ед.', 'Кол-во', 'Цена', 'Сумма']
        data = [{
            'id': m.get('id', 0),
            'name': m.get('name', ''),
            'unit': m.get('unit', ''),
            'quantity': m.get('quantity', 0),
            'unit_price': m.get('unit_price', 0),
            'total': m.get('total', m.get('quantity', 0) * m.get('unit_price', 0))
        } for m in subsection.get('materials', [])]

        def on_add():
            dlg = MaterialDialog(self, title="Добавить материал")
            if dlg.exec() == 1 and dlg.validate():
                d = dlg.get_data()
                try:
                    self.api.create_material({
                        'object_id': self.object_id,
                        'subsection_id': subsection['id'],
                        'custom_name': d['name'],
                        'quantity': d['quantity'],
                        'unit_price': d['unit_price'],
                        'unit': d['unit']
                    })
                    self._refresh_materials_table(subsection, dialog)
                except Exception as e:
                    QMessageBox.critical(self, 'Ошибка', str(e))

        def on_edit():
            rows = dialog.table.selectedItems()
            if not rows:
                return
            row = rows[0].row()
            mat_id = dialog.data[row].get('id')
            mat = next((m for m in subsection['materials'] if m.get('id') == mat_id), None)
            if not mat:
                return
            dlg = MaterialDialog(self, material_data={
                'name': mat.get('name', ''),
                'quantity': mat.get('quantity', 0),
                'unit': mat.get('unit', ''),
                'unit_price': mat.get('unit_price', 0)
            }, title="Редактировать материал")
            if dlg.exec() == 1 and dlg.validate():
                d = dlg.get_data()
                try:
                    self.api.update_material(mat_id, {
                        'custom_name': d['name'],
                        'quantity': d['quantity'],
                        'unit_price': d['unit_price'],
                        'unit': d['unit']
                    })
                    self._refresh_materials_table(subsection, dialog)
                except Exception as e:
                    QMessageBox.critical(self, 'Ошибка', str(e))

        def on_delete(items):
            for item in items:
                try:
                    self.api.delete_material(item.get('id'))
                except:
                    pass
            self._refresh_materials_table(subsection, dialog)

        dialog = FullscreenTableDialog(
            self, f"Материалы: {subsection['name']}", columns, data,
            on_add=on_add, on_edit=on_edit, on_delete=on_delete
        )

        try:
            dialog.exec()
            try:
                if self.isVisible() and self.parent() is not None:
                    self.load_structure()
            except RuntimeError:
                pass
        except RuntimeError:
            pass

    def open_fullscreen_labor(self, subsection: dict):
        columns = ['Название', 'Ед.', 'Кол-во', 'Цена', 'Сумма']
        data = [{
            'id': l.get('id', 0),
            'name': l.get('name', ''),
            'unit': l.get('unit', ''),
            'hours': l.get('hours', 0),
            'hourly_rate': l.get('hourly_rate', 0),
            'total': l.get('total', l.get('hours', 0) * l.get('hourly_rate', 0))
        } for l in subsection.get('labor', [])]

        def on_add():
            dlg = LaborDialog(self, title="Добавить трудозатраты")
            if dlg.exec() == 1 and dlg.validate():
                d = dlg.get_data()
                try:
                    self.api.create_labor({
                        'object_id': self.object_id,
                        'subsection_id': subsection['id'],
                        'custom_name': d['name'],
                        'hours': d['hours'],
                        'hourly_rate': d['hourly_rate'],
                        'unit': d['unit']
                    })
                    self._refresh_labor_table(subsection, dialog)
                except Exception as e:
                    QMessageBox.critical(self, 'Ошибка', str(e))

        def on_edit():
            rows = dialog.table.selectedItems()
            if not rows:
                return
            row = rows[0].row()
            lab_id = dialog.data[row].get('id')
            lab = next((l for l in subsection['labor'] if l.get('id') == lab_id), None)
            if not lab:
                return
            dlg = LaborDialog(self, labor_data={
                'name': lab.get('name', ''),
                'hours': lab.get('hours', 0),
                'hourly_rate': lab.get('hourly_rate', 0),
                'unit': lab.get('unit', '')
            }, title="Редактировать трудозатраты")
            if dlg.exec() == 1 and dlg.validate():
                d = dlg.get_data()
                try:
                    self.api.update_labor(lab_id, {
                        'custom_name': d['name'],
                        'hours': d['hours'],
                        'hourly_rate': d['hourly_rate'],
                        'unit': d['unit']
                    })
                    self._refresh_labor_table(subsection, dialog)
                except Exception as e:
                    QMessageBox.critical(self, 'Ошибка', str(e))

        def on_delete(items):
            for item in items:
                try:
                    self.api.delete_labor(item.get('id'))
                except:
                    pass
            self._refresh_labor_table(subsection, dialog)

        dialog = FullscreenTableDialog(
            self, f"Трудозатраты: {subsection['name']}", columns, data,
            on_add=on_add, on_edit=on_edit, on_delete=on_delete
        )

        try:
            dialog.exec()
            try:
                if self.isVisible() and self.parent() is not None:
                    self.load_structure()
            except RuntimeError:
                pass
        except RuntimeError:
            pass

    def _refresh_materials_table(self, subsection, dialog):
        try:
            items = self.api.get_object_materials(self.object_id)
            sub = [m for m in items if m.get('subsection_id') == subsection['id']]
            dialog.update_data([{
                'id': m.get('id', 0),
                'name': m.get('custom_name', ''),
                'unit': m.get('unit', 'шт'),
                'quantity': m.get('quantity', 0),
                'unit_price': m.get('unit_price', 0),
                'total': m.get('total', m.get('quantity', 0) * m.get('unit_price', 0))
            } for m in sub])
            subsection['materials'] = sub
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', str(e))

    def _refresh_labor_table(self, subsection, dialog):
        try:
            items = self.api.get_object_labor(self.object_id)
            sub = [l for l in items if l.get('subsection_id') == subsection['id']]
            dialog.update_data([{
                'id': l.get('id', 0),
                'name': l.get('custom_name', ''),
                'unit': l.get('unit', ''),
                'hours': l.get('hours', 0),
                'hourly_rate': l.get('hourly_rate', 0),
                'total': l.get('total', l.get('hours', 0) * l.get('hourly_rate', 0))
            } for l in sub])
            subsection['labor'] = sub
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', str(e))