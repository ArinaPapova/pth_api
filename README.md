# Django REST API — course project

This project meets the assignment requirements: 5 models, token authentication,
role-based access, and at least two non-CRUD endpoints.

## Quick start

1) Install dependencies:
```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2) Create and apply migrations:
```
python manage.py makemigrations
python manage.py migrate
```

3) Create an admin user:
```
python manage.py createsuperuser
```

4) Run the server:
```
python manage.py runserver
```

## Authentication

- Token: `POST /api/auth/token/`
  - body: `{"username": "...", "password": "..."}`
- Registration (optional): `POST /api/auth/register/`
  - body: `{"username": "...", "email": "...", "password": "..." }`

Send the token in the header:
`Authorization: Token <token>`

## Models

- Category
- Product
- Order
- OrderItem
- Review

## Endpoints

CRUD for all models (via DRF ViewSet):
- `/api/categories/`
- `/api/products/`
- `/api/orders/`
- `/api/order-items/`
- `/api/reviews/`

Additional endpoints:
- `GET /api/products/by-prefix/?prefix=ab` — products with names starting with `ab`
- `GET /api/orders/monthly-summary/` — monthly order summary (admin only)
- `GET /api/orders/my-orders/` — current user's orders

## Access levels

- **Admin** can create/update categories and products, and can see all orders.
- **Regular user** can read categories/products, create orders, and see only their
  own orders and reviews.

## Documentation

- Swagger UI: `GET /api/docs/`
- OpenAPI schema: `GET /api/schema/`
