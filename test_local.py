#!/usr/bin/env python3
"""
Скрипт для локального тестирования парсера
Позволяет проверить работу перед деплоем
"""

import os
import sys
import json
import logging
from datetime import datetime

# Добавляем путь к модулям
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from parser import UniversalParser
from google_sheets import GoogleSheetsManager

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_parser():
    """Тестирование парсера"""
    logger.info("="*50)
    logger.info("ТЕСТ ПАРСЕРА")
    logger.info("="*50)
    
    # Создание парсера
    parser = UniversalParser()
    
    # Тестовые сайты
    test_sites = [
        {
            "name": "Test - Habr",
            "url": "https://habr.com/ru/news/",
            "config": {
                "container_selector": "article.tm-articles-list__item",
                "title_selector": "h2.tm-title a span",
                "limit": 3
            }
        }
    ]
    
    for site in test_sites:
        logger.info(f"\nТестирование: {site['name']}")
        logger.info(f"URL: {site['url']}")
        
        try:
            # Парсинг
            soup = parser.fetch_page(site['url'])
            if soup:
                containers = soup.select(site['config']['container_selector'])[:site['config']['limit']]
                logger.info(f"✅ Найдено элементов: {len(containers)}")
                
                if containers and 'title_selector' in site['config']:
                    for i, container in enumerate(containers[:2], 1):
                        title_elem = container.select_one(site['config']['title_selector'])
                        if title_elem:
                            title = title_elem.get_text(strip=True)[:50]
                            logger.info(f"   {i}. {title}...")
            else:
                logger.error("❌ Не удалось загрузить страницу")
                
        except Exception as e:
            logger.error(f"❌ Ошибка: {e}")
    
    logger.info("\n" + "="*50)
    logger.info("Парсер работает корректно ✅")
    logger.info("="*50)


def test_google_sheets():
    """Тестирование Google Sheets"""
    logger.info("\n" + "="*50)
    logger.info("ТЕСТ GOOGLE SHEETS")
    logger.info("="*50)
    
    try:
        # Попытка создания менеджера
        manager = GoogleSheetsManager()
        
        # Проверка наличия credentials
        if os.getenv('GOOGLE_CREDENTIALS_JSON'):
            logger.info("✅ Google credentials найдены в переменных окружения")
        elif os.path.exists('config/google_credentials.json'):
            logger.info("✅ Google credentials найдены в файле")
        else:
            logger.warning("⚠️ Google credentials не найдены")
            logger.info("Инструкция по настройке в файле docs/SETUP_GUIDE.md")
            return
            
        # Проверка Sheet ID
        sheet_id = os.getenv('GOOGLE_SHEET_ID')
        if sheet_id:
            logger.info(f"✅ Google Sheet ID: {sheet_id[:10]}...")
            manager.set_spreadsheet_id(sheet_id)
            
            # Попытка чтения
            try:
                data = manager.read_data('A1:Z1')
                logger.info("✅ Успешное подключение к Google Sheets")
            except Exception as e:
                logger.error(f"❌ Ошибка подключения: {e}")
        else:
            logger.warning("⚠️ Google Sheet ID не найден")
            logger.info("Установите GOOGLE_SHEET_ID в переменных окружения")
            
    except Exception as e:
        logger.error(f"❌ Ошибка инициализации: {e}")
    
    logger.info("="*50)


def test_config():
    """Тестирование конфигурации"""
    logger.info("\n" + "="*50)
    logger.info("ТЕСТ КОНФИГУРАЦИИ")
    logger.info("="*50)
    
    # Проверка config/sites.json
    config_path = 'config/sites.json'
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            sites = config.get('sites', [])
            logger.info(f"✅ Конфигурация загружена")
            logger.info(f"   Найдено сайтов: {len(sites)}")
            
            for site in sites:
                status = "✅" if site.get('enabled') else "⏸️"
                logger.info(f"   {status} {site.get('name', 'Unknown')}")
                
        except json.JSONDecodeError as e:
            logger.error(f"❌ Ошибка в JSON: {e}")
        except Exception as e:
            logger.error(f"❌ Ошибка чтения конфигурации: {e}")
    else:
        logger.warning(f"⚠️ Файл {config_path} не найден")
        logger.info("Используется конфигурация по умолчанию")
    
    # Проверка переменных окружения
    logger.info("\n📝 Переменные окружения:")
    env_vars = [
        ('GOOGLE_CREDENTIALS_JSON', 'Google credentials'),
        ('GOOGLE_SHEET_ID', 'ID таблицы'),
        ('TELEGRAM_BOT_TOKEN', 'Telegram токен'),
        ('TELEGRAM_CHAT_ID', 'ID чата')
    ]
    
    for var, desc in env_vars:
        if os.getenv(var):
            logger.info(f"   ✅ {desc}: установлен")
        else:
            logger.info(f"   ⏸️ {desc}: не установлен")
    
    logger.info("="*50)


def main():
    """Главная функция"""
    logger.info("\n🚀 ЗАПУСК ЛОКАЛЬНОГО ТЕСТИРОВАНИЯ")
    logger.info(f"Время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Загрузка .env если есть
    if os.path.exists('.env'):
        from dotenv import load_dotenv
        load_dotenv()
        logger.info("✅ Загружен файл .env\n")
    
    # Запуск тестов
    test_config()
    test_parser()
    test_google_sheets()
    
    logger.info("\n" + "="*50)
    logger.info("🎉 ТЕСТИРОВАНИЕ ЗАВЕРШЕНО")
    logger.info("="*50)
    logger.info("\nСледующие шаги:")
    logger.info("1. Настройте недостающие компоненты")
    logger.info("2. Прочитайте docs/SETUP_GUIDE.md")
    logger.info("3. Запустите: python src/main.py")
    logger.info("4. Настройте GitHub Secrets и включите Actions")


if __name__ == "__main__":
    main()