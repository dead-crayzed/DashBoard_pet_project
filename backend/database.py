import psycopg2
from psycopg2 import pool
import os

DB_CONFIG = {
    "dbname": "shop",
    "user": "admin",
    "password": "password",
    "host": os.getenv("DB_HOST", "localhost"),
    "port": "5432"
}

connection_pool = psycopg2.pool.SimpleConnectionPool(
    1,
    10,
    **DB_CONFIG
)

def get_db_connection():
    """Получить соединение из пула"""
    return connection_pool.getconn()

def release_db_connection(conn):
    """Вернуть соединение в пул"""
    connection_pool.putconn(conn)