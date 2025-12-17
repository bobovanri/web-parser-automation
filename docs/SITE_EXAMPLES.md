# 📚 Примеры конфигурации для популярных сайтов

Здесь собраны готовые конфигурации для парсинга популярных сайтов. Просто скопируйте нужный блок и добавьте в ваш `config/sites.json`.

## 🛒 Интернет-магазины

### Wildberries
```json
{
  "name": "Wildberries - Смартфоны",
  "url": "https://www.wildberries.ru/catalog/elektronika/smartfony-i-telefony/vse-smartfony",
  "type": "ecommerce",
  "enabled": true,
  "config": {
    "product_selector": ".product-card",
    "name_selector": ".product-card__brand-name",
    "price_selector": ".price__lower-price",
    "old_price_selector": ".price__price-old",
    "link_selector": ".product-card__link",
    "limit": 30
  }
}
```

### OZON
```json
{
  "name": "OZON - Ноутбуки",
  "url": "https://www.ozon.ru/category/noutbuki-15692/",
  "type": "ecommerce",
  "enabled": true,
  "config": {
    "product_selector": "[data-widget='searchResultsV2'] .tile-hover-target",
    "name_selector": ".tsBody500Medium",
    "price_selector": ".tsHeadline500Medium",
    "old_price_selector": ".tsBodyCaption",
    "link_selector": "a",
    "limit": 25
  }
}
```

### AliExpress
```json
{
  "name": "AliExpress - Электроника",
  "url": "https://aliexpress.ru/category/44/consumer-electronics.html",
  "type": "ecommerce",
  "enabled": true,
  "config": {
    "product_selector": ".search-item-card-wrapper",
    "name_selector": ".item-title",
    "price_selector": ".price-current",
    "old_price_selector": ".price-original",
    "link_selector": "a.item-link",
    "limit": 20
  }
}
```

## 📰 Новостные сайты

### Lenta.ru
```json
{
  "name": "Lenta.ru - Главные новости",
  "url": "https://lenta.ru/",
  "type": "news",
  "enabled": true,
  "config": {
    "container_selector": ".card-mini",
    "title_selector": ".card-mini__title",
    "desc_selector": ".card-mini__text",
    "link_selector": "a",
    "date_selector": "time",
    "limit": 15
  }
}
```

### РИА Новости
```json
{
  "name": "РИА Новости",
  "url": "https://ria.ru/",
  "type": "news",
  "enabled": true,
  "config": {
    "container_selector": ".list-item",
    "title_selector": ".list-item__title",
    "desc_selector": ".list-item__text",
    "link_selector": ".list-item__title",
    "date_selector": ".list-item__date",
    "limit": 20
  }
}
```

### Meduza
```json
{
  "name": "Meduza - Новости",
  "url": "https://meduza.io/",
  "type": "news",
  "enabled": true,
  "config": {
    "container_selector": ".BlockTitle",
    "title_selector": ".BlockTitle-title",
    "desc_selector": ".BlockTitle-lead",
    "link_selector": "a",
    "date_selector": ".BlockTitle-info time",
    "limit": 15
  }
}
```

## 💰 Финансовые сайты

### Investing.com - Криптовалюты
```json
{
  "name": "Crypto Prices",
  "url": "https://www.investing.com/crypto/",
  "type": "finance",
  "enabled": true,
  "config": {
    "container_selector": "tr[data-id]",
    "name_selector": ".crypto-name",
    "price_selector": ".price",
    "change_selector": ".change",
    "market_cap_selector": ".js-market-cap",
    "limit": 50
  }
}
```

### Московская биржа
```json
{
  "name": "MOEX - Акции",
  "url": "https://www.moex.com/ru/marketdata/",
  "type": "finance",
  "enabled": true,
  "config": {
    "container_selector": ".market-data-table tr",
    "ticker_selector": "td:nth-child(1)",
    "price_selector": "td:nth-child(3)",
    "change_selector": "td:nth-child(4)",
    "volume_selector": "td:nth-child(5)",
    "limit": 30
  }
}
```

## 🏠 Недвижимость

### ЦИАН
```json
{
  "name": "ЦИАН - Квартиры Москва",
  "url": "https://www.cian.ru/cat.php?deal_type=sale&engine_version=2&offer_type=flat&region=1",
  "type": "realestate",
  "enabled": true,
  "config": {
    "container_selector": "article[data-name='CardComponent']",
    "title_selector": "._2zFOC",
    "price_selector": "._2zFy7",
    "address_selector": "._2FHno",
    "description_selector": "._2FdXn",
    "link_selector": "a._2P2Nh",
    "limit": 20
  }
}
```

