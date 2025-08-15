# Little Lemon Restaurant API

A fully-featured REST API for the Little Lemon restaurant, built with Django REST Framework, featuring role-based authentication, cart management, and order processing.

## Features

This API implements all 21 required functionalities:

### Admin Features
1. ✅ Assign users to the manager group
2. ✅ Access the manager group with an admin token
3. ✅ Add menu items
4. ✅ Add categories

### Manager Features
5. ✅ Managers can log in
6. ✅ Update the item of the day
7. ✅ Assign users to the delivery crew
8. ✅ Assign orders to the delivery crew

### Delivery Crew Features
9. ✅ Access orders assigned to them
10. ✅ Update an order as delivered

### Customer Features
11. ✅ Register new accounts
12. ✅ Log in and get access tokens
13. ✅ Browse all categories
14. ✅ Browse all menu items at once
15. ✅ Browse menu items by category
16. ✅ Paginate menu items
17. ✅ Sort menu items by price
18. ✅ Add menu items to cart
19. ✅ Access previously added items in cart
20. ✅ Place orders
21. ✅ Browse their own orders

## Technology Stack

- Django 4.x
- Django REST Framework
- Djoser (Authentication)
- Simple JWT
- SQLite Database
- Token Authentication

## Installation

1. Clone the repository and navigate to the project directory:
```bash
cd LittleLemon
```

2. Install pipenv and dependencies:
```bash
pip install pipenv
pipenv install django djangorestframework djoser djangorestframework-simplejwt
```

3. Activate the virtual environment:
```bash
pipenv shell
```

4. Run migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```

5. Create initial data (groups, users, categories, menu items):
```bash
python manage.py setup_groups
```

6. Run the development server:
```bash
python manage.py runserver
```

## Default Users

See `notes.txt` for all user credentials. Quick reference:

- **Admin**: admin / admin123
- **Manager**: manager1 / manager123
- **Delivery**: delivery1 / delivery123
- **Customer**: customer1 / customer123

## API Documentation

### Authentication

All endpoints except menu browsing require authentication. Use Token or JWT authentication.

To get a token:
```
POST /api/auth/token/login/
Body: {"username": "your_username", "password": "your_password"}
```

Include the token in subsequent requests:
```
Authorization: Token your_token_here
```

### Key Endpoints

#### Menu Management
- `GET /api/menu-items` - Browse menu (public)
- `POST /api/menu-items` - Add menu item (admin only)
- `GET /api/menu-items?category=1&ordering=price` - Filter and sort

#### Cart Operations
- `GET /api/cart/menu-items` - View cart
- `POST /api/cart/menu-items` - Add to cart
- `DELETE /api/cart/menu-items` - Clear cart

#### Order Management
- `GET /api/orders` - View orders (filtered by role)
- `POST /api/orders` - Place order
- `PATCH /api/orders/{id}` - Update order (manager/delivery)

#### User Management
- `POST /api/groups/manager/users` - Add manager (admin)
- `POST /api/groups/delivery-crew/users` - Add delivery crew (manager)

## Testing

Run the included test script to verify all 21 functionalities:

```bash
python test_api.py
```

This will automatically test all required features and display the results.

## Project Structure

```
LittleLemon/
├── LittleLemon/          # Main project settings
├── LittleLemonAPI/       # API application
│   ├── models.py         # Database models
│   ├── serializers.py    # DRF serializers
│   ├── views.py          # API views
│   ├── urls.py          # URL routing
│   ├── permissions.py    # Custom permissions
│   └── admin.py         # Admin interface
├── db.sqlite3           # SQLite database
├── manage.py            # Django management
├── notes.txt            # User credentials
├── test_api.py          # Testing script
└── README.md            # This file
```

## Role-Based Permissions

- **Admin**: Full access to all endpoints
- **Manager**: Can manage delivery crew, orders, and featured items
- **Delivery Crew**: Can view and update assigned orders
- **Customer**: Can browse menu, manage cart, and place orders

## Submission Checklist

- [x] Project directory named `LittleLemon`
- [x] App named `LittleLemonAPI`
- [x] SQLite database included (`db.sqlite3`)
- [x] All 21 functionalities implemented
- [x] `notes.txt` with user credentials
- [x] Pipenv for dependency management

## Support

For any issues or questions, please check the API endpoints documentation or run the test script to verify functionality.