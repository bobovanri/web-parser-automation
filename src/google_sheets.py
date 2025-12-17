"""
Модуль для работы с Google Sheets API
Загружает и обновляет данные в Google таблицах
"""

import os
import json
import logging
from datetime import datetime
from typing import List, Dict, Any
import pandas as pd
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

logger = logging.getLogger(__name__)


class GoogleSheetsManager:
    """Менеджер для работы с Google Sheets"""
    
    def __init__(self, credentials_path: str = None):
        """
        Инициализация менеджера
        
        Args:
            credentials_path: Путь к файлу с credentials или None для использования переменной окружения
        """
        self.service = None
        self.spreadsheet_id = None
        self.init_service(credentials_path)
        
    def init_service(self, credentials_path: str = None):
        """Инициализация сервиса Google Sheets"""
        try:
            # Определяем источник credentials
            if credentials_path and os.path.exists(credentials_path):
                # Используем файл
                creds = service_account.Credentials.from_service_account_file(
                    credentials_path,
                    scopes=['https://www.googleapis.com/auth/spreadsheets']
                )
            else:
                # Используем переменную окружения
                creds_json = os.environ.get('GOOGLE_CREDENTIALS_JSON')
                if not creds_json:
                    raise ValueError("Не найдены Google credentials. Укажите путь к файлу или установите GOOGLE_CREDENTIALS_JSON")
                
                creds_info = json.loads(creds_json)
                creds = service_account.Credentials.from_service_account_info(
                    creds_info,
                    scopes=['https://www.googleapis.com/auth/spreadsheets']
                )
            
            self.service = build('sheets', 'v4', credentials=creds)
            logger.info("Google Sheets сервис успешно инициализирован")
            
        except Exception as e:
            logger.error(f"Ошибка инициализации Google Sheets: {e}")
            raise
            
    def create_spreadsheet(self, title: str) -> str:
        """
        Создание новой таблицы
        
        Args:
            title: Название таблицы
            
        Returns:
            ID созданной таблицы
        """
        try:
            spreadsheet = {
                'properties': {
                    'title': title,
                    'locale': 'ru_RU',
                    'timeZone': 'Europe/Moscow'
                },
                'sheets': [{
                    'properties': {
                        'title': 'Data',
                        'gridProperties': {
                            'rowCount': 1000,
                            'columnCount': 20
                        }
                    }
                }]
            }
            
            result = self.service.spreadsheets().create(body=spreadsheet).execute()
            spreadsheet_id = result.get('spreadsheetId')
            logger.info(f"Создана таблица: {title} (ID: {spreadsheet_id})")
            
            return spreadsheet_id
            
        except HttpError as e:
            logger.error(f"Ошибка создания таблицы: {e}")
            raise
            
    def set_spreadsheet_id(self, spreadsheet_id: str):
        """Установка ID таблицы для работы"""
        self.spreadsheet_id = spreadsheet_id
        logger.info(f"Установлен ID таблицы: {spreadsheet_id}")
        
    def clear_sheet(self, range_name: str = 'Data!A:Z'):
        """Очистка диапазона в таблице"""
        if not self.spreadsheet_id:
            raise ValueError("Не установлен ID таблицы")
            
        try:
            self.service.spreadsheets().values().clear(
                spreadsheetId=self.spreadsheet_id,
                range=range_name
            ).execute()
            logger.info(f"Очищен диапазон {range_name}")
            
        except HttpError as e:
            logger.error(f"Ошибка очистки таблицы: {e}")
            raise
            
    def append_data(self, data: List[Dict], sheet_name: str = 'Data'):
        """
        Добавление данных в конец таблицы
        
        Args:
            data: Список словарей с данными
            sheet_name: Имя листа
        """
        if not self.spreadsheet_id:
            raise ValueError("Не установлен ID таблицы")
            
        if not data:
            logger.warning("Нет данных для добавления")
            return
            
        try:
            # Преобразуем в DataFrame для удобства
            df = pd.DataFrame(data)
            
            # Добавляем timestamp если его нет
            if 'timestamp' not in df.columns:
                df['timestamp'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Проверяем, есть ли уже заголовки
            range_name = f'{sheet_name}!A1:Z1'
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id,
                range=range_name
            ).execute()
            
            values = result.get('values', [])
            
            if not values:
                # Добавляем заголовки
                headers = [df.columns.tolist()]
                self.service.spreadsheets().values().update(
                    spreadsheetId=self.spreadsheet_id,
                    range=f'{sheet_name}!A1',
                    valueInputOption='RAW',
                    body={'values': headers}
                ).execute()
                logger.info("Добавлены заголовки")
            
            # Добавляем данные
            values_to_append = df.fillna('').values.tolist()
            
            self.service.spreadsheets().values().append(
                spreadsheetId=self.spreadsheet_id,
                range=f'{sheet_name}!A:Z',
                valueInputOption='RAW',
                insertDataOption='INSERT_ROWS',
                body={'values': values_to_append}
            ).execute()
            
            logger.info(f"Добавлено {len(values_to_append)} строк в таблицу")
            
        except HttpError as e:
            logger.error(f"Ошибка добавления данных: {e}")
            raise
            
    def update_data(self, data: List[Dict], sheet_name: str = 'Data', clear_first: bool = True):
        """
        Полное обновление данных в таблице
        
        Args:
            data: Список словарей с данными
            sheet_name: Имя листа
            clear_first: Очистить таблицу перед обновлением
        """
        if not self.spreadsheet_id:
            raise ValueError("Не установлен ID таблицы")
            
        if not data:
            logger.warning("Нет данных для обновления")
            return
            
        try:
            # Очищаем таблицу если нужно
            if clear_first:
                self.clear_sheet(f'{sheet_name}!A:Z')
            
            # Преобразуем в DataFrame
            df = pd.DataFrame(data)
            
            # Добавляем timestamp
            if 'timestamp' not in df.columns:
                df['timestamp'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Подготавливаем данные с заголовками
            values = [df.columns.tolist()] + df.fillna('').values.tolist()
            
            # Обновляем таблицу
            self.service.spreadsheets().values().update(
                spreadsheetId=self.spreadsheet_id,
                range=f'{sheet_name}!A1',
                valueInputOption='RAW',
                body={'values': values}
            ).execute()
            
            logger.info(f"Обновлено {len(values)-1} строк в таблице")
            
            # Форматируем таблицу
            self._format_sheet(sheet_name, len(df.columns))
            
        except HttpError as e:
            logger.error(f"Ошибка обновления данных: {e}")
            raise
            
    def read_data(self, range_name: str = 'Data!A:Z') -> List[Dict]:
        """
        Чтение данных из таблицы
        
        Args:
            range_name: Диапазон для чтения
            
        Returns:
            Список словарей с данными
        """
        if not self.spreadsheet_id:
            raise ValueError("Не установлен ID таблицы")
            
        try:
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id,
                range=range_name
            ).execute()
            
            values = result.get('values', [])
            
            if not values:
                logger.warning("Таблица пуста")
                return []
            
            # Первая строка - заголовки
            headers = values[0]
            data = []
            
            for row in values[1:]:
                # Дополняем короткие строки пустыми значениями
                row_data = row + [''] * (len(headers) - len(row))
                data.append(dict(zip(headers, row_data)))
            
            logger.info(f"Прочитано {len(data)} строк из таблицы")
            return data
            
        except HttpError as e:
            logger.error(f"Ошибка чтения данных: {e}")
            raise
            
    def search_data(self, search_term: str, column: str = None) -> List[Dict]:
        """
        Поиск данных в таблице
        
        Args:
            search_term: Строка для поиска
            column: Название колонки для поиска (None = поиск по всем)
            
        Returns:
            Список найденных записей
        """
        data = self.read_data()
        results = []
        
        for row in data:
            if column:
                # Поиск в конкретной колонке
                if column in row and search_term.lower() in str(row[column]).lower():
                    results.append(row)
            else:
                # Поиск по всем колонкам
                for value in row.values():
                    if search_term.lower() in str(value).lower():
                        results.append(row)
                        break
        
        logger.info(f"Найдено {len(results)} записей по запросу '{search_term}'")
        return results
        
    def _format_sheet(self, sheet_name: str, num_columns: int):
        """Форматирование таблицы"""
        try:
            # Получаем ID листа
            sheet_metadata = self.service.spreadsheets().get(
                spreadsheetId=self.spreadsheet_id
            ).execute()
            
            sheet_id = None
            for sheet in sheet_metadata.get('sheets', []):
                if sheet['properties']['title'] == sheet_name:
                    sheet_id = sheet['properties']['sheetId']
                    break
            
            if sheet_id is None:
                return
            
            requests = [
                # Жирный шрифт для заголовков
                {
                    'repeatCell': {
                        'range': {
                            'sheetId': sheet_id,
                            'startRowIndex': 0,
                            'endRowIndex': 1
                        },
                        'cell': {
                            'userEnteredFormat': {
                                'textFormat': {'bold': True},
                                'backgroundColor': {
                                    'red': 0.9,
                                    'green': 0.9,
                                    'blue': 0.9
                                }
                            }
                        },
                        'fields': 'userEnteredFormat(textFormat,backgroundColor)'
                    }
                },
                # Автоподбор ширины колонок
                {
                    'autoResizeDimensions': {
                        'dimensions': {
                            'sheetId': sheet_id,
                            'dimension': 'COLUMNS',
                            'startIndex': 0,
                            'endIndex': num_columns
                        }
                    }
                },
                # Закрепление первой строки
                {
                    'updateSheetProperties': {
                        'properties': {
                            'sheetId': sheet_id,
                            'gridProperties': {
                                'frozenRowCount': 1
                            }
                        },
                        'fields': 'gridProperties.frozenRowCount'
                    }
                }
            ]
            
            self.service.spreadsheets().batchUpdate(
                spreadsheetId=self.spreadsheet_id,
                body={'requests': requests}
            ).execute()
            
            logger.info("Таблица отформатирована")
            
        except Exception as e:
            logger.warning(f"Не удалось отформатировать таблицу: {e}")


