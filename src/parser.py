"""
Универсальный парсер для различных сайтов
Поддерживает парсинг новостей, цен, товаров и других данных
"""

import requests
from bs4 import BeautifulSoup
import json
import csv
from datetime import datetime
import logging
from typing import Dict, List, Any
import time
import re

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class UniversalParser:
    """Универсальный парсер для извлечения данных с веб-сайтов"""
    
    def __init__(self, headers=None):
        """Инициализация парсера"""
        self.session = requests.Session()
        self.headers = headers or {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'ru,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        self.session.headers.update(self.headers)
        
    def fetch_page(self, url: str, retries: int = 3) -> BeautifulSoup:
        """Загрузка и парсинг страницы"""
        for attempt in range(retries):
            try:
                logger.info(f"Загружаю страницу: {url}")
                response = self.session.get(url, timeout=30)
                response.raise_for_status()
                
                # Определение кодировки
                if response.encoding == 'ISO-8859-1':
                    response.encoding = response.apparent_encoding
                    
                soup = BeautifulSoup(response.text, 'lxml')
                logger.info(f"Страница успешно загружена: {url}")
                return soup
                
            except Exception as e:
                logger.error(f"Ошибка при загрузке {url}: {e}")
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)  # Экспоненциальная задержка
                else:
                    raise
                    
    def parse_news_site(self, url: str, config: Dict) -> List[Dict]:
        """Парсинг новостного сайта"""
        results = []
        soup = self.fetch_page(url)
        
        # Находим контейнер с новостями
        news_container = soup.select(config.get('container_selector', 'article'))
        
        for article in news_container[:config.get('limit', 10)]:
            try:
                news_item = {
                    'title': self._get_text(article, config.get('title_selector', 'h2')),
                    'description': self._get_text(article, config.get('desc_selector', 'p')),
                    'link': self._get_link(article, config.get('link_selector', 'a'), url),
                    'date': self._get_text(article, config.get('date_selector', 'time')),
                    'image': self._get_image(article, config.get('image_selector', 'img')),
                    'source': url,
                    'parsed_at': datetime.now().isoformat()
                }
                
                if news_item['title']:  # Добавляем только если есть заголовок
                    results.append(news_item)
                    
            except Exception as e:
                logger.error(f"Ошибка при парсинге статьи: {e}")
                continue
                
        return results
        
    def parse_ecommerce_site(self, url: str, config: Dict) -> List[Dict]:
        """Парсинг интернет-магазина"""
        results = []
        soup = self.fetch_page(url)
        
        # Находим контейнер с товарами
        products = soup.select(config.get('product_selector', '.product'))
        
        for product in products[:config.get('limit', 20)]:
            try:
                product_data = {
                    'name': self._get_text(product, config.get('name_selector', '.product-name')),
                    'price': self._extract_price(product, config.get('price_selector', '.price')),
                    'old_price': self._extract_price(product, config.get('old_price_selector', '.old-price')),
                    'link': self._get_link(product, config.get('link_selector', 'a'), url),
                    'image': self._get_image(product, config.get('image_selector', 'img')),
                    'rating': self._get_text(product, config.get('rating_selector', '.rating')),
                    'availability': self._get_text(product, config.get('availability_selector', '.availability')),
                    'source': url,
                    'parsed_at': datetime.now().isoformat()
                }
                
                if product_data['name'] and product_data['price']:
                    results.append(product_data)
                    
            except Exception as e:
                logger.error(f"Ошибка при парсинге товара: {e}")
                continue
                
        return results
        
    def parse_custom(self, url: str, selectors: Dict) -> List[Dict]:
        """Кастомный парсинг с произвольными селекторами"""
        soup = self.fetch_page(url)
        results = []
        
        # Находим основной контейнер
        containers = soup.select(selectors.get('container', 'body'))
        
        for container in containers:
            item = {'source': url, 'parsed_at': datetime.now().isoformat()}
            
            # Извлекаем данные по каждому селектору
            for field, selector in selectors.items():
                if field != 'container':
                    item[field] = self._get_text(container, selector)
                    
            results.append(item)
            
        return results
        
    def _get_text(self, element, selector: str) -> str:
        """Безопасное извлечение текста"""
        try:
            if selector:
                found = element.select_one(selector)
                if found:
                    return found.get_text(strip=True)
            return element.get_text(strip=True)
        except:
            return ""
            
    def _get_link(self, element, selector: str, base_url: str) -> str:
        """Извлечение и нормализация ссылки"""
        try:
            if selector:
                link_elem = element.select_one(selector)
                if link_elem and link_elem.get('href'):
                    link = link_elem.get('href')
                    if not link.startswith('http'):
                        from urllib.parse import urljoin
                        link = urljoin(base_url, link)
                    return link
            return ""
        except:
            return ""
            
    def _get_image(self, element, selector: str) -> str:
        """Извлечение URL изображения"""
        try:
            if selector:
                img = element.select_one(selector)
                if img:
                    return img.get('src', '') or img.get('data-src', '')
            return ""
        except:
            return ""
            
    def _extract_price(self, element, selector: str) -> float:
        """Извлечение и очистка цены"""
        try:
            if selector:
                price_elem = element.select_one(selector)
                if price_elem:
                    price_text = price_elem.get_text(strip=True)
                    # Удаляем все символы кроме цифр, точки и запятой
                    price_text = re.sub(r'[^\d.,]', '', price_text)
                    price_text = price_text.replace(',', '.')
                    if price_text:
                        return float(price_text)
            return 0.0
        except:
            return 0.0
            
    def save_to_json(self, data: List[Dict], filename: str):
        """Сохранение данных в JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        logger.info(f"Данные сохранены в {filename}")
        
    def save_to_csv(self, data: List[Dict], filename: str):
        """Сохранение данных в CSV"""
        if not data:
            logger.warning("Нет данных для сохранения")
            return
            
        keys = data[0].keys()
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(data)
        logger.info(f"Данные сохранены в {filename}")


# Примеры конфигураций для популярных сайтов
SITE_CONFIGS = {
    'habr': {
        'type': 'news',
        'container_selector': 'article.tm-articles-list__item',
        'title_selector': 'h2.tm-title',
        'desc_selector': '.article-formatted-body',
        'link_selector': 'a.tm-title__link',
        'date_selector': 'time',
        'limit': 10
    },
    'ria': {
        'type': 'news',
        'container_selector': '.list-item',
        'title_selector': '.list-item__title',
        'desc_selector': '.list-item__text',
        'link_selector': 'a',
        'date_selector': '.list-item__date',
        'limit': 10
    },
    'wildberries': {
        'type': 'ecommerce',
        'product_selector': '.product-card',
        'name_selector': '.product-card__name',
        'price_selector': '.price__lower-price',
        'old_price_selector': '.price__wrap del',
        'link_selector': 'a.product-card__link',
        'image_selector': 'img',
        'rating_selector': '.rating__value',
        'limit': 20
    }
}


def parse_site(url: str, config_name: str = None) -> List[Dict]:
    """Главная функция для парсинга сайта"""
    parser = UniversalParser()
    
    # Определяем конфигурацию
    if config_name and config_name in SITE_CONFIGS:
        config = SITE_CONFIGS[config_name]
        
        if config['type'] == 'news':
            return parser.parse_news_site(url, config)
        elif config['type'] == 'ecommerce':
            return parser.parse_ecommerce_site(url, config)
    else:
        # Используем кастомный парсинг
        return parser.parse_custom(url, {
            'container': 'article',
            'title': 'h1, h2, h3',
            'text': 'p',
            'link': 'a'
        })


if __name__ == "__main__":
    # Пример использования
    parser = UniversalParser()
    
    # Парсим новости с Habr
    habr_news = parser.parse_news_site(
        'https://habr.com/ru/news/', 
        SITE_CONFIGS['habr']
    )
    parser.save_to_json(habr_news, 'data/habr_news.json')
    parser.save_to_csv(habr_news, 'data/habr_news.csv')
    
    print(f"Спарсено {len(habr_news)} новостей")