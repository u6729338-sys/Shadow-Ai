
from app.services import chat_service


def test_relevant_memory_is_added_to_ai_context(
    client,
    monkeypatch,
):
    captured_messages = []
    captured_model_ids = []

    async def fake_generate_response(
        messages,
        model_id=None,
    ):
        captured_messages.extend(messages)
        captured_model_ids.append(model_id)
        return "Memory context received."

    monkeypatch.setattr(
        chat_service,
        "generate_response",
        fake_generate_response,
    )

    memory_response = client.post(
        "/api/v1/memories/",
        json={
            "content": "SHADOW is my personal AI assistant project.",
            "category": "project",
        },
    )

    assert memory_response.status_code == 201

    chat_response = client.post(
        "/api/v1/chat",
        json={
            "content": "Tell me about my SHADOW project.",
        },
    )

    assert chat_response.status_code == 200

    system_messages = [
        message["content"]
        for message in captured_messages
        if message["role"] == "system"
    ]

    assert any(
        "SHADOW is my personal AI assistant project."
        in message
        for message in system_messages
    )

    assert captured_model_ids == [None]
    
