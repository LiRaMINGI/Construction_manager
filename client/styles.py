DARK_THEME = """
QMainWindow {
    background-color: #1e1e2e;
}

QWidget {
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 12px;
    color: #ffffff;
}

QPushButton {
    background-color: #2196F3;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #1976D2;
}

QPushButton:pressed {
    background-color: #0D47A1;
}

QLineEdit, QTextEdit, QComboBox, QDateEdit, QSpinBox {
    border: 1px solid #3a3a5c;
    border-radius: 4px;
    padding: 6px;
    background-color: #2a2a3e;
    color: #ffffff;
    selection-background-color: #2196F3;
    selection-color: #ffffff;
}

QLineEdit:focus, QTextEdit:focus {
    border: 2px solid #2196F3;
}

QTableWidget {
    border: 1px solid #3a3a5c;
    border-radius: 4px;
    background-color: #2a2a3e;
    gridline-color: #3a3a5c;
    color: #ffffff;
}

QTableWidget::item {
    padding: 8px;
}

QTableWidget::item:selected {
    background-color: #2196F3;
    color: white;
}

QHeaderView::section {
    background-color: #2196F3;
    color: white;
    padding: 8px;
    border: none;
    font-weight: bold;
}

QLabel {
    color: #ffffff;
}

QGroupBox {
    border: 1px solid #3a3a5c;
    border-radius: 4px;
    margin-top: 10px;
    padding-top: 10px;
    font-weight: bold;
    color: #ffffff;
}

QGroupBox::title {
    color: #2196F3;
}

QTabWidget::pane {
    border: 1px solid #3a3a5c;
    border-radius: 4px;
}

QTabBar::tab {
    background-color: #2a2a3e;
    color: #ffffff;
    padding: 8px 16px;
    margin-right: 2px;
    border-radius: 4px 4px 0 0;
}

QTabBar::tab:selected {
    background-color: #2196F3;
    color: white;
}

QMenuBar {
    background-color: #2196F3;
    color: white;
}

QMenuBar::item:selected {
    background-color: #1976D2;
}

QStatusBar {
    background-color: #1e1e2e;
    color: #ffffff;
}

QDialog {
    background-color: #1e1e2e;
}

QMessageBox {
    background-color: #1e1e2e;
}

QTreeWidget {
    background-color: #2a2a3e;
    border: 1px solid #3a3a5c;
    border-radius: 4px;
    color: #ffffff;
}

QTreeWidget::item {
    padding: 5px;
}

QTreeWidget::item:selected {
    background-color: #2196F3;
    color: white;
}

QScrollArea {
    border: none;
    background-color: transparent;
}

QFrame {
    background-color: transparent;
}
"""

LIGHT_THEME = """
QMainWindow {
    background-color: #f5f5f5;
}

QWidget {
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 12px;
    color: #333333;
}

QPushButton {
    background-color: #2196F3;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #1976D2;
}

QPushButton:pressed {
    background-color: #0D47A1;
}

QLineEdit, QTextEdit, QComboBox, QDateEdit, QSpinBox {
    border: 1px solid #dddddd;
    border-radius: 4px;
    padding: 6px;
    background-color: #ffffff;
    color: #000000;
    selection-background-color: #2196F3;
    selection-color: #ffffff;
}

QLineEdit:focus, QTextEdit:focus {
    border: 2px solid #2196F3;
}

QTableWidget {
    border: 1px solid #dddddd;
    border-radius: 4px;
    background-color: #ffffff;
    gridline-color: #e0e0e0;
    color: #000000;
}

QTableWidget::item {
    padding: 8px;
}

QTableWidget::item:selected {
    background-color: #2196F3;
    color: white;
}

QHeaderView::section {
    background-color: #2196F3;
    color: white;
    padding: 8px;
    border: none;
    font-weight: bold;
}

QLabel {
    color: #333333;
}

QGroupBox {
    border: 1px solid #dddddd;
    border-radius: 4px;
    margin-top: 10px;
    padding-top: 10px;
    font-weight: bold;
    color: #333333;
}

QGroupBox::title {
    color: #2196F3;
}

QTabWidget::pane {
    border: 1px solid #dddddd;
    border-radius: 4px;
}

QTabBar::tab {
    background-color: #e0e0e0;
    color: #333333;
    padding: 8px 16px;
    margin-right: 2px;
    border-radius: 4px 4px 0 0;
}

QTabBar::tab:selected {
    background-color: #2196F3;
    color: white;
}

QMenuBar {
    background-color: #2196F3;
    color: white;
}

QMenuBar::item:selected {
    background-color: #1976D2;
}

QStatusBar {
    background-color: #f5f5f5;
    color: #666666;
}

QDialog {
    background-color: #f5f5f5;
}

QMessageBox {
    background-color: #f5f5f5;
}

QTreeWidget {
    background-color: #ffffff;
    border: 1px solid #dddddd;
    border-radius: 4px;
    color: #000000;
}

QTreeWidget::item {
    padding: 5px;
}

QTreeWidget::item:selected {
    background-color: #2196F3;
    color: white;
}

QScrollArea {
    border: none;
    background-color: transparent;
}

QFrame {
    background-color: transparent;
}
"""

def get_stylesheet(theme: str = "dark") -> str:
    """Получить таблицу стилей для темы"""
    if theme == "light":
        return LIGHT_THEME
    return DARK_THEME