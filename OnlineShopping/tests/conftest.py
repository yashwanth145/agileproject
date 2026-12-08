"""Selenium fixtures for the ShopEase demonstration suite."""

import socket
import sys
import threading
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from werkzeug.serving import make_server

from db import DatabaseError, get_db
from seed_products import restore_sample_stock, seed_products

PORT = 5057
BASE = f"http://127.0.0.1:{PORT}"


class ServerThread(threading.Thread):
    def __init__(self, flask_app):
        super().__init__(daemon=True)
        self.server = make_server("127.0.0.1", PORT, flask_app, threaded=True)

    def run(self):
        self.server.serve_forever()

    def stop(self):
        self.server.shutdown()


def mongo_ready():
    try:
        get_db().command("ping")
        return True
    except Exception:
        return False


def cleanup_test_users():
    database = get_db()
    query = {"email": {"$regex": r"^selenium\+[0-9a-f]+@shopease\.test$"}}
    users = list(database.users.find(query, {"_id": 1}))
    ids = [user["_id"] for user in users]
    if not ids:
        return
    database.carts.delete_many({"user_id": {"$in": ids}})
    database.orders.delete_many({"user_id": {"$in": ids}})
    database.users.delete_many({"_id": {"$in": ids}})


def _port_open():
    with socket.socket() as sock:
        sock.settimeout(0.2)
        return sock.connect_ex(("127.0.0.1", PORT)) == 0


@pytest.fixture(scope="session")
def base_url():
    if not mongo_ready():
        pytest.skip(
            "MongoDB is not configured or not reachable. Add MONGO_URI to .env before running Selenium tests."
        )
    try:
        seed_products()
        restore_sample_stock()
        cleanup_test_users()
    except DatabaseError as exc:
        pytest.skip(str(exc))

    from app import app

    server = ServerThread(app)
    server.start()
    deadline = time.time() + 15
    while time.time() < deadline:
        if _port_open():
            break
        time.sleep(0.1)
    else:
        server.stop()
        pytest.fail("The ShopEase test server did not start.")
    yield BASE
    cleanup_test_users()
    restore_sample_stock()
    server.stop()


@pytest.fixture
def driver(base_url):
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,1100")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    try:
        browser = webdriver.Chrome(options=options)
    except Exception as exc:
        pytest.skip(f"Chrome WebDriver is not available: {exc}")
    browser.set_page_load_timeout(30)
    yield browser
    browser.quit()

