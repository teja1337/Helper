"""
Главное окно программы – здесь собираем весь интерфейс
"""
import customtkinter as ctk
from typing import TYPE_CHECKING
import json
from pathlib import Path
import sys

if TYPE_CHECKING:
    from models.template_manager import TemplateManager

from views.template_widgets import CategoryHeader, TemplateWidget
from utils.clipboard import copy_to_clipboard
from utils.icon_generator import EmojiIconButton
from models.search_indexer import get_search_indexer
from config.constants import COLORS, FONTS, SIZES
from config.settings import MESSAGES, EMOJI, PATHS, APP_NAME, APP_AUTHOR


class MainWindow:
    """
    Главное окно программы – создаем все кнопки, списки и окна
    
    Attributes:
        root: Главное окно customtkinter
        template_manager: Менеджер который хранит все шаблоны
        is_always_on_top: Закрепляем ли окно поверх остальных
    """
    
    def __init__(self, root: ctk.CTk, template_manager: 'TemplateManager'):
        self.root = root
        self.template_manager = template_manager
        self.is_always_on_top = False  # Отдельно отмечаем, закреплено окно или нет
        self.search_query = ""  # Тут хранится текст из поиска
        
        # Создаем объект для быстрого поиска по шаблонам
        self.search_indexer = get_search_indexer()
        
        # Эти флаги нужны чтобы случайно не открыть один и тот же диалог два раза
        self.add_template_dialog_open = False
        self.edit_template_dialog_open = False
        self.add_category_dialog_open = False
        self.edit_category_dialog_open = False
        self.settings_dialog_open = False
        self.statistics_dialog_open = False
        
        # Кэшируем разные данные, чтобы интерфейс работал быстрее
        self._widget_cache = {}
        self._last_displayed_category = None
        self._last_search_query = None
        self._search_update_timer = None  # Таймер для «паузы» при вводе в поиск
        
        self.setup_window()
        self.setup_ui()
        
        # Загружаем нужные иконки заранее, чтобы потом не тормозило
        self.root.after(100, EmojiIconButton.preload_common_icons)
        
        self.update_templates_display()
    
    @staticmethod
    def get_app_version():
        """Берем версию программы удобным способом"""
        # Сначала пробуем взять из version.py
        try:
            from config.version import VERSION
            return VERSION
        except ImportError:
            pass
        
        # Если модуля нет - читаем из version.json
        try:
            # Определяем где лежит version.json (для .exe и для python)
            if getattr(sys, 'frozen', False):
                # Если упаковано в PyInstaller
                if hasattr(sys, '_MEIPASS'):
                    version_path = Path(sys._MEIPASS) / "version.json"
                else:
                    version_path = Path(sys.executable).parent / "version.json"
            else:
                # Если запускаем обычным скриптом
                version_path = Path(__file__).parent.parent / "version.json"
            
            if version_path.exists():
                with open(version_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get('version', '0.0.1')
        except Exception as e:
            print(f"Ошибка при получении версии: {e}")
        
        return "0.0.1"  # Если все упало – хотя бы что-то вернем
    
    def setup_context_menu_for_widget(self, widget: ctk.CTkBaseClass) -> None:
        """Вешаем горячие клавиши на текстовый виджет"""
        # Тут фабрики обработчиков, чтобы код не копировать
        def make_copy_handler():
            def copy_handler(event=None):
                try:
                    if isinstance(widget, ctk.CTkTextbox):
                        text = widget.tag_ranges("sel")
                        if text:
                            text_content = widget.get(text[0], text[1])
                            self.root.clipboard_clear()
                            self.root.clipboard_append(text_content)
                            self.root.update()
                    return "break"
                except Exception:
                    return "break"
            return copy_handler
        
        def make_paste_handler():
            def paste_handler(event=None):
                try:
                    text = self.root.clipboard_get()
                    if isinstance(widget, ctk.CTkTextbox):
                        widget.insert(ctk.END, text)
                    return "break"
                except Exception:
                    return "break"
            return paste_handler
        
        def make_cut_handler():
            def cut_handler(event=None):
                try:
                    if isinstance(widget, ctk.CTkTextbox):
                        text = widget.tag_ranges("sel")
                        if text:
                            text_content = widget.get(text[0], text[1])
                            widget.delete(text[0], text[1])
                            self.root.clipboard_clear()
                            self.root.clipboard_append(text_content)
                            self.root.update()
                    return "break"
                except Exception:
                    return "break"
            return cut_handler
        
        def make_select_all_handler():
            def select_all_handler(event=None):
                if isinstance(widget, ctk.CTkTextbox):
                    widget.tag_add("sel", "1.0", ctk.END)
                elif isinstance(widget, ctk.CTkEntry):
                    widget.select_range(0, ctk.END)
                return "break"
            return select_all_handler
        
        # Подключаем сами сочетания
        widget.bind('<Control-c>', make_copy_handler())
        widget.bind('<Control-v>', make_paste_handler())
        widget.bind('<Control-x>', make_cut_handler())
        widget.bind('<Control-a>', make_select_all_handler())
    
    def setup_window(self) -> None:
        """Настраиваем базовые параметры окна"""
        self.root.title(APP_NAME)
        
        # Пробуем подцепить иконку, если нашли
        try:
            icon_paths = PATHS.get_icon_paths()
            icon_path = None
            
            for path in icon_paths:
                if path and path.exists():
                    icon_path = path
                    break
            
            if icon_path:
                try:
                    self.root.iconbitmap(str(icon_path))
                except Exception as e:
                    pass
            
        except Exception as e:
            pass
        
        # Размеры экрана нужны чтобы центрировать окно
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Считаем координаты по центру
        x = (screen_width - SIZES.WINDOW_WIDTH) // 2
        y = (screen_height - SIZES.WINDOW_HEIGHT) // 2
        
        # Ставим размеры
        self.root.geometry(f'{SIZES.WINDOW_WIDTH}x{SIZES.WINDOW_HEIGHT}+{x}+{y}')
        
        # Ограничиваем минимальный размер
        self.root.minsize(SIZES.WINDOW_MIN_WIDTH, SIZES.WINDOW_MIN_HEIGHT)
    
    def setup_ui(self) -> None:
        """Собираем все элементы интерфейса"""
        # Заголовок делаем сами, чтобы выглядел прилично
        self.create_custom_titlebar()
        
        # Основной фрейм с небольшим отступом
        main_frame = ctk.CTkFrame(self.root, fg_color=COLORS.BG_DARK)
        main_frame.pack(fill=ctk.BOTH, expand=True, padx=0, pady=(SIZES.PADDING_MEDIUM, 0))
        
        # Верхняя панель с категориями
        self.category_header = CategoryHeader(
            parent=main_frame,
            categories=self.template_manager.get_categories(),
            category_types=self.template_manager.get_category_types(),
            on_category_select=self.on_category_selected,
            on_category_type_select=self.on_category_type_selected,
            on_add_category=self.add_category,
            on_edit_category=self.edit_category,
            on_add_template=self.add_template
        )
        
        # Панель поиска и кнопок
        self.setup_wip_panel(main_frame)
        
        # Фрейм, где будут карточки шаблонов
        self.templates_frame = ctk.CTkFrame(main_frame, fg_color=COLORS.BG_DARK)
        self.templates_frame.pack(fill=ctk.BOTH, expand=True, padx=SIZES.PADDING_MEDIUM, pady=SIZES.PADDING_MEDIUM)
        
        # Небольшой статус-бар внизу
        self.setup_status_bar(main_frame)
        
        # Просим выбрать первую категорию сразу
        self.root.after(100, self.on_category_selected)
    
    def setup_status_bar(self, parent):
        """Рисуем простой статус-бар"""
        status_frame = ctk.CTkFrame(parent, fg_color=COLORS.BG_MEDIUM, height=SIZES.STATUS_BAR_HEIGHT)
        status_frame.pack(fill=ctk.X, side=ctk.BOTTOM)
        status_frame.pack_propagate(False)
        
        # Левая часть со стандартным текстом
        self.status_left = ctk.CTkLabel(
            status_frame, 
            text=MESSAGES.STATUS_READY, 
            text_color=COLORS.TEXT_MUTED,
            font=FONTS.SMALL
        )
        self.status_left.pack(side=ctk.LEFT, padx=SIZES.PADDING_MEDIUM, pady=SIZES.PADDING_MEDIUM)
        
        # Правая часть под временные уведомления
        self.status_right = ctk.CTkLabel(
            status_frame, 
            text="", 
            text_color=COLORS.SUCCESS,
            font=FONTS.SMALL
        )
        self.status_right.pack(side=ctk.RIGHT, padx=SIZES.PADDING_MEDIUM, pady=SIZES.PADDING_MEDIUM)
    
    def show_status_message(self, message: str, duration: int = 2000):
        """На пару секунд меняем текст справа"""
        self.status_right.configure(text=message, text_color=COLORS.SUCCESS)
        
        # Через указанное время стираем сообщение
        self.root.after(duration, lambda: self.status_right.configure(text=""))
    
    def setup_wip_panel(self, parent) -> None:
        """Делаем панель поиска и иконку"""
        search_frame = ctk.CTkFrame(parent, fg_color=COLORS.BG_MEDIUM, corner_radius=SIZES.CORNER_RADIUS_LARGE)
        search_frame.pack(fill=ctk.X, padx=SIZES.PADDING_MEDIUM, pady=(0, SIZES.PADDING_MEDIUM))
        
        # Иконка из твимодзи
        search_icon_img = EmojiIconButton.get_ctk_image("🔍", size=16)
        search_icon = ctk.CTkLabel(
            search_frame,
            text="",
            image=search_icon_img,
            text_color=COLORS.TEXT_SECONDARY
        )
        search_icon.pack(side=ctk.LEFT, padx=(SIZES.PADDING_LARGE, 5), pady=SIZES.PADDING_MEDIUM)
        
        # Само поле ввода
        self.search_var = ctk.StringVar()
        self.search_var.trace("w", lambda name, index, mode: self.filter_templates_by_search(self.search_var.get()))
        
        search_entry = ctk.CTkEntry(
            search_frame,
            textvariable=self.search_var,
            placeholder_text="Поиск...",
            font=FONTS.TEXT,
            fg_color=COLORS.BG_LIGHT,
            text_color=COLORS.TEXT_PRIMARY,
            border_color=COLORS.BORDER_DEFAULT,
            border_width=1,
            corner_radius=SIZES.CORNER_RADIUS_SMALL,
            height=32
        )
        search_entry.pack(side=ctk.LEFT, fill=ctk.X, expand=True, padx=(0, SIZES.PADDING_LARGE), pady=SIZES.PADDING_MEDIUM)
    
    def filter_templates_by_search(self, search_text: str) -> None:
        """Обновляем список с задержкой, чтобы не мигал"""
        # Если таймер уже был, отменяем
        if self._search_update_timer:
            self.root.after_cancel(self._search_update_timer)
        
        # Запоминаем текст поиска
        self.search_query = search_text.lower().strip()
        
        # Через 300 мс дергаем обновление
        self._search_update_timer = self.root.after(300, self._delayed_update)
    
    def _delayed_update(self) -> None:
        """Коллбек от таймера – просто перерисовываем"""
        self._search_update_timer = None
        self.update_templates_display()
    
    def show_statistics_dialog(self) -> None:
        """Открываем окно со списком самых популярных шаблонов"""
        # Не открываем второй раз, если уже есть
        if self.statistics_dialog_open:
            return
        
        current_category = self.category_header.get_selected_category()
        if not current_category:
            self.show_status_message("Выберите категорию сначала")
            return
        
        # Сортируем шаблоны по количеству копирований
        all_templates = self.template_manager.get_templates(current_category)
        sorted_templates = sorted(
            all_templates, 
            key=lambda t: t.get('stats', {}).get('usage_count', 0), 
            reverse=True
        )
        
        # Оставляем только те, где число копирований больше нуля
        templates_with_stats = [t for t in sorted_templates if t.get('stats', {}).get('usage_count', 0) > 0]
        
        if not templates_with_stats:
            self.show_status_message("Статистика ещё недоступна")
            return
        
        self.statistics_dialog_open = True
        
        # Флажок снимаем при закрытии
        def on_close():
            self.statistics_dialog_open = False
        
        # Само окно статистики
        stats_dialog = ctk.CTkToplevel(self.root)
        stats_dialog.title("Статистика")
        stats_dialog.geometry("600x500")
        stats_dialog.protocol("WM_DELETE_WINDOW", lambda: [on_close(), stats_dialog.destroy()])
        
        # Подтягиваем ту же иконку что и у главного окна
        try:
            icon_paths = PATHS.get_icon_paths()
            for path in icon_paths:
                if path and path.exists():
                    stats_dialog.iconbitmap(str(path))
                    break
        except:
            pass
        
        # Немного заставляем окно быть поверх остальных
        stats_dialog.attributes("-topmost", True)
        stats_dialog.after(100, lambda: stats_dialog.lift())
        stats_dialog.after(100, lambda: stats_dialog.focus_force())
        
        stats_dialog.resizable(False, False)
        
        # Внутренний фрейм и заголовок
        main_frame = ctk.CTkFrame(stats_dialog, fg_color="transparent")
        main_frame.pack(fill=ctk.BOTH, expand=True, padx=20, pady=20)
        
        title_label = ctk.CTkLabel(
            main_frame,
            text=f"Статистика копирований в '{current_category}'",
            font=("Segoe UI", 14, "bold"),
            text_color="#FFFFFF"
        )
        title_label.pack(anchor="w", pady=(0, 15))
        
        # Скроллируемый список с элементами
        scrollable_frame = ctk.CTkScrollableFrame(
            main_frame,
            fg_color="transparent",
            corner_radius=6
        )
        scrollable_frame.pack(fill=ctk.BOTH, expand=True, pady=(0, 15))
        
        # Рисуем каждый шаблон
        for idx, template in enumerate(templates_with_stats, 1):
            usage_count = template.get('stats', {}).get('usage_count', 0)
            
            item_frame = ctk.CTkFrame(scrollable_frame, fg_color="transparent")
            item_frame.pack(fill=ctk.X, pady=8)
            
            # Ранг
            rank_label = ctk.CTkLabel(
                item_frame,
                text=f"#{idx}",
                font=("Segoe UI", 11, "bold"),
                text_color="#FFD700",
                width=30
            )
            rank_label.pack(side=ctk.LEFT, padx=(0, 10))
            
            # Название
            title = ctk.CTkLabel(
                item_frame,
                text=template.get('title', 'Template'),
                font=("Segoe UI", 11),
                text_color="#FFFFFF",
                anchor="w"
            )
            title.pack(side=ctk.LEFT, fill=ctk.X, expand=True)
            
            # Счётчик
            count_label = ctk.CTkLabel(
                item_frame,
                text=f"{usage_count}x",
                font=("Segoe UI", 11, "bold"),
                text_color="#1E90FF"
            )
            count_label.pack(side=ctk.RIGHT, padx=(10, 0))
        
        # Кнопка закрытия
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill=ctk.X, pady=(0, 0))
        
        close_btn = ctk.CTkButton(
            btn_frame,
            text="Закрыть",
            command=lambda: [on_close(), stats_dialog.destroy()],
            width=100,
            height=32
        )
        close_btn.pack(side=ctk.RIGHT)
        
        # Горячие клавиши
        stats_dialog.bind('<Escape>', lambda e: [on_close(), stats_dialog.destroy()])
        stats_dialog.bind('<Return>', lambda e: [on_close(), stats_dialog.destroy()])
        
        # Центрируем окно
        stats_dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (stats_dialog.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (stats_dialog.winfo_height() // 2)
        stats_dialog.geometry(f"+{x}+{y}")
    
    def show_settings_dialog(self) -> None:
        """Простое окно настроек для сброса статистики"""
        # Не плодим клонов окна
        if self.settings_dialog_open:
            return
        
        self.settings_dialog_open = True
        
        # При закрытии снимаем флаг
        def on_close():
            self.settings_dialog_open = False
        
        # Стандартное окно с фиксированным размером
        settings_dialog = ctk.CTkToplevel(self.root)
        settings_dialog.title("Настройки")
        settings_dialog.geometry("400x250")
        settings_dialog.protocol("WM_DELETE_WINDOW", lambda: [on_close(), settings_dialog.destroy()])
        
        # Та же иконка что у главного окна
        try:
            icon_paths = PATHS.get_icon_paths()
            for path in icon_paths:
                if path and path.exists():
                    settings_dialog.iconbitmap(str(path))
                    break
        except:
            pass
        
        # Чуть подталкиваем окно на передний план
        settings_dialog.attributes("-topmost", True)
        settings_dialog.after(100, lambda: settings_dialog.lift())
        settings_dialog.after(100, lambda: settings_dialog.focus_force())
        
        settings_dialog.resizable(False, False)
        
        # Контентная часть
        main_frame = ctk.CTkFrame(settings_dialog, fg_color="transparent")
        main_frame.pack(fill=ctk.BOTH, expand=True, padx=20, pady=20)
        
        title_label = ctk.CTkLabel(
            main_frame,
            text="Настройки приложения",
            font=("Segoe UI", 14, "bold"),
            text_color="#FFFFFF"
        )
        title_label.pack(anchor="w", pady=(0, 20))
        
        stats_section = ctk.CTkLabel(
            main_frame,
            text="Статистика:",
            font=("Segoe UI", 11, "bold"),
            text_color="#FFFFFF"
        )
        stats_section.pack(anchor="w", pady=(0, 10))
        
        # Кнопка тут одна – сбросить статистику
        def reset_statistics():
            current_category = self.category_header.get_selected_category()
            if current_category:
                self.template_manager.reset_statistics(current_category)
                self.show_status_message("✓ Статистика сброшена")
                self.force_update_templates_display()
                on_close()
                settings_dialog.destroy()
        
        reset_btn = ctk.CTkButton(
            main_frame,
            text="Сбросить статистику",
            command=reset_statistics,
            height=32,
            fg_color="#ff6b6b",
            hover_color="#ff5252",
            text_color="#FFFFFF"
        )
        reset_btn.pack(fill=ctk.X, pady=5)
        
        # Нижняя панель с закрытием
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill=ctk.X, pady=(20, 0))
        
        close_btn = ctk.CTkButton(
            btn_frame,
            text="Закрыть",
            command=lambda: [on_close(), settings_dialog.destroy()],
            width=100,
            height=32
        )
        close_btn.pack(side=ctk.RIGHT)
        
        # Удобное закрытие по Escape
        settings_dialog.bind('<Escape>', lambda e: [on_close(), settings_dialog.destroy()])
        
        # Центруем относительно основного
        settings_dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (settings_dialog.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (settings_dialog.winfo_height() // 2)
        settings_dialog.geometry(f"+{x}+{y}")
    
    def create_custom_dialog(self, title: str, width: int, height: int, on_close_callback=None) -> ctk.CTkToplevel:
        """Небольшой конструктор окон без стандартных рамок"""
        dialog = ctk.CTkToplevel(self.root)
        dialog.title(title)
        dialog.overrideredirect(True)
        dialog.geometry(f"{width}x{height}")
        
        # Если главное окно закреплено, ведём себя так же
        if self.is_always_on_top:
            dialog.wm_attributes("-topmost", True)
        
        # Ставим окно по центру родителя
        dialog.update_idletasks()
        x = (self.root.winfo_x() + (self.root.winfo_width() // 2)) - (width // 2)
        y = (self.root.winfo_y() + (self.root.winfo_height() // 2)) - (height // 2)
        dialog.geometry(f"{width}x{height}+{x}+{y}")
        
        # Общий контейнер с тонкой обводкой
        border_frame = ctk.CTkFrame(
            dialog,
            fg_color="#1a1a1a",
            border_width=1,
            border_color="#1e1e1e",
            corner_radius=0
        )
        border_frame.pack(fill=ctk.BOTH, expand=True)
        
        # Собственный заголовок с кнопкой закрытия
        dialog_titlebar = ctk.CTkFrame(
            border_frame,
            fg_color="#1e1e1e",
            corner_radius=0,
            height=35
        )
        dialog_titlebar.pack(side=ctk.TOP, fill=ctk.X)
        dialog_titlebar.pack_propagate(False)
        
        dialog_title_label = ctk.CTkLabel(
            dialog_titlebar,
            text=title,
            font=("Segoe UI", 12, "bold"),
            text_color="#e0e0e0"
        )
        dialog_title_label.pack(side=ctk.LEFT, padx=12, pady=0)
        
        def close_dialog():
            if on_close_callback:
                on_close_callback()
            dialog.destroy()
        
        dialog_close_button = ctk.CTkButton(
            dialog_titlebar,
            text="✕",
            font=("Arial", 14, "bold"),
            width=35,
            height=35,
            fg_color="transparent",
            hover_color="#e81123",
            text_color="#e0e0e0",
            command=close_dialog,
            corner_radius=0,
            border_width=0
        )
        dialog_close_button.pack(side=ctk.RIGHT)
        
        # Даём возможность перетаскивать окно
        dialog_drag_data = {"x": 0, "y": 0}
        
        def start_dialog_move(event):
            dialog_drag_data["x"] = event.x_root - dialog.winfo_x()
            dialog_drag_data["y"] = event.y_root - dialog.winfo_y()
        
        def do_dialog_move(event):
            x = event.x_root - dialog_drag_data["x"]
            y = event.y_root - dialog_drag_data["y"]
            dialog.geometry(f"+{x}+{y}")
        
        dialog_titlebar.bind("<Button-1>", start_dialog_move)
        dialog_titlebar.bind("<B1-Motion>", do_dialog_move)
        dialog_title_label.bind("<Button-1>", start_dialog_move)
        dialog_title_label.bind("<B1-Motion>", do_dialog_move)
        
        # Сохраняем куда добавлять остальное содержимое
        dialog.content_frame = border_frame
        
        return dialog
    
    def create_custom_titlebar(self) -> None:
        """Рисуем собственный заголовок вместо стандартного"""
        # Основной контейнер заголовка
        titlebar = ctk.CTkFrame(
            self.root,
            fg_color="#1e1e1e",
            corner_radius=0,
            height=40,
            border_width=0
        )
        titlebar.pack(side=ctk.TOP, fill=ctk.X, padx=0, pady=0)
        titlebar.pack_propagate(False)
        
        # Кнопка "Настройки" без текста
        settings_image = EmojiIconButton.get_ctk_image("🔨", size=20, bg_color="transparent")
        settings_btn = ctk.CTkButton(
            titlebar,
            text="",
            image=settings_image,
            command=self.show_settings_dialog,
            font=("Segoe UI", 10),
            width=28,
            height=28,
            fg_color="transparent",
            hover_color="#5a5a5a",
            text_color="#ffffff",
            corner_radius=4,
            border_width=0
        )
        settings_btn.pack(side=ctk.LEFT, padx=6, pady=6)
        
        # Простой разделитель
        separator = ctk.CTkLabel(
            titlebar,
            text="|",
            text_color="#666666",
            font=("Segoe UI", 14)
        )
        separator.pack(side=ctk.LEFT, padx=4, pady=6)
        
        # Кнопка для быстрого доступа к статистике
        stats_image = EmojiIconButton.get_ctk_image("📊", size=20, bg_color="transparent")
        stats_btn = ctk.CTkButton(
            titlebar,
            text="Статистика",
            image=stats_image,
            compound="left",
            command=self.show_statistics_dialog,
            font=("Segoe UI", 10),
            width=115,
            height=28,
            fg_color="#4a4a4a",
            hover_color="#5a5a5a",
            text_color="#ffffff",
            corner_radius=4,
            border_width=0
        )
        stats_btn.pack(side=ctk.LEFT, padx=6, pady=6)
        
        # Замочек показывает режим "поверх всех"
        self.pin_button = ctk.CTkButton(
            titlebar,
            text=EMOJI.LOCK,
            font=FONTS.BUTTON_EMOJI,
            width=SIZES.BUTTON_ICON_SIZE,
            height=SIZES.TITLEBAR_HEIGHT,
            fg_color="transparent",
            hover_color=COLORS.HOVER_DARK,
            text_color=COLORS.TEXT_DISABLED,
            command=self.toggle_always_on_top,
            corner_radius=0,
            border_width=0
        )
        self.pin_button.pack(side=ctk.RIGHT, padx=5, pady=0)
        
        # Справа отображаем автора и версию, при клике открывается GitHub
        info_frame = ctk.CTkFrame(titlebar, fg_color="transparent")
        info_frame.pack(side=ctk.RIGHT, padx=15, pady=0)
        
        def open_github():
            import webbrowser
            webbrowser.open("https://github.com/teja1337")
        
        info_button = ctk.CTkButton(
            info_frame,
            text=f"{APP_AUTHOR} | v{self.get_app_version()}",
            font=FONTS.LABEL,
            text_color=COLORS.TEXT_DISABLED,
            fg_color="transparent",
            hover_color=COLORS.HOVER_DARK,
            command=open_github,
            border_width=0,
            corner_radius=4
        )
        info_button.pack(side=ctk.TOP, pady=0)
        
        # Тот же drag для всей панели
        self.drag_data = {"x": 0, "y": 0}
        titlebar.bind("<Button-1>", self.start_move)
        titlebar.bind("<B1-Motion>", self.do_move)
    
    def start_move(self, event):
        """Запоминаем смещение для перетаскивания"""
        self.drag_data["x"] = event.x_root - self.root.winfo_x()
        self.drag_data["y"] = event.y_root - self.root.winfo_y()
    
    def do_move(self, event):
        """Сдвигаем окно вслед за мышью"""
        x = event.x_root - self.drag_data["x"]
        y = event.y_root - self.drag_data["y"]
        self.root.geometry(f"+{x}+{y}")
    
    def toggle_always_on_top(self) -> None:
        """Переключаем режим закрепления окна"""
        self.is_always_on_top = not self.is_always_on_top
        self.root.wm_attributes("-topmost", self.is_always_on_top)
        
        # Меняем цвет замочка, чтобы было понятно состояние
        if self.is_always_on_top:
            self.pin_button.configure(text_color=COLORS.ACCENT_GREEN)  # Зелёный – активно
        else:
            self.pin_button.configure(text_color=COLORS.TEXT_DISABLED)  # Серый – неактивно
    
    def on_category_selected(self, event=None) -> None:
        """Когда кликаем на новую категорию – обновляем список"""
        self.update_templates_display()
        
        # Обновляем подпись с количеством шаблонов
        current_category = self.category_header.get_selected_category()
        if current_category:
            templates_count = len(self.template_manager.get_templates(current_category))
            self.status_left.configure(text=f"Категория: {current_category} | Шаблонов: {templates_count}")
    
    def on_category_type_selected(self, category_type: str) -> None:
        """Меняем тип категорий (клиенты, коллеги и т.д.)"""
        self.template_manager.set_category_type(category_type)
        # Сразу обновляем список в хедере
        categories = self.template_manager.get_categories()
        self.category_header.update_categories(categories)
        # И перерисовываем шаблоны
        if categories:
            self.on_category_selected()
        else:
            # Если категорий нет, просто очищаем область
            self.update_templates_display()
    
    def add_category(self) -> None:
        """Диалог для добавления новой категории"""
        # Блокируем повторное открытие
        if self.add_category_dialog_open:
            return
        
        self.add_category_dialog_open = True
        
        category_name = self.show_modern_dialog(
            "Новая категория", 
            "Введите название категории:"
        )
        
        self.add_category_dialog_open = False
        
        if category_name:
            if self.template_manager.add_category(category_name):
                # Обновляем индекс поиска, чтобы новая категория сразу виделась
                self.search_indexer.build_index(self.template_manager)
                self.category_header.update_categories(self.template_manager.get_categories())
                self.category_header.set_selected_category(category_name)
                self.force_update_templates_display()
                self.show_status_message("✓ Категория добавлена")
            else:
                self.show_status_message("✗ Ошибка добавления категории")
    
    def edit_category(self) -> None:
        """Диалог переименования или удаления выбранной категории"""
        # Не даём открыть два раза
        if self.edit_category_dialog_open:
            return
        
        current_category = self.category_header.get_selected_category()
        if not current_category:
            self.show_status_message("⚠ Сначала выберите категорию")
            return
        
        self.edit_category_dialog_open = True
        
        # При закрытии возвращаем флаг
        def on_close():
            self.edit_category_dialog_open = False
        
        # Общий диалог со своей шапкой
        dialog = self.create_custom_dialog("Редактирование категории", 450, 235, on_close_callback=on_close)
        
        # Подменяем обработчик крестика
        dialog.protocol("WM_DELETE_WINDOW", on_close)
        
        # Контент диалога
        main_frame = ctk.CTkFrame(dialog.content_frame, fg_color="#1a1a1a")
        main_frame.pack(fill=ctk.BOTH, expand=True, padx=15, pady=15)
        
        # Заголовок
        title_label = ctk.CTkLabel(
            main_frame,
            text=f"Категория: {current_category}",
            font=("Segoe UI", 16, "bold"),
            text_color="white"
        )
        title_label.pack(anchor="w", pady=(0, 15))
        
        # Поле для переименования
        ctk.CTkLabel(main_frame, text="Новое название:", text_color="white").pack(anchor="w", pady=(10, 3))
        
        name_entry = ctk.CTkTextbox(
            main_frame,
            height=2,
            font=("Segoe UI Emoji", 12),
            text_color="white",
            fg_color="#2b2b2b",
            border_color="#404040",
            border_width=1
        )
        name_entry.pack(fill=ctk.X, pady=(0, 20))
        name_entry.insert("1.0", current_category)
        name_entry.focus()
        self.setup_context_menu_for_widget(name_entry)
        
        # Кнопки снизу: переименовать/удалить/отмена
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill=ctk.X, pady=(10, 0))
        
        def on_rename():
            new_name = name_entry.get("1.0", ctk.END).strip()
            if not new_name:
                self.show_status_message("✗ Введите название")
                return
            
            if new_name == current_category:
                self.edit_category_dialog_open = False
                dialog.destroy()
                return
            
            if self.template_manager.rename_category(current_category, new_name):
                self.category_header.update_categories(self.template_manager.get_categories())
                self.category_header.set_selected_category(new_name)
                self.force_update_templates_display()
                self.show_status_message("✓ Категория переименована")
                self.edit_category_dialog_open = False
                dialog.destroy()
            else:
                self.show_status_message("✗ Ошибка переименования")
        
        def on_delete():
            self.edit_category_dialog_open = False
            dialog.destroy()
            # Отдельное окно для подтверждения
            confirm_dialog = self.create_custom_dialog("Подтверждение", 400, 195)
            
            confirm_frame = ctk.CTkFrame(confirm_dialog.content_frame, fg_color="#1a1a1a")
            confirm_frame.pack(fill=ctk.BOTH, expand=True, padx=15, pady=15)
            
            ctk.CTkLabel(
                confirm_frame,
                text=f"Удалить категорию '{current_category}'?\nВсе шаблоны будут удалены.",
                text_color="white",
                font=("Segoe UI", 12)
            ).pack(pady=20)
            
            btn_confirm_frame = ctk.CTkFrame(confirm_frame, fg_color="transparent")
            btn_confirm_frame.pack(pady=10)
            
            def confirm_delete():
                if self.template_manager.delete_category(current_category):
                    categories = self.template_manager.get_categories()
                    self.category_header.update_categories(categories)
                    
                    if categories:
                        self.category_header.set_selected_category(categories[0])
                    
                    self.force_update_templates_display()
                    self.show_status_message("✓ Категория удалена")
                    self.edit_category_dialog_open = False
                    confirm_dialog.destroy()
                else:
                    self.show_status_message("✗ Ошибка удаления")
                    confirm_dialog.destroy()
            
            ctk.CTkButton(btn_confirm_frame, text="Да", command=confirm_delete, width=100).pack(side=ctk.LEFT, padx=5)
            ctk.CTkButton(btn_confirm_frame, text="Нет", command=confirm_dialog.destroy, width=100).pack(side=ctk.LEFT, padx=5)
        
        def on_cancel():
            self.edit_category_dialog_open = False
            dialog.destroy()
        
        # Кнопка переименования
        ctk.CTkButton(
            btn_frame,
            text="🔤 Переименовать",
            command=on_rename,
            width=SIZES.BUTTON_WIDTH_LARGE,
            font=FONTS.BUTTON_EMOJI
        ).pack(side=ctk.LEFT, padx=SIZES.PADDING_SMALL)
        
        # Кнопка удаления
        ctk.CTkButton(
            btn_frame,
            text=f"{EMOJI.DELETE} Удалить",
            command=on_delete,
            fg_color=COLORS.ACCENT_RED,
            hover_color=COLORS.ACCENT_RED_HOVER,
            width=SIZES.BUTTON_WIDTH_LARGE,
            font=FONTS.BUTTON_EMOJI
        ).pack(side=ctk.LEFT, padx=SIZES.PADDING_SMALL)
        
        # Кнопка отмены
        ctk.CTkButton(
            btn_frame,
            text="Отмена",
            command=on_cancel,
            width=SIZES.BUTTON_WIDTH_SMALL
        ).pack(side=ctk.LEFT, padx=SIZES.PADDING_SMALL)
        
        # Горячие клавиши, чтобы не тянуться к мыши
        dialog.bind('<Return>', lambda e: on_rename())
        dialog.bind('<Escape>', lambda e: on_cancel())
    
    def add_template(self) -> None:
        """Большой диалог для добавления нового шаблона"""
        # Не открываем два окна сразу
        if self.add_template_dialog_open:
            return
        
        current_category = self.category_header.get_selected_category()
        if not current_category:
            self.show_status_message("⚠ Сначала выберите категорию")
            return
        
        self.add_template_dialog_open = True
        
        # Возвращаем флаг при закрытии
        def on_close():
            self.add_template_dialog_open = False
        
        # Сам диалог
        dialog = self.create_custom_dialog("Добавить новый шаблон", 750, 700, on_close_callback=on_close)
        
        # Перепривязываем обработчик крестика
        dialog.protocol("WM_DELETE_WINDOW", on_close)
        
        # Контент
        main_frame = ctk.CTkFrame(dialog.content_frame, fg_color="#1a1a1a")
        main_frame.pack(fill=ctk.BOTH, expand=True, padx=15, pady=15)
        
        # Заголовок
        title_label = ctk.CTkLabel(
            main_frame,
            text=f"Добавить шаблон в категорию '{current_category}'",
            font=("Segoe UI", 14, "bold"),
            text_color="white"
        )
        title_label.pack(anchor="w", pady=(0, 15))
        
        # Поле названия
        ctk.CTkLabel(main_frame, text="Название шаблона:", text_color="white").pack(anchor="w", pady=(10, 3))
        
        title_var = ctk.StringVar()
        title_entry = ctk.CTkTextbox(
            main_frame,
            height=2,
            font=("Segoe UI Emoji", 12),
            text_color="white",
            fg_color="#2b2b2b",
            border_color="#404040",
            border_width=1
        )
        title_entry.pack(fill=ctk.X, pady=(0, 15))
        title_entry.focus()
        self.setup_context_menu_for_widget(title_entry)
        
        # Поле с текстом
        ctk.CTkLabel(main_frame, text="Текст шаблона:", text_color="white").pack(anchor="w", pady=(10, 3))
        
        text_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        text_frame.pack(fill=ctk.BOTH, expand=True, pady=(0, 15))
        
        # Сам textbox для содержимого
        text_widget = ctk.CTkTextbox(
            text_frame,
            height=18,
            width=70,
            font=("Segoe UI", 12)
        )
        text_widget.pack(fill=ctk.BOTH, expand=True)
        self.setup_context_menu_for_widget(text_widget)
        
        # Нижние кнопки сохранения/отмены
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill=ctk.X, pady=(10, 0), anchor="e")
        
        def on_save():
            template_title = title_entry.get("1.0", ctk.END).strip()
            template_text = text_widget.get("1.0", ctk.END).strip()
            
            if not template_title:
                self.show_status_message("✗ Введите название")
                return
            
            if not template_text:
                self.show_status_message("✗ Введите текст")
                return
            
            if self.template_manager.add_template(current_category, template_title, template_text):
                # Обновляем индекс поиска, чтобы шаблон попадал в фильтр
                self.search_indexer.build_index(self.template_manager)
                self.show_status_message("✓ Шаблон добавлен")
                self.force_update_templates_display()
                self.add_template_dialog_open = False
                dialog.destroy()
            else:
                self.show_status_message("✗ Ошибка добавления")
        
        def on_cancel():
            self.add_template_dialog_open = False
            dialog.destroy()
        
        save_img = EmojiIconButton.get_ctk_image("💾", size=16)
        ctk.CTkButton(
            btn_frame,
            text="Сохранить",
            image=save_img,
            compound="left",
            command=on_save,
            width=150
        ).pack(side=ctk.LEFT, padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="Отмена",
            command=on_cancel,
            width=100
        ).pack(side=ctk.LEFT, padx=5)
        
        # Позволяем закрыть на Escape
        dialog.bind('<Escape>', lambda e: on_cancel())
    
    def show_modern_dialog(self, title: str, prompt: str, initial_value: str = "") -> str:
        """Небольшой диалог ввода текста (под эмодзи)"""
        dialog = self.create_custom_dialog(title, 400, 215)
        
        # Основа диалога
        main_frame = ctk.CTkFrame(dialog.content_frame, fg_color="#1a1a1a")
        main_frame.pack(fill=ctk.BOTH, expand=True, padx=15, pady=15)
        
        ctk.CTkLabel(main_frame, text=prompt, text_color="white").pack(pady=15)
        
        # Используем Textbox вместо Entry для поддержки эмодзи
        text_widget = ctk.CTkTextbox(
            main_frame, 
            height=2,
            font=("Segoe UI Emoji", 12),
            text_color="white",
            fg_color="#2b2b2b",
            border_color="#404040",
            border_width=1
        )
        text_widget.pack(fill=ctk.X, pady=5)
        text_widget.insert("1.0", initial_value)
        text_widget.focus()
        self.setup_context_menu_for_widget(text_widget)
        
        result = []
        
        def on_ok():
            result.append(text_widget.get("1.0", ctk.END).strip())
            dialog.destroy()
        
        def on_cancel():
            result.append(None)
            dialog.destroy()
        
        # Если закрыли крестиком – считаем что отмена
        def on_dialog_close():
            self.add_category_dialog_open = False
            if not result:  # Если результат не добавлен (закрыто крестиком)
                on_cancel()
        
        dialog.protocol("WM_DELETE_WINDOW", on_dialog_close)
        
        # Кнопки
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(pady=15)
        
        ctk.CTkButton(btn_frame, text="OK", command=on_ok, width=100).pack(side=ctk.LEFT, padx=5)
        ctk.CTkButton(btn_frame, text="Отмена", command=on_cancel, width=100).pack(side=ctk.LEFT, padx=5)
        
        # Сразу навешиваем Enter/Escape
        dialog.bind('<Return>', lambda e: on_ok())
        dialog.bind('<Escape>', lambda e: on_cancel())
        
        self.root.wait_window(dialog)
        return result[0] if result else None
    
    def update_templates_display(self) -> None:
        """Обновляем список шаблонов в правой части"""
        current_category = self.category_header.get_selected_category()
        
        # Запоминаем последнюю категорию и поиск
        self._last_displayed_category = current_category
        self._last_search_query = self.search_query
        
        # Стираем все старые виджеты
        for widget in self.templates_frame.winfo_children():
            widget.destroy()
        
        if not current_category:
            # Если ничего не выбрано – просим выбрать
            placeholder = ctk.CTkLabel(
                self.templates_frame, 
                text="👆 Выберите категорию для просмотра шаблонов", 
                text_color="#a0a0a0",
                font=("Segoe UI", 14)
            )
            placeholder.pack(expand=True, pady=100)
            return
        
        # Берём список из кэша менеджера
        templates = self.template_manager.get_templates_cached(current_category)
        
        # Фильтруем по поиску, если он есть
        if self.search_query:
            templates = [t for t in templates 
                        if self.search_query in t.get('title', '').lower() 
                        or self.search_query in t.get('text', '').lower()]
        
        if not templates:
            # Показываем сообщение в зависимости от ситуации
            if self.search_query:
                empty_label = ctk.CTkLabel(
                    self.templates_frame, 
                    text=f'Ничего не найдено: "{self.search_query}"', 
                    text_color="#a0a0a0",
                    font=("Segoe UI", 12)
                )
            else:
                empty_label = ctk.CTkLabel(
                    self.templates_frame, 
                    text="В этой категории пока нет шаблонов", 
                    text_color="#a0a0a0",
                    font=("Segoe UI", 12)
                )
            empty_label.pack(expand=True, pady=100)
            return
        
        # Контейнер для будущего скролла
        content_container = ctk.CTkFrame(self.templates_frame, fg_color="transparent")
        content_container.pack(fill=ctk.BOTH, expand=True)
        
        # Строим скролируемый список
        self.create_modern_scrollable_frame(templates, content_container, current_category)
    
    def force_update_templates_display(self) -> None:
        """Сбрасываем кеш и перерисовываем шаблоны"""
        self._last_displayed_category = None
        self._last_search_query = None
        self.update_templates_display()
    
    def create_modern_scrollable_frame(self, templates: list, parent_container, current_category: str) -> None:
        """Настраиваем скролл и подгрузку карточек"""
        # Фильтрация уже сделана выше, тут просто сохраняем что пришло
        filtered_templates = templates
        
        # Основной контейнер
        container = ctk.CTkFrame(parent_container, fg_color="transparent")
        container.pack(fill=ctk.BOTH, expand=True)
        
        # Если после фильтра ничего не осталось
        if not filtered_templates and self.search_query:
            no_results = ctk.CTkLabel(
                container,
                text=f'Шаблоны не найдены: "{self.search_query}"',
                text_color="#a0a0a0",
                font=("Segoe UI", 12)
            )
            no_results.pack(expand=True, pady=100)
            return
        
        # Canvas и скроллбар
        canvas = ctk.CTkCanvas(
            container, 
            bg="#1a1a1a",
            highlightthickness=0
        )
        
        scrollbar = ctk.CTkScrollbar(
            container, 
            orientation="vertical", 
            command=canvas.yview
        )
        
        scrollable_frame = ctk.CTkFrame(canvas, fg_color="#1a1a1a")
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        # Получаем доступную ширину
        available_width = self.templates_frame.winfo_width()
        if available_width <= 1:
            available_width = 900  # Значение по умолчанию
        
        canvas_id = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=available_width - 20)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Автоматическое изменение ширины контента
        def configure_canvas(event):
            canvas.itemconfig(canvas_id, width=event.width - 20)
        
        canvas.bind("<Configure>", configure_canvas)
        
        # Прокрутка колесиком по всей зоне
        def on_mousewheel(event):
            """Обработка скролла мышью по всему canvas"""
            # Двигаем вверх/вниз в зависимости от направления
            if event.num == 5 or event.delta < 0:
                canvas.yview_scroll(3, "units")
            elif event.num == 4 or event.delta > 0:
                canvas.yview_scroll(-3, "units")
        
        # Привязываем обработчик ко всем виджетам внутри
        canvas.bind("<MouseWheel>", on_mousewheel)
        canvas.bind("<Button-4>", on_mousewheel)
        canvas.bind("<Button-5>", on_mousewheel)
        scrollable_frame.bind("<MouseWheel>", on_mousewheel)
        scrollable_frame.bind("<Button-4>", on_mousewheel)
        scrollable_frame.bind("<Button-5>", on_mousewheel)
        
        # Рисуем каждую карточку шаблона
        templates_full = self.template_manager.get_templates_cached(current_category)
        for idx, template in enumerate(filtered_templates):
            # Найди реальный индекс в полном списке
            real_idx = None
            for full_idx, full_tpl in enumerate(templates_full):
                if full_tpl.get('title') == template.get('title'):
                    real_idx = full_idx
                    break
            
            TemplateWidget(
                parent=scrollable_frame,
                template=template,
                template_index=real_idx,
                copy_callback=self.copy_template_text,
                edit_callback=self.edit_template_with_index,
                pin_callback=self.toggle_pin_template_by_name,
                stats_callback=self.show_template_stats
            )
        
        # Финальная упаковка
        canvas.pack(side="left", fill="both", expand=True, padx=(0, 5))
        scrollbar.pack(side="right", fill="y")
    
    def display_top_used_templates(self, parent_container, category: str) -> None:
        """Опциональный блок с тремя самыми популярными шаблонами"""
        top_templates = self.template_manager.get_top_used_templates(category, limit=3)
        
        if not top_templates or sum(t.get('stats', {}).get('usage_count', 0) for t in top_templates) == 0:
            # Если никто ещё не копировал текст – просто пропускаем блок
            return
        
        # Секция топ используемых
        top_frame = ctk.CTkFrame(parent_container, fg_color=COLORS.BG_MEDIUM, corner_radius=10)
        top_frame.pack(fill=ctk.X, pady=(0, 15), padx=0)
        
        # Заголовок
        header_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        header_frame.pack(fill=ctk.X, padx=15, pady=(10, 5))
        
        header_label = ctk.CTkLabel(
            header_frame,
            text="🏆 Топ используемых шаблонов",
            font=("Segoe UI", 12, "bold"),
            text_color="#1E90FF"
        )
        header_label.pack(anchor="w")
        
        # Сами популярные шаблоны
        for idx, template in enumerate(top_templates, 1):
            usage_count = template.get('stats', {}).get('usage_count', 0)
            if usage_count == 0:
                continue
            
            item_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
            item_frame.pack(fill=ctk.X, padx=15, pady=3)
            
            # Ранг
            rank_label = ctk.CTkLabel(
                item_frame,
                text=f"#{idx}",
                font=("Segoe UI", 11, "bold"),
                text_color="#FFD700",
                width=30
            )
            rank_label.pack(side=ctk.LEFT, padx=(0, 10))
            
            # Название и количество использований
            info_label = ctk.CTkLabel(
                item_frame,
                text=f"{template.get('title', 'Шаблон')} ({usage_count}x)",
                font=("Segoe UI", 11),
                text_color="#FFFFFF",
                anchor="w"
            )
            info_label.pack(side=ctk.LEFT, fill=ctk.X, expand=True)
    
    def copy_template_text(self, template: dict) -> None:
        """Копируем текст в буфер и увеличиваем счётчик"""
        text = template.get('text', '')
        if copy_to_clipboard(self.root, text):
            # Сразу обновляем статистику без перерисовки
            current_category = self.category_header.get_selected_category()
            if current_category:
                self.template_manager.increment_usage(current_category, template)
            self.show_status_message("✓ Текст скопирован")
        else:
            self.show_status_message("✗ Ошибка копирования")
    
    def toggle_pin_template(self, template_index: int) -> None:
        """Старый способ закрепить шаблон по индексу (оставлен для совместимости)"""
        current_category = self.category_header.get_selected_category()
        if not current_category:
            return
        
        if self.template_manager.toggle_pin_template(current_category, template_index):
            self.force_update_templates_display()
        else:
            self.show_status_message("✗ Ошибка закрепления")
    
    def toggle_pin_template_by_name(self, template: dict) -> None:
        """Нормальный способ закрепить/открепить шаблон по названию"""
        current_category = self.category_header.get_selected_category()
        if not current_category:
            return
        
        if self.template_manager.toggle_pin_template_by_name(current_category, template):
            # Узнаём новое состояние из свежего списка
            templates = self.template_manager.get_templates(current_category)
            for tpl in templates:
                if tpl.get('title') == template.get('title'):
                    is_pinned = tpl.get('pinned', False)
                    break
            else:
                is_pinned = False
            
            # Перерисовываем список
            self.force_update_templates_display()
            
            # Показываем статус
            if is_pinned:
                self.show_status_message("⭐ Шаблон закреплён")
            else:
                self.show_status_message("☆ Закрепление снято")
        else:
            self.show_status_message("✗ Ошибка закрепления")
    
    def edit_template_with_index(self, template: dict, template_index: int = None) -> None:
        """Позволяет открыть редактор, даже если есть только название"""
        current_category = self.category_header.get_selected_category()
        if not current_category:
            return
        
        # Если индекс не передали, ищем его по названию
        if template_index is None:
            templates = self.template_manager.get_templates(current_category)
            for idx, tpl in enumerate(templates):
                if tpl.get('title') == template.get('title'):
                    template_index = idx
                    break
        
        if template_index is None:
            self.show_status_message("✗ Шаблон не найден")
            return
        
        # Вызываем основной метод редактирования
        self.edit_template(template_index)
    
    def edit_template(self, template_index: int) -> None:
        """Диалог редактирования шаблона"""
        # Следим, чтобы окно было одно
        if self.edit_template_dialog_open:
            return
        
        current_category = self.category_header.get_selected_category()
        if not current_category:
            self.show_status_message("⚠ Сначала выберите категорию")
            return
        
        templates = self.template_manager.get_templates(current_category)
        if not templates or template_index >= len(templates) or template_index < 0:
            self.show_status_message("⚠ Ошибка: шаблон не найден")
            return
        
        self.edit_template_dialog_open = True
        
        template = templates[template_index]
        
        # Снимаем флаг при закрытии
        def on_close():
            self.edit_template_dialog_open = False
        
        # Диалог редактирования
        dialog = self.create_custom_dialog("Редактировать шаблон", 750, 700, on_close_callback=on_close)
        
        # Обработчик крестика
        dialog.protocol("WM_DELETE_WINDOW", on_close)
        
        # Контент
        main_frame = ctk.CTkFrame(dialog.content_frame, fg_color="#1a1a1a")
        main_frame.pack(fill=ctk.BOTH, expand=True, padx=15, pady=15)
        
        # Заголовок
        title_label = ctk.CTkLabel(
            main_frame,
            text=f"Редактировать шаблон в категории '{current_category}'",
            font=("Segoe UI", 14, "bold"),
            text_color="white"
        )
        title_label.pack(anchor="w", pady=(0, 15))
        
        # Поле для названия шаблона
        ctk.CTkLabel(main_frame, text="Название шаблона:", text_color="white").pack(anchor="w", pady=(10, 3))
        
        title_entry = ctk.CTkTextbox(
            main_frame,
            height=2,
            font=("Segoe UI Emoji", 12),
            text_color="white",
            fg_color="#2b2b2b",
            border_color="#404040",
            border_width=1
        )
        title_entry.pack(fill=ctk.X, pady=(0, 15))
        title_entry.insert("1.0", template['title'])
        self.setup_context_menu_for_widget(title_entry)
        
        # Поле для текста шаблона
        ctk.CTkLabel(main_frame, text="Текст шаблона:", text_color="white").pack(anchor="w", pady=(10, 3))
        
        text_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        text_frame.pack(fill=ctk.BOTH, expand=True, pady=(0, 15))
        
        # Текстовое поле для содержимого шаблона
        text_widget = ctk.CTkTextbox(
            text_frame,
            height=18,
            width=70,
            font=("Segoe UI", 12)
        )
        text_widget.insert("1.0", template['text'])
        text_widget.pack(fill=ctk.BOTH, expand=True)
        self.setup_context_menu_for_widget(text_widget)
        
        # Кнопки действий
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill=ctk.X, pady=(10, 0), anchor="e")
        
        def on_save():
            template_title = title_entry.get("1.0", ctk.END).strip()
            template_text = text_widget.get("1.0", ctk.END).strip()
            
            if not template_title:
                self.show_status_message("✗ Введите название")
                return
            
            if not template_text:
                self.show_status_message("✗ Введите текст")
                return
            
            if self.template_manager.edit_template(current_category, template_index, template_title, template_text):
                # Не забываем обновить поисковый индекс
                self.search_indexer.build_index(self.template_manager)
                self.show_status_message("✓ Шаблон обновлен")
                self.force_update_templates_display()
                self.edit_template_dialog_open = False
                dialog.destroy()
            else:
                self.show_status_message("✗ Ошибка сохранения")
        
        def on_delete():
            self.edit_template_dialog_open = False
            dialog.destroy()
            # Дополнительное подтверждение удаления
            confirm_dialog = self.create_custom_dialog("Подтверждение", 350, 175)
            
            confirm_frame = ctk.CTkFrame(confirm_dialog.content_frame, fg_color="#1a1a1a")
            confirm_frame.pack(fill=ctk.BOTH, expand=True, padx=15, pady=15)
            
            ctk.CTkLabel(
                confirm_frame,
                text="Удалить этот шаблон?",
                text_color="white",
                font=("Segoe UI", 12)
            ).pack(pady=20)
            
            btn_confirm_frame = ctk.CTkFrame(confirm_frame, fg_color="transparent")
            btn_confirm_frame.pack(pady=10)
            
            def confirm_delete():
                if self.template_manager.delete_template(current_category, template_index):
                    # После удаления тоже перестраиваем индекс
                    self.search_indexer.build_index(self.template_manager)
                    self.show_status_message("✓ Шаблон удален")
                    self.force_update_templates_display()
                    confirm_dialog.destroy()
                else:
                    self.show_status_message("✗ Ошибка удаления")
                    confirm_dialog.destroy()
            
            ctk.CTkButton(btn_confirm_frame, text="Да", command=confirm_delete, width=100).pack(side=ctk.LEFT, padx=5)
            ctk.CTkButton(btn_confirm_frame, text="Нет", command=confirm_dialog.destroy, width=100).pack(side=ctk.LEFT, padx=5)
        
        def on_cancel():
            self.edit_template_dialog_open = False
            dialog.destroy()
        
        save_img2 = EmojiIconButton.get_ctk_image("💾", size=16)
        ctk.CTkButton(
            btn_frame,
            text="Сохранить",
            image=save_img2,
            compound="left",
            command=on_save,
            width=150
        ).pack(side=ctk.LEFT, padx=5)
        
        delete_img = EmojiIconButton.get_ctk_image("🗑️", size=16)
        ctk.CTkButton(
            btn_frame,
            text="Удалить",
            image=delete_img,
            compound="left",
            command=on_delete,
            fg_color="#d32f2f",
            hover_color="#b71c1c",
            width=150
        ).pack(side=ctk.LEFT, padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="Отмена",
            command=on_cancel,
            width=100
        ).pack(side=ctk.LEFT, padx=5)
    
    def show_template_stats(self, template: dict) -> None:
        """Маленькое окошко с количеством копирований выбранного шаблона"""
        current_category = self.category_header.get_selected_category()
        if not current_category:
            return
        
        # Берём статистику у менеджера
        stats = self.template_manager.get_template_stats(current_category, template)
        usage_count = stats.get('usage_count', 0) if stats else 0
        
        # Простое окно без наворотов
        stats_dialog = ctk.CTkToplevel(self.root)
        stats_dialog.title("Статистика использования")
        stats_dialog.geometry("400x250")
        
        # Та же иконка что и раньше
        try:
            icon_paths = PATHS.get_icon_paths()
            for path in icon_paths:
                if path and path.exists():
                    stats_dialog.iconbitmap(str(path))
                    break
        except:
            pass
        
        stats_dialog.attributes("-topmost", True)
        stats_dialog.resizable(False, False)
        
        # Контент
        main_frame = ctk.CTkFrame(stats_dialog, fg_color="transparent")
        main_frame.pack(fill=ctk.BOTH, expand=True, padx=20, pady=20)
        
        # Название шаблона
        title_label = ctk.CTkLabel(
            main_frame,
            text=template.get('title', 'Шаблон'),
            font=("Segoe UI", 14, "bold"),
            text_color="#FFFFFF"
        )
        title_label.pack(anchor="w", pady=(0, 15))
        
        # Статистика
        stats_text = f"👁️ Использован {usage_count} раз"
        stats_label = ctk.CTkLabel(
            main_frame,
            text=stats_text,
            font=("Segoe UI", 13),
            text_color="#1E90FF"
        )
        stats_label.pack(anchor="w", pady=10)
        
        # Кнопка закрытия
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill=ctk.X, pady=(20, 0))
        
        close_btn = ctk.CTkButton(
            btn_frame,
            text="Закрыть",
            command=stats_dialog.destroy,
            width=100,
            height=32
        )
        close_btn.pack(side=ctk.RIGHT)
        
        # Горячие клавиши
        stats_dialog.bind('<Escape>', lambda e: stats_dialog.destroy())
        stats_dialog.bind('<Return>', lambda e: stats_dialog.destroy())
        
        # Центрируем окно
        stats_dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (stats_dialog.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (stats_dialog.winfo_height() // 2)
        stats_dialog.geometry(f"+{x}+{y}")
