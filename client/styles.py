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
    background-color: #1565C0;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #0D47A1;
}

QPushButton:pressed {
    background-color: #083066;
}

QLineEdit, QTextEdit, QComboBox, QDateEdit, QSpinBox, QDoubleSpinBox {
    border: 1px solid #3a3a5c;
    border-radius: 4px;
    padding: 6px;
    background-color: #2a2a3e;
    color: #ffffff;
    selection-background-color: #1565C0;
    selection-color: #ffffff;
}

QLineEdit:focus, QTextEdit:focus, QDoubleSpinBox:focus, QDateEdit:focus {
    border: 2px solid #1565C0;
    outline: none;
}

QTableWidget {
    border: 1px solid #3a3a5c;
    border-radius: 4px;
    background-color: #2a2a3e;
    gridline-color: #3a3a5c;
    color: #ffffff;
    outline: none;
}

QTableWidget::item {
    padding: 8px;
    background-color: #2a2a3e;
    color: #ffffff;
    border: none;
    outline: none;
}

QTableWidget::item:selected {
    background-color: #3a3a5c;
    color: white;
    border: none;
    outline: none;
}

QTableWidget::item:focus {
    border: none;
    outline: none;
}

QHeaderView::section {
    background-color: #353550;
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
    background-color: #1565C0;
    color: white;
}

QMenuBar {
    background-color: #1565C0;
    color: white;
}

QMenuBar::item:selected {
    background-color: #0D47A1;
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
    background-color: #3a3a5c;
    color: white;
}

QScrollArea {
    border: none;
    background-color: transparent;
}

QFrame {
    background-color: transparent;
}

QMenu {
    background-color: #2a2a3e;
    border: 1px solid #3a3a5c;
    border-radius: 4px;
    padding: 5px;
    color: #ffffff;
}

QMenu::item {
    padding: 8px 20px;
    background-color: transparent;
    color: #ffffff;
}

QMenu::item:selected {
    background-color: #1565C0;
    color: white;
}

QMenu::separator {
    height: 1px;
    background-color: #3a3a5c;
    margin: 5px 0;
}

QMenu::item:disabled {
    color: #666666;
}

/* Убираем пунктирный фокус везде */
QTableWidget:focus {
    outline: none;
}

QTableWidget::item:focus {
    border: none;
    outline: none;
}

QPushButton:focus {
    outline: none;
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
    background-color: #1565C0;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #0D47A1;
}

QPushButton:pressed {
    background-color: #083066;
}

QLineEdit, QTextEdit, QComboBox, QDateEdit, QSpinBox, QDoubleSpinBox {
    border: 1px solid #dddddd;
    border-radius: 4px;
    padding: 6px;
    background-color: #ffffff;
    color: #000000;
    selection-background-color: #1565C0;
    selection-color: #ffffff;
}

QLineEdit:focus, QTextEdit:focus, QDoubleSpinBox:focus, QDateEdit:focus {
    border: 2px solid #1565C0;
    outline: none;
}

QTableWidget {
    border: 1px solid #dddddd;
    border-radius: 4px;
    background-color: #ffffff;
    gridline-color: #e0e0e0;
    color: #000000;
    outline: none;
}

QTableWidget::item {
    padding: 8px;
    border: none;
    outline: none;
}

QTableWidget::item:selected {
    background-color: #3a3a5c;
    color: white;
    border: none;
    outline: none;
}

QTableWidget::item:focus {
    border: none;
    outline: none;
}

QHeaderView::section {
    background-color: #353550;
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
    color: #1565C0;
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
    background-color: #1565C0;
    color: white;
}

QMenuBar {
    background-color: #1565C0;
    color: white;
}

QMenuBar::item:selected {
    background-color: #0D47A1;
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
    background-color: #3a3a5c;
    color: white;
}

QScrollArea {
    border: none;
    background-color: transparent;
}

QFrame {
    background-color: transparent;
}

QMenu {
    background-color: #ffffff;
    border: 1px solid #dddddd;
    border-radius: 4px;
    padding: 5px;
    color: #333333;
}

QMenu::item {
    padding: 8px 20px;
    background-color: transparent;
    color: #333333;
}

QMenu::item:selected {
    background-color: #1565C0;
    color: white;
}

QMenu::separator {
    height: 1px;
    background-color: #e0e0e0;
    margin: 5px 0;
}

QMenu::item:disabled {
    color: #999999;
}

QTableWidget:focus {
    outline: none;
}

QTableWidget::item:focus {
    border: none;
    outline: none;
}

QPushButton:focus {
    outline: none;
}
"""


def get_stylesheet(theme: str = "dark") -> str:
    """Получить таблицу стилей для темы"""
    if theme == "light":
        return LIGHT_THEME
    return DARK_THEME