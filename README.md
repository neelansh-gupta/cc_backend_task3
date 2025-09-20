# E-Commerce Shop API

A FastAPI-based e-commerce backend with authentication, inventory management, shopping cart, and order processing.

## Features

- Username/password authentication for users and administrators
- Product catalog with search and filtering
- Shopping cart functionality
- Order management system
- Inventory management for administrators
- Revenue tracking and stock alerts

## Tech Stack

- API Documentation: https://documenter.getpostman.com/view/48630375/2sB3HtEwXT
- Built using python 3.12.10
- FastAPI - Web framework
- SQLAlchemy - ORM
- SQLite - Database
- JWT - Authentication tokens
- Pydantic - Data validation

## Setup and Installation

### 1. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate.bat
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Create Environment File
Create a `.env` file in the root directory:
```
SECRET_KEY=your-secret-key-change-this-in-production
DATABASE_URL=sqlite:///./shop.db
```

### 4. Initialize Database
```bash
python create_db.py
```

### 5. (Optional) Add Sample Data
```bash
python seed_data.py
```

### 6. Run the API
```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

## API Documentation

Visit `http://localhost:8000/docs` for interactive API documentation (Swagger UI)
Visit `http://localhost:8000/redoc` for alternative documentation

## Default Admin Credentials

After running `create_db.py`, use these credentials:
- Username: `admin`
- Password: `admin123`

## Sample Data

The `seed_data.py` script adds sample products to test the API:
- Laptop (Electronics)
- T-Shirt (Clothing) 
- Coffee Mug (Home)
- Phone Case (Accessories)

## API Endpoints

### Authentication
- `POST /auth/user/signup` - Register new user
- `POST /auth/user/login` - User login
- `POST /auth/admin/login` - Admin login
- `POST /auth/create-admin` - Create admin user

### Shop Catalogue (Public)
- `GET /shop/list` - List all items with filters
- `GET /shop/categories` - Get all categories
- `GET /shop/item/{item_id}` - Get item details

### Inventory Management (Admin Only)
- `GET /inventory/list` - List all inventory items
- `POST /inventory/new` - Create new item
- `PUT /inventory/update/{item_id}` - Update item
- `PATCH /inventory/restock/{item_id}` - Restock item
- `GET /inventory/orders` - View all orders
- `GET /inventory/revenue` - Get revenue statistics
- `GET /inventory/alerts` - Get stock alerts

### Cart Management (User Only)
- `POST /cart/add` - Add item to cart
- `GET /cart/info` - Get cart contents
- `DELETE /cart/remove/{item_id}` - Remove item from cart
- `POST /cart/checkout` - Checkout cart

### Order Management (User Only)
- `GET /orders/past` - Get user's past orders
- `POST /orders/new` - Create direct order
- `GET /orders/{order_id}` - Get order details

## Usage Examples

### 1. Create Admin User
```bash
curl -X POST "http://localhost:8000/auth/create-admin"
```

### 2. Login as Admin
```bash
curl -X POST "http://localhost:8000/auth/admin/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

### 3. Add New Product
```bash
curl -X POST "http://localhost:8000/inventory/new" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Laptop",
    "description": "Gaming laptop",
    "category": "Electronics",
    "price": 999.99,
    "quantity": 10
  }'
```

### 4. Search Products
```bash
curl "http://localhost:8000/shop/list?search=laptop&category=Electronics"
```

## Postman Collection

Import the provided Postman collection files:
- `ecommerce-api.postman_collection.json`
- `ecommerce-api.postman_environment.json`

## Database Schema

The application uses SQLite with the following main tables:
- `users` - User accounts and roles
- `items` - Product inventory
- `orders` - Customer orders
- `order_items` - Order line items
- `cart_items` - Shopping cart contents

## Authentication

The API uses JWT tokens for authentication. Include the token in the Authorization header:
```
Authorization: Bearer YOUR_JWT_TOKEN
```

Tokens expire after 30 minutes and need to be refreshed by logging in again.

## Error Handling

The API returns standard HTTP status codes:
- 200: Success
- 400: Bad Request
- 401: Unauthorized
- 403: Forbidden
- 404: Not Found
- 422: Validation Error
- 500: Internal Server Error