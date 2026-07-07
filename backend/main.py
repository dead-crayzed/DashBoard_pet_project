from fastapi import FastAPI, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import database
import models
from typing import Optional

app = FastAPI(
    title="Pet Project Analytics API",
    description="API для аналитического дашборда интернет-магазина",
    version="1.0.0"
)

# CORS middleware (разрешение запросов с фронтенда)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency для получения соединения с БД
def get_db():
    conn = database.get_db_connection()
    try:
        yield conn
    finally:
        database.release_db_connection(conn)

@app.get("/")
def root():
    return {"message": "🚀 API работает! Перейди на /docs для документации."}

@app.get("/api/stats", response_model=models.Stats)
def get_stats(db=Depends(get_db)):
    """Общая статистика: количество товаров, категорий, средняя цена"""
    cursor = db.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM products")
    total_products = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM categories")
    total_categories = cursor.fetchone()[0]
    
    cursor.execute("SELECT AVG(price) FROM prices")
    avg_price = cursor.fetchone()[0] or 0.0
    
    cursor.close()
    return models.Stats(
        total_products=total_products,
        total_categories=total_categories,
        avg_price=round(avg_price, 2)
    )

@app.get("/api/categories", response_model=list[models.Category])
def get_categories(db=Depends(get_db)):
    """Список всех категорий"""
    cursor = db.cursor()
    cursor.execute("SELECT id, name FROM categories ORDER BY name")
    rows = cursor.fetchall()
    cursor.close()
    
    return [models.Category(id=row[0], name=row[1]) for row in rows]

@app.get("/api/products", response_model=models.ProductList)
def get_products(
    category_id: Optional[int] = Query(None, description="Фильтр по категории"),
    page: int = Query(1, ge=1, description="Номер страницы"),
    limit: int = Query(20, ge=1, le=100, description="Товаров на странице"),
    db=Depends(get_db)
):
    """Список товаров с пагинацией и фильтром по категории"""
    cursor = db.cursor()
    
    # Базовый запрос
    base_query = """
        SELECT p.id, p.wb_id, p.name, c.name as category, p.description,
               pr.price, r.rating, r.feedbacks
        FROM products p
        JOIN categories c ON p.category_id = c.id
        LEFT JOIN LATERAL (
            SELECT price FROM prices 
            WHERE product_id = p.id 
            ORDER BY recorded_at DESC LIMIT 1
        ) pr ON true
        LEFT JOIN LATERAL (
            SELECT rating, feedbacks FROM reviews 
            WHERE product_id = p.id 
            ORDER BY review_date DESC LIMIT 1
        ) r ON true
    """
    
    where_clause = ""
    params = []
    if category_id:
        where_clause = " WHERE p.category_id = %s"
        params.append(category_id)
    
    # Подсчёт общего количества
    count_query = f"SELECT COUNT(*) FROM products p{where_clause}"
    cursor.execute(count_query, params)
    total = cursor.fetchone()[0]
    
    offset = (page - 1) * limit
    query = base_query + where_clause + " ORDER BY p.id LIMIT %s OFFSET %s"
    cursor.execute(query, params + [limit, offset])
    rows = cursor.fetchall()
    cursor.close()
    
    products = [
        models.Product(
            id=row[0],
            wb_id=row[1],
            name=row[2],
            category=row[3],
            description=row[4],
            price=float(row[5] or 0),
            rating=float(row[6]) if row[6] else None,
            feedbacks=int(row[7]) if row[7] else None
        )
        for row in rows
    ]
    
    return models.ProductList(total=total, products=products)

@app.get("/api/top-products")
def get_top_products(
    limit: int = Query(10, ge=1, le=50, description="Количество товаров"),
    db=Depends(get_db)
):
    """Топ товаров по количеству отзывов"""
    cursor = db.cursor()
    
    query = """
        SELECT p.name, p.wb_id, c.name as category, pr.price, r.feedbacks
        FROM products p
        JOIN categories c ON p.category_id = c.id
        LEFT JOIN LATERAL (
            SELECT price FROM prices 
            WHERE product_id = p.id 
            ORDER BY recorded_at DESC LIMIT 1
        ) pr ON true
        LEFT JOIN LATERAL (
            SELECT feedbacks FROM reviews 
            WHERE product_id = p.id 
            ORDER BY review_date DESC LIMIT 1
        ) r ON true
        WHERE r.feedbacks IS NOT NULL
        ORDER BY r.feedbacks DESC
        LIMIT %s
    """
    
    cursor.execute(query, (limit,))
    rows = cursor.fetchall()
    cursor.close()
    
    return [
        {
            "name": row[0],
            "wb_id": row[1],
            "category": row[2],
            "price": float(row[3] or 0),
            "feedbacks": int(row[4]) if row[4] else 0
        }
        for row in rows
    ]

@app.get("/api/price-trends")
def get_price_trends(
    days: int = Query(7, ge=1, le=30, description="Количество дней"),
    category_id: Optional[int] = Query(None, description="Фильтр по категории"),
    db=Depends(get_db)
):
    """Динамика средней цены по дням"""
    cursor = db.cursor()
    
    where_clause = ""
    params = []
    if category_id:
        where_clause = " AND p.category_id = %s"
        params.append(category_id)
    
    query = f"""
        SELECT 
            DATE(pr.recorded_at) as date,
            AVG(pr.price) as avg_price,
            c.name as category
        FROM prices pr
        JOIN products p ON pr.product_id = p.id
        JOIN categories c ON p.category_id = c.id
        WHERE pr.recorded_at >= NOW() - INTERVAL '{days} days'
        {where_clause}
        GROUP BY DATE(pr.recorded_at), c.name
        ORDER BY date
    """
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    cursor.close()
    
    return [
        {
            "date": row[0].isoformat(),
            "avg_price": round(float(row[1]), 2),
            "category": row[2]
        }
        for row in rows
    ]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)