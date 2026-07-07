import requests
import psycopg2
import logging
import time
from datetime import datetime
import random

logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - [%(levelname)s] - %(message)s',
    datefmt='%H:%M:%S'
)

class WBParser:
    def __init__(self, db_config):
        self.db_config = db_config
        self.conn = None
        self.cursor = None
        self.session_id = None
        self.base_url = "https://search.wb.ru/exactmatch/ru/common/v18/search"
        
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
            "Accept-Encoding": "gzip, deflate, br",
            "Origin": "https://www.wildberries.ru",
            "Referer": "https://www.wildberries.ru/",
        }

    def connect(self):
        """Подключение к PostgreSQL"""
        try:
            self.conn = psycopg2.connect(**self.db_config)
            self.cursor = self.conn.cursor()
            logging.info("✅ Подключение к БД успешно установлено.")
        except Exception as e:
            logging.error(f"❌ Критическая ошибка подключения к БД: {e}")
            raise

    def close(self):
        """Закрытие соединения"""
        if self.cursor: self.cursor.close()
        if self.conn: self.conn.close()
        logging.info("🔒 Соединение с БД закрыто.")

    def start_session(self):
        """Фиксируем начало парсинга в таблице parsing_sessions"""
        self.cursor.execute("""
            INSERT INTO parsing_sessions (started_at, status) 
            VALUES (%s, %s) RETURNING id;
        """, (datetime.now(), 'running'))
        self.session_id = self.cursor.fetchone()[0]
        self.conn.commit()
        logging.info(f"🚀 Сессия парсинга #{self.session_id} начата.")

    def end_session(self, status='success'):
        """Фиксируем завершение парсинга"""
        self.cursor.execute("""
            UPDATE parsing_sessions 
            SET finished_at = %s, status = %s 
            WHERE id = %s;
        """, (datetime.now(), status, self.session_id))
        self.conn.commit()
        logging.info(f"🏁 Сессия #{self.session_id} завершена. Статус: {status}")

    def fetch_data(self, category, page=1, max_retries=3):
        """Запрос к API Wildberries с retry-логикой и диагностикой"""
        params = {
            "appType": 1,
            "curr": "rub",
            "dest": -1257786,
            "lang": "ru",
            "query": category,
            "resultset": "catalog",
            "sort": "popular",
            "page": page,
            "spp": 30,
            "count": 100
        }
        
        for attempt in range(max_retries):
            try:
                response = requests.get(
                    self.base_url, 
                    params=params, 
                    headers=self.headers,
                    timeout=15
                )
                
                logging.debug(f"  📡 Статус: {response.status_code}, Content-Type: {response.headers.get('Content-Type')}")
                
                if response.status_code == 429:
                    wait_time = (attempt + 1) * 10 + random.uniform(2, 5)
                    logging.warning(f"  ⏳ WB заблокировал запрос (429). Ждем {wait_time:.1f} сек... (попытка {attempt + 1}/{max_retries})")
                    time.sleep(wait_time)
                    continue
                
                if response.status_code != 200:
                    logging.error(f"  ⚠️ Неожиданный статус {response.status_code}: {response.text[:200]}")
                    time.sleep(5)
                    continue
                
                content_type = response.headers.get('Content-Type', '')
                if 'application/json' not in content_type:
                    logging.error(f"  ❌ Ожидался JSON, но пришёл {content_type}. Первые 300 символов ответа:")
                    logging.error(f"     {response.text[:300]}")
                    time.sleep(10)
                    continue
                
                return response.json()
                    
            except requests.RequestException as e:
                logging.error(f"⚠️ Ошибка сети для '{category}' (стр. {page}, попытка {attempt + 1}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(5)
                continue
        
        logging.error(f"❌ Не удалось получить данные для '{category}' (стр. {page}) после {max_retries} попыток")
        return None

    def parse_and_save_category(self, category_name, max_pages=3):
        """Основной цикл обработки категории"""
        logging.info(f"🔍 Начинаем парсинг категории: {category_name}")
        
        cat_id = self._ensure_category(category_name)
        
        for page in range(1, max_pages + 1):
            logging.info(f"  📄 Обработка страницы {page}...")
            data = self.fetch_data(category_name, page)
            
            if not data or not data.get("products"):
                logging.info(f"  🛑 Товары на странице {page} закончились.")
                break
                
            products = data.get("products", [])
            self._process_products(products, cat_id)
            
            delay = random.uniform(3, 5)
            logging.info(f"  💤 Пауза {delay:.1f} сек...")
            time.sleep(delay)

        # 🐢 Вежливая задержка между категориями (5-8 секунд)
        delay = random.uniform(5, 8)
        logging.info(f"💤 Пауза перед следующей категорией: {delay:.1f} сек...")
        time.sleep(delay)

    def _ensure_category(self, name):
        """Создает категорию, если её нет, и возвращает ID"""
        self.cursor.execute("SELECT id FROM categories WHERE name = %s;", (name,))
        res = self.cursor.fetchone()
        if res: return res[0]
        
        self.cursor.execute("INSERT INTO categories (name) VALUES (%s) RETURNING id;", (name,))
        cat_id = self.cursor.fetchone()[0]
        self.conn.commit()
        return cat_id

    def _process_products(self, products, category_id):
        """Обработка списка товаров и сохранение в БД"""
        for p in products:
            try:
                wb_id = p.get("id")
                name = p.get("name")
                brand = p.get("brand", "Нет бренда")
                
                # --- Извлечение цены ---
                # Цена лежит в sizes[0].price.product в копейках
                price = 0.0
                sizes = p.get("sizes", [])
                if sizes:
                    price = sizes[0].get("price", {}).get("product", 0) / 100.0
                
                rating = p.get("rating", 0)
                feedbacks = p.get("feedbacks", 0)

                # 1. Сохранение/Обновление
                product_id = self._upsert_product(wb_id, name, category_id, brand)
                
                # 2. История цены
                self._insert_price(product_id, price)
                
                # 3. Срез рейтинга
                self._insert_review_snapshot(product_id, rating, feedbacks)
                
            except Exception as e:
                logging.error(f"  ❌ Ошибка обработки товара {p.get('id')}: {e}")
                continue
        
        self.conn.commit() 

    def _upsert_product(self, wb_id, name, category_id, brand):
        """Вставка или обновление товара. Возвращает внутренний ID."""
        query = """
            INSERT INTO products (wb_id, name, category_id, description)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (wb_id) DO UPDATE 
            SET name = EXCLUDED.name, category_id = EXCLUDED.category_id
            RETURNING id;
        """
        self.cursor.execute(query, (wb_id, name, category_id, f"Бренд: {brand}"))
        return self.cursor.fetchone()[0]

    def _insert_price(self, product_id, price):
        """Добавляет запись в историю цен"""
        query = "INSERT INTO prices (product_id, price, recorded_at) VALUES (%s, %s, %s);"
        self.cursor.execute(query, (product_id, price, datetime.now()))

    def _insert_review_snapshot(self, product_id, rating, feedbacks):
        """Добавляет срез рейтинга на текущую дату"""
        query = "INSERT INTO reviews (product_id, rating, review_date) VALUES (%s, %s, %s);"
        self.cursor.execute(query, (product_id, rating, datetime.now()))

    def run(self, categories):
        """Точка входа"""
        self.connect()
        self.start_session()
        try:
            for cat in categories:
                self.parse_and_save_category(cat, max_pages=2)
            self.end_session('success')
        except Exception as e:
            logging.error(f"Критическая ошибка выполнения: {e}")
            self.end_session('error')
        finally:
            self.close()

if __name__ == "__main__":
    DB_CONFIG = {
        "dbname": "shop",
        "user": "admin",
        "password": "password",
        "host": "localhost", 
        "port": "5433"
    }
    
    CATEGORIES = ["видеоняни", "смартфоны", "кроссовки"]
    
    parser = WBParser(DB_CONFIG)
    parser.run(CATEGORIES)