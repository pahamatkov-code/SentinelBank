import os
import pytest
import jwt

from datetime import datetime, timedelta, timezone
from fastapi.testclient import TestClient

from main import app
client = TestClient(app)


def get_token(username: str, password: str) -> str:
    """Отримує JWT для тестового користувача."""
    response = client.post(
        "/api/auth/login",
        json={
            "username": username,
            "password": password
        }
    )

    assert response.status_code == 200
    return response.json()["access_token"]


def test_account_without_token():
    """Без JWT доступ до рахунку заборонений."""
    response = client.get("/api/accounts/5001")

    assert response.status_code == 401


def test_user_can_access_own_account():
    """Павло може отримати власний рахунок."""
    token = get_token("pavel", "pavel123")

    response = client.get(
        "/api/accounts/5001",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["owner_id"] == 101


def test_user_cannot_access_foreign_account():
    """Павло не може отримати рахунок Андрія."""
    token = get_token("pavel", "pavel123")

    response = client.get(
        "/api/accounts/5002",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 404

def test_invalid_token_is_rejected():
    """Підроблений JWT не повинен давати доступ."""
    response = client.get(
        "/api/accounts/5001",
        headers={
            "Authorization": "Bearer invalid.fake.token"
        }
    )

    assert response.status_code == 401

def test_expired_token_is_rejected():
    """JWT із правильним підписом, але минулим терміном дії."""

    expired_payload = {
        "sub": "101",
        "exp": datetime.now(timezone.utc) - timedelta(minutes=1)
    }

    expired_token = jwt.encode(
        expired_payload,
        os.environ["JWT_SECRET_KEY"],
        algorithm="HS256"
    )

    response = client.get(
        "/api/accounts/5001",
        headers={
            "Authorization": f"Bearer {expired_token}"
        }
    )

    assert response.status_code == 401


def test_login_with_wrong_password():
    """Неправильний пароль не повинен видавати JWT."""

    response = client.post(
        "/api/auth/login",
        json={
            "username": "pavel",
            "password": "wrong-password"
        }
    )

    assert response.status_code == 401
def test_login_with_unknown_username():
    """Невідомий користувач не повинен отримати JWT."""

    response = client.post(
        "/api/auth/login",
        json={
            "username": "unknown_user",
            "password": "some-password"
        }
    )

    assert response.status_code == 401
def test_andrii_can_access_own_account():
    """Андрій може отримати власний рахунок."""

    token = get_token("andrii", "andrii123")

    response = client.get(
        "/api/accounts/5002",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["owner_id"] == 102
def test_andrii_cannot_access_pavel_account():
    """Андрій не може отримати рахунок Павла."""

    token = get_token("andrii", "andrii123")

    response = client.get(
        "/api/accounts/5001",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 404