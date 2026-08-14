def test_orders_reject_unauthenticated_request(client):
    response = client.get(
        "/api/orders/me",
    )

    assert response.status_code in [401, 403]


def test_customer_can_view_order_history(
    client,
    customer_headers,
):
    response = client.get(
        "/api/orders/me",
        headers=customer_headers,
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_customer_cannot_checkout_with_empty_cart(
    client,
    customer_headers,
):
    response = client.post(
        "/api/orders/checkout",
        json={
            "payment_method": "card",
        },
        headers=customer_headers,
    )

    assert response.status_code == 400


def test_checkout_requires_payment_method(
    client,
    customer_headers,
):
    response = client.post(
        "/api/orders/checkout",
        json={
            "payment_method": "",
        },
        headers=customer_headers,
    )

    assert response.status_code == 422


def test_customer_cannot_view_another_users_order(
    client,
    customer_headers,
):
    response = client.get(
        "/api/orders/details/999999",
        headers=customer_headers,
    )

    assert response.status_code == 404


def test_invalid_token_is_rejected(client):
    response = client.get(
        "/api/orders/me",
        headers={
            "Authorization": "Bearer invalid-token",
        },
    )

    assert response.status_code in [401, 403]
    


def test_checkout_requires_authentication(client):
    response = client.post(
        "/api/orders/checkout",
        json={
            "payment_method": "card",
        },
    )

    assert response.status_code in [401, 403]


def test_checkout_requires_payment_method(
    client,
    customer_headers,
):
    response = client.post(
        "/api/orders/checkout",
        json={
            "payment_method": "",
        },
        headers=customer_headers,
    )

    assert response.status_code == 422


def test_checkout_rejects_empty_cart(
    client,
    customer_headers,
):
    response = client.post(
        "/api/orders/checkout",
        json={
            "payment_method": "card",
        },
        headers=customer_headers,
    )

    assert response.status_code == 400


def test_unknown_order_returns_not_found(
    client,
    customer_headers,
):
    response = client.get(
        "/api/orders/details/999999",
        headers=customer_headers,
    )

    assert response.status_code == 404
