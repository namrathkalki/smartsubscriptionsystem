import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def register(client, name="Test User", email="user@test.com", password="password123"):
    r = client.post("/api/auth/register", json={"name": name, "email": email, "password": password})
    assert r.status_code == 201, r.text
    return r.json()


def login(client, email="user@test.com", password="password123"):
    r = client.post("/api/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture(scope="module")
def auth(client):
    try:
        login(client)
    except AssertionError:
        register(client)
    return login(client)


@pytest.fixture(scope="module")
def other_auth(client):
    try:
        login(client, "other@test.com")
    except AssertionError:
        register(client, "Other User", "other@test.com")
    return login(client, "other@test.com")
