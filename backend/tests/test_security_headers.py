
def test_security_headers_are_present_on_root_response(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "no-referrer"

    assert response.headers["Permissions-Policy"] == (
        "camera=(self), "
        "microphone=(self), "
        "geolocation=(), "
        "payment=(), "
        "usb=()"
    )


def test_api_responses_disable_caching(client):
    response = client.get("/api/v1/conversations")

    # The endpoint requires authentication. Its response should still
    # contain the security headers, even when authentication fails.
    assert response.status_code in (401, 403)

    assert response.headers["Cache-Control"] == (
        "no-store, no-cache, must-revalidate, private"
    )
    assert response.headers["Pragma"] == "no-cache"
    assert response.headers["Expires"] == "0"


def test_security_headers_are_present_on_health_response(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "no-referrer"
