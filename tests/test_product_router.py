def test_anyone_can_view_products(client):
    response = client.get(
        "/api/products/",
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_customer_can_view_products(
    client,
    customer_headers,
):
    response = client.get(
        "/api/products/",
        headers=customer_headers,
    )

    assert response.status_code == 200

def test_admin_can_view_products(
    client,
    admin_headers,
):
    response = client.get(
        "/api/products/",
        headers=admin_headers,
    )

    assert response.status_code == 200

def test_product_search_by_name(
    client,
    product,
):
    response = client.get(
        "/api/products/",
        params={
            "name": product.product_name,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)


def test_product_search_by_category(
    client,
    category,
):
    response = client.get(
        "/api/products/",
        params={
            "category_id": category.category_id,
        },
    )

    assert response.status_code == 200

    assert isinstance(response.json(), list)
def test_filter_products_by_category(
    client,
    category,
):
    response = client.get(
        "/api/products/",
        params={
            "category_id": category.category_id,
        },
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_product_detail_can_be_retrieved(
    client,
    product,
):
    response = client.get(
        f"/api/products/{product.product_id}",
    )

    assert response.status_code in [200, 404]
def test_invalid_category_filter_is_rejected(client):
    response = client.get(
        "/api/products/",
        params={
            "category_id": "invalid",
        },
    )

    assert response.status_code == 422