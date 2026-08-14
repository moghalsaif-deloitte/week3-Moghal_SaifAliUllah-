import pytest

from fastapi.testclient import TestClient
from pwdlib import PasswordHash
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app as fastapi_app

from app.models.category import Category
from app.models.product import Product
from app.models.user import User


import app.models.cart
import app.models.category
import app.models.order
import app.models.product
import app.models.user


TEST_DATABASE_URL = "sqlite://"


test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={
        "check_same_thread": False,
    },
    poolclass=StaticPool,
)


TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autocommit=False,
    autoflush=False,
)


password_hasher = PasswordHash.recommended()


@pytest.fixture
def db():
    Base.metadata.create_all(
        bind=test_engine,
    )

    database = TestingSessionLocal()

    try:
        yield database

    finally:
        database.close()

        Base.metadata.drop_all(
            bind=test_engine,
        )


@pytest.fixture
def client(db):
    def override_get_db():
        yield db

    fastapi_app.dependency_overrides[get_db] = (
        override_get_db
    )

    try:
        with TestClient(fastapi_app) as test_client:
            yield test_client

    finally:
        fastapi_app.dependency_overrides.clear()


def create_test_user(
    db,
    name: str,
    email: str,
    password: str,
    role: str,
):
    user_values = {
        "name": name,
        "email": email,
        "password": password_hasher.hash(password),
        "mobile": "0712345678",
    }

    if "role" in User.__table__.columns:
        user_values["role"] = role

    new_user = User(**user_values)

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@pytest.fixture
def customer_user(db):
    return create_test_user(
        db=db,
        name="Pytest Customer",
        email="pytest.customer@example.com",
        password="CustomerPass123!",
        role="customer",
    )


@pytest.fixture
def admin_user(db):
    return create_test_user(
        db=db,
        name="Pytest Admin",
        email="pytest.admin@example.com",
        password="AdminPass123!",
        role="admin",
    )


def login_user(
    client,
    email: str,
    password: str,
):
    attempts = [
        {
            "json": {
                "email": email,
                "password": password,
            },
        },
        {
            "json": {
                "username": email,
                "password": password,
            },
        },
        {
            "data": {
                "username": email,
                "password": password,
            },
        },
    ]

    response = None

    for attempt in attempts:
        response = client.post(
            "/api/auth/login",
            **attempt,
        )

        if response.status_code == 200:
            break

    assert response is not None
    assert response.status_code == 200, response.text

    response_data = response.json()

    token = (
        response_data.get("access_token")
        or response_data.get("token")
    )

    assert token is not None, response.text

    return token


@pytest.fixture
def customer_headers(
    client,
    customer_user,
):
    token = login_user(
        client=client,
        email=customer_user.email,
        password="CustomerPass123!",
    )

    return {
        "Authorization": f"Bearer {token}",
    }


@pytest.fixture
def admin_headers(
    client,
    admin_user,
):
    token = login_user(
        client=client,
        email=admin_user.email,
        password="AdminPass123!",
    )

    return {
        "Authorization": f"Bearer {token}",
    }


@pytest.fixture
def category(db):
    new_category = Category(
        category_name="Pytest Category",
    )

    db.add(new_category)
    db.commit()
    db.refresh(new_category)

    return new_category


@pytest.fixture
def product(db, category):
    product_values = {
        "product_name": "Pytest Product",
        "category_id": category.category_id,
        "price": 25.50,
        "available_quantity": 20,
    }

    if "is_active" in Product.__table__.columns:
        product_values["is_active"] = True

    if "description" in Product.__table__.columns:
        product_values["description"] = (
            "Product created for pytest"
        )

    new_product = Product(**product_values)

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return new_product
