
def test_trusted_host_is_accepted(client):
    response = client.get(
        "/health",
        headers={"Host": "testserver"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_untrusted_host_is_rejected(client):
    response = client.get(
        "/health",
        headers={"Host": "untrusted.example"},
    )

    assert response.status_code == 400
    assert "Invalid host header" in response.text


def test_untrusted_host_is_rejected_on_root(client):
    response = client.get(
        "/",
        headers={"Host": "attacker.example"},
    )

    assert response.status_code == 400
