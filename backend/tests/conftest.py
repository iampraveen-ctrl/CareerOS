import os

# Use an isolated SQLite database for API tests.
# This is set before importing the application/database modules.
os.environ["DATABASE_URL"] = "sqlite:///./.test_careeros.db"
os.environ["JWT_SECRET_KEY"] = "career-os-integration-test-secret-key-32-bytes-minimum"

import pytest
from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app


@pytest.fixture(autouse=True)
def reset_test_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def registered_user(client):
    response = client.post(
        "/auth/register",
        json={
            "full_name": "Test User",
            "email": "test.user@example.com",
            "password": "StrongPass123"
        }
    )
    assert response.status_code == 201
    return response.json()


@pytest.fixture
def authenticated_client(client, registered_user):
    response = client.post(
        "/auth/login",
        json={
            "email": "test.user@example.com",
            "password": "StrongPass123"
        }
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    client.headers.update({"Authorization": f"Bearer {token}"})
    return client
