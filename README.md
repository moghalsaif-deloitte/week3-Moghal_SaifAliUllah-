# Week 2 Case Study Continuation

This project is a continuation of last week's case study work.

The original project provided the basic shopping platform structure, including products, users, carts, orders, and the layered architecture of routers, services, repositories, and models.

This week's work focused on improving the application's security, administration, validation, error handling, documentation, logging, and automated testing.

## New Features Added This Week

### Password Security

Password hashing was added using `pwdlib`.

Passwords are now:

- Hashed before being stored in the database.
- Verified securely during login.
- Validated against a minimum length requirement.
- Excluded from API responses and application logs.

This improves the project by protecting user credentials and preventing plain-text passwords from being stored.

### JWT Authentication

JWT-based authentication was added to protect user-specific and administrative endpoints.

Users can now:

- Log in using their email and password.
- Receive an access token.
- Use the token to access protected routes.

This improves the project by ensuring that the application can identify authenticated users securely.

### Role-Based Authorization

Role-based access control was added for:

- Customers
- Administrators

Customers can access shopping features such as products, carts, checkout, and their own orders.

Administrators can manage products and categories and view platform orders.

This improves the project by preventing customers from accessing administrative operations and ensuring that permissions are enforced on the server.

### Administrator APIs

New administrator functionality was added for:

- Creating products.
- Updating products.
- Deleting or deactivating products.
- Creating categories.
- Updating categories.
- Viewing all orders.

This improves the project by allowing platform administrators to manage the shopping platform without directly modifying the database.

### Input Validation

Validation was added for:

- User names.
- Email addresses.
- Password length.
- Mobile numbers.
- Product names.
- Product prices.
- Product quantities.
- Product IDs.
- Category IDs.
- Cart quantities.
- Cart item IDs.
- Order IDs.
- Payment methods.

Invalid data is rejected before it reaches the business logic.

This improves the project by reducing invalid database records and providing clearer feedback to users through Swagger.

### Improved Error Handling

The application now handles common errors such as:

- Invalid login credentials.
- Missing authentication.
- Insufficient permissions.
- Missing products, categories, carts, and orders.
- Duplicate products, categories, and users.
- Invalid quantities and prices.
- Insufficient product stock.
- Checkout failures.
- Database operation failures.

The application uses appropriate HTTP status codes, including:

- `400` for invalid business operations.
- `401` for missing or invalid authentication.
- `403` for unauthorized operations.
- `404` for missing resources.
- `409` for duplicate or conflicting records.
- `422` for invalid input data.
- `500` for unexpected server errors.

This improves the project by making failures easier to understand while preventing internal database details from being exposed to users.

### Application Logging

Application logging was added to record important events, including:

- User registration.
- Successful logins.
- Failed login attempts.
- Administrator product actions.
- Administrator category actions.
- Administrator order access.
- Checkout activity.
- Expected business errors.
- Unexpected exceptions.

Logs are stored in:

```text
logs/application.log



A FastAPI-based shopping platform with authentication, role-based authorization, product management, shopping carts, checkout, order history, validation, logging, and automated tests.

##Features

- User registration and login
- Password hashing using `pwdlib`
- JWT authentication
- Customer and admin roles
- Product browsing and searching
- Shopping cart management
- Checkout and order history
- Admin product management
- Admin category management
- Admin order viewing
- Request validation with Pydantic
- Controlled error handling
- Application logging
- Swagger/OpenAPI documentation
- Automated tests with pytest

## Technology Stack

- Python
- FastAPI
- SQLAlchemy
- PostgreSQL
- Psycopg2
- Pydantic
- Pwdlib
- Python-JOSE
- Uvicorn
- Pytest
- SQLite test database

## Project Structure

```text
Casestudy/
│
├── app/
│   ├── core/
│   │   ├── __init__.py
│   │   └── logger.py
│   │
│   ├── db/
│   │   ├── base.py
│   │   └── session.py
│   │
│   ├── models/
│   │   ├── cart.py
│   │   ├── category.py
│   │   ├── order.py
│   │   ├── product.py
│   │   └── user.py
│   │
│   ├── repositories/
│   │   ├── cart_repository.py
│   │   ├── order_repository.py
│   │   ├── product_repository.py
│   │   └── user_repository.py
│   │
│   ├── routers/
│   │   ├── admin_router.py
│   │   ├── auth_router.py
│   │   ├── cart_router.py
│   │   ├── order_router.py
│   │   ├── product_router.py
│   │   └── user_router.py
│   │
│   ├── schemas/
│   │   ├── admin_schema.py
│   │   ├── cart_schema.py
│   │   ├── order_schema.py
│   │   ├── product_schema.py
│   │   └── user_schema.py
│   │
│   ├── services/
│   │   ├── cart_service.py
│   │   ├── order_service.py
│   │   ├── product_service.py
│   │   └── user_service.py
│   │
│   ├── dependencies.py
│   ├── main.py
│   └── security.py
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_admin_router.py
│   ├── test_auth_router.py
│   ├── test_cart_router.py
│   ├── test_order_router.py
│   ├── test_product_router.py
│   └── test_user_router.py
│
├── .env.example
├── .gitignore
├── pytest.ini
└── README.md
```

## Architecture

The project follows a layered architecture:

```text
Router
   ↓
