from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QPushButton,
    QHeaderView, QMessageBox, QMenu, QLineEdit, QApplication
)
from PyQt6.QtCore import Qt


class FullscreenTableDialog(QDialog):
    def __init__(self, parent, title: str, columns: list, data: list,
                 on_add=None, on_edit=None, on_delete=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setWindowState(Qt.WindowState.WindowMaximized)
        self.columns = columns
        self.data = data
        self.on_add = on_add
        self.on_edit = on_edit
        self.on_delete = on_delete
        
        self.key_mapping = {
            'Название': ['name', 'custom_name'],
            'Ед.': ['unit'],
            'Кол-во': ['quantity', 'hours'],
            'Цена': ['unit_price', 'hourly_rate'],
            'Сумма': ['total']
        }

        self.setStyleSheet("""
            QDialog { background-color: #1e1e2e; }
            QTableWidget {
                background-color: #2a2a3e; color: #ffffff;
                border: 1px solid #3a3a5c; gridline-color: #3a3a5c;
            }
            QTableWidget::item {
                padding: 10px; background-color: #2a2a3e; color: #ffffff;
                border: none; min-height: 35px;
            }
            QTableWidget::item:selected { background-color: #3a3a5c; color: white; border: none; }
            QHeaderView::section {
                background-color: #353550; color: #ffffff; padding: 12px; border: none;
                font-weight: bold; font-size: 13px; min-height: 40px;
            }
            QLineEdit {
                background-color: #2a2a3e; border: 1px solid #3a3a5c; border-radius: 4px;
                padding: 8px 12px; color: #ffffff; font-size: 13px;
            }
            QLineEdit:focus { border: 2px solid #2196F3; }
        """)

        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel(self.windowTitle())
        title.setStyleSheet('font-size: 20px; font-weight: bold; color: #2196F3;')
        layout.addWidget(title)

        # Верхняя панель
        top_layout = QHBoxLayout()
        
        # Поиск
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('🔍 Поиск по названию...')
        self.search_input.setFixedWidth(300)
        self.search_input.textChanged.connect(self.filter_table)
        self.search_input.returnPressed.connect(self.search_input.clearFocus)
        top_layout.addWidget(self.search_input)
        top_layout.addStretch()

        if self.on_add:
            add_btn = QPushButton('➕ Добавить')
            add_btn.setStyleSheet('padding: 10px 20px; font-size: 13px;')
            add_btn.setAutoDefault(False)
            add_btn.setDefault(False)
            add_btn.clicked.connect(self.handle_add)
            top_layout.addWidget(add_btn)

        if self.on_edit:
            edit_btn = QPushButton('✏️ Редактировать')
            edit_btn.setStyleSheet('padding: 10px 20px; font-size: 13px;')
            edit_btn.setAutoDefault(False)
            edit_btn.setDefault(False)
            edit_btn.clicked.connect(self.handle_edit)
            top_layout.addWidget(edit_btn)

        if self.on_delete:
            delete_btn = QPushButton('🗑️ Удалить')
            delete_btn.setStyleSheet('padding: 10px 20px; font-size: 13px; background-color: #f44336;')
            delete_btn.setAutoDefault(False)
            delete_btn.setDefault(False)
            delete_btn.clicked.connect(self.handle_delete)
            top_layout.addWidget(delete_btn)

        layout.addLayout(top_layout)

        # Таблица — СТАНДАРТНОЕ множественное выделение Qt
        self.table = QTableWidget()
        self.table.setColumnCount(len(self.columns))
        self.table.setHorizontalHeaderLabels(self.columns)
        self.table.setWordWrap(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        # ExtendedSelection = Ctrl+клик для toggle, Shift+клик для диапазона
        self.table.setSelectionMode(QTableWidget.SelectionMode.ExtendedSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(45)
        self.table.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        # Только подсчёт суммы — НЕ трогаем выделение!
        self.table.itemSelectionChanged.connect(self.update_selection_total)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)

        self.populate_table()
        layout.addWidget(self.table)

        # Лейбл с суммой выделенных
        self.selection_total_label = QLabel('Выделено: 0 строк, сумма: 0 ₽')
        self.selection_total_label.setStyleSheet('font-size: 14px; font-weight: bold; color: #4CAF50; padding: 10px; background-color: #2a2a3e; border-radius: 4px;')
        layout.addWidget(self.selection_total_label)

        self.setLayout(layout)

    def populate_table(self):
        self.table.setRowCount(len(self.data))
        for row, item in enumerate(self.data):
            for col, column_name in enumerate(self.columns):
                possible_keys = self.key_mapping.get(column_name, [column_name])
                value = ''
                for key in possible_keys:
                    if key in item:
                        value = item[key]
                        break
                
                if isinstance(value, (int, float)):
                    if column_name in ['Сумма', 'Цена']:
                        value = f"{value:,.2f} ₽".replace(",", " ")
                    elif column_name == 'Кол-во':
                        value = str(int(value)) if value == int(value) else f"{value:.2f}"
                
                cell = QTableWidgetItem(str(value))
                cell.setToolTip(str(value))
                self.table.setItem(row, col, cell)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

    def filter_table(self, search_text: str):
        search_text = search_text.lower()
        for row in range(self.table.rowCount()):
            name_item = self.table.item(row, 0)
            if name_item:
                self.table.setRowHidden(row, search_text not in name_item.text().lower())

    def update_selection_total(self):
        try:
            selected = self.table.selectedItems()
            if not selected:
                self.selection_total_label.setText('Выделено: 0 строк, сумма: 0 ₽')
                return
            
            rows = set(item.row() for item in selected)
            total = 0
            sum_col = len(self.columns) - 1
            
            for row in rows:
                item = self.table.item(row, sum_col)
                if item:
                    try:
                        total += float(item.text().replace(' ₽', '').replace(' ', '').replace(',', '.'))
                    except ValueError:
                        pass
            
            total_str = f"{int(total):,} ₽".replace(",", " ") if total == int(total) else f"{total:,.2f} ₽".replace(",", " ")
            self.selection_total_label.setText(f'Выделено: {len(rows)} строк, сумма: {total_str}')
        except RuntimeError:
            pass

    def handle_add(self):
        if self.on_add:
            try:
                if self.isVisible():
                    self.on_add()
            except RuntimeError:
                pass

    def handle_edit(self):
        if not self.on_edit:
            return
        try:
            if not self.isVisible():
                return
        except RuntimeError:
            return
        
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, 'Внимание', 'Выберите строку для редактирования')
            return
        
        try:
            self.on_edit()
        except RuntimeError:
            pass

    def handle_delete(self):
        if not self.on_delete:
            return
        try:
            if not self.isVisible():
                return
        except RuntimeError:
            return
        
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, 'Внимание', 'Выберите строки для удаления')
            return
        
        rows = sorted(set(item.row() for item in selected))
        count = len(rows)
        
        reply = QMessageBox.question(
            self, 'Подтверждение', f'Удалить {count} строк(и)?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.on_delete([self.data[r] for r in rows if r < len(self.data)])
            except RuntimeError:
                pass

    def show_context_menu(self, pos):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu { background-color: #2a2a3e; border: 1px solid #3a3a5c; color: #ffffff; }
            QMenu::item { padding: 8px 20px; }
            QMenu::item:selected { background-color: #1565C0; }
        """)
        if self.on_edit:
            menu.addAction('✏️ Редактировать', self.handle_edit)
        if self.on_delete:
            menu.addAction('️ Удалить выделенные', self.handle_delete)
        menu.exec(self.table.viewport().mapToGlobal(pos))

    def update_data(self, new_data: list):
        self.data = new_data
        self.populate_table()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
        else:
            super().keyPressEvent(event)