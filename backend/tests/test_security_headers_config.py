
def test_security_headers_are_present_on_not_found_response(client):
    response = client.get("/route-that-does-not-exist")

    assert response.status_code == 404
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "no-referrer"


def test_api_prefix_receives_no_cache_headers(client):
    response = client.get("/api/nonexistent")

    assert response.status_code == 404
    assert response.headers["Cache-Control"] == (
        "no-store, no-cache, must-revalidate, private"
    )
    assert response.headers["Pragma"] == "no-cache"
    assert response.headers["Expires"] == "0"


def test_security_headers_do_not_allow_framing(client):
    response = client.get("/health")

    assert response.headers["X-Frame-Options"] == "DENY"
