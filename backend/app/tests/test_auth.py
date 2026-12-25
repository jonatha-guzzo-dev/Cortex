def test_register_success(client):
    r = client.post("/auth/register", json={"email": "a@test.com", "password": "12345678"})
    assert r.status_code == 201
    assert r.json()["email"] == "a@test.com"
    assert "hashed_password" not in r.json()


def test_register_duplicate_email(client):
    body = {"email": "a@test.com", "password": "12345678"}
    client.post("/auth/register", json=body)
    r = client.post("/auth/register", json=body)
    assert r.status_code == 409


def test_register_short_password(client):
    r = client.post("/auth/register", json={"email": "a@test.com", "password": "123"})
    assert r.status_code == 422


def test_register_invalid_email(client):
    r = client.post("/auth/register", json={"email": "not-an-email", "password": "12345678"})
    assert r.status_code == 422


def test_login_success(client):
    client.post("/auth/register", json={"email": "a@test.com", "password": "12345678"})
    r = client.post("/auth/login", data={"username": "a@test.com", "password": "12345678"})
    assert r.status_code == 200
    assert r.json()["token_type"] == "bearer"
    assert r.json()["access_token"]


def test_login_wrong_password(client):
    client.post("/auth/register", json={"email": "a@test.com", "password": "12345678"})
    r = client.post("/auth/login", data={"username": "a@test.com", "password": "wrongpass"})
    assert r.status_code == 401


def test_me_requires_token(client):
    assert client.get("/auth/me").status_code == 401


def test_me_with_token(client, auth_headers):
    r = client.get("/auth/me", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["email"] == "a@test.com"


def test_me_with_invalid_token(client):
    r = client.get("/auth/me", headers={"Authorization": "Bearer garbage"})
    assert r.status_code == 401