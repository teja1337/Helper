"""
Менеджер который работает с шаблонами - загружает, сохраняет, редактирует
"""
import json
import os
from typing import List, Dict, Optional
from config.settings import CATEGORIES, PATHS


class TemplateManager:
    """
    Класс для работы с шаблонами и категориями
    
    Attributes:
        current_category_type (str): Какой тип категорий сейчас выбран (клиенты или коллеги)
        files (dict): Пути к .json файлам для каждого типа категорий
        categories (dict): Все категории и шаблоны которые в них
    """
    
    def __init__(self):
        """Создаем менеджер и загружаем шаблоны"""
        # Создаём папку для данных если её еще нет
        os.makedirs(PATHS.APP_DATA_DIR, exist_ok=True)
        
        # По умолчанию открываем категории для клиентов
        self.current_category_type = CATEGORIES.CLIENTS
        
        # Тут храним пути к файлам для разных типов
        self.files = {
            CATEGORIES.CLIENTS: PATHS.TEMPLATES_CLIENTS,
            CATEGORIES.COLLEAGUES: PATHS.TEMPLATES_COLLEAGUES
        }
        
        # Тут будут все наши категории и шаблоны
        self.categories: Dict[str, List[Dict]] = {}
        
        # Для оптимизации - не сохраняем каждый раз сразу, а немного подождем
        self._save_pending = False
        self._save_timer_id = None
        
        # Кэш категорий чтобы быстрее работало
        self._category_cache: Dict[str, List[Dict]] = {}
        self._cache_dirty = True
        
        # Загружаем шаблоны из файла
        self.load_templates()
    
    def get_current_filename(self) -> str:
        """
        Ищем файл .json для текущего типа категорий
        
        Returns:
            str: Полный путь к файлу с шаблонами
        """
        return self.files[self.current_category_type]
    
    def load_templates(self) -> None:
        """Загружаем шаблоны из .json файла"""
        filename = self.get_current_filename()
        
        if os.path.exists(filename):
            try:
                # Открываем файл и читаем JSON
                with open(filename, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Проверяем что данные в правильном формате
                    if isinstance(data, dict):
                        self.categories = self._validate_templates(data)
                    else:
                        raise ValueError("Неверный формат JSON")
            except (json.JSONDecodeError, IOError, ValueError) as e:
                print(f"Ошибка при загрузке шаблонов из {filename}: {e}")
                self._create_default_templates()
        else:
            # Если файла нет - создаем дефолтные шаблоны
            self._create_default_templates()
    
    def _validate_templates(self, data: dict) -> dict:
        """Проверяем что шаблоны из файла нормальные и не сломанные"""
        MAX_TEXT_LENGTH = 50000  # Максимум 50KB текста в одном шаблоне (чтобы не сломалось)
        validated = {}
        
        for category, templates in data.items():
            # Проверяем что templates это список
            if not isinstance(templates, list):
                continue
            
            valid_templates = []
            for template in templates:
                # Проверяем что template это словарь
                if not isinstance(template, dict):
                    continue
                
                # Берем название и текст шаблона
                title = template.get('title', '').strip()
                text = template.get('text', '').strip()
                
                # Пропускаем пустые или слишком большие шаблоны
                if not title or not text or len(text) > MAX_TEXT_LENGTH:
                    continue
                
                # Все ок - добавляем шаблон
                valid_templates.append({
                    'title': title[:200],  # Ограничиваем заголовок 200 символов
                    'text': text,
                    'pinned': template.get('pinned', False),
                    'stats': template.get('stats', {})
                })
            
            if valid_templates:
                validated[category] = valid_templates
        
        return validated if validated else self._get_default_templates()
    
    def _get_default_templates(self) -> dict:
        """Берем стандартные шаблоны которые создаем при первом запуске"""
        if self.current_category_type == CATEGORIES.CLIENTS:
            # Шаблоны для клиентов
            return {
                "Приветствие": [
                    {"title": "Стандартное приветствие", "text": "Здравствуйте! Чем могу помочь?"}
                ],
                "Прощание": [
                    {"title": "Стандартное прощание", "text": "Всего доброго! Обращайтесь еще!"}
                ]
            }
        else:  # CATEGORIES.COLLEAGUES
            # Шаблоны для коллег
            return {
                "Общение": [
                    {"title": "Привет", "text": "Привет! Как дела?"}
                ]
            }
    
    def _create_default_templates(self) -> None:
        """Создаем дефолтные шаблоны и сохраняем их в файл"""
        self.categories = self._get_default_templates()
        self.save_templates()
    
    def save_templates(self) -> bool:
        """
        Сохраняем шаблоны в .json файл
        
        Returns:
            bool: Получилось сохранить или нет
        """
        try:
            filename = self.get_current_filename()
            # Записываем в файл в красивом формате (с отступами)
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.categories, f, ensure_ascii=False, indent=2)
            return True
        except IOError as e:
            print(f"Ошибка при сохранении шаблонов: {e}")
            return False
    
    def schedule_save(self, delay_ms: int = 500):
        """
        Отложенное сохранение - не сохраняем сразу а ждем немного
        Это чтобы если быстро делать несколько изменений - сохранить один раз а не 10
        
        Args:
            delay_ms: Сколько миллисекунд ждать перед сохранением
        """
        import threading
        
        # Если уже запланировано сохранение - отменяем его
        if self._save_timer_id:
            try:
                self._save_timer_id.cancel()
            except:
                pass
        
        # Функция которая сработает через delay_ms миллисекунд
        def delayed_save():
            self.save_templates()
            self._save_pending = False
            self._save_timer_id = None
        
        self._save_pending = True
        self._save_timer_id = threading.Timer(delay_ms / 1000, delayed_save)
        self._save_timer_id.start()
    
    def force_save(self) -> bool:
        """
        Принудительно сохраняем прямо сейчас (отменяем отложенное сохранение)
        
        Returns:
            bool: Получилось сохранить или нет
        """
        # Отменяем таймер если он был запущен
        if self._save_timer_id:
            self._save_timer_id.cancel()
            self._save_timer_id = None
        
        self._save_pending = False
        return self.save_templates()
    
    def set_category_type(self, category_type: str) -> bool:
        """
        Переключаем тип категорий (клиенты/коллеги) и загружаем их шаблоны
        
        Args:
            category_type (str): Тип категорий (CATEGORIES.CLIENTS или CATEGORIES.COLLEAGUES)
        
        Returns:
            bool: Получилось переключить или нет
        """
        if category_type in self.files:
            self.current_category_type = category_type
            self.load_templates()  # Загружаем шаблоны для нового типа
            return True
        return False
    
    def get_category_types(self) -> List[str]:
        """
        Берем список всех типов категорий (клиенты, коллеги)
        
        Returns:
            List[str]: Список типов
        """
        return list(self.files.keys())
    
    def get_categories(self) -> List[str]:
        """
        Берем список всех категорий
        
        Returns:
            List[str]: Названия всех категорий
        """
        return list(self.categories.keys())
    
    def add_category(self, category_name: str) -> bool:
        """
        Добавляем новую категорию
        
        Args:
            category_name (str): Название новой категории
        
        Returns:
            bool: Получилось добавить или нет
        """
        # Проверяем что название не пустое и такой категории еще нет
        if not category_name or category_name in self.categories:
            return False
        
        # Создаем пустую категорию
        self.categories[category_name] = []
        return self.save_templates()
    
    def rename_category(self, old_name: str, new_name: str) -> bool:
        """
        Переименовываем категорию
        
        Args:
            old_name (str): Старое название
            new_name (str): Новое название
        
        Returns:
            bool: Получилось переименовать или нет
        """
        # Проверяем что старая категория существует и новое имя не занято
        if old_name not in self.categories or not new_name or new_name in self.categories:
            return False
        
        # Переименовываем категорию
        self.categories[new_name] = self.categories.pop(old_name)
        return self.save_templates()
    
    def delete_category(self, category_name: str) -> bool:
        """
        Удаляем категорию со всеми шаблонами
        
        Args:
            category_name (str): Название категории которую удаляем
        
        Returns:
            bool: Получилось удалить или нет
        """
        # Проверяем что такая категория существует
        if category_name not in self.categories:
            return False
        
        # Удаляем категорию
        del self.categories[category_name]
        return self.save_templates()
    
    def get_templates(self, category: str) -> List[Dict]:
        """
        Берем все шаблоны из категории (закрепленные показываем первыми)
        
        Args:
            category (str): Название категории
        
        Returns:
            List[Dict]: Список шаблонов (закреплённые в начале списка)
        """
        templates = self.categories.get(category, [])
        # Сортируем чтобы закреплённые (pinned=True) были сверху
        return sorted(templates, key=lambda t: not t.get('pinned', False))
    
    def add_template(self, category: str, title: str, text: str) -> bool:
        """
        Добавляем новый шаблон в категорию
        
        Args:
            category (str): Название категории
            title (str): Заголовок шаблона
            text (str): Текст шаблона
        
        Returns:
            bool: Получилось добавить или нет
        """
        # Проверяем что такая категория существует
        if category not in self.categories:
            return False
        
        # Добавляем новый шаблон
        self.categories[category].append({"title": title, "text": text})
        self._invalidate_category_cache(category)
        return self.save_templates()
    
    def edit_template(self, category: str, index: int, new_title: str, new_text: str) -> bool:
        """
        Редактируем существующий шаблон
        
        Args:
            category (str): Название категории
            index (int): Номер шаблона в списке (начиная с 0)
            new_title (str): Новый заголовок
            new_text (str): Новый текст
        
        Returns:
            bool: Получилось отредактировать или нет
        """
        # Проверяем что категория есть
        if category not in self.categories:
            return False
        
        # Проверяем что индекс в пределах списка
        if not (0 <= index < len(self.categories[category])):
            return False
        
        # Заменяем шаблон на новый
        self.categories[category][index] = {"title": new_title, "text": new_text}
        self._invalidate_category_cache(category)
        return self.save_templates()
    
    def delete_template(self, category: str, index: int) -> bool:
        """
        Удаляем шаблон из категории
        
        Args:
            category (str): Название категории
            index (int): Номер шаблона который удаляем
        
        Returns:
            bool: Получилось удалить или нет
        """
        # Проверки
        if category not in self.categories:
            return False
        
        if not (0 <= index < len(self.categories[category])):
            return False
        
        # Удаляем шаблон
        self.categories[category].pop(index)
        self._invalidate_category_cache(category)
        return self.save_templates()
    
    def toggle_pin_template(self, category: str, index: int) -> bool:
        """
        Закрепляем/откре пляем шаблон (чтобы он был сверху списка или нет)
        
        Args:
            category (str): Название категории
            index (int): Номер шаблона
        
        Returns:
            bool: Получилось или нет
        """
        if category not in self.categories:
            return False
        
        templates = self.categories[category]
        if not (0 <= index < len(templates)):
            return False
        
        # Переключаем закрепление (было True -> станет False и наоборот)
        current_pinned = templates[index].get('pinned', False)
        templates[index]['pinned'] = not current_pinned
        self._invalidate_category_cache(category)
        
        return self.save_templates()
    
    def toggle_pin_template_by_name(self, category: str, template: dict) -> bool:
        """
        Закрепляем/открепляем шаблон по названию
        
        Args:
            category (str): Название категории
            template (dict): Словарь с названием шаблона ('title')
        
        Returns:
            bool: Получилось или нет
        """
        if category not in self.categories:
            return False
        
        templates = self.categories[category]
        title = template.get('title')
        
        # Ищем шаблон по названию
        for tpl in templates:
            if tpl.get('title') == title:
                # Переключаем закрепление
                tpl['pinned'] = not tpl.get('pinned', False)
                self._invalidate_category_cache(category)
                return self.save_templates()
        
        return False
    
    def increment_usage(self, category: str, template: dict) -> bool:
        """
        Увеличиваем счетчик сколько раз использовали шаблон
        
        Args:
            category (str): Название категории
            template (dict): Шаблон
        
        Returns:
            bool: Получилось или нет
        """
        if category not in self.categories:
            return False
        
        templates = self.categories[category]
        title = template.get('title')
        text = template.get('text')
        
        # Находим нужный шаблон
        for tpl in templates:
            if tpl.get('title') == title and tpl.get('text') == text:
                # Создаем stats если их нет
                if 'stats' not in tpl:
                    tpl['stats'] = {'usage_count': 0}
                
                # Увеличиваем счетчик на 1
                tpl['stats']['usage_count'] = tpl['stats'].get('usage_count', 0) + 1
                # Используем отложенное сохранение чтобы быстрее работало
                self.schedule_save(delay_ms=1000)
                return True
        
        return False
    
    def get_top_used_templates(self, category: str, limit: int = 3) -> List[Dict]:
        """
        Берем самые часто используемые шаблоны
        
        Args:
            category (str): Название категории
            limit (int): Сколько шаблонов взять (по умолчанию 3)
        
        Returns:
            List[Dict]: Список топ шаблонов
        """
        if category not in self.categories:
            return []
        
        templates = self.categories[category]
        # Сортируем по количеству использований (больше = выше)
        sorted_templates = sorted(
            templates,
            key=lambda t: t.get('stats', {}).get('usage_count', 0),
            reverse=True
        )
        
        return sorted_templates[:limit]
    
    def get_template_stats(self, category: str, template: dict) -> dict:
        """
        Берем статистику конкретного шаблона
        
        Args:
            category (str): Название категории
            template (dict): Шаблон
        
        Returns:
            dict: Статистика (сколько раз использовали)
        """
        if category not in self.categories:
            return {}
        
        templates = self.categories[category]
        
        # Ищем наш шаблон
        for tpl in templates:
            if tpl.get('title') == template.get('title') and tpl.get('text') == template.get('text'):
                return tpl.get('stats', {'usage_count': 0})
        
        return {}
    
    def reset_statistics(self, category: str) -> bool:
        """
        Сбрасываем статистику всех шаблонов в категории (обнуляем счетчики)
        
        Args:
            category (str): Название категории
        
        Returns:
            bool: Получилось сбросить или нет
        """
        if category not in self.categories:
            return False
        
        # Обнуляем счётчик для всех шаблонов
        for template in self.categories[category]:
            if 'stats' not in template:
                template['stats'] = {}
            template['stats']['usage_count'] = 0
        
        # Очищаем кэш
        self._invalidate_category_cache(category)
        
        # Сохраняем
        return self.save_templates()
    
    def get_templates_cached(self, category: str) -> List[Dict]:
        """
        Берем шаблоны из кэша (работает быстрее чем обычный get_templates)
        Если кэш пустой - загружаем и сохраняем в кэш
        
        Args:
            category: Название категории
        
        Returns:
            Список шаблонов
        """
        # Проверяем есть ли в кэше
        if not self._cache_dirty and category in self._category_cache:
            return self._category_cache[category]
        
        # Загружаем и сохраняем в кэш
        templates = self.get_templates(category)
        self._category_cache[category] = templates
        self._cache_dirty = False
        return templates
    
    def _invalidate_category_cache(self, category: str = None) -> None:
        """Очищаем кэш (чтобы при следующем запросе загрузилась свежая инфа)"""
        if category:
            self._category_cache.pop(category, None)
        else:
            self._category_cache.clear()
        self._cache_dirty = True