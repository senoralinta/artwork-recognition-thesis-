"""Authentication tests: registration, login, token checks."""
from datetime import datetime, timedelta, timezone

import jwt

from backend.app import security
from backend.app.database import SessionLocal
from backend.app.models.user import User


def test_register_creates_user_without_exposing_password(client):
    response = client.post("/auth/register", json={"name": "Ada", "email": "ada@example.com", "password": "Secret-123"})
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "ada@example.com"
    assert "password" not in body and "password_hash" not in body


def test_password_is_stored_as_bcrypt_hash(client):
    client.post("/auth/register", json={"name": "Bob", "email": "bob@example.com", "password": "Secret-123"})
    with SessionLocal() as db:
        stored = db.query(User).filter(User.email == "bob@example.com").first().password_hash
    assert stored != "Secret-123"
    assert stored.startswith("$2")  # bcrypt hash prefix


def test_register_duplicate_email_is_rejected(client):
    payload = {"name": "Eve", "email": "eve@example.com", "password": "Secret-123"}
    assert client.post("/auth/register", json=payload).status_code == 201
    second = client.post("/auth/register", json=payload)
    assert second.status_code == 400


def test_register_invalid_email_is_rejected(client):
    response = client.post("/auth/register", json={"name": "X", "email": "not-an-email", "password": "Secret-123"})
    assert response.status_code == 422


def test_register_missing_field_is_rejected(client):
    response = client.post("/auth/register", json={"name": "X", "email": "x@example.com"})
    assert response.status_code == 422


def test_login_returns_bearer_token(client, user):
    response = client.post("/auth/login", data={"username": user["email"], "password": user["password"]})
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


def test_login_wrong_password_is_rejected(client, user):
    response = client.post("/auth/login", data={"username": user["email"], "password": "wrong-password"})
    assert response.status_code == 401


def test_login_unknown_email_is_rejected(client):
    response = client.post("/auth/login", data={"username": "nobody@example.com", "password": "whatever"})
    assert response.status_code == 401


def test_token_expires_after_60_minutes():
    assert security.ACCESS_TOKEN_EXPIRE_MINUTES == 60
    token = security.create_access_token({"sub": "1"})
    payload = jwt.decode(token, security.SECRET_KEY, algorithms=[security.ALGORITHM])
    remaining = datetime.fromtimestamp(payload["exp"], timezone.utc) - datetime.now(timezone.utc)
    assert timedelta(minutes=59) < remaining <= timedelta(minutes=60)


def test_me_with_valid_token(client, user):
    response = client.get("/users/me", headers=user["headers"])
    assert response.status_code == 200
    assert response.json()["email"] == user["email"]


def test_me_without_token_is_rejected(client):
    assert client.get("/users/me").status_code == 401


def test_me_with_garbage_token_is_rejected(client):
    response = client.get("/users/me", headers={"Authorization": "Bearer not.a.token"})
    assert response.status_code == 401


def test_me_with_expired_token_is_rejected(client, user):
    expired = jwt.encode(
        {"sub": "1", "exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
        security.SECRET_KEY, algorithm=security.ALGORITHM,
    )
    response = client.get("/users/me", headers={"Authorization": f"Bearer {expired}"})
    assert response.status_code == 401


def test_me_with_token_signed_by_other_key_is_rejected(client):
    forged = jwt.encode(
        {"sub": "1", "exp": datetime.now(timezone.utc) + timedelta(minutes=5)},
        "some-other-key-0123456789-0123456789", algorithm="HS256",
    )
    response = client.get("/users/me", headers={"Authorization": f"Bearer {forged}"})
    assert response.status_code == 401
