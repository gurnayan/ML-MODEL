import os
import sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.database.models import Base
from backend.database.session import get_db
from backend.main import app


@pytest.fixture
def auth_client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    test_session = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    def override_get_db():
        db = test_session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.pop(get_db, None)
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_signup_and_signin_return_a_valid_access_token(auth_client):
    registration = auth_client.post(
        "/auth/register",
        json={"name": "  Ada Lovelace  ", "email": "ADA@example.com", "password": "secure-pass"},
    )

    assert registration.status_code == 201
    registered_user = registration.json()["user"]
    assert registered_user["name"] == "Ada Lovelace"
    assert registered_user["email"] == "ada@example.com"

    login = auth_client.post(
        "/auth/login",
        json={"email": "Ada@Example.com", "password": "secure-pass"},
    )

    assert login.status_code == 200
    assert login.json()["user"] == registered_user
    assert auth_client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {login.json()['access_token']}"},
    ).json() == registered_user


def test_signup_rejects_duplicate_email_case_insensitively(auth_client):
    payload = {"name": "Ada", "email": "ada@example.com", "password": "secure-pass"}
    assert auth_client.post("/auth/register", json=payload).status_code == 201

    payload["email"] = "ADA@example.com"
    duplicate = auth_client.post("/auth/register", json=payload)

    assert duplicate.status_code == 409
    assert duplicate.json()["detail"] == "An account with this email already exists."


def test_signin_rejects_invalid_credentials(auth_client):
    auth_client.post(
        "/auth/register",
        json={"name": "Ada", "email": "ada@example.com", "password": "secure-pass"},
    )

    response = auth_client.post(
        "/auth/login",
        json={"email": "ada@example.com", "password": "wrong-pass"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password."


@pytest.mark.parametrize(
    "payload",
    [
        {"name": "   ", "email": "ada@example.com", "password": "secure-pass"},
        {"name": "Ada", "email": "not-an-email", "password": "secure-pass"},
        {"name": "Ada", "email": "ada@example.com", "password": "short"},
    ],
)
def test_signup_rejects_invalid_input(auth_client, payload):
    response = auth_client.post("/auth/register", json=payload)

    assert response.status_code == 422