### Авито - Недвижимость
```json
{
  "name": "Авито - Квартиры",
  "url": "https://www.avito.ru/moskva/kvartiry/prodam",
  "type": "realestate",
  "enabled": true,
  "config": {
    "container_selector": "[data-marker='item']",
    "title_selector": "[data-marker='item-title']",
    "price_selector": "[data-marker='item-price']",
    "address_selector": "[data-marker='item-address']",
    "description_selector": "[data-marker='item-description']",
    "link_selector": "[data-marker='item-title']",
    "limit": 25
  }
}
```

## 🚗 Автомобили

### Auto.ru
```json
{
  "name": "Auto.ru - Новые авто",
  "url": "https://auto.ru/cars/new/",
  "type": "auto",
  "enabled": true,
  "config": {
    "container_selector": ".ListingItem",
    "title_selector": ".ListingItemTitle",
    "price_selector": ".ListingItemPrice",
    "specs_selector": ".ListingItemTechSummary",
    "link_selector": ".ListingItemTitle a",
    "limit": 20
  }
}
```

## 💼 Вакансии

### HH.ru
```json
{
  "name": "HeadHunter - IT вакансии",
  "url": "https://hh.ru/search/vacancy?text=python&area=1",
  "type": "jobs",
  "enabled": true,
  "config": {
    "container_selector": ".vacancy-serp-item",
    "title_selector": ".vacancy-serp-item__title",
    "salary_selector": ".vacancy-serp-item__salary",
    "company_selector": ".vacancy-serp-item__meta-info-company",
    "description_selector": ".vacancy-serp-item__info",
    "link_selector": ".vacancy-serp-item__title a",
    "limit": 30
  }
}
```

## 🎮 Игры и развлечения

### Steam - Топ продаж
```json
{
  "name": "Steam - Топ игр",
  "url": "https://store.steampowered.com/search/?filter=topsellers",
  "type": "games",
  "enabled": true,
  "config": {
    "container_selector": ".search_result_row",
    "title_selector": ".title",
    "price_selector": ".discount_final_price",
    "discount_selector": ".discount_pct",
    "link_selector": "a",
    "limit": 25
  }
}
```

## 📱 Социальные сети и блоги

### Medium - Технологии
```json
{
  "name": "Medium - Tech",
  "url": "https://medium.com/tag/technology",
  "type": "blog",
  "enabled": true,
  "config": {
    "container_selector": "article",
    "title_selector": "h2",
    "author_selector": "p[data-testid='author-name']",
    "preview_selector": "h3",
    "read_time_selector": "span[data-testid='reading-time']",
    "link_selector": "a[data-action='open-post']",
    "limit": 15
  }
}
```

## 🔧 Как добавить свой сайт

1. **Откройте сайт в браузере**
2. **Нажмите F12 для открытия инструментов разработчика**
3. **Найдите нужные селекторы:**
   - Наведите на элемент
   - Правый клик → Inspect
   - Скопируйте класс или ID
4. **Создайте конфигурацию по шаблону:**

```json
{
  "name": "Название сайта",
  "url": "https://example.com/page",
  "type": "тип_контента",
  "enabled": true,
  "config": {
    "container_selector": ".класс-контейнера",
    "title_selector": ".класс-заголовка",
    "desc_selector": ".класс-описания",
    "link_selector": "a.класс-ссылки",
    "date_selector": ".класс-даты",
    "limit": 20
  }
}
```

## 📝 Полезные советы

### Селекторы CSS
- `.class` - выбор по классу
- `#id` - выбор по ID
- `tag` - выбор по тегу
- `.class1 .class2` - вложенные элементы
- `[attribute='value']` - выбор по атрибуту

### Тестирование селекторов
В консоли браузера (F12) введите:
```javascript
document.querySelectorAll('ваш_селектор')
```

### Обход блокировок
Некоторые сайты блокируют парсеры. Решения:
1. Добавьте задержку между запросами
2. Используйте разные User-Agent
3. Ротируйте IP через прокси
4. Используйте Selenium для сложных сайтов

## ⚠️ Важные замечания

1. **Соблюдайте robots.txt** сайтов
2. **Не перегружайте** сервера частыми запросами
3. **Проверяйте лицензии** на использование данных
4. **Некоторые сайты требуют** API ключи
5. **Динамические сайты** могут требовать Selenium

## 🆘 Проблемы и решения

### Сайт не парсится?
- Проверьте, не изменилась ли структура
- Убедитесь, что селекторы актуальны
- Попробуйте увеличить задержку
- Проверьте, не требуется ли авторизация

### Данные не сохраняются?
- Проверьте права доступа к Google Sheets
- Убедитесь в правильности ID таблицы
- Проверьте формат данных

### Бот не отвечает?
- Проверьте токен бота
- Убедитесь, что бот запущен
- Проверьте логи на ошибки