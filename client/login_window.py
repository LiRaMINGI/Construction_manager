from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit, 
    QPushButton, QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import traceback

class LoginWindow(QWidget):
    def __init__(self, main_window_callback):
        super().__init__()
        self.main_window_callback = main_window_callback
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle('TGI Construction Manager - Вход')
        # Увеличил высоту окна
        self.setFixedSize(400, 520)
        
        # Тёмная тема
        self.setStyleSheet("""
            QWidget {
                background-color: #1e1e2e;
                color: #ffffff;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QLabel {
                color: #ffffff;
            }
            QLineEdit {
                background-color: #2a2a3e;
                border: 1px solid #3a3a5c;
                border-radius: 6px;
                padding: 10px 12px;
                color: #ffffff;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 2px solid #2196F3;
            }
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton#exitBtn {
                background-color: #3a3a5c;
            }
            QPushButton#exitBtn:hover {
                background-color: #4a4a6c;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(35, 35, 35, 35)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Заголовок
        title = QLabel('🏗️ TGI Construction Manager')
        title.setFont(QFont('Arial', 18, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet('color: #2196F3; font-size: 20px;')
        layout.addWidget(title)
        
        subtitle = QLabel('Система управления строительными проектами')
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet('color: #aaaaaa; font-size: 11px;')
        layout.addWidget(subtitle)
        
        layout.addSpacing(25)
        
        # Подпись "Логин"
        login_label = QLabel('👤 Логин')
        login_label.setStyleSheet('color: #cccccc; font-size: 12px; font-weight: bold;')
        layout.addWidget(login_label)
        
        # Поле логина
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText('Введите ваш логин')
        self.username_input.setMinimumHeight(40)
        layout.addWidget(self.username_input)
        
        layout.addSpacing(8)
        
        # Подпись "Пароль"
        password_label = QLabel('🔒 Пароль')
        password_label.setStyleSheet('color: #cccccc; font-size: 12px; font-weight: bold;')
        layout.addWidget(password_label)
        
        # Поле пароля
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText('Введите ваш пароль')
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setMinimumHeight(40)
        layout.addWidget(self.password_input)
        
        layout.addSpacing(20)
        
        # Кнопка входа (уменьшил padding)
        login_btn = QPushButton('🚪 Войти')
        login_btn.setMinimumHeight(42)
        login_btn.clicked.connect(self.login)
        layout.addWidget(login_btn)
        
        # Кнопка выхода
        exit_btn = QPushButton('❌ Выйти')
        exit_btn.setObjectName('exitBtn')
        exit_btn.setMinimumHeight(42)
        exit_btn.clicked.connect(self.close)
        layout.addWidget(exit_btn)
        
        # Подсказка внизу
        hint = QLabel('ℹ️ Регистрация пока недоступна. Обратитесь к администратору.')
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint.setStyleSheet('color: #666666; font-size: 9px; margin-top: 15px;')
        hint.setWordWrap(True)
        layout.addWidget(hint)
        
        self.setLayout(layout)
    
    def login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        
        if username and password:
            try:
                self.main_window_callback(username)
                self.close()
            except Exception as e:
                error_msg = f"Ошибка при открытии главного окна:\n{str(e)}\n\n{traceback.format_exc()}"
                QMessageBox.critical(self, 'Критическая ошибка', error_msg)
        else:
            QMessageBox.warning(self, 'Ошибка', 'Введите логин и пароль')