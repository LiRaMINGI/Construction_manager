from PyQt6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QStackedWidget
from .widgets.sidebar import Sidebar
from .pages.objects_list import ObjectsListPage
from . import styles

class MainWindow(QMainWindow):
    """Главное окно приложения"""
    
    def __init__(self, username: str = "Администратор"):
        super().__init__()
        self.username = username
        self.current_theme = "dark"
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle(f'TGI Construction Manager - {self.username}')
        # Устанавливаем начальный размер (будет переопределено showMaximized)
        self.setGeometry(100, 100, 1400, 900)
        
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Основной layout
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        central_widget.setLayout(main_layout)
        
        # Боковая панель
        self.sidebar = Sidebar()
        self.sidebar.navigation_requested.connect(self.navigate_to_page)
        main_layout.addWidget(self.sidebar)
        
        # Область контента
        content_area = QWidget()
        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_area.setLayout(content_layout)
        
        # Стек страниц
        self.stack = QStackedWidget()
        content_layout.addWidget(self.stack)
        
        main_layout.addWidget(content_area, 1)
        
        # Создаём страницы
        self.create_pages()
        
        # Применяем тему
        self.apply_theme()
        
        # Строка состояния
        self.statusBar().showMessage('Готов к работе')
    
    def create_pages(self):
        """Создать все страницы"""
        # Страница объектов
        self.objects_page = ObjectsListPage(on_object_double_click=self.open_object_detail)
        self.stack.addWidget(self.objects_page)
        
        # Заглушки для других страниц
        self.workers_page = QWidget()
        self.stack.addWidget(self.workers_page)
        
        self.reports_page = QWidget()
        self.stack.addWidget(self.reports_page)
        
        self.calendar_page = QWidget()
        self.stack.addWidget(self.calendar_page)
        
        self.settings_page = QWidget()
        self.stack.addWidget(self.settings_page)
    
    def navigate_to_page(self, page_name: str):
        """Переключение между страницами"""
        pages = {
            'objects': 0,
            'workers': 1,
            'reports': 2,
            'calendar': 3,
            'settings': 4
        }
        
        if page_name in pages:
            self.stack.setCurrentIndex(pages[page_name])
            self.sidebar.set_active_page(page_name)
    
    def open_object_detail(self, obj):
        """Открыть детали объекта (будет реализовано)"""
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.information(
            self, 
            'Объект', 
            f'Открываем объект:\n{obj.get("name")}\nID: {obj.get("id")}'
        )
    
    def apply_theme(self):
        """Применить текущую тему"""
        from PyQt6.QtWidgets import QApplication
        app = QApplication.instance()
        if app:
            stylesheet = styles.get_stylesheet(self.current_theme)
            app.setStyleSheet(stylesheet)
    
    def toggle_theme(self):
        """Переключить тему"""
        self.current_theme = "light" if self.current_theme == "dark" else "dark"
        self.apply_theme()
    
    def showEvent(self, event):
        """Показать окно в полноэкранном режиме"""
        super().showEvent(event)
        self.showMaximized()  # Разворачиваем на весь экран