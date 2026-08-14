import uuid


REGISTER_URL = "/api/users/register"


def unique_email():
    return (
        f"pytest_{uuid.uuid4().hex}"
        "@example.com"
    )


def test_user_can_register(client):
    email = unique_email()

    response = client.post(
        REGISTER_URL,
        json={
            "name": "Router Test User",
            "email": email,
            "password": "TestPassword123!",
            "mobile": "0712345678",
        },
    )

    assert response.status_code in [200, 201]

    data = response.json()

    assert data["email"] == email
    assert "password" not in data

def test_duplicate_email_is_rejected(
    client,
    customer_user,
):
    response = client.post(
        REGISTER_URL,
        json={
            "name": "Duplicate User",
            "email": customer_user.email,
            "password": "AnotherPassword123!",
            "mobile": "0712345678",
        },
    )

    assert response.status_code in [400, 409]
    
def test_password_shorter_than_eight_characters_is_rejected(
    client,
):
    response = client.post(
        "/api/users/register",
        json={
            "name": "Short Password User",
            "email": "short.password@example.com",
            "password": "abc",
            "mobile": "0712345678",
        },
    )

    assert response.status_code == 422

    assert "8 characters" in response.text

def test_duplicate_email_is_rejected(
    client,
    customer_user,
):
    response = client.post(
        REGISTER_URL,
        json={
            "name": "Duplicate User",
            "email": customer_user.email,
            "password": "AnotherPassword123!",
            "mobile": "0712345678",
        },
    )

    assert response.status_code in [400, 409]


def test_invalid_registration_data_is_rejected(client):
    response = client.post(
        REGISTER_URL,
        json={
            "name": "",
            "email": "not-an-email",
            "password": "",
            "mobile": "0712345678",
        },
    )

    assert response.status_code == 422
