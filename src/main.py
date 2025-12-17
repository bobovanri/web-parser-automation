"""
Главный скрипт для запуска парсинга
Парсит данные и загружает их в Google Sheets
"""

import os
import sys
import json
import logging
from datetime import datetime
from typing import List, Dict
from parser import UniversalParser
from google_sheets import GoogleSheetsManager

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('parser.log')
    ]
)
logger = logging.getLogger(__name__)


def load_config(config_path: str = 'config/sites.json') -> Dict:
    """Загрузка конфигурации сайтов для парсинга"""
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        logger.info(f"Конфигурация загружена из {config_path}")
        return config
    except FileNotFoundError:
        logger.warning(f"Файл конфигурации {config_path} не найден, использую примеры по умолчанию")
        return get_default_config()
    except Exception as e:
        logger.error(f"Ошибка загрузки конфигурации: {e}")
        return get_default_config()


def get_default_config() -> Dict:
    """Конфигурация по умолчанию с примерами популярных сайтов"""
    return {
        "sites": [
            {
                "name": "Habr - IT новости",
                "url": "https://habr.com/ru/news/",
                "type": "news",
                "enabled": True,
                "config": {
                    "container_selector": "article.tm-articles-list__item",
                    "title_selector": "h2.tm-title a span",
                    "desc_selector": ".article-formatted-body",
                    "link_selector": "h2.tm-title a",
                    "date_selector": "time",
                    "limit": 10
                }
            },
            {
                "name": "RBC - Экономические новости",
                "url": "https://www.rbc.ru/economics/",
                "type": "news",
                "enabled": True,
                "config": {
                    "container_selector": ".item__wrap",
                    "title_selector": ".item__title",
                    "desc_selector": ".item__text",
                    "link_selector": "a",
                    "date_selector": ".item__date",
                    "limit": 10
                }
            },
            {
                "name": "DNS Shop - Ноутбуки",
                "url": "https://www.dns-shop.ru/catalog/17a892f816404e77/noutbuki/",
                "type": "ecommerce",
                "enabled": True,
                "config": {
                    "product_selector": ".catalog-product",
                    "name_selector": ".catalog-product__name",
                    "price_selector": ".product-buy__price",
                    "old_price_selector": ".product-buy__prev",
                    "link_selector": "a.catalog-product__name",
                    "image_selector": "img",
                    "rating_selector": ".product-info__rating",
                    "limit": 15
                }
            }
        ],
        "settings": {
            "save_to_file": True,
            "file_format": "json",
            "clear_old_data": False,
            "max_retries": 3,
            "delay_between_requests": 2
        }
    }


def parse_all_sites(config: Dict) -> List[Dict]:
    """Парсинг всех сайтов из конфигурации"""
    all_results = []
    parser = UniversalParser()
    
    sites = config.get('sites', [])
    enabled_sites = [s for s in sites if s.get('enabled', True)]
    
    logger.info(f"Начинаю парсинг {len(enabled_sites)} сайтов")
    
    for site in enabled_sites:
        try:
            logger.info(f"Парсинг сайта: {site['name']}")
            
            site_type = site.get('type', 'custom')
            url = site['url']
            site_config = site.get('config', {})
            
            # Выбираем метод парсинга в зависимости от типа
            if site_type == 'news':
                results = parser.parse_news_site(url, site_config)
            elif site_type == 'ecommerce':
                results = parser.parse_ecommerce_site(url, site_config)
            else:
                results = parser.parse_custom(url, site_config)
            
            # Добавляем имя сайта к результатам
            for item in results:
                item['site_name'] = site['name']
                
            all_results.extend(results)
            logger.info(f"Получено {len(results)} записей с {site['name']}")
            
        except Exception as e:
            logger.error(f"Ошибка при парсинге {site['name']}: {e}")
            continue
            
    logger.info(f"Всего получено {len(all_results)} записей")
    return all_results


def save_to_local_file(data: List[Dict], format: str = 'json'):
    """Сохранение данных в локальный файл"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    try:
        if format == 'json':
            filename = f'data/parsed_data_{timestamp}.json'
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        elif format == 'csv':
            import pandas as pd
            filename = f'data/parsed_data_{timestamp}.csv'
            df = pd.DataFrame(data)
            df.to_csv(filename, index=False, encoding='utf-8')
        else:
            logger.warning(f"Неизвестный формат файла: {format}")
            return
            
        logger.info(f"Данные сохранены в {filename}")
        
    except Exception as e:
        logger.error(f"Ошибка при сохранении в файл: {e}")


def upload_to_google_sheets(data: List[Dict]):
    """Загрузка данных в Google Sheets"""
    try:
        # Получаем ID таблицы из переменной окружения
        spreadsheet_id = os.environ.get('GOOGLE_SHEET_ID')
        
        if not spreadsheet_id:
            logger.error("Не установлен GOOGLE_SHEET_ID")
            return False
            
        # Создаем менеджер и загружаем данные
        sheets_manager = GoogleSheetsManager()
        sheets_manager.set_spreadsheet_id(spreadsheet_id)
        
        # Опционально: очищаем старые данные
        if os.environ.get('CLEAR_OLD_DATA', 'false').lower() == 'true':
            sheets_manager.clear_sheet()
            logger.info("Старые данные очищены")
            
        # Загружаем новые данные
        sheets_manager.append_data(data)
        logger.info(f"Данные успешно загружены в Google Sheets (ID: {spreadsheet_id})")
        return True
        
    except Exception as e:
        logger.error(f"Ошибка при загрузке в Google Sheets: {e}")
        return False


def main():
    """Главная функция"""
    logger.info("=" * 50)
    logger.info("Запуск парсера")
    logger.info(f"Время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 50)
    
    # Загружаем конфигурацию
    config = load_config()
    
    # Парсим все сайты
    parsed_data = parse_all_sites(config)
    
    if not parsed_data:
        logger.warning("Не удалось получить данные")
        sys.exit(1)
        
    # Сохраняем локально если нужно
    settings = config.get('settings', {})
    if settings.get('save_to_file', True):
        save_to_local_file(parsed_data, settings.get('file_format', 'json'))
        
    # Загружаем в Google Sheets
    success = upload_to_google_sheets(parsed_data)
    
    if success:
        logger.info("✅ Парсинг завершен успешно")
    else:
        logger.warning("⚠️ Парсинг завершен с предупреждениями")
        
    logger.info("=" * 50)
    
    # Возвращаем код завершения для GitHub Actions
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()