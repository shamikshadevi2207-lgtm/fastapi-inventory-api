from contextlib import asynccontextmanager
import logging
from typing import Dict

from fastapi import FastAPI, HTTPException, Path, status
from pydantic import BaseModel, ConfigDict, Field

# Basic application logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("inventory_api")

# In-memory storage for this T2 REST API demonstration.
# Data resets when the application restarts. SQLite persistence can be added in T3.
inventory: Dict[int, "Product"] = {}


class ProductCreate(BaseModel):
    """Fields required when creating a product."""
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=80, examples=["Arduino Uno"])
    price: float = Field(gt=0, examples=[450.0])
    quantity: int = Field(ge=0, examples=[10])


class ProductUpdate(BaseModel):
    """Fields accepted when updating a product."""
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=80)
    price: float = Field(gt=0)
    quantity: int = Field(ge=0)


class Product(ProductCreate):
    """Product response including its unique ID."""
    id: int


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Inventory API started")
    yield
    logger.info("Inventory API stopped")


app = FastAPI(
    title="Inventory Management API",
    description=(
        "A beginner-friendly REST API for inventory CRUD operations. "
        "Request data is validated with Pydantic. Use the interactive "
        "Swagger UI at /docs to try the endpoints."
    ),
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/", tags=["General"])
def home():
    return {"message": "Welcome to Inventory Management API", "docs": "/docs"}


@app.get("/health", tags=["General"])
def health_check():
    return {"status": "healthy"}


@app.post(
    "/products",
    response_model=Product,
    status_code=status.HTTP_201_CREATED,
    tags=["Products"],
)
def add_product(product: ProductCreate):
    product_id = max(inventory.keys(), default=0) + 1
    saved_product = Product(id=product_id, **product.model_dump())
    inventory[product_id] = saved_product
    logger.info("Created product id=%s", product_id)
    return saved_product


@app.get("/products", response_model=list[Product], tags=["Products"])
def view_products():
    return list(inventory.values())


@app.get("/products/{product_id}", response_model=Product, tags=["Products"])
def search_product(product_id: int = Path(gt=0)):
    product = inventory.get(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.put("/products/{product_id}", response_model=Product, tags=["Products"])
def update_product(product_id: int, details: ProductUpdate):
    if product_id <= 0:
        raise HTTPException(status_code=400, detail="Product ID must be positive")
    if product_id not in inventory:
        raise HTTPException(status_code=404, detail="Product not found")

    updated = Product(id=product_id, **details.model_dump())
    inventory[product_id] = updated
    logger.info("Updated product id=%s", product_id)
    return updated


@app.delete("/products/{product_id}", tags=["Products"])
def delete_product(product_id: int):
    if product_id <= 0:
        raise HTTPException(status_code=400, detail="Product ID must be positive")
    if inventory.pop(product_id, None) is None:
        raise HTTPException(status_code=404, detail="Product not found")

    logger.info("Deleted product id=%s", product_id)
    return {"message": "Product deleted successfully", "product_id": product_id}
