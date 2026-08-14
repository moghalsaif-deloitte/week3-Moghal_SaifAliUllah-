def test_unauthenticated_user_cannot_create_product(
    client,
    category,
):
    response = client.post(
        "/api/admin/products",
        json={
            "product_name": "Unauthorised Product",
            "price": 50.00,
            "available_quantity": 10,
            "category_id": category.category_id,
        },
    )

    assert response.status_code in [401, 403]


def test_customer_cannot_create_product(
    client,
    customer_headers,
    category,
):
    response = client.post(
        "/api/admin/products",
        json={
            "product_name": "Customer Product",
            "price": 50.00,
            "available_quantity": 10,
            "category_id": category.category_id,
        },
        headers=customer_headers,
    )

    assert response.status_code == 403


def test_admin_can_create_product(
    client,
    admin_headers,
    category,
):
    response = client.post(
        "/api/admin/products",
        json={
            "product_name": "Admin Created Product",
            "price": 50.00,
            "available_quantity": 10,
            "category_id": category.category_id,
        },
        headers=admin_headers,
    )

    assert response.status_code == 201, response.text

    data = response.json()

    assert data["product_name"] == "Admin Created Product"


def test_admin_cannot_create_duplicate_product(
    client,
    admin_headers,
    product,
):
    response = client.post(
        "/api/admin/products",
        json={
            "product_name": product.product_name,
            "price": 50.00,
            "available_quantity": 10,
            "category_id": product.category_id,
        },
        headers=admin_headers,
    )

    assert response.status_code == 409


def test_product_price_must_be_positive(
    client,
    admin_headers,
    category,
):
    response = client.post(
        "/api/admin/products",
        json={
            "product_name": "Invalid Price Product",
            "price": 0,
            "available_quantity": 10,
            "category_id": category.category_id,
        },
        headers=admin_headers,
    )

    assert response.status_code == 422


def test_product_quantity_cannot_be_negative(
    client,
    admin_headers,
    category,
):
    response = client.post(
        "/api/admin/products",
        json={
            "product_name": "Invalid Quantity Product",
            "price": 50.00,
            "available_quantity": -1,
            "category_id": category.category_id,
        },
        headers=admin_headers,
    )

    assert response.status_code == 422


def test_admin_can_update_product(
    client,
    admin_headers,
    product,
):
    response = client.put(
        f"/api/admin/products/{product.product_id}",
        json={
            "product_name": "Updated Admin Product",
            "price": 75.00,
            "available_quantity": 30,
        },
        headers=admin_headers,
    )

    assert response.status_code == 200, response.text

    data = response.json()

    assert data["product_name"] == "Updated Admin Product"


def test_product_update_requires_a_field(
    client,
    admin_headers,
    product,
):
    response = client.put(
        f"/api/admin/products/{product.product_id}",
        json={},
        headers=admin_headers,
    )

    assert response.status_code == 422


def test_admin_can_deactivate_product(
    client,
    admin_headers,
    product,
):
    response = client.delete(
        f"/api/admin/products/{product.product_id}",
        headers=admin_headers,
    )

    assert response.status_code == 200


def test_customer_cannot_create_category(
    client,
    customer_headers,
):
    response = client.post(
        "/api/admin/categories",
        json={
            "category_name": "Customer Category",
        },
        headers=customer_headers,
    )

    assert response.status_code == 403


def test_admin_can_create_category(
    client,
    admin_headers,
):
    response = client.post(
        "/api/admin/categories",
        json={
            "category_name": "Admin Created Category",
        },
        headers=admin_headers,
    )

    assert response.status_code == 201, response.text

    data = response.json()

    assert data["category_name"] == "Admin Created Category"


def test_admin_cannot_create_duplicate_category(
    client,
    admin_headers,
    category,
):
    response = client.post(
        "/api/admin/categories",
        json={
            "category_name": category.category_name,
        },
        headers=admin_headers,
    )

    assert response.status_code == 409


def test_category_name_cannot_be_empty(
    client,
    admin_headers,
):
    response = client.post(
        "/api/admin/categories",
        json={
            "category_name": "   ",
        },
        headers=admin_headers,
    )

    assert response.status_code == 422


def test_admin_can_update_category(
    client,
    admin_headers,
    category,
):
    response = client.put(
        f"/api/admin/categories/{category.category_id}",
        json={
            "category_name": "Updated Admin Category",
        },
        headers=admin_headers,
    )

    assert response.status_code == 200, response.text

    data = response.json()

    assert data["category_name"] == "Updated Admin Category"


def test_admin_can_view_all_orders(
    client,
    admin_headers,
):
    response = client.get(
        "/api/admin/orders",
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_customer_cannot_view_all_orders(
    client,
    customer_headers,
):
    response = client.get(
        "/api/admin/orders",
        headers=customer_headers,
    )

    assert response.status_code == 403