Service
   ↓
Repository
   ↓
SQLAlchemy Model
   ↓
Database
```

### Routers

Routers handle:

- HTTP requests
- Request validation
- Authentication dependencies
- Authorization dependencies
- HTTP responses
- Swagger documentation

### Services

Services contain application business logic such as:

- Password verification
- Duplicate record checks
- Cart operations
- Stock validation
- Checkout processing
- Order ownership validation

### Repositories

Repositories contain database access logic.

### Models

Models define database tables using SQLAlchemy.

### Schemas

Schemas validate incoming request data and format outgoing responses.

## Installation

Clone the repository:

```powershell
git clone https://github.com/moghalsaif-deloitte/week3-Moghal_SaifAliUllah-.git
```

Move into the project directory:

```powershell
cd week3-Moghal_SaifAliUllah-
```

Create a virtual environment:

```powershell
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
venv\Scripts\Activate.ps1
```

Install the dependencies:

```powershell
pip install fastapi uvicorn
pip install sqlalchemy psycopg2-binary
pip install python-jose[cryptography]
pip install python-multipart
pip install pwdlib
pip install email-validator
pip install pytest pytest-cov httpx
```

## Database Configuration

Create a PostgreSQL database called:

```text
shopping_db
```

Create a local `.env` file containing your local configuration:

```env
DATABASE_URL=postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5432/shopping_db
SECRET_KEY=replace-with-a-long-random-secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Do not commit `.env` to GitHub.

The database contains the following main tables:

```text
users
categories
products
cart
orders
order_details
```

Products should reference categories using:

```text
products.category_id → categories.category_id
```

## Running the Application

Run the application from the project root:

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

The API will be available at:

```text
http://127.0.0.1:8000
```

## Swagger Documentation

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

OpenAPI JSON:

```text
http://127.0.0.1:8000/openapi.json
```

Swagger provides:

- Endpoint summaries
- Endpoint descriptions
- Request schemas
- Response schemas
- Authentication controls
- Expected HTTP error responses

## Authentication

The login endpoint is:

```text
POST /api/auth/login
```

The endpoint uses OAuth2 form data.

In Swagger, enter the user's email in the `username` field:

```text
Username: user@example.com
Password: YourPassword123!
```

A successful login returns:

```json
{
  "access_token": "your-jwt-token",
  "token_type": "bearer"
}
```

Protected requests use:

```http
Authorization: Bearer your-jwt-token
```

Swagger adds the authorization header automatically after using the **Authorize** button.

## Password Security

Passwords are hashed before being stored.

During registration:

1. The user submits a password.
2. The password is hashed using `pwdlib`.
3. Only the password hash is stored in the database.

During login:

1. The user submits their password.
2. The password is verified against the stored hash.
3. A JWT is generated after successful verification.

The password policy requires at least 10 characters.

Passwords, password hashes, JWT tokens, and secret keys are not returned in API responses or written to logs.

## User Roles

The application currently supports two roles:

```text
customer
admin
```

### Customer permissions

Customers can:

- Register
- Log in
- Browse products
- Search products
- View their own cart
- Add products to their cart
- Update cart quantities
- Remove cart items
- Checkout
- View their own order history
- View their own order details

Customers cannot:

- Create products
- Update products
- Delete products
- Create categories
- Update categories
- View all platform orders

### Admin permissions

