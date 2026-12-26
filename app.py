import logging
import os
import sqlite3
from contextlib import asynccontextmanager, contextmanager

from collections.abc import Iterator

from fastapi import FastAPI, HTTPException, Path, status
from pydantic import BaseModel, ConfigDict, Field

DATABASE = os.getenv("DATABASE_PATH", "inventory.db")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("inventory_api")


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """Open a database connection and always close it after use."""
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
    finally:
        connection.close()


def create_table() -> None:
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NOT NULL CHECK (price > 0),
                quantity INTEGER NOT NULL CHECK (quantity >= 0)
            )
            """
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_table()
    logger.info("Inventory API started; SQLite database: %s", DATABASE)
    yield
    logger.info("Inventory API stopped")


app = FastAPI(
    title="Database-Backed Inventory Management API",
    description="FastAPI CRUD service with permanent SQLite storage. Try the endpoints at /docs.",
    version="2.0.0",
    lifespan=lifespan,
)


class ProductCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    name: str = Field(min_length=2, max_length=80, examples=["Arduino Uno"])
    price: float = Field(gt=0, examples=[450.0])
    quantity: int = Field(ge=0, examples=[10])


class ProductUpdate(ProductCreate):
    pass


class Product(ProductCreate):
    id: int


def row_to_product(row: sqlite3.Row) -> dict:
    return dict(row)


@app.get("/", tags=["General"])
def home():
    return {
        "message": "Welcome to Database-Backed Inventory Management API",
        "database": "SQLite",
        "docs": "/docs",
    }


@app.get("/health", tags=["General"])
def health_check():
    try:
        with get_connection() as connection:
            connection.execute("SELECT 1")
        return {"status": "healthy", "database": "connected"}
    except sqlite3.Error:
        logger.exception("Database health check failed")
        raise HTTPException(status_code=503, detail="Database unavailable")


@app.post("/products", response_model=Product, status_code=status.HTTP_201_CREATED, tags=["Products"])
def add_product(product: ProductCreate):
    try:
        with get_connection() as connection:
            cursor = connection.execute(
                "INSERT INTO products (name, price, quantity) VALUES (?, ?, ?)",
                (product.name, product.price, product.quantity),
            )
            product_id = cursor.lastrowid
            row = connection.execute(
                "SELECT * FROM products WHERE id = ?", (product_id,)
            ).fetchone()
        logger.info("Created product id=%s", product_id)
        return row_to_product(row)
    except sqlite3.Error:
        logger.exception("Could not create product")
        raise HTTPException(status_code=500, detail="Could not save product")


@app.get("/products", response_model=list[Product], tags=["Products"])
def view_products():
    with get_connection() as connection:
        rows = connection.execute("SELECT * FROM products ORDER BY id").fetchall()
    return [row_to_product(row) for row in rows]


@app.get("/products/{product_id}", response_model=Product, tags=["Products"])
def search_product(product_id: int = Path(gt=0)):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM products WHERE id = ?", (product_id,)
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return row_to_product(row)


@app.put("/products/{product_id}", response_model=Product, tags=["Products"])
def update_product(product_id: int, details: ProductUpdate):
    if product_id <= 0:
        raise HTTPException(status_code=400, detail="Product ID must be positive")
    with get_connection() as connection:
        cursor = connection.execute(
            "UPDATE products SET name = ?, price = ?, quantity = ? WHERE id = ?",
            (details.name, details.price, details.quantity, product_id),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Product not found")
        row = connection.execute(
            "SELECT * FROM products WHERE id = ?", (product_id,)
        ).fetchone()
    logger.info("Updated product id=%s", product_id)
    return row_to_product(row)


@app.delete("/products/{product_id}", tags=["Products"])
def delete_product(product_id: int):
    if product_id <= 0:
        raise HTTPException(status_code=400, detail="Product ID must be positive")
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM products WHERE id = ?", (product_id,)
        )
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    logger.info("Deleted product id=%s", product_id)
    return {"message": "Product deleted successfully", "product_id": product_id}
