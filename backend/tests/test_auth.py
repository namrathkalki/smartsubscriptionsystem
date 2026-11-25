import uuid


def test_register(client):
    email = f"reg-{uuid.uuid4().hex[:8]}@test.com"
    r = client.post("/api/auth/register", json={"name": "Reg User", "email": email, "password": "password123"})
    assert r.status_code == 201
    assert r.json()["email"] == email
    assert "password" not in r.json() and "password_hash" not in r.json()


def test_register_duplicate_email(client):
    email = f"dup-{uuid.uuid4().hex[:8]}@test.com"
    client.post("/api/auth/register", json={"name": "User A", "email": email, "password": "password123"})
    r = client.post("/api/auth/register", json={"name": "User B", "email": email, "password": "password123"})
    assert r.status_code == 400


def test_register_short_password(client):
    r = client.post("/api/auth/register", json={"name": "A", "email": f"s-{uuid.uuid4().hex[:6]}@t.com", "password": "short"})
    assert r.status_code == 422


def test_login_success(client, auth):
    r = client.post("/api/auth/login", json={"email": "user@test.com", "password": "password123"})
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_login_wrong_password(client):
    r = client.post("/api/auth/login", json={"email": "user@test.com", "password": "wrongpass"})
    assert r.status_code == 401


def test_login_unknown_email(client):
    r = client.post("/api/auth/login", json={"email": "nobody@test.com", "password": "password123"})
    assert r.status_code == 401


def test_me_requires_auth(client):
    assert client.get("/api/auth/me").status_code == 401


def test_me_with_token(client, auth):
    r = client.get("/api/auth/me", headers=auth)
    assert r.status_code == 200
    assert r.json()["email"] == "user@test.com"


def test_me_invalid_token(client):
    r = client.get("/api/auth/me", headers={"Authorization": "Bearer invalid.token.here"})
    assert r.status_code == 401
