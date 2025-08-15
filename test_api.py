# test_api.py - Script untuk testing semua 21 fungsi

import requests
import json

BASE_URL = "http://127.0.0.1:8000/api"

# Store tokens
tokens = {
    'admin': '',
    'manager': '',
    'delivery': '',
    'customer': ''
}


def print_response(response, title):
    print(f"\n{'=' * 50}")
    print(f"{title}")
    print(f"{'=' * 50}")
    print(f"Status: {response.status_code}")
    try:
        print(json.dumps(response.json(), indent=2))
    except:
        print(response.text)


def get_token(username, password):
    """Login and get token"""
    response = requests.post(
        f"{BASE_URL}/auth/token/login/",
        data={"username": username, "password": password}
    )
    if response.status_code == 200:
        return response.json()['auth_token']
    return None


def test_all_functions():
    print("Starting Little Lemon API Test...")

    # Get tokens for all users
    print("\n1. Getting authentication tokens...")
    tokens['admin'] = get_token('admin', 'admin123')
    tokens['manager'] = get_token('manager1', 'manager123')
    tokens['delivery'] = get_token('delivery1', 'delivery123')
    tokens['customer'] = get_token('customer1', 'customer123')

    # Test 1: Admin assigns user to manager group
    print("\n2. TEST 1: Admin assigns user to manager group")
    response = requests.post(
        f"{BASE_URL}/groups/manager/users",
        headers={"Authorization": f"Token {tokens['admin']}"},
        data={"username": "manager2"}
    )
    print_response(response, "Admin adds manager2 to manager group")

    # Test 2: Access manager group with admin token
    print("\n3. TEST 2: Access manager group with admin token")
    response = requests.get(
        f"{BASE_URL}/groups/manager/users",
        headers={"Authorization": f"Token {tokens['admin']}"}
    )
    print_response(response, "Admin views manager group")

    # Test 3: Admin adds menu item
    print("\n4. TEST 3: Admin adds menu item")
    response = requests.post(
        f"{BASE_URL}/menu-items",
        headers={"Authorization": f"Token {tokens['admin']}"},
        data={
            "title": "Special Lemon Tart",
            "price": "8.50",
            "category_id": 3,  # Desserts
            "featured": False
        }
    )
    print_response(response, "Admin adds new menu item")

    # Test 4: Admin adds category
    print("\n5. TEST 4: Admin adds category")
    response = requests.post(
        f"{BASE_URL}/categories",
        headers={"Authorization": f"Token {tokens['admin']}"},
        data={
            "title": "Specials",
            "slug": "specials"
        }
    )
    print_response(response, "Admin adds new category")

    # Test 5: Manager logs in (already done above)
    print("\n6. TEST 5: Manager login - Already completed (token obtained)")

    # Test 6: Manager updates item of the day
    print("\n7. TEST 6: Manager updates item of the day")
    response = requests.post(
        f"{BASE_URL}/menu-items/featured",
        headers={"Authorization": f"Token {tokens['manager']}"},
        data={"menuitem_id": 1}
    )
    print_response(response, "Manager sets featured item")

    # Test 7: Manager assigns user to delivery crew
    print("\n8. TEST 7: Manager assigns user to delivery crew")
    response = requests.post(
        f"{BASE_URL}/groups/delivery-crew/users",
        headers={"Authorization": f"Token {tokens['manager']}"},
        data={"username": "delivery2"}
    )
    print_response(response, "Manager adds delivery2 to delivery crew")

    # Test 11: Customer registers
    print("\n9. TEST 11: Customer registers")
    response = requests.post(
        f"{BASE_URL}/auth/users/",
        data={
            "username": "newcustomer",
            "password": "newpass123",
            "re_password": "newpass123"
        }
    )
    print_response(response, "New customer registration")

    # Test 12: Customer logs in and gets token
    print("\n10. TEST 12: Customer login")
    new_customer_token = get_token('newcustomer', 'newpass123')
    print(f"New customer token: {new_customer_token}")

    # Test 13: Customer browses categories
    print("\n11. TEST 13: Customer browses categories")
    response = requests.get(f"{BASE_URL}/categories")
    print_response(response, "Browse all categories")

    # Test 14: Customer browses all menu items
    print("\n12. TEST 14: Customer browses all menu items")
    response = requests.get(f"{BASE_URL}/menu-items")
    print_response(response, "Browse all menu items")

    # Test 15: Customer browses menu items by category
    print("\n13. TEST 15: Customer browses menu items by category")
    response = requests.get(f"{BASE_URL}/menu-items?category=1")
    print_response(response, "Browse menu items in category 1")

    # Test 16: Customer paginates menu items
    print("\n14. TEST 16: Customer paginates menu items")
    response = requests.get(f"{BASE_URL}/menu-items?page=1")
    print_response(response, "Menu items page 1")

    # Test 17: Customer sorts menu items by price
    print("\n15. TEST 17: Customer sorts menu items by price")
    response = requests.get(f"{BASE_URL}/menu-items?ordering=price")
    print_response(response, "Menu items sorted by price (ascending)")

    # Test 18: Customer adds items to cart
    print("\n16. TEST 18: Customer adds items to cart")
    response = requests.post(
        f"{BASE_URL}/cart/menu-items",
        headers={"Authorization": f"Token {tokens['customer']}"},
        data={"menuitem": 1, "quantity": 2}
    )
    print_response(response, "Add item to cart")

    # Test 19: Customer accesses cart
    print("\n17. TEST 19: Customer accesses cart")
    response = requests.get(
        f"{BASE_URL}/cart/menu-items",
        headers={"Authorization": f"Token {tokens['customer']}"}
    )
    print_response(response, "View cart items")

    # Test 20: Customer places order
    print("\n18. TEST 20: Customer places order")
    response = requests.post(
        f"{BASE_URL}/orders",
        headers={"Authorization": f"Token {tokens['customer']}"}
    )
    print_response(response, "Place order")
    order_id = response.json().get('id', 1)

    # Test 21: Customer browses their orders
    print("\n19. TEST 21: Customer browses their orders")
    response = requests.get(
        f"{BASE_URL}/orders",
        headers={"Authorization": f"Token {tokens['customer']}"}
    )
    print_response(response, "View customer orders")

    # Test 8: Manager assigns order to delivery crew
    print("\n20. TEST 8: Manager assigns order to delivery crew")
    response = requests.patch(
        f"{BASE_URL}/orders/{order_id}",
        headers={"Authorization": f"Token {tokens['manager']}"},
        data={"delivery_crew": "delivery1"}
    )
    print_response(response, "Manager assigns order to delivery crew")

    # Test 9: Delivery crew accesses assigned orders
    print("\n21. TEST 9: Delivery crew accesses assigned orders")
    response = requests.get(
        f"{BASE_URL}/orders",
        headers={"Authorization": f"Token {tokens['delivery']}"}
    )
    print_response(response, "Delivery crew views assigned orders")

    # Test 10: Delivery crew updates order as delivered
    print("\n22. TEST 10: Delivery crew updates order as delivered")
    response = requests.patch(
        f"{BASE_URL}/orders/{order_id}",
        headers={"Authorization": f"Token {tokens['delivery']}"},
        data={"status": True}
    )
    print_response(response, "Delivery crew marks order as delivered")

    print("\n" + "=" * 50)
    print("All 21 tests completed!")
    print("=" * 50)


if __name__ == "__main__":
    test_all_functions()