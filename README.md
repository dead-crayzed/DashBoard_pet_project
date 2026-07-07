# 📊 Аналитический дашборд для маркетплейсов

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green?logo=fastapi)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue?logo=postgresql)
![Docker](https://img.shields.io/badge/Docker-Compose-blue?logo=docker)
![License](https://img.shields.io/badge/License-MIT-green)

**Полноценное аналитическое решение для мониторинга товаров на Wildberries**

[Быстрый старт](#-быстрый-старт) • [Архитектура](#-архитектура) • [API Docs](#-api-документация) • [Демо](#-демо)

</div>

---

## 📋 О проекте

### Проблема
Владельцы интернет-магазинов и аналитики маркетплейсов сталкиваются с необходимостью:
- Отслеживать динамику цен конкурентов в реальном времени
- Анализировать популярность товаров по категориям
- Находить трендовые ниши для выхода на маркетплейс
- Принимать решения на основе данных, а не интуиции

### Решение
Этот проект — **полноценный аналитический дашборд**, который:
- 🕷️ Автоматически собирает данные с Wildberries через внутренний API
- 🗄️ Хранит историю цен и рейтингов в нормализованной PostgreSQL базе
- ⚡ Предоставляет REST API для получения аналитики
- 📊 Визуализирует данные через интерактивные графики Chart.js
- 🐳 Разворачивается одной командой `docker-compose up`

### Бизнес-ценность
- **Для аналитиков:** Готовый инструмент мониторинга рынка без ручной работы
- **Для продавцов:** Понимание ценовой стратегии конкурентов
- **Для разработчиков:** Production-ready пример full-stack приложения

---

## 🎯 Ключевые возможности

| Функция | Описание | Статус |
|---------|----------|--------|
| 📦 Парсинг данных | Сбор товаров, цен, рейтингов с WB API | ✅ Реализовано |
| 🗄️ Нормализованная БД | 5 связанных таблиц с индексами | ✅ Реализовано |
| ⚡ REST API | 5 эндпоинтов с Swagger документацией | ✅ Реализовано |
| 📊 Интерактивные графики | Динамика цен, топ товаров | ✅ Реализовано |
| 🔍 Фильтрация | По категориям с пересчётом данных | ✅ Реализовано |
| 🐳 Docker | Контейнеризация всех компонентов | ✅ Реализовано |
| 🔄 История цен | График изменения цен по дням | ✅ Реализовано |
| 📱 Адаптивный дизайн | Работает на desktop и mobile | ✅ Реализовано |

---

## 🛠️ Технологический стек

### Backend
- **Python 3.11** — основной язык
- **FastAPI** — современный async веб-фреймворк
- **Pydantic** — валидация данных и автогенерация документации
- **psycopg2** — драйвер PostgreSQL
- **requests** — HTTP-клиент для парсинга

### Frontend
- **HTML5/CSS3** — семантическая разметка и стили
- **JavaScript (ES6+)** — логика приложения
- **Chart.js** — интерактивные графики
- **Fetch API** — асинхронные запросы к backend

### Database
- **PostgreSQL 15** — реляционная СУБД
- **Нормализация до 3НФ** — устранение дублирования
- **Индексы** — ускорение запросов в 100+ раз
- **LATERAL JOIN** — получение последних цен/рейтингов

### Infrastructure
- **Docker** — контейнеризация
- **docker-compose** — оркестрация сервисов
- **Nginx** — веб-сервер для frontend
- **Volumes** — персистентное хранение данных

---

## 🏗️ Архитектура

```
┌─────────────────────────────────────────────────────────────┐
│                      Браузер (Клиент)                       │
│                    http://localhost:80                      │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              Frontend (Nginx + Static Files)                │
│  • index.html  • style.css  • script.js  • Chart.js        │
└────────────────────────┬────────────────────────────────────┘
                         │ REST API (JSON)
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              Backend (FastAPI + Uvicorn)                    │
│  • /api/stats  • /api/products  • /api/top-products        │
│  • /api/price-trends  • /api/categories                    │
└────────────────────────┬────────────────────────────────────┘
                         │ SQL Queries
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              Database (PostgreSQL 15)                       │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │categories│←─│ products │←─│  prices  │  │ reviews  │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
                         ▲
                         │ Запись данных
                         │
┌─────────────────────────────────────────────────────────────┐
│              Parser (Python Script)                         │
│  • WB API → JSON → Нормализация → PostgreSQL               │
└─────────────────────────────────────────────────────────────┘
```

---

## 🚀 Быстрый старт

### Предварительные требования
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (v4.0+)
- [Git](https://git-scm.com/) (опционально)

### Установка и запуск

```bash
# 1. Клонируйте репозиторий
git clone https://github.com/your-username/dashboard-pet-project.git
cd dashboard-pet-project

# 2. Создайте файл окружения (опционально, настройки по умолчанию работают)
cp .env.example .env

# 3. Запустите все сервисы одной командой
docker-compose up --build

# 4. Откройте браузер
# Frontend: http://localhost
# API Docs: http://localhost:8000/docs
```

### Остановка

```bash
# Остановить контейнеры
docker-compose down

# Остановить и удалить данные (внимание: удалит БД!)
docker-compose down -v
```

---

## 📊 Демо

### Дашборд
![Dashboard Screenshot](docs/screenshots/dashboard.png)
*Главная страница с карточками статистики, графиками и таблицей товаров*

### API Документация
![API Docs](docs/screenshots/api-docs.png)
*Автоматически сгенерированная Swagger документация*

---

## 📁 Структура проекта

```
dashboard-pet-project/
│
├── 📄 docker-compose.yml          # Оркестрация всех сервисов
├── 📄 .gitignore                  # Правила для Git
├── 📄 .env.example                # Шаблон переменных окружения
├── 📄 README.md                   # Документация проекта
│
├── 📂 database/
│   └── 📄 init.sql                # SQL-скрипт создания таблиц
│
├── 📂 parser/
│   ├── 📄 parser.py               # Парсер Wildberries API
│   └── 📄 requirements.txt        # Зависимости Python
│
├── 📂 backend/
│   ├── 📄 main.py                 # FastAPI приложение
│   ├── 📄 database.py             # Подключение к PostgreSQL
│   ├── 📄 models.py               # Pydantic схемы
│   ├── 📄 requirements.txt        # Зависимости Python
│   └── 📄 Dockerfile              # Инструкция сборки контейнера
│
└── 📂 frontend/
    ├── 📄 index.html              # Главная страница
    ├── 📄 style.css               # Стили
    ├── 📄 script.js               # JavaScript логика
    ├── 📄 nginx.conf              # Конфигурация Nginx
    └── 📄 Dockerfile              # Инструкция сборки контейнера
```

---

## 🔌 API Документация

После запуска проекта откройте **http://localhost:8000/docs** для интерактивной документации Swagger.

### Основные эндпоинты

#### `GET /api/stats`
Общая статистика по базе данных.

**Ответ:**
```json
{
  "total_products": 300,
  "total_categories": 3,
  "avg_price": 15234.56
}
```

#### `GET /api/products`
Список товаров с пагинацией и фильтрацией.

**Параметры:**
- `category_id` (опционально) — фильтр по категории
- `page` (по умолчанию 1) — номер страницы
- `limit` (по умолчанию 20, макс 100) — товаров на странице

**Ответ:**
```json
{
  "total": 300,
  "products": [
    {
      "id": 1,
      "wb_id": 898935754,
      "name": "Смартфон Pura 80 12 256 ГБ",
      "category": "смартфоны",
      "price": 44773.00,
      "rating": 4.8,
      "feedbacks": 1234
    }
  ]
}
```

#### `GET /api/top-products`
Топ товаров по количеству отзывов.

**Параметры:**
- `limit` (по умолчанию 10, макс 50)

#### `GET /api/price-trends`
Динамика средней цены по дням.

**Параметры:**
- `days` (по умолчанию 7, макс 30) — период в днях
- `category_id` (опционально) — фильтр по категории

**Ответ:**
```json
[
  {
    "date": "2026-07-01",
    "avg_price": 15234.56,
    "category": "смартфоны"
  }
]
```

#### `GET /api/categories`
Список всех категорий.

---

## 🗄️ Схема базы данных

```sql
categories (id, name)
    ↓ 1:N
products (id, wb_id, name, category_id, description)
    ↓ 1:N         ↓ 1:N
prices (id, product_id, price, recorded_at)
                    ↓ 1:N
reviews (id, product_id, rating, feedbacks, review_date)

parsing_sessions (id, started_at, finished_at, status)
```

### Ключевые SQL-техники
- **JOIN** — соединение товаров с категориями и ценами
- **LATERAL JOIN** — получение последней цены для каждого товара
- **GROUP BY + AVG** — агрегация средних цен по дням
- **Индексы** — по `product_id`, `recorded_at`, `wb_id`
- **UPSERT (ON CONFLICT)** — обновление существующих товаров

---

## 🕷️ Как работает парсер

### Алгоритм
1. Отправляет GET-запрос к внутреннему API Wildberries
2. Получает JSON с массивом товаров
3. Извлекает: `id`, `name`, `brand`, `rating`, `feedbacks`, `price`
4. Нормализует данные (цена в копейках → рубли)
5. Сохраняет в PostgreSQL с помощью UPSERT

### Защита от блокировок
- **User-Agent** — маскировка под браузер Chrome
- **Случайные задержки** — 3-8 секунд между запросами
- **Retry-логика** — повторные попытки при ошибке 429
- **Лимиты** — не более 100 товаров за запрос

### Запуск парсера

```bash
# Активировать виртуальное окружение
cd parser
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Установить зависимости
pip install -r requirements.txt

# Запустить парсинг
python parser.py
```

---

## 🎨 Frontend

### Виджеты дашборда
1. **Карточки статистики** — общее количество товаров, категорий, средняя цена
2. **График динамики цен** — линейный график по дням с фильтрацией по категориям
3. **Топ-5 товаров** — горизонтальная столбчатая диаграмма по отзывам
4. **Таблица товаров** — список с пагинацией и фильтрацией
5. **Фильтр по категории** — выпадающий список с пересчётом данных

### Технологии
- **Chart.js** — интерактивные графики с анимацией
- **Fetch API** — асинхронные запросы без перезагрузки страницы
- **CSS Grid/Flexbox** — адаптивная верстка
- **Градиенты и тени** — современный дизайн

---

## 🐳 Docker

### Сервисы

#### PostgreSQL
- Образ: `postgres:15`
- Порт: `5433:5432`
- Volume: `postgres_data` для персистентности
- Auto-init: выполнение `init.sql` при первом запуске

#### Backend
- Образ: `python:3.11-slim`
- Порт: `8000:8000`
- Зависит от: `postgres`
- Переменные окружения: `DB_HOST`, `DB_PORT`

#### Frontend
- Образ: `nginx:alpine`
- Порт: `80:80`
- Зависит от: `backend`
- Раздаёт статику: HTML, CSS, JS

### Полезные команды

```bash
# Посмотреть логи
docker-compose logs -f backend

# Зайти в контейнер
docker exec -it pet_backend bash

# Перезапустить один сервис
docker-compose restart backend

# Пересобрать после изменения кода
docker-compose up --build backend
```

---

## 🔐 Безопасность

### Что сделано
- ✅ Секреты хранятся в `.env` (не коммитится в Git)
- ✅ `.gitignore` исключает чувствительные данные
- ✅ CORS настроен для frontend
- ✅ Валидация входных данных через Pydantic
- ✅ SQL-инъекции защищены через параметризованные запросы

### Рекомендации для production
- [ ] Использовать HTTPS (Nginx + Let's Encrypt)
- [ ] Добавить аутентификацию (JWT токены)
- [ ] Настроить rate limiting для API
- [ ] Использовать переменные окружения для всех секретов
- [ ] Настроить бэкапы PostgreSQL

---

## 🚧 Roadmap

### Версия 1.1 (в планах)
- [ ] Кэширование запросов через Redis
- [ ] Автоматический запуск парсера по расписанию (APScheduler)
- [ ] Экспорт данных в CSV/Excel
- [ ] Поиск по названию товара
- [ ] Пагинация с кнопками "Назад/Вперёд"

### Версия 2.0 (долгосрочные планы)
- [ ] Асинхронный парсер на `aiohttp`
- [ ] Очереди задач через Celery + RabbitMQ
- [ ] Мониторинг через Prometheus + Grafana
- [ ] CI/CD через GitHub Actions
- [ ] Деплой на AWS/DigitalOcean
- [ ] Поддержка других маркетплейсов (Ozon, Яндекс.Маркет)

---

## 🧪 Тестирование

```bash
# Запустить тесты backend (в разработке)
cd backend
pytest

# Проверить API endpoints
curl http://localhost:8000/api/stats
curl http://localhost:8000/api/products?limit=5
```

---

## 📚 Полезные ссылки

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Chart.js Documentation](https://www.chartjs.org/docs/)
- [Docker Documentation](https://docs.docker.com/)
- [Wildberries API (неофициальный)](https://habr.com/ru/companies/amvera/articles/948988/)

---

## 🤝 Вклад в проект

Приветствуются:
- Bug reports
- Feature requests
- Pull requests
- Улучшение документации

---

## 📄 Лицензия

MIT License — используйте freely для обучения и коммерческих проектов.

---

## 👤 Автор

**[Ваше Имя]**
- GitHub: [@your-username](https://github.com/your-username)
- LinkedIn: [Your Profile](https://linkedin.com/in/your-profile)
- Email: your.email@example.com

---

## 🙏 Благодарности

- [Amvera](https://habr.com/ru/companies/amvera/articles/948988/) — статья про парсинг WB
- [FastAPI](https://fastapi.tiangolo.com/) — отличный фреймворк
- [Chart.js](https://www.chartjs.org/) — красивые графики

---

<div align="center">

**Если проект был полезен — поставьте ⭐ на GitHub!**

[⬆ Вернуться наверх](#-аналитический-дашборд-для-маркетплейсов)

</div>