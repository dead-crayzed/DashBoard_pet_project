from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class Category(BaseModel):
    id: int
    name: str

class Product(BaseModel):
    id: int
    wb_id: int
    name: str
    category: str
    description: Optional[str] = None
    price: float
    rating: Optional[float] = None
    feedbacks: Optional[int] = None

class ProductList(BaseModel):
    total: int
    products: list[Product]

class Stats(BaseModel):
    total_products: int
    total_categories: int
    avg_price: float

class PriceTrend(BaseModel):
    date: datetime
    avg_price: float
    category: str