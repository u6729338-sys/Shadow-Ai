
def test_create_conversation(client):
    response = client.post(
        "/api/v1/conversations",
        json={"title": "SHADOW Test"},
    )

    assert response.status_code == 201
    assert response.json()["title"] == "SHADOW Test"
    assert "id" in response.json()


def test_list_conversations(client):
    client.post(
        "/api/v1/conversations",
        json={"title": "First Conversation"},
    )

    response = client.get("/api/v1/conversations")

    assert response.status_code == 200
    assert len(response.json()) >= 1


def test_delete_conversation(client):
    create_response = client.post(
        "/api/v1/conversations",
        json={"title": "Delete Me"},
    )

    conversation_id = create_response.json()["id"]

    delete_response = client.delete(
        f"/api/v1/conversations/{conversation_id}"
    )

    assert delete_response.status_code == 200

    get_response = client.get(
        f"/api/v1/conversations/{conversation_id}/messages"
    )

    assert get_response.status_code == 404
