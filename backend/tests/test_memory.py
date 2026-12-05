
def test_create_memory(client):
    response = client.post(
        "/api/v1/memories/",
        json={
            "content": "SHADOW is my personal AI assistant.",
            "category": "project",
        },
    )

    assert response.status_code == 201
    assert response.json()["content"] == "SHADOW is my personal AI assistant."
    assert response.json()["category"] == "project"


def test_list_memories(client):
    client.post(
        "/api/v1/memories/",
        json={
            "content": "Remember my project preferences.",
            "category": "preference",
        },
    )

    response = client.get("/api/v1/memories/")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_edit_memory(client):
    create_response = client.post(
        "/api/v1/memories/",
        json={
            "content": "Original memory",
            "category": "general",
        },
    )

    memory_id = create_response.json()["id"]

    response = client.put(
        f"/api/v1/memories/{memory_id}",
        json={
            "content": "Updated memory",
            "category": "important",
        },
    )

    assert response.status_code == 200
    assert response.json()["content"] == "Updated memory"
    assert response.json()["category"] == "important"


def test_delete_memory(client):
    create_response = client.post(
        "/api/v1/memories/",
        json={
            "content": "Memory to delete",
            "category": "general",
        },
    )

    memory_id = create_response.json()["id"]

    response = client.delete(
        f"/api/v1/memories/{memory_id}"
    )

    assert response.status_code == 200

    list_response = client.get("/api/v1/memories/")

    assert list_response.json() == []
  