Administrators can:

- Browse products
- Create products
- Update products
- Delete products
- Create categories
- Update categories
- View all orders

## API Endpoints

### Authentication

| Method | Endpoint | Description | Access |
|---|---|---|---|
| `POST` | `/api/auth/login` | Log in and receive a JWT | Public |

### Users

| Method | Endpoint | Description | Access |
|---|---|---|---|
| `POST` | `/api/users/register` | Register a customer account | Public |

### Products

| Method | Endpoint | Description | Access |
|---|---|---|---|
| `GET` | `/api/products/` | Browse active products | Public |
| `GET` | `/api/products/search` | Search products | Public |
| `GET` | `/api/products/{product_id}` | View product details | Public |

### Cart

| Method | Endpoint | Description | Access |
|---|---|---|---|
| `GET` | `/api/cart/me` | View the authenticated user's cart | Customer/Admin |
| `GET` | `/api/cart/me/summary` | View the cart summary | Customer/Admin |
| `POST` | `/api/cart/add` | Add a product to the cart | Customer |
| `PUT` | `/api/cart/update/{cart_item_id}` | Update cart quantity | Customer |
| `DELETE` | `/api/cart/remove/{cart_item_id}` | Remove a cart item | Customer |

### Orders

| Method | Endpoint | Description | Access |
|---|---|---|---|
| `POST` | `/api/orders/checkout` | Create an order from the cart | Customer |
| `GET` | `/api/orders/me` | View the user's order history | Customer/Admin |
| `GET` | `/api/orders/details/{order_id}` | View order details | Authenticated owner |

### Admin

| Method | Endpoint | Description | Access |
|---|---|---|---|
| `POST` | `/api/admin/products` | Create a product | Admin |
| `PUT` | `/api/admin/products/{product_id}` | Update a product | Admin |
| `DELETE` | `/api/admin/products/{product_id}` | Delete a product | Admin |
| `POST` | `/api/admin/categories` | Create a category | Admin |
| `PUT` | `/api/admin/categories/{category_id}` | Update a category | Admin |
| `GET` | `/api/admin/orders` | View all orders | Admin |

## Validation

The application validates:

- Required fields
- Email format
- Password length
- Name length
- Mobile number format
- Product name
- Product price
- Product quantity
- Product ID
- Category ID
- Cart quantity
- Cart item ID
- Order ID
- Payment method

Invalid input normally returns:

```text
422 Unprocessable Entity
```

## HTTP Error Responses

| Status code | Meaning |
|---:|---|
| `400` | Invalid business operation |
| `401` | Authentication is missing or invalid |
| `403` | User does not have permission |
| `404` | Resource was not found |
| `409` | Duplicate or conflicting resource |
| `422` | Invalid request input |
| `500` | Unexpected application or database error |

Database errors are logged internally, while users receive controlled error messages.

## Checkout

Checkout currently uses a synchronous SQLAlchemy database session.

The checkout process:

1. Retrieves the authenticated user's cart.
2. Checks whether the cart is empty.
3. Validates product availability.
4. Validates stock quantities.
5. Calculates the order total using `Decimal`.
6. Creates the order.
7. Creates order details.
8. Decreases product stock.
9. Removes purchased cart items.
10. Commits the transaction.

If an error occurs, the transaction is rolled back.

External payment, shipping, and notification integrations are outside the current project scope.

## Logging

Application logs are written to:

```text
logs/application.log
```

The logger records:

- User registration attempts
- Successful registrations
- Login attempts
- Failed logins
- Successful logins
- Admin product actions
- Admin category actions
- Admin order access
- Checkout events
- Expected business failures
- Unexpected exceptions

The following information must never be logged:

- Plain-text passwords
- Password hashes
- JWT tokens
- JWT secret keys
- Database passwords

## Testing

The project uses pytest with an isolated SQLite test database.

Tests do not use the production PostgreSQL database.

Run all tests:

```powershell
python -m pytest tests -v
```

Run authentication tests:

```powershell
python -m pytest tests/test_auth_router.py -v
```

Run user tests:

```powershell
python -m pytest tests/test_user_router.py -v
```

Run product tests:

```powershell
python -m pytest tests/test_product_router.py -v
```

Run cart tests:

```powershell
python -m pytest tests/test_cart_router.py -v
```

Run order tests:

```powershell
python -m