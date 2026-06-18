import sys
from PyQt6.QtWidgets import QApplication
from .login_window import LoginWindow
from .app import MainWindow
from . import styles

def main():
    app = QApplication(sys.argv)
    
    # Применяем тёмную тему по умолчанию
    app.setStyleSheet(styles.DARK_THEME)
    
    # Функция открытия главного окна после входа
    def on_login(username: str):
        window = MainWindow(username=username)
        window.show()  # showMaximized() вызывается автоматически в showEvent
    
    # Показываем окно входа
    login = LoginWindow(main_window_callback=on_login)
    login.show()
    
    sys.exit(app.exec())

if __name__ == '__main__':
    main()