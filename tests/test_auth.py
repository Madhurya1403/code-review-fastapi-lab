from datetime import timedelta

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import create_access_token
from app.models.user import User
from tests.conftest import register_and_login


def test_register_user_success(client: TestClient, db_session: Session) -> None:
    response = client.post(
        "/auth/register",
        json={
            "email": "alice@example.com",
            "username": "alice",
            "password": "SecurePassword123!",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "alice@example.com"
    assert data["username"] == "alice"
    assert data["is_active"] is True
    assert "id" in data
    assert "hashed_password" not in data
    assert "password" not in data

    user = db_session.scalar(select(User).where(User.email == "alice@example.com"))
    assert user is not None
    assert user.hashed_password != "SecurePassword123!"


def test_register_duplicate_email_or_username(client: TestClient) -> None:
    payload = {
        "email": "alice@example.com",
        "username": "alice",
        "password": "SecurePassword123!",
    }
    first = client.post("/auth/register", json=payload)
    assert first.status_code == 201

    dup_email = client.post(
        "/auth/register",
        json={
            "email": "alice@example.com",
            "username": "alice_other",
            "password": "SecurePassword123!",
        },
    )
    assert dup_email.status_code == 409

    dup_username = client.post(
        "/auth/register",
        json={
            "email": "other@example.com",
            "username": "alice",
            "password": "SecurePassword123!",
        },
    )
    assert dup_username.status_code == 409


def test_register_validation_errors(client: TestClient) -> None:
    bad_email = client.post(
        "/auth/register",
        json={"email": "not-an-email", "username": "alice", "password": "SecurePassword123!"},
    )
    assert bad_email.status_code == 422

    short_password = client.post(
        "/auth/register",
        json={"email": "alice@example.com", "username": "alice", "password": "short"},
    )
    assert short_password.status_code == 422


def test_login_success_and_me_profile(client: TestClient) -> None:
    headers = register_and_login(client)
    me_resp = client.get("/auth/me", headers=headers)
    assert me_resp.status_code == 200
    data = me_resp.json()
    assert data["email"] == "alice@example.com"
    assert data["username"] == "alice"
    assert "hashed_password" not in data


def test_login_invalid_credentials(client: TestClient) -> None:
    client.post(
        "/auth/register",
        json={
            "email": "alice@example.com",
            "username": "alice",
            "password": "SecurePassword123!",
        },
    )

    wrong_pw = client.post(
        "/auth/login",
        json={"email": "alice@example.com", "password": "WrongPassword!"},
    )
    assert wrong_pw.status_code == 401

    unknown_email = client.post(
        "/auth/login",
        json={"email": "nobody@example.com", "password": "SecurePassword123!"},
    )
    assert unknown_email.status_code == 401


def test_auth_missing_and_invalid_tokens(client: TestClient) -> None:
    missing = client.get("/auth/me")
    assert missing.status_code == 401

    invalid = client.get("/auth/me", headers={"Authorization": "Bearer not.a.valid.jwt"})
    assert invalid.status_code == 401


def test_auth_expired_token(client: TestClient) -> None:
    reg_resp = client.post(
        "/auth/register",
        json={
            "email": "alice@example.com",
            "username": "alice",
            "password": "SecurePassword123!",
        },
    )
    user_id = reg_resp.json()["id"]
    expired_token = create_access_token(subject=user_id, expires_delta=timedelta(minutes=-5))

    resp = client.get("/auth/me", headers={"Authorization": f"Bearer {expired_token}"})
    assert resp.status_code == 401
