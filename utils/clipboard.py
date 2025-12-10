import tkinter as tk
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import tkinter as tk

def copy_to_clipboard(root: 'tk.Tk', text: str) -> bool:
    """
    Копируем текст в буфер обмена (чтобы можно было Ctrl+V)
    
    Args:
        root: Главное окно программы
        text: Текст который копируем
    
    Returns:
        bool: Получилось скопировать или нет
    """
    try:
        # Проверяем что текст не слишком большой (больше 10 МБ буфер может не осилить)
        MAX_CLIPBOARD_SIZE = 10 * 1024 * 1024  # 10 МБ максимум
        if len(text.encode('utf-8')) > MAX_CLIPBOARD_SIZE:
            return False
        
        root.clipboard_clear()  # Очищаем буфер
        root.clipboard_append(text)  # Добавляем наш текст
        root.update()  # Обновляем чтобы текст остался в буфере после закрытия программы
        return True
    except Exception:
        return False