from tests.conftest import make_headers


def test_user_cannot_access_other_users_note(client):
    a = make_headers(client, "a@test.com")
    b = make_headers(client, "b@test.com")

    note_id = client.post("/notes", json={"title": "Secret", "content": "A only"}, headers=a).json()["id"]

    assert client.get(f"/notes/{note_id}", headers=b).status_code == 404
    assert client.patch(f"/notes/{note_id}", json={"title": "Hacked"}, headers=b).status_code == 404
    assert client.delete(f"/notes/{note_id}", headers=b).status_code == 404
    assert client.get("/notes", headers=b).json()["total"] == 0

    # still intact for the owner
    assert client.get(f"/notes/{note_id}", headers=a).json()["title"] == "Secret"