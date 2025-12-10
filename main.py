"""
Это главный файл программы - тут всё начинается
"""
import customtkinter as ctk
from models.template_manager import TemplateManager
from views.main_window import MainWindow
from views.welcome_window import WelcomeWindow
from config import UI_CONFIG
from config.settings import PATHS


def main():
    """Основная функция - запускает программу"""
    # Ставим темную тему и синий цвет - так красивее
    ctk.set_appearance_mode(UI_CONFIG.APPEARANCE_MODE)
    ctk.set_default_color_theme(UI_CONFIG.COLOR_THEME)
    
    # Создаем главное окно программы
    root = ctk.CTk()
    
    # Проверяем первый раз запускается программа или нет
    if PATHS.is_first_run():
        # Если первый раз - показываем окно приветствия
        welcome = WelcomeWindow(root)
        root.wait_window(welcome)  # Ждем пока пользователь закроет окно приветствия
        
        # Создаем файл-метку что программа уже запускалась
        PATHS.mark_first_run_complete()
    
    # Создаем менеджер который будет работать с шаблонами
    template_manager = TemplateManager()
    
    # Создаем и показываем главное окно приложения
    app = MainWindow(root, template_manager)
    
    # Запускаем программу (тут она будет работать пока не закроем)
    root.mainloop()


if __name__ == "__main__":
    main()