"""
Окно приветствия которое показываем когда программа запускается первый раз
"""
import customtkinter as ctk
from config.settings import APP_NAME, APP_AUTHOR
from config.version import VERSION


class WelcomeWindow(ctk.CTkToplevel):
    """Окошко приветствия которое показываем при первом запуске"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        # Настройки окна - размер, заголовок и т.д.
        self.title("Добро пожаловать!")
        self.geometry("600x600")
        self.resizable(False, False)  # Чтобы нельзя было растягивать окно
        
        # Делаем чтобы окно было по центру экрана
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (600 // 2)
        y = (self.winfo_screenheight() // 2) - (600 // 2)
        self.geometry(f"600x600+{x}+{y}")
        
        # Делаем окно модальным (чтобы пока не закроешь его нельзя было кликнуть на главное окно)
        self.transient(parent)
        self.grab_set()
        
        # Строим интерфейс - все кнопки, текст и т.д.
        self._build_ui()
        
        # Ставим фокус на кнопку чтобы можно было нажать Enter
        self.after(100, lambda: self.start_button.focus_set())
    
    def _build_ui(self):
        """Тут создаем весь интерфейс - заголовок, текст, кнопки"""
        # Основной контейнер где будут все элементы
        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        # ==================== ЗАГОЛОВОК ====================
        title_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        title_frame.pack(fill="x", pady=(0, 20))
        
        # Эмодзи машущей руки
        emoji_label = ctk.CTkLabel(
            title_frame,
            text="👋",
            font=("Segoe UI Emoji", 50)
        )
        emoji_label.pack(pady=(0, 8))
        
        # Название программы большими буквами
        app_name_label = ctk.CTkLabel(
            title_frame,
            text=APP_NAME,
            font=("Segoe UI", 28, "bold")
        )
        app_name_label.pack()
        
        # Номер версии маленькими серыми буквами
        version_label = ctk.CTkLabel(
            title_frame,
            text=f"версия {VERSION}",
            font=("Segoe UI", 13),
            text_color="gray"
        )
        version_label.pack(pady=(3, 0))
        
        # ==================== ОПИСАНИЕ ====================
        description_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        description_frame.pack(fill="x", pady=15)
        
        # Текст приветствия
        welcome_text = ctk.CTkLabel(
            description_frame,
            text="Добро пожаловать в Template Helper!",
            font=("Segoe UI", 16, "bold"),
            wraplength=500
        )
        welcome_text.pack(pady=(0, 12))
        
        # Список что умеет программа
        features_text = (
            "Это приложение поможет вам:\n\n"
            "📝 Создавать и управлять текстовыми шаблонами\n"
            "📋 Быстро копировать нужный текст в буфер обмена\n"
            "🔍 Мгновенно находить шаблоны через поиск\n"
            "📌 Закреплять важные шаблоны для быстрого доступа\n"
            "📁 Организовывать шаблоны по категориям"
        )
        
        features_label = ctk.CTkLabel(
            description_frame,
            text=features_text,
            font=("Segoe UI", 13),
            justify="left",
            wraplength=500
        )
        features_label.pack(pady=8)
        
        # ==================== КНОПКА НАЧАТЬ ====================
        self.start_button = ctk.CTkButton(
            main_frame,
            text="Понятно, начать работу",
            font=("Segoe UI", 16, "bold"),
            height=50,
            corner_radius=10,
            fg_color=("#2CC985", "#2FA572"),  # Зеленый цвет в светлой и темной теме
            hover_color=("#27B574", "#28925F"),  # Цвет при наведении мышки
            command=self._on_start
        )
        self.start_button.pack(fill="x", pady=(0, 10))
        
        # ==================== АВТОР ====================
        author_label = ctk.CTkLabel(
            main_frame,
            text=APP_AUTHOR,
            font=("Segoe UI", 11),
            text_color="gray"
        )
        author_label.pack()
        
        # Привязываем Enter и Escape чтобы можно было закрыть окно с клавиатуры
        self.bind("<Return>", lambda e: self._on_start())
        self.bind("<Escape>", lambda e: self._on_start())
    
    def _on_start(self):
        """Закрываем окно приветствия когда нажали кнопку"""
        self.grab_release()
        self.destroy()
