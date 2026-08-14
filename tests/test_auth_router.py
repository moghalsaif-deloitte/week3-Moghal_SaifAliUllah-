def login_request(
    client,
    email: str,
    password: str,
):
    # First try OAuth2 form-data login.
    response = client.post(
        "/api/auth/login",
        data={
            "username": email,
            "password": password,
        },
    )

    # If the route expects JSON instead, try JSON.
    if response.status_code in [400, 415, 422]:
        response = client.post(
            "/api/auth/login",
            json={
                "email": email,
                "password": password,
            },
        )

    return response


def get_token(response):
    data = response.json()

    return (
        data.get("access_token")
        or data.get("token")
    )


def test_customer_can_login(
    client,
    customer_user,
):
    response = login_request(
        client=client,
        email=customer_user.email,
        password="CustomerPass123!",
    )

    assert response.status_code == 200, response.text

    token = get_token(response)

    assert token is not None


def test_admin_can_login(
    client,
    admin_user,
):
    response = login_request(
        client=client,
        email=admin_user.email,
        password="AdminPass123!",
    )

    assert response.status_code == 200, response.text

    token = get_token(response)

    assert token is not None


def test_wrong_password_is_rejected(
    client,
    customer_user,
):
    response = login_request(
        client=client,
        email=customer_user.email,
        password="WrongPassword123!",
    )

    assert response.status_code == 401


def test_unknown_email_is_rejected(client):
    response = login_request(
        client=client,
        email="unknown@example.com",
        password="Password123!",
    )

    assert response.status_code == 401


def test_missing_login_data_is_rejected(client):
    response = client.post(
        "/api/auth/login",
        json={},
    )

    assert response.status_code in [400, 401, 422]
