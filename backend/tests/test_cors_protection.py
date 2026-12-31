
def test_unapproved_origin_does_not_receive_cors_permission(client):
    response = client.get(
        "/health",
        headers={
            "Origin": "https://unapproved.example",
        },
    )

    assert response.status_code == 200
    assert "access-control-allow-origin" not in response.headers


def test_unapproved_origin_preflight_is_rejected(client):
    response = client.options(
        "/api/v1/conversations",
        headers={
            "Origin": "https://unapproved.example",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "authorization",
        },
    )

    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers


def test_cors_does_not_use_wildcard_origin(client):
    response = client.get(
        "/health",
        headers={
            "Origin": "https://example.com",
        },
    )

    assert response.status_code == 200
    assert response.headers.get(
        "access-control-allow-origin"
    ) != "*"
