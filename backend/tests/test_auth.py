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


def test_register_missing_name(client):
    r = client.post("/api/auth/register", json={"email": f"n-{uuid.uuid4().hex[:6]}@t.com", "password": "password123"})
    assert r.status_code == 422


def test_register_missing_email(client):
    r = client.post("/api/auth/register", json={"name": "Test", "password": "password123"})
    assert r.status_code == 422


def test_register_invalid_email_format(client):
    r = client.post("/api/auth/register", json={"name": "Test", "email": "notanemail", "password": "password123"})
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


def test_login_missing_email(client):
    r = client.post("/api/auth/login", json={"password": "password123"})
    assert r.status_code == 422


def test_login_missing_password(client):
    r = client.post("/api/auth/login", json={"email": "user@test.com"})
    assert r.status_code == 422


def test_me_requires_auth(client):
    assert client.get("/api/auth/me").status_code == 401


def test_me_with_token(client, auth):
    r = client.get("/api/auth/me", headers=auth)
    assert r.status_code == 200
    assert r.json()["email"] == "user@test.com"


def test_me_invalid_token(client):
    r = client.get("/api/auth/me", headers={"Authorization": "Bearer invalid.token.here"})
    assert r.status_code == 401


def test_me_no_bearer_prefix(client):
    r = client.get("/api/auth/me", headers={"Authorization": "sometoken"})
    assert r.status_code == 401


def test_logout(client):
    r = client.post("/api/auth/logout")
    assert r.status_code == 200
    assert "Logged out" in r.json()["detail"]


def test_update_profile(client, auth):
    r = client.patch("/api/auth/me", json={"name": "Updated Name"}, headers=auth)
    assert r.status_code == 200
    assert r.json()["name"] == "Updated Name"


def test_update_profile_with_password(client):
    """Test password change with a dedicated user to avoid affecting other tests."""
    email = f"pwd-{uuid.uuid4().hex[:8]}@test.com"
    password = "original123"
    new_password = "newpassword456"

    # Register a new user
    r = client.post("/api/auth/register", json={"name": "Password User", "email": email, "password": password})
    assert r.status_code == 201

    # Login with original password
    r = client.post("/api/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200
    auth = {"Authorization": f"Bearer {r.json()['access_token']}"}

    # Update password
    r = client.patch("/api/auth/me", json={
        "current_password": password,
        "new_password": new_password
    }, headers=auth)
    assert r.status_code == 200

    # Login with new password
    r = client.post("/api/auth/login", json={"email": email, "password": new_password})
    assert r.status_code == 200

    # Verify old password no longer works
    r = client.post("/api/auth/login", json={"email": email, "password": password})
    assert r.status_code == 401


def test_update_profile_wrong_current_password(client, auth):
    r = client.patch("/api/auth/me", json={
        "current_password": "wrongpassword",
        "new_password": "newpassword456"
    }, headers=auth)
    assert r.status_code == 400


def test_update_profile_duplicate_email(client, auth, other_auth):
    # Try to change email to one already used by another user
    r = client.patch("/api/auth/me", json={"email": "other@test.com"}, headers=auth)
    assert r.status_code == 400
