from app.services import chat_service


def test_selected_model_reaches_provider(client, monkeypatch):
    captured = {}

    async def fake_generate_response(messages, model_id=None):
        captured["model_id"] = model_id
        return "Response from selected model."

    monkeypatch.setattr(
        chat_service,
        "generate_response",
        fake_generate_response,
    )

    response = client.post(
        "/api/v1/chat",
        json={
            "content": "Hello SHADOW",
            "model_id": "openai/gpt-4o-mini",
        },
    )

    assert response.status_code == 200
    assert captured["model_id"] == "openai/gpt-4o-mini"
    assert response.json()["assistant_message"]["content"] == (
        "Response from selected model."
    )


def test_default_model_used_when_not_selected(client, monkeypatch):
    captured = {}

    async def fake_generate_response(messages, model_id=None):
        captured["model_id"] = model_id
        return "Response from default model."

    monkeypatch.setattr(
        chat_service,
        "generate_response",
        fake_generate_response,
    )

    response = client.post(
        "/api/v1/chat",
        json={
            "content": "Hello again",
        },
    )

    assert response.status_code == 200
    assert captured["model_id"] is None


def test_selected_model_keeps_conversation_history(client, monkeypatch):
    async def fake_generate_response(messages, model_id=None):
        return "Model selection works."

    monkeypatch.setattr(
        chat_service,
        "generate_response",
        fake_generate_response,
    )

    response = client.post(
        "/api/v1/chat",
        json={
            "content": "Test conversation",
            "model_id": "openai/gpt-4o-mini",
        },
    )

    assert response.status_code == 200

    conversation_id = response.json()["conversation_id"]

    history = client.get(
        f"/api/v1/conversations/{conversation_id}/messages"
    )

    assert history.status_code == 200
    assert len(history.json()) == 2
    assert history.json()[0]["role"] == "user"
    assert history.json()[1]["role"] == "assistant"