# Вспомогательные функции
def init_google_sheets(spreadsheet_id: str = None) -> GoogleSheetsManager:
    """
    Инициализация менеджера Google Sheets
    
    Args:
        spreadsheet_id: ID существующей таблицы или None для создания новой
        
    Returns:
        Настроенный менеджер
    """
    manager = GoogleSheetsManager()
    
    if spreadsheet_id:
        manager.set_spreadsheet_id(spreadsheet_id)
    else:
        # Создаем новую таблицу
        sheet_id = os.environ.get('GOOGLE_SHEET_ID')
        if sheet_id:
            manager.set_spreadsheet_id(sheet_id)
        else:
            # Создаем новую таблицу
            new_id = manager.create_spreadsheet(
                f"Parsed Data {datetime.now().strftime('%Y-%m-%d')}"
            )
            manager.set_spreadsheet_id(new_id)
            print(f"Создана новая таблица. ID: {new_id}")
            print(f"URL: https://docs.google.com/spreadsheets/d/{new_id}")
    
    return manager


if __name__ == "__main__":
    # Пример использования
    manager = GoogleSheetsManager()
    
    # Тестовые данные
    test_data = [
        {'title': 'Новость 1', 'url': 'http://example.com/1', 'date': '2024-01-01'},
        {'title': 'Новость 2', 'url': 'http://example.com/2', 'date': '2024-01-02'},
    ]
    
    # Создаем таблицу и добавляем данные
    sheet_id = manager.create_spreadsheet("Test Parser Data")
    manager.set_spreadsheet_id(sheet_id)
    manager.update_data(test_data)
    
    print(f"Данные добавлены в таблицу:")
    print(f"https://docs.google.com/spreadsheets/d/{sheet_id}")