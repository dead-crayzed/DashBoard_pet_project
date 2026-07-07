-- Таблица категорий (электроника, одежда и т.д.)
CREATE TABLE IF NOT EXISTS categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) UNIQUE NOT NULL
);

-- Таблица товаров
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    wb_id BIGINT UNIQUE NOT NULL,
    name VARCHAR(500) NOT NULL,
    category_id INTEGER REFERENCES categories(id),
    description TEXT
);

-- Таблица истории цен (одна запись = одна цена в конкретный момент времени)
CREATE TABLE IF NOT EXISTS prices (
    id SERIAL PRIMARY KEY,
    product_id INTEGER REFERENCES products(id) ON DELETE CASCADE,
    price NUMERIC(10, 2) NOT NULL,
    recorded_at TIMESTAMP DEFAULT NOW()
);

-- Таблица отзывов (срез рейтинга на дату)
CREATE TABLE IF NOT EXISTS reviews (
    id SERIAL PRIMARY KEY,
    product_id INTEGER REFERENCES products(id) ON DELETE CASCADE,
    rating NUMERIC(2, 1),
    feedbacks INTEGER,
    review_date TIMESTAMP DEFAULT NOW()
);

-- Таблица логирования сессий парсинга
CREATE TABLE IF NOT EXISTS parsing_sessions (
    id SERIAL PRIMARY KEY,
    started_at TIMESTAMP NOT NULL,
    finished_at TIMESTAMP,
    status VARCHAR(50) DEFAULT 'running'
);

-- Индексы для ускорения запросов
CREATE INDEX IF NOT EXISTS idx_prices_product_id ON prices(product_id);
CREATE INDEX IF NOT EXISTS idx_prices_recorded_at ON prices(recorded_at);
CREATE INDEX IF NOT EXISTS idx_reviews_product_id ON reviews(product_id);
CREATE INDEX IF NOT EXISTS idx_products_category_id ON products(category_id);
CREATE INDEX IF NOT EXISTS idx_products_wb_id ON products(wb_id);