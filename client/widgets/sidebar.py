from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel, QFrame
from PyQt6.QtCore import Qt, pyqtSignal

class Sidebar(QWidget):
    """Боковая панель навигации"""
    
    navigation_requested = pyqtSignal(str)  # Сигнал для переключения страниц
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(220)  # Уменьшил ширину
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(5)  # Уменьшил отступы
        layout.setContentsMargins(10, 20, 10, 20)
        
        # Логотип
        logo = QLabel('🏗️ TGI Manager')
        logo.setStyleSheet('font-size: 18px; font-weight: bold; color: #2196F3;')
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(logo)
        
        layout.addSpacing(20)  # Уменьшил отступ
        
        # Кнопки навигации
        self.buttons = {}
        
        nav_items = [
            ('objects', '📁 Объекты'),
            ('workers', '👥 Работники'),
            ('reports', '📊 Отчёты'),
            ('calendar', '📅 Календарь'),
            ('settings', '⚙️ Настройки'),
        ]
        
        for page_name, display_name in nav_items:
            btn = QPushButton(display_name)
            btn.setFixedHeight(45)
            btn.setStyleSheet("""
                QPushButton {
                    text-align: left;
                    padding-left: 20px;
                    border-radius: 8px;
                    background-color: transparent;
                    font-size: 14px;
                    font-weight: 500;
                }
                QPushButton:hover {
                    background-color: rgba(33, 150, 243, 0.1);
                }
                QPushButton:checked {
                    background-color: #2196F3;
                }
            """)
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, name=page_name: self.on_button_clicked(name))
            
            self.buttons[page_name] = btn
            layout.addWidget(btn)
        
        layout.addStretch()
        
        # Разделитель
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet('background-color: #3a3a5c;')
        layout.addWidget(line)
        
        # Профиль пользователя
        self.user_label = QLabel('👤 Администратор')
        self.user_label.setStyleSheet('padding: 10px; font-size: 13px;')
        self.user_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.user_label)
        
        self.setLayout(layout)
    
    def on_button_clicked(self, page_name: str):
        """Обработчик нажатия кнопки"""
        for name, btn in self.buttons.items():
            if name != page_name:
                btn.setChecked(False)
        
        self.navigation_requested.emit(page_name)
    
    def set_active_page(self, page_name: str):
        """Установить активную страницу"""
        for name, btn in self.buttons.items():
            btn.setChecked(name == page_name)