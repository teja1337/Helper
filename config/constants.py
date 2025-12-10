"""
Тут все константы программы - цвета, размеры, шрифты и т.д.
"""

# ==================== ЦВЕТА ====================
class COLORS:
    """Все цвета которые используем в интерфейсе"""
    # Цвета фона
    BG_DARK = "#1a1a1a"  # Самый темный фон
    BG_MEDIUM = "#2b2b2b"  # Средний фон
    BG_LIGHT = "#404040"  # Светлый фон
    BG_TITLEBAR = "#1e1e1e"  # Цвет заголовка окна
    
    # Цвета текста
    TEXT_PRIMARY = "#ffffff"  # Основной текст (белый)
    TEXT_SECONDARY = "#e0e0e0"  # Второстепенный текст (светло-серый)
    TEXT_MUTED = "#a0a0a0"  # Приглушенный текст (серый)
    TEXT_DISABLED = "#808080"  # Неактивный текст (темно-серый)
    
    # Акцентные цвета (для кнопок и т.д.)
    ACCENT_GREEN = "#4CAF50"  # Зеленый
    ACCENT_GREEN_HOVER = "#45a049"  # Зеленый при наведении
    ACCENT_RED = "#d32f2f"  # Красный
    ACCENT_RED_HOVER = "#b71c1c"  # Красный при наведении
    ACCENT_BLUE = "#2196F3"  # Синий
    
    # Цвета рамок
    BORDER_DEFAULT = "#404040"  # Обычная рамка
    BORDER_FOCUS = "#505050"  # Рамка когда элемент выбран
    
    # Цвета для статусов
    SUCCESS = "#90EE90"  # Успех (светло-зеленый)
    ERROR = "#FF6B6B"  # Ошибка (красный)
    WARNING = "#FFA500"  # Предупреждение (оранжевый)
    INFO = "#64B5F6"  # Информация (голубой)
    
    # Цвета при наведении мышки
    HOVER_DARK = "#404040"  # Темный hover
    HOVER_LIGHT = "#505050"  # Светлый hover
    HOVER_DANGER = "#e81123"  # Опасный hover (для удаления и т.д.)


# ==================== ШРИФТЫ ====================
class FONTS:
    """Настройки всех шрифтов в программе"""
    FAMILY = "Segoe UI"  # Основной шрифт
    FAMILY_EMOJI = "Segoe UI Emoji"  # Шрифт для эмодзи
    
    # Размеры и стили (название шрифта, размер, стиль)
    TITLE = (FAMILY, 14, "bold")  # Заголовки
    SUBTITLE = (FAMILY, 12, "bold")  # Подзаголовки
    BUTTON_EMOJI = (FAMILY_EMOJI, 13)  # Эмодзи на кнопках
    BUTTON = (FAMILY, 12)  # Текст на кнопках
    LABEL = (FAMILY, 11)  # Надписи
    SMALL = (FAMILY, 10)  # Мелкий текст
    TEXT = (FAMILY_EMOJI, 12)  # Обычный текст
    HEADER = (FAMILY, 18, "bold")  # Большие заголовки


# ==================== РАЗМЕРЫ ====================
class SIZES:
    """Размеры всех элементов интерфейса"""
    # Размеры главного окна
    WINDOW_WIDTH = 1000  # Ширина окна
    WINDOW_HEIGHT = 800  # Высота окна
    WINDOW_MIN_WIDTH = 800  # Минимальная ширина
    WINDOW_MIN_HEIGHT = 600  # Минимальная высота
    
    # Размеры диалоговых окон
    DIALOG_SMALL_WIDTH = 350  # Маленькое окно
    DIALOG_SMALL_HEIGHT = 175
    DIALOG_MEDIUM_WIDTH = 400  # Среднее окно
    DIALOG_MEDIUM_HEIGHT = 215
    DIALOG_LARGE_WIDTH = 450  # Большое окно
    DIALOG_LARGE_HEIGHT = 235
    DIALOG_XLARGE_WIDTH = 750  # Очень большое окно
    DIALOG_XLARGE_HEIGHT = 700
    
    # Элементы управления
    TITLEBAR_HEIGHT = 40  # Высота заголовка
    STATUS_BAR_HEIGHT = 40  # Высота статус-бара внизу
    BUTTON_HEIGHT = 32  # Высота кнопки
    BUTTON_LARGE_HEIGHT = 36  # Высота большой кнопки
    
    # Кнопки разных размеров
    BUTTON_WIDTH_SMALL = 100
    BUTTON_WIDTH_MEDIUM = 130
    BUTTON_WIDTH_LARGE = 150
    BUTTON_ICON_SIZE = 45  # Размер кнопки с иконкой
    BUTTON_CLOSE_SIZE = 35  # Размер кнопки закрытия
    
    # Отступы между элементами
    PADDING_SMALL = 5  # Маленький отступ
    PADDING_MEDIUM = 10  # Средний отступ
    PADDING_LARGE = 15  # Большой отступ
    PADDING_XLARGE = 20  # Очень большой отступ
    
    # Скругления углов
    CORNER_RADIUS_SMALL = 6  # Слегка скругленные
    CORNER_RADIUS_MEDIUM = 8  # Средне скругленные
    CORNER_RADIUS_LARGE = 10  # Сильно скругленные
    
    # Текстовые поля
    TEXTBOX_HEIGHT_SMALL = 2  # Маленькое поле
    TEXTBOX_HEIGHT_MEDIUM = 18  # Среднее поле
    TEXTBOX_WIDTH = 70  # Ширина поля
    TEMPLATE_DISPLAY_HEIGHT = 150  # Высота поля показа шаблона


# ==================== КОНФИГУРАЦИЯ UI ====================
class UI_CONFIG:
    """Общие настройки интерфейса программы"""
    APPEARANCE_MODE = "dark"  # Темная тема
    COLOR_THEME = "dark-blue"  # Синяя цветовая схема
    
    # Прокрутка
    SCROLL_SPEED = 3  # Скорость прокрутки колесиком мыши
    
    # Canvas (холст для рисования)
    CANVAS_HIGHLIGHTTHICKNESS = 0  # Без рамки
    
    # Анимации (если добавим)
    ANIMATION_DURATION = 200  # Длительность анимации в миллисекундах
    
    # Статус-бар
    STATUS_MESSAGE_DURATION = 2000  # Сколько показывать сообщение (в миллисекундах)
