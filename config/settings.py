"""
Тут хранятся все настройки программы - пути к файлам, названия и т.д.
"""
import os
from pathlib import Path

# Базовые настройки программы
APP_NAME = "Template Helper"
APP_TITLE_PANEL = "TitlePanel"
APP_AUTHOR = "Created by Nostro"

# Все пути к файлам в одном месте
class PATHS:
    """Тут собраны пути ко всем файлам которые нужны программе"""
    # Папка где храним данные пользователя (в AppData)
    APP_DATA_DIR = os.path.join(os.getenv('APPDATA'), 'Helper')
    
    # Файлы с шаблонами (отдельно для клиентов и коллег)
    TEMPLATES_CLIENTS = os.path.join(APP_DATA_DIR, "templates_clients.json")
    TEMPLATES_COLLEAGUES = os.path.join(APP_DATA_DIR, "templates_colleagues.json")
    
    # Разные служебные файлы
    VERSION_FILE = "version.json"
    ICON_FILE = "icon.ico"
    FIRST_RUN_FLAG = os.path.join(APP_DATA_DIR, ".first_run_complete")  # Файл-флаг что программа уже запускалась
    
    @staticmethod
    def is_first_run():
        """Проверяем первый раз запускается программа или нет"""
        return not os.path.exists(PATHS.FIRST_RUN_FLAG)
    
    @staticmethod
    def mark_first_run_complete():
        """Создаем файл-метку что программа уже запускалась"""
        os.makedirs(PATHS.APP_DATA_DIR, exist_ok=True)  # Создаем папку если ее еще нет
        Path(PATHS.FIRST_RUN_FLAG).touch()  # Создаем пустой файл
    
    @staticmethod
    def get_version_path():
        """Ищем файл version.json - по-разному для .exe и для обычного запуска"""
        import sys
        
        if getattr(sys, 'frozen', False):
            # Если программа скомпилирована в .exe
            if hasattr(sys, '_MEIPASS'):
                return Path(sys._MEIPASS) / "data" / PATHS.VERSION_FILE
            else:
                return Path(sys.executable).parent / "data" / PATHS.VERSION_FILE
        else:
            # Если запускаем как простой .py файл
            return Path(__file__).parent.parent / "data" / PATHS.VERSION_FILE
    
    @staticmethod
    def get_icon_paths():
        """Ищем иконку программы в разных местах"""
        import sys
        
        icon_paths = []
        
        if getattr(sys, 'frozen', False):
            # Если это .exe файл
            exe_dir = Path(sys.executable).parent
            
            # Сначала ищем рядом с .exe
            icon_paths.append(exe_dir / PATHS.ICON_FILE)
            
            # Потом во временной папке PyInstaller
            if hasattr(sys, '_MEIPASS'):
                icon_paths.append(Path(sys._MEIPASS) / PATHS.ICON_FILE)
        else:
            # Если запускаем как скрипт
            icon_paths.append(Path(__file__).parent.parent / PATHS.ICON_FILE)
        
        # Возвращаем только те пути где файл реально существует
        return [p for p in icon_paths if p.exists()]


# Две категории шаблонов - для клиентов и для коллег
class CATEGORIES:
    """Тут определяем какие бывают категории шаблонов"""
    CLIENTS = "Клиенты"
    COLLEAGUES = "Коллеги"
    
    @staticmethod
    def get_all():
        """Возвращает список всех категорий"""
        return [CATEGORIES.CLIENTS, CATEGORIES.COLLEAGUES]
    
    @staticmethod
    def get_file_path(category_type: str):
        """Возвращает путь к .json файлу для конкретной категории"""
        if category_type == CATEGORIES.CLIENTS:
            return PATHS.TEMPLATES_CLIENTS
        elif category_type == CATEGORIES.COLLEAGUES:
            return PATHS.TEMPLATES_COLLEAGUES
        return None


# Все текстовые сообщения в одном месте
class MESSAGES:
    """Тут все тексты которые показываются пользователю"""
    # Сообщения в статус-баре (внизу окна)
    STATUS_READY = "Готов к работе"
    STATUS_COPIED = "✓ Текст скопирован"
    STATUS_ERROR_COPY = "✗ Ошибка копирования"
    STATUS_CATEGORY_ADDED = "✓ Категория добавлена"
    STATUS_CATEGORY_ERROR = "✗ Ошибка добавления категории"
    STATUS_SELECT_CATEGORY = "⚠ Сначала выберите категорию"
    STATUS_CATEGORY_RENAMED = "✓ Категория переименована"
    STATUS_ERROR_RENAME = "✗ Ошибка переименования"
    STATUS_CATEGORY_DELETED = "✓ Категория удалена"
    STATUS_ERROR_DELETE = "✗ Ошибка удаления"
    STATUS_TEMPLATE_ADDED = "✓ Шаблон добавлен"
    STATUS_TEMPLATE_ERROR = "✗ Ошибка добавления"
    STATUS_TEMPLATE_UPDATED = "✓ Шаблон обновлен"
    STATUS_TEMPLATE_DELETED = "✓ Шаблон удален"
    STATUS_ERROR_SAVE = "✗ Ошибка сохранения"
    STATUS_ENTER_TITLE = "✗ Введите название"
    STATUS_ENTER_TEXT = "✗ Введите текст"
    
    # Текст-подсказки когда ничего не выбрано
    PLACEHOLDER_SELECT = "👆 Выберите категорию для просмотра шаблонов"
    PLACEHOLDER_EMPTY = "📝 В этой категории пока нет шаблонов"
    
    # Тексты для диалоговых окон
    DIALOG_DELETE_CATEGORY = "Удалить категорию '{}'?\nВсе шаблоны будут удалены."
    DIALOG_DELETE_TEMPLATE = "Удалить этот шаблон?"


# Просто набор эмодзи для красоты
class EMOJI:
    """Эмодзи которые используем в интерфейсе"""
    LOCK = "🔒"
    COPY = "📋"
    EDIT = "✏️"
    ADD = "➕"
    DELETE = "🗑️"
    SAVE = "💾"
    CLOSE = "✕"
    CHECK = "✅"
    CROSS = "❌"
    PARTY = "🎉"


# Разные значки для кнопок
class ICONS:
    """Красивые значки для кнопок в интерфейсе"""
    # Для навигации
    SETTINGS = "⚙"      # Шестеренка настроек
    CHART = "📈"        # График
    TRASH = "🗑"        # Мусорка
    
    # Для действий
    COPY = "📋"         # Буфер обмена
    EDIT = "✏"          # Карандаш
    PLUS = "✚"          # Плюс
    LOCK = "🔒"         # Замок
    
    # Разное
    CHECK = "✓"         # Галочка
    CLOSE = "✕"         # Крестик
    
    @staticmethod
    def get_font_path():
        """Эта функция для совместимости, просто возвращает None"""
        return None
