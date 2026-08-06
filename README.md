
# E-Commerce Backend API

A RESTful e-commerce backend API built with **FastAPI**, **SQLAlchemy**, **PostgreSQL**, and **Pydantic**.

The application supports users, categories, products, shopping carts, and orders.

## Features

- User registration and login
- Category creation and retrieval
- Product creation and retrieval
- Product search by name and category
- Shopping cart management
- Cart quantity updates
- Cart summary calculation
- Order checkout
- Order history
- Product stock validation
- Automatic inventory reduction after checkout
- Swagger API documentation
- Layered backend architecture

## Technologies Used

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Pydantic
- Uvicorn
- Swagger/OpenAPI

## Project Architecture

```text
app/
├── db/
│   ├── base.py
│   └── session.py
├── models/
│   ├── user.py
│   ├── category.py
│   ├── product.py
│   ├── cart.py
│   └── order.py
├── schemas/
│   ├── user_schema.py
│   ├── category_schema.py
│   ├── product_schema.py
│   ├── cart_schema.py
│   └── order_schema.py
├── repositories/
│   ├── user_repository.py
│   ├── category_repository.py
│   ├── product_repository.py
│   ├── cart_repository.py
│   └── order_repository.py
├── services/
│   ├── user_service.py
│   ├── category_service.py
│   ├── product_service.py
│   ├── cart_service.py
│   └── order_service.py
├── routers/
│   ├── user_router.py
│   ├── category_router.py
│   ├── product_router.py
│   ├── cart_router.py
│   └── order_router.py
└── main.py
```

## Architecture Flow

```text
Client
  ↓
FastAPI Router
  ↓
Service Layer
  ↓
Repository Layer
  ↓
SQLAlchemy Model
  ↓
PostgreSQL Database
```

## API Endpoints

### Users

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/users/register` | Register a new user |
| POST | `/api/users/login` | Login a user |

### Categories

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/categories/` | Retrieve all categories |
| POST | `/api/categories/` | Create a new category |

### Products

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/products/` | Retrieve all products |
| GET | `/api/products/search` | Search products |
| GET | `/api/products/{product_id}` | Retrieve a product by ID |
| POST | `/api/products/` | Create a new product |

Example product search:

```text
/api/products/search?name=keyboard&category_id=1
```

### Cart

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/cart/{user_id}` | Retrieve a user's cart |
| GET | `/api/cart/{user_id}/summary` | Retrieve cart summary |
| POST | `/api/cart/add` | Add a product to the cart |
| PUT | `/api/cart/update/{cart_item_id}` | Update cart quantity |
| DELETE | `/api/cart/remove/{cart_item_id}` | Remove a cart item |

### Orders

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/orders/checkout` | Create an order from the cart |
| GET | `/api/orders/{user_id}` | Retrieve user order history |
| GET | `/api/orders/details/{order_id}` | Retrieve order details |

## Database Tables

### Users

The `users` table stores customer information.

Main fields:

- `user_id`
- `name`
- `email`
- `password`
- `mobile`

### Categories

The `categories` table stores product categories.

Main fields:

- `category_id`
- `category_name`

### Products

The `products` table stores product details and inventory information.

Main fields:

- `product_id`
- `product_name`
- `description`
- `category_id`
- `price`
- `available_quantity`
- `product_url`

### Cart Items

The `cart_items` table stores products added to users' shopping carts.

Main fields:

- `cart_item_id`
- `user_id`
- `product_id`
- `quantity`

### Orders

The `orders` table stores completed order information.

Main fields:

- `order_id`
- `user_id`
- `order_date`
- `payment_method`
- `total_amount`

### Order Details

The `order_details` table stores the products included in each order.

Main fields:

- `order_detail_id`
- `order_id`
- `product_id`
- `quantity`
- `price`

## Installation

### 1. Clone the Repository

```bash
git clone <your-github-repository-url>
cd <your-project-folder>
```

### 2. Create a Virtual Environment

For Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

For macOS or Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install fastapi uvicorn sqlalchemy psycopg2-binary pydantic pydantic-settings email-validator
```

