"""
Telegram бот для работы с данными из Google Sheets
Позволяет искать, получать статистику и последние записи
"""

import os
import logging
import json
from datetime import datetime, timedelta
from typing import List, Dict
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)
from telegram.constants import ParseMode
import pandas as pd
from google_sheets import GoogleSheetsManager

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Глобальные переменные
sheets_manager = None
user_states = {}  # Хранение состояний пользователей


class TelegramBot:
    """Telegram бот для работы с парсенными данными"""
    
    def __init__(self, token: str, spreadsheet_id: str):
        """
        Инициализация бота
        
        Args:
            token: Telegram bot token
            spreadsheet_id: ID Google таблицы
        """
        self.token = token
        self.spreadsheet_id = spreadsheet_id
        self.sheets_manager = GoogleSheetsManager()
        self.sheets_manager.set_spreadsheet_id(spreadsheet_id)
        self.application = None
        
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /start"""
        user = update.effective_user
        welcome_text = f"""
👋 Привет, {user.first_name}!

Я бот для работы с данными парсинга. 

📋 **Доступные команды:**

/search <текст> - поиск по всем данным
/last [N] - показать последние N записей (по умолчанию 5)
/stats - статистика данных
/today - данные за сегодня
/yesterday - данные за вчера
/sources - список источников
/help - справка по командам

💡 **Примеры использования:**
• `/search iPhone` - найти все записи с iPhone
• `/last 10` - показать 10 последних записей
• `/stats` - общая статистика

Просто отправьте мне текст для быстрого поиска!
        """
        
        keyboard = [
            [
                InlineKeyboardButton("🔍 Поиск", callback_data="search"),
                InlineKeyboardButton("📊 Статистика", callback_data="stats")
            ],
            [
                InlineKeyboardButton("📰 Последние", callback_data="last"),
                InlineKeyboardButton("📅 Сегодня", callback_data="today")
            ],
            [
                InlineKeyboardButton("ℹ️ Помощь", callback_data="help")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            welcome_text,
            reply_markup=reply_markup,
            parse_mode=ParseMode.MARKDOWN
        )
        
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /help"""
        help_text = """
📚 **Подробная справка по командам:**

**Поиск данных:**
• `/search <текст>` - поиск по всем полям
• `/search_title <текст>` - поиск только по заголовкам
• `/search_price <мин> <макс>` - поиск по диапазону цен

**Просмотр данных:**
• `/last [N]` - последние N записей (по умолчанию 5)
• `/today` - записи за сегодня
• `/yesterday` - записи за вчера
• `/week` - записи за последнюю неделю

**Статистика:**
• `/stats` - общая статистика
• `/sources` - статистика по источникам
• `/trends` - тренды и изменения

**Экспорт:**
• `/export_csv` - экспортировать данные в CSV
• `/export_json` - экспортировать данные в JSON

**Настройки:**
• `/subscribe` - подписаться на уведомления
• `/unsubscribe` - отписаться от уведомлений
• `/settings` - настройки уведомлений

💡 **Совет:** Просто отправьте текст для быстрого поиска!
        """
        
        await update.message.reply_text(help_text, parse_mode=ParseMode.MARKDOWN)
        
    async def search_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /search"""
        if not context.args:
            await update.message.reply_text(
                "❌ Укажите текст для поиска\nПример: `/search iPhone`",
                parse_mode=ParseMode.MARKDOWN
            )
            return
            
        search_term = ' '.join(context.args)
        await self._perform_search(update, search_term)
        
    async def _perform_search(self, update: Update, search_term: str):
        """Выполнение поиска"""
        try:
            # Показываем индикатор загрузки
            loading_msg = await update.message.reply_text("🔍 Ищу...")
            
            # Выполняем поиск
            results = self.sheets_manager.search_data(search_term)
            
            # Удаляем сообщение о загрузке
            await loading_msg.delete()
            
            if not results:
                await update.message.reply_text(
                    f"❌ По запросу *{search_term}* ничего не найдено",
                    parse_mode=ParseMode.MARKDOWN
                )
                return
                
            # Форматируем результаты
            response = f"🔍 **Найдено {len(results)} результатов по запросу:** _{search_term}_\n\n"
            
            for i, item in enumerate(results[:10], 1):  # Показываем максимум 10
                response += self._format_item(item, i)
                
                # Telegram имеет лимит на длину сообщения
                if len(response) > 3500:
                    response += "\n_...и другие результаты_"
                    break
                    
            if len(results) > 10:
                response += f"\n📊 _Показаны первые 10 из {len(results)} результатов_"
                
            await update.message.reply_text(response, parse_mode=ParseMode.MARKDOWN)
            
        except Exception as e:
            logger.error(f"Ошибка при поиске: {e}")
            await update.message.reply_text(
                "❌ Произошла ошибка при поиске. Попробуйте позже."
            )
            
    async def last_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /last"""
        try:
            # Определяем количество записей
            count = 5
            if context.args and context.args[0].isdigit():
                count = min(int(context.args[0]), 20)  # Максимум 20
                
            # Получаем данные
            all_data = self.sheets_manager.read_data()
            
            if not all_data:
                await update.message.reply_text("📭 Нет данных в таблице")
                return
                
            # Берем последние N записей
            last_items = all_data[-count:]
            last_items.reverse()  # Сначала самые новые
            
            response = f"📰 **Последние {len(last_items)} записей:**\n\n"
            
            for i, item in enumerate(last_items, 1):
                response += self._format_item(item, i)
                
                if len(response) > 3500:
                    response += "\n_...список обрезан_"
                    break
                    
            await update.message.reply_text(response, parse_mode=ParseMode.MARKDOWN)
            
        except Exception as e:
            logger.error(f"Ошибка при получении последних записей: {e}")
            await update.message.reply_text("❌ Произошла ошибка. Попробуйте позже.")
            
    async def stats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /stats"""
        try:
            # Получаем все данные
            all_data = self.sheets_manager.read_data()
            
            if not all_data:
                await update.message.reply_text("📭 Нет данных для статистики")
                return
                
            # Преобразуем в DataFrame для анализа
            df = pd.DataFrame(all_data)
            
            # Собираем статистику
            total_records = len(df)
            
            # Статистика по источникам
            source_stats = ""
            if 'source' in df.columns:
                source_counts = df['source'].value_counts().head(5)
                source_stats = "\n".join([f"• {source}: {count}" for source, count in source_counts.items()])
                
            # Статистика по датам
            date_stats = ""
            if 'timestamp' in df.columns or 'date' in df.columns or 'parsed_at' in df.columns:
                date_col = 'timestamp' if 'timestamp' in df.columns else ('date' if 'date' in df.columns else 'parsed_at')
                try:
                    df['date_parsed'] = pd.to_datetime(df[date_col])
                    today_count = len(df[df['date_parsed'].dt.date == datetime.now().date()])
                    yesterday_count = len(df[df['date_parsed'].dt.date == (datetime.now() - timedelta(days=1)).date()])
                    week_count = len(df[df['date_parsed'] >= datetime.now() - timedelta(days=7)])
                    
                    date_stats = f"""
📅 **По времени:**
• Сегодня: {today_count}
• Вчера: {yesterday_count}
• За неделю: {week_count}
                    """
                except:
                    pass
                    
            # Статистика по ценам (если есть)
            price_stats = ""
            if 'price' in df.columns:
                try:
                    prices = pd.to_numeric(df['price'], errors='coerce').dropna()
                    if len(prices) > 0:
                        price_stats = f"""
💰 **Цены:**
• Минимальная: {prices.min():.2f}
• Максимальная: {prices.max():.2f}
• Средняя: {prices.mean():.2f}
                        """
                except:
                    pass
                    
            response = f"""
📊 **Статистика данных:**

📝 **Общее количество записей:** {total_records}

🌐 **Топ источников:**
{source_stats if source_stats else 'Нет данных'}

{date_stats}

{price_stats}

⏱ **Последнее обновление:** {datetime.now().strftime('%Y-%m-%d %H:%M')}
            """
            
            await update.message.reply_text(response, parse_mode=ParseMode.MARKDOWN)
            
        except Exception as e:
            logger.error(f"Ошибка при подсчете статистики: {e}")
            await update.message.reply_text("❌ Произошла ошибка при подсчете статистики")
            
    async def today_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /today"""
        await self._get_by_date(update, datetime.now().date())
        
    async def yesterday_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /yesterday"""
        await self._get_by_date(update, (datetime.now() - timedelta(days=1)).date())
        
    async def _get_by_date(self, update: Update, target_date):
        """Получение записей за определенную дату"""
        try:
            all_data = self.sheets_manager.read_data()
            
            if not all_data:
                await update.message.reply_text("📭 Нет данных")
                return
                
            # Фильтруем по дате
            filtered = []
            for item in all_data:
                # Проверяем разные возможные поля с датой
                date_str = item.get('timestamp') or item.get('date') or item.get('parsed_at', '')
                try:
                    item_date = pd.to_datetime(date_str).date()
                    if item_date == target_date:
                        filtered.append(item)
                except:
                    continue
                    
            if not filtered:
                date_str = target_date.strftime('%Y-%m-%d')
                await update.message.reply_text(f"📭 Нет данных за {date_str}")
                return
                
            response = f"📅 **Данные за {target_date.strftime('%Y-%m-%d')}** ({len(filtered)} записей):\n\n"
            
            for i, item in enumerate(filtered[:10], 1):
                response += self._format_item(item, i)
                
                if len(response) > 3500:
                    response += f"\n_...показаны первые {i} из {len(filtered)} записей_"
                    break
                    
            await update.message.reply_text(response, parse_mode=ParseMode.MARKDOWN)
            
        except Exception as e:
            logger.error(f"Ошибка при получении данных по дате: {e}")
            await update.message.reply_text("❌ Произошла ошибка")
            
    async def sources_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /sources"""
        try:
            all_data = self.sheets_manager.read_data()
            
            if not all_data:
                await update.message.reply_text("📭 Нет данных")
                return
                
            df = pd.DataFrame(all_data)
            
            if 'source' not in df.columns:
                await update.message.reply_text("❌ Нет информации об источниках")
                return
                
            source_stats = df['source'].value_counts()
            
            response = "📊 **Статистика по источникам:**\n\n"
            
            for source, count in source_stats.items():
                percentage = (count / len(df)) * 100
                response += f"🌐 **{source}**\n"
                response += f"   Записей: {count} ({percentage:.1f}%)\n\n"
                
            response += f"\n_Всего источников: {len(source_stats)}_"
            
            await update.message.reply_text(response, parse_mode=ParseMode.MARKDOWN)
            
        except Exception as e:
            logger.error(f"Ошибка при получении источников: {e}")
            await update.message.reply_text("❌ Произошла ошибка")
            
    async def text_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка текстовых сообщений (быстрый поиск)"""
        search_term = update.message.text
        await self._perform_search(update, search_term)
        
    async def callback_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка нажатий на inline кнопки"""
        query = update.callback_query
        await query.answer()
        
        if query.data == "search":
            await query.message.reply_text(
                "🔍 Отправьте текст для поиска или используйте команду:\n`/search <текст>`",
                parse_mode=ParseMode.MARKDOWN
            )
        elif query.data == "stats":
            # Создаем новый Update объект для вызова команды
            await self.stats_command(query, context)
        elif query.data == "last":
            await self.last_command(query, context)
        elif query.data == "today":
            await self.today_command(query, context)
        elif query.data == "help":
            await self.help_command(query, context)
            
    def _format_item(self, item: Dict, index: int) -> str:
        """Форматирование элемента для вывода"""
        # Базовое форматирование
        result = f"**{index}.** "
        
        # Заголовок/название
        if 'title' in item and item['title']:
            result += f"*{item['title']}*\n"
        elif 'name' in item and item['name']:
            result += f"*{item['name']}*\n"
            
        # Цена
        if 'price' in item and item['price']:
            result += f"💰 Цена: {item['price']}\n"
            
        # Описание
        if 'description' in item and item['description']:
            desc = item['description'][:100] + "..." if len(item['description']) > 100 else item['description']
            result += f"📝 {desc}\n"
            
        # Ссылка
        if 'link' in item and item['link']:
            result += f"🔗 [Подробнее]({item['link']})\n"
        elif 'url' in item and item['url']:
            result += f"🔗 [Подробнее]({item['url']})\n"
            
        # Источник
        if 'source' in item and item['source']:
            result += f"📍 Источник: {item['source']}\n"
            
        # Дата
        if 'date' in item and item['date']:
            result += f"📅 {item['date']}\n"
        elif 'timestamp' in item and item['timestamp']:
            result += f"📅 {item['timestamp']}\n"
            
        result += "\n"
        return result
        
    def run(self):
        """Запуск бота"""
        # Создаем приложение
        self.application = Application.builder().token(self.token).build()
        
        # Регистрируем обработчики
        self.application.add_handler(CommandHandler("start", self.start))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("search", self.search_command))
        self.application.add_handler(CommandHandler("last", self.last_command))
        self.application.add_handler(CommandHandler("stats", self.stats_command))
        self.application.add_handler(CommandHandler("today", self.today_command))
        self.application.add_handler(CommandHandler("yesterday", self.yesterday_command))
        self.application.add_handler(CommandHandler("sources", self.sources_command))
        
        # Обработчик текстовых сообщений (для быстрого поиска)
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.text_message))
        
        # Обработчик inline кнопок
        self.application.add_handler(CallbackQueryHandler(self.callback_handler))
        
        # Запускаем бота
        logger.info("Бот запущен...")
        self.application.run_polling(allowed_updates=Update.ALL_TYPES)


def main():
    """Главная функция"""
    # Получаем настройки из переменных окружения
    bot_token = os.environ.get('TELEGRAM_BOT_TOKEN')
    spreadsheet_id = os.environ.get('GOOGLE_SHEET_ID')
    
    if not bot_token:
        logger.error("Не установлен TELEGRAM_BOT_TOKEN")
        return
        
    if not spreadsheet_id:
        logger.error("Не установлен GOOGLE_SHEET_ID")
        return
        
    # Создаем и запускаем бота
    bot = TelegramBot(bot_token, spreadsheet_id)
    bot.run()


if __name__ == "__main__":
    main()