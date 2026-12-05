
def test_get_empty_conversation_messages(client):
    create_response = client.post(
        "/api/v1/conversations",
        json={"title": "Message Test"},
    )

    conversation_id = create_response.json()["id"]

    response = client.get(
        f"/api/v1/conversations/{conversation_id}/messages"
    )

    assert response.status_code == 200
    assert response.json() == []


def test_get_messages_for_missing_conversation(client):
    response = client.get(
        "/api/v1/conversations/999999/messages"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Conversation not found."