If password hashing is implemented with `pwdlib`, install it with:

```bash
pip install "pwdlib[argon2]"
```

## Database Configuration

Create a PostgreSQL database and configure the database connection in your application settings.

Example database connection format:

```text
postgresql://username:password@localhost:5432/database_name
```

Replace the following values:

- `username` with your PostgreSQL username
- `password` with your PostgreSQL password
- `database_name` with your database name

Do not commit passwords or sensitive credentials to GitHub.

Use environment variables or a `.env` file for database credentials.

## Running the Application

Start the FastAPI application with:

```bash
uvicorn app.main:app --reload
```

The application will be available at:

```text
http://127.0.0.1:8000
```

## API Documentation

Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

Alternative ReDoc documentation:

```text
http://127.0.0.1:8000/redoc
```

## Example User Registration Request

```json
{
  "name": "John Smith",
  "email": "john@example.com",
  "password": "password123",
  "mobile": "9876543210"
}
```

## Example User Login Request

```json
{
  "email": "john@example.com",
  "password": "password123"
}
```

## Example Category Request

```json
{
  "category_name": "Electronics"
}
```

## Example Product Request

```json
{
  "product_name": "Wireless Headphones",
  "description": "Bluetooth noise-cancelling headphones",
  "category_id": 1,
  "price": 79.99,
  "available_quantity": 25,
  "product_url": "https://example.com/headphones"
}
```

## Example Add-to-Cart Request

```json
{
  "user_id": 1,
  "product_id": 1,
  "quantity": 2
}
```

## Example Update-Cart Request

```json
{
  "quantity": 3
}
```

## Example Checkout Request

```json
{
  "user_id": 1,
  "payment_method": "Card"
}
```

## Checkout Workflow

1. Retrieve the user's cart.
2. Validate that the cart is not empty.
3. Check that every product exists.
4. Validate the requested quantity.
5. Check available product stock.
6. Calculate the total order amount.
7. Create the order record.
8. Create order-detail records.
9. Reduce the available product quantity.
10. Remove the purchased products from the cart.
11. Commit the transaction.
12. Return the completed order.

## Layer Responsibilities

### Router Layer

The router layer:

- Defines API endpoints
- Receives HTTP requests
- Validates request data through Pydantic schemas
- Passes requests to the service layer
- Returns API responses

### Service Layer

The service layer:

- Contains business logic
- Validates product stock
- Prevents duplicate users and products
- Calculates cart and order totals
- Coordinates multiple repositories
- Handles business-level exceptions

### Repository Layer

The repository layer:

- Communicates with the database
- Executes SQLAlchemy queries
- Creates, retrieves, updates, and deletes records
- Handles database persistence operations

### Model Layer

The model layer:

- Defines database tables
- Defines columns
- Defines primary keys
- Defines foreign keys
- Represents database records as Python objects

### Schema Layer

The schema layer:

- Validates request data
- Defines response formats
- Prevents unwanted fields from being returned
- Converts SQLAlchemy objects into API responses

## Error Handling

The API validates several common errors, including:

- Duplicate email addresses
- Duplicate product names
- Missing products
- Missing users
- Missing cart items
- Empty carts
- Invalid quantities
- Insufficient product stock
- Invalid login credentials
- Database integrity errors

## Security Considerations

For a production-ready application:

- Passwords should never be stored as plain text.
- Passwords should be hashed using Argon2 or bcrypt.
- JWT authentication should be added.
- Protected endpoints should verify the logged-in user.
- Database credentials should be stored in environment variables.
- Sensitive configuration files should not be committed to GitHub.
- Input validation should be applied to all request fields.

## Git Commands

Check the current Git status:

```bash
git status
```

Add all changed files:

```bash
git add .
```

Create a commit:

```bash
git commit -m "Update e-commerce backend"
```

Push the changes to GitHub:

```bash
git push
```

If GitHub contains changes that are not available locally:

```bash
git pull --rebase
git push
```
