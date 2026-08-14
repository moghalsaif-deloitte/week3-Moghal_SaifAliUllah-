def test_cart_requires_authentication(client):
    response = client.get(
        "/api/cart/me",
    )

    assert response.status_code in [401, 403]


def test_invalid_cart_token_is_rejected(client):
    response = client.get(
        "/api/cart/me",
        headers={
            "Authorization": "Bearer invalid-token",
        },
    )

    assert response.status_code in [401, 403]


def test_customer_can_view_own_cart(
    client,
    customer_headers,
):
    response = client.get(
        "/api/cart/me",
        headers=customer_headers,
    )

    assert response.status_code in [200, 404]


def test_add_to_cart_requires_positive_product_id(
    client,
    customer_headers,
):
    response = client.post(
        "/api/cart/add",
        json={
            "product_id": 0,
            "quantity": 1,
        },
        headers=customer_headers,
    )

    assert response.status_code == 422


def test_add_to_cart_requires_positive_quantity(
    client,
    customer_headers,
    product,
):
    response = client.post(
        "/api/cart/add",
        json={
            "product_id": product.product_id,
            "quantity": 0,
        },
        headers=customer_headers,
    )

    assert response.status_code == 422


def test_add_to_cart_rejects_negative_quantity(
    client,
    customer_headers,
    product,
):
    response = client.post(
        "/api/cart/add",
        json={
            "product_id": product.product_id,
            "quantity": -1,
        },
        headers=customer_headers,
    )

    assert response.status_code == 422


def test_customer_can_add_product_to_cart(
    client,
    customer_headers,
    product,
):
    response = client.post(
        "/api/cart/add",
        json={
            "product_id": product.product_id,
            "quantity": 2,
        },
        headers=customer_headers,
    )

    assert response.status_code in [200, 201], response.text

    data = response.json()

    assert data["product_id"] == product.product_id
    assert data["quantity"] == 2


def test_unknown_product_cannot_be_added(
    client,
    customer_headers,
):
    response = client.post(
        "/api/cart/add",
        json={
            "product_id": 999999,
            "quantity": 1,
        },
        headers=customer_headers,
    )

    assert response.status_code in [400, 404]


def test_admin_cannot_use_customer_cart_operation(
    client,
    admin_headers,
    product,
):
    response = client.post(
        "/api/cart/add",
        json={
            "product_id": product.product_id,
            "quantity": 1,
        },
        headers=admin_headers,
    )

    assert response.status_code == 403


def test_update_cart_requires_positive_quantity(
    client,
    customer_headers,
):
    response = client.put(
        "/api/cart/update/1",
        json={
            "quantity": 0,
        },
        headers=customer_headers,
    )

    assert response.status_code == 422


def test_customer_can_update_cart_item(
    client,
    customer_headers,
    product,
):
    add_response = client.post(
        "/api/cart/add",
        json={
            "product_id": product.product_id,
            "quantity": 1,
        },
        headers=customer_headers,
    )

    assert add_response.status_code in [200, 201]

    cart_item_id = add_response.json()["cart_item_id"]

    update_response = client.put(
        f"/api/cart/update/{cart_item_id}",
        json={
            "quantity": 3,
        },
        headers=customer_headers,
    )

    assert update_response.status_code == 200

    data = update_response.json()

    assert data["quantity"] == 3


def test_customer_can_remove_cart_item(
    client,
    customer_headers,
    product,
):
    add_response = client.post(
        "/api/cart/add",
        json={
            "product_id": product.product_id,
            "quantity": 1,
        },
        headers=customer_headers,
    )

    assert add_response.status_code in [200, 201]

    cart_item_id = add_response.json()["cart_item_id"]

    delete_response = client.delete(
        f"/api/cart/remove/{cart_item_id}",
        headers=customer_headers,
    )

    assert delete_response.status_code == 200
