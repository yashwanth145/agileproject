"""Checks that do not need a browser. They still use the real Flask app."""

from app import app


def test_unknown_page_returns_404():
    client = app.test_client()
    response = client.get("/missing-shop-page")
    assert response.status_code == 404
    assert b"not in the shop" in response.data


def test_stylesheet_is_served():
    client = app.test_client()
    response = client.get("/static/css/style.css")
    assert response.status_code == 200
    assert b"--accent" in response.data


def test_home_handles_database_state():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code in (200, 503)
    body = response.get_data()
    if response.status_code == 503:
        assert b"MongoDB" in body
    else:
        assert b"ShopEase" in body
        assert b"Shop by category" in body
