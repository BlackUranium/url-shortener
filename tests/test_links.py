import re

from app.config import get_settings


def test_write_requires_api_key_when_configured(client, monkeypatch):
    monkeypatch.setattr(get_settings(), "api_key", "secret-key")

    response = client.post("/api/links", json={"url": "https:example.com", "slug": "secure"})
    assert response.status_code == 401
    assert client.get("/api/links").status_code == 200


def test_write_rejects_wrong_api_key(client, monkeypatch):
    monkeypatch.setattr(get_settings(), "api_key", "secret-key")

    response = client.post(
        "/api/links",
        json={"url": "https://example.com", "slug": "secure"},
        headers={"x-API-Key": "key-yang-salah"},
    )
    assert response.status_code == 401


def test_write_accepts_valid_api_key(client, monkeypatch):
    monkeypatch.setattr(get_settings(), "api_key", "secret-key")
    headers = {"x-API-Key": "secret-key"}

    response = client.post(
        "/api/links",
        json={"url": "https://example.com", "slug": "secure"},
        headers=headers,
    )
    assert response.status_code == 201

    assert client.delete("/api/links/secure").status_code == 401
    assert client.delete("/api/links/secure", headers=headers).status_code == 204


def create_link(client, **payload):
    response = client.post("/api/links", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def test_health(client):
    response = client.get("/ping")
    assert response.status_code == 200
    assert response.json() == {"ping": "pong"}


def test_create_link_generates_slug(client):
    body = create_link(client, url="https://youtube.com")
    assert len(body["slug"]) == 6
    assert body["short_url"] == f"http://localhost:8000/hpgua/{body['slug']}"
    assert body["clicks"] == 0
    assert body["is_expired"] is False


CSRF_RE = re.compile(r'name="csrf" value="([^"]+)"')


def extract_csrf(html: str) -> str:
    match = CSRF_RE.search(html)
    assert match is not None
    return match.group(1)


def test_dashboard_login_page(client):
    response = client.get("/dashboard/login")
    assert "Login dashboard" in response.text
    assert extract_csrf(response.text)
    assert response.status_code == 200


def test_dashboard_create_requires_login(client):
    response = client.post(
        "/dashboard/create",
        data={"url": "https://example.com", "slug": "from-form"},
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/dashboard/login"


def test_dashboard_login_then_create(client, monkeypatch):
    monkeypatch.setattr(get_settings(), "api_key", "secret-key")

    csrf = extract_csrf(client.get("/dashboard/login").text)

    salah = client.post("/dashboard/login", data={"api_key": "salah", "csrf": csrf})
    assert salah.status_code == 401

    masuk = client.post(
        "/dashboard/login", data={"api_key": "secret-key", "csrf": csrf}, follow_redirects=False
    )
    assert masuk.status_code == 303
    assert masuk.headers["location"] == "/dashboard"

    csrf = extract_csrf(client.get("/dashboard").text)
    buat = client.post(
        "/dashboard/create",
        data={"url": "https://example.com", "slug": "from-form", "csrf": csrf},
        follow_redirects=False,
    )
    assert buat.status_code == 303

    assert client.get("/api/links/from-form").status_code == 200


def test_create_link_with_custom_slug(client):
    body = create_link(client, url="https://youtube.com", slug="custom")
    assert body["slug"] == "custom"


def test_duplicate_slug_returns_409(client):
    create_link(client, url="https://youtube.com", slug="custom")
    response = client.post("/api/links", json={"url": "https://google.com", "slug": "custom"})
    assert response.status_code == 409
    assert response.json() == {"detail": "Slug sudah ada."}


def test_reserved_slug_returns_422(client):
    response = client.post("/api/links", json={"url": "https://google.com", "slug": "health"})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "slug"]


def test_redirect_increments_click(client):
    body = create_link(client, url="https://youtube.com")
    response = client.get(f"/{body['slug']}", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"].startswith("https://youtube.com")

    stats = client.get(f"/api/links/{body['slug']}").json()
    assert stats["clicks"] == 1


def test_unknown_slug_returns_404(client):
    assert client.get("/unknown", follow_redirects=False).status_code == 404


def test_list_and_delete(client):
    create_link(client, url="https://youtube.com", slug="yts")
    create_link(client, url="https://instagram.com", slug="igs")

    listing = client.get("/api/links").json()
    assert {item["slug"] for item in listing} == {"yts", "igs"}

    assert client.delete("/api/links/yts").status_code == 204
    assert client.get("/api/links/yts").status_code == 404


def test_qr_endpoint_returns_png(client):
    create_link(client, url="https://youtube.com", slug="yts")
    response = client.get("/api/links/yts/qr")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("image/png")
    assert response.content.startswith(b"\x89PNG")  # PNG file signature


def test_dashboard_returns_html(client):
    create_link(client, url="https://example.com", slug="dash-test")
    response = client.get("/dashboard")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "dash-test" in response.text
    assert "Total klik" in response.text
