from tests.conftest import make_headers


def test_note_with_tags_are_lowercase_and_reused(client, auth_headers):
    client.post("/notes", json={"title": "n1", "content": "c", "tags": ["Docker", "Python"]}, headers=auth_headers)
    client.post("/notes", json={"title": "n2", "content": "c", "tags": ["python"]}, headers=auth_headers)
    tags = client.get("/tags", headers=auth_headers).json()
    assert sorted(t["name"] for t in tags) == ["docker", "python"]


def test_filter_notes_by_tag(client, auth_headers):
    client.post("/notes", json={"title": "n1", "content": "c", "tags": ["docker"]}, headers=auth_headers)
    client.post("/notes", json={"title": "n2", "content": "c", "tags": ["python"]}, headers=auth_headers)
    r = client.get("/notes?tag=docker", headers=auth_headers).json()
    assert r["total"] == 1
    assert r["items"][0]["title"] == "n1"


def test_patch_replaces_tags(client, auth_headers):
    note = client.post("/notes", json={"title": "n", "content": "c", "tags": ["a", "b"]}, headers=auth_headers).json()
    r = client.patch(f"/notes/{note['id']}", json={"tags": ["backend"]}, headers=auth_headers).json()
    assert [t["name"] for t in r["tags"]] == ["backend"]


def test_tags_are_per_user(client):
    a = make_headers(client, "a@test.com")
    b = make_headers(client, "b@test.com")
    client.post("/notes", json={"title": "n", "content": "c", "tags": ["private"]}, headers=a)
    assert client.get("/tags", headers=b).json() == []