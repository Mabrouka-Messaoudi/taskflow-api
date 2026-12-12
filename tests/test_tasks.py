def _create(client, title="Write CI", description=None):
    return client.post("/tasks", json={"title": title, "description": description})


def test_create_task(client):
    r = _create(client)
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "Write CI"
    assert body["done"] is False


def test_create_task_validation(client):
    r = client.post("/tasks", json={"title": ""})
    assert r.status_code == 422


def test_list_and_filter(client):
    a = _create(client, "A").json()
    _create(client, "B")
    client.patch(f"/tasks/{a['id']}", json={"done": True})

    assert len(client.get("/tasks").json()) == 2
    assert [t["title"] for t in client.get("/tasks?done=true").json()] == ["A"]
    assert [t["title"] for t in client.get("/tasks?done=false").json()] == ["B"]


def test_get_task(client):
    created = _create(client).json()
    r = client.get(f"/tasks/{created['id']}")
    assert r.status_code == 200
    assert r.json()["id"] == created["id"]


def test_get_missing_task(client):
    assert client.get("/tasks/999").status_code == 404


def test_update_task(client):
    created = _create(client).json()
    r = client.patch(f"/tasks/{created['id']}", json={"title": "New", "done": True})
    assert r.status_code == 200
    assert r.json()["title"] == "New"
    assert r.json()["done"] is True


def test_update_missing_task(client):
    assert client.patch("/tasks/999", json={"done": True}).status_code == 404


def test_delete_task(client):
    created = _create(client).json()
    assert client.delete(f"/tasks/{created['id']}").status_code == 204
    assert client.get(f"/tasks/{created['id']}").status_code == 404


def test_delete_missing_task(client):
    assert client.delete("/tasks/999").status_code == 404
