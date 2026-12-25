def create_note(client, headers, **overrides):
    body = {"title": "My note", "content": "Some content", **overrides}
    return client.post("/notes", json=body, headers=headers)


def test_notes_require_auth(client):
    assert client.get("/notes").status_code == 401
    assert client.post("/notes", json={"title": "x", "content": "y"}).status_code == 401


def test_create_note(client, auth_headers):
    r = create_note(client, auth_headers)
    assert r.status_code == 201
    assert r.json()["title"] == "My note"
    assert r.json()["summary"] is None


def test_create_note_validation(client, auth_headers):
    assert create_note(client, auth_headers, title="").status_code == 422
    assert create_note(client, auth_headers, title="x" * 201).status_code == 422


def test_get_note(client, auth_headers):
    note_id = create_note(client, auth_headers).json()["id"]
    r = client.get(f"/notes/{note_id}", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["id"] == note_id


def test_get_note_not_found(client, auth_headers):
    assert client.get("/notes/9999", headers=auth_headers).status_code == 404


def test_list_pagination(client, auth_headers):
    for i in range(7):
        create_note(client, auth_headers, title=f"Note {i}")
    r = client.get("/notes?limit=3&offset=0", headers=auth_headers).json()
    assert len(r["items"]) == 3
    assert r["total"] == 7
    last = client.get("/notes?limit=3&offset=6", headers=auth_headers).json()
    assert len(last["items"]) == 1


def test_list_search_is_case_insensitive(client, auth_headers):
    create_note(client, auth_headers, title="Docker tips")
    create_note(client, auth_headers, title="FastAPI")
    r = client.get("/notes?q=DOCKER", headers=auth_headers).json()
    assert r["total"] == 1
    assert r["items"][0]["title"] == "Docker tips"


def test_list_limit_validation(client, auth_headers):
    assert client.get("/notes?limit=0", headers=auth_headers).status_code == 422
    assert client.get("/notes?limit=1000", headers=auth_headers).status_code == 422


def test_patch_changes_only_sent_fields(client, auth_headers):
    note = create_note(client, auth_headers).json()
    r = client.patch(f"/notes/{note['id']}", json={"title": "New title"}, headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["title"] == "New title"
    assert r.json()["content"] == note["content"]


def test_delete_note(client, auth_headers):
    note_id = create_note(client, auth_headers).json()["id"]
    assert client.delete(f"/notes/{note_id}", headers=auth_headers).status_code == 204
    assert client.get(f"/notes/{note_id}", headers=auth_headers).status_code == 404