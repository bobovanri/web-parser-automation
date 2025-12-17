#!/usr/bin/env python3
"""
Скрипт для запуска Telegram бота
Может работать на отдельном сервере или локально
"""

import os
import sys
import logging
from dotenv import load_dotenv

# Добавляем путь к модулям
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from telegram_bot import TelegramBot

# Загрузка переменных окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


def main():
    """Главная функция для запуска бота"""
    
    # Получение конфигурации
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    sheet_id = os.getenv('GOOGLE_SHEET_ID')
    
    if not bot_token:
        logger.error("TELEGRAM_BOT_TOKEN не найден в переменных окружения")
        sys.exit(1)
        
    if not sheet_id:
        logger.error("GOOGLE_SHEET_ID не найден в переменных окружения")
        sys.exit(1)
    
    try:
        # Создание и запуск бота
        logger.info("Запуск Telegram бота...")
        bot = TelegramBot(token=bot_token, spreadsheet_id=sheet_id)
        bot.run()
        
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"Ошибка при запуске бота: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()