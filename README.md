# Database-Backed Inventory Management API

**Internship task:** T3 – Integrate PostgreSQL/SQLite with the API and implement database operations  
**Main output:** Database-backed service

## Overview
A Python REST API built with FastAPI and SQLite. Product records are stored in a local database file named inventory.db and remain available after the API server restarts.

## Features
- SQLite database integration using Python's built-in sqlite3 module
- Automatic creation of the products table
- Create, read, update and delete (CRUD) operations
- Parameterized SQL queries
- Pydantic request validation
- Swagger UI and ReDoc documentation
- Database connectivity health check
- Logging and automated tests
- Configurable database path using the DATABASE_PATH environment variable

## Project files
- app.py – FastAPI application, SQLite connection and CRUD endpoints
- test_app.py – Automated API and database tests
- requirements.txt – Python dependencies
- .gitignore – Excludes local database and generated files
- .github/workflows/tests.yml – Runs tests on GitHub Actions
- README.md – Project documentation

## Run in GitHub Codespaces
Run these commands in the terminal:

    pip install -r requirements.txt
    uvicorn app:app --reload --host 0.0.0.0 --port 8000

Open port 8000 in the Codespaces Ports tab, then select Open in Browser.

- API home: /
- Swagger UI: /docs
- ReDoc: /redoc
- Health check: /health

The application automatically creates inventory.db and its products table on startup. SQLite is included with Python; no separate database server is required.

## API endpoints

| Method | Endpoint | Purpose | Success |
|---|---|---|---|
| GET | / | Welcome message | 200 |
| GET | /health | Check API and database | 200 |
| POST | /products | Add a product | 201 |
| GET | /products | View all products | 200 |
| GET | /products/{product_id} | Search by ID | 200 |
| PUT | /products/{product_id} | Update product details | 200 |
| DELETE | /products/{product_id} | Delete a product | 200 |

## Test with Swagger UI
1. Start the server and open /docs.
2. Expand POST /products, select Try it out, and enter this JSON:

    {
      "name": "Arduino Uno",
      "price": 450,
      "quantity": 10
    }

3. Select Execute. The response contains the database-generated product ID.
4. Use GET /products to view saved products.
5. Use the returned ID to test GET, PUT and DELETE.

Example PUT request:

    {
      "name": "Arduino Uno R3",
      "price": 500,
      "quantity": 15
    }

## Validation rules
- Product name: 2–80 characters
- Price: greater than zero
- Quantity: zero or greater
- Product ID: positive integer

Invalid request data returns HTTP 422. A product that does not exist returns HTTP 404.

## Run automated tests

    pip install -r requirements.txt
    pytest -v

Tests use a separate temporary SQLite database for each test, so they do not modify your normal inventory database.

## Database design

| Column | Type | Description |
|---|---|---|
| id | INTEGER | Primary key, auto-generated |
| name | TEXT | Product name |
| price | REAL | Product price, greater than zero |
| quantity | INTEGER | Available quantity, zero or greater |

The API uses parameterized SQL statements and commits database changes so saved records persist after the server stops.

## Internship deliverable
T3 implementation: FastAPI integrated with SQLite and CRUD database operations. Demonstrate the service using Swagger documentation at /docs.
