"""Application settings loaded from the environment."""

import os
import secrets
import warnings
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

if not os.getenv("SECRET_KEY"):
    # Local demo fallback only. Sessions will not survive a restart.
    os.environ["SECRET_KEY"] = secrets.token_hex(32)
    warnings.warn(
        "SECRET_KEY is not set. A temporary key is being used, so login sessions "
        "reset when the app restarts. Add SECRET_KEY to your .env file.",
        stacklevel=1,
    )


class Config:
    SECRET_KEY = os.environ["SECRET_KEY"]
    MONGO_URI = os.getenv("MONGO_URI", "").strip()
    MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "shopease").strip() or "shopease"
    SESSION_COOKIE_NAME = "shopease_session"
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "0") == "1"
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    WTF_CSRF_TIME_LIMIT = None
    JSON_SORT_KEYS = False


PRODUCTS_PER_PAGE = 9
PAYMENT_METHOD = "Cash on Delivery"

CATEGORIES = [
    "Electronics",
    "Fashion",
    "Home Appliances",
    "Accessories",
    "Sports and Fitness",
]

CATEGORY_META = {
    "Electronics": {"icon": "bi-phone", "text": "Phones, laptops, and audio"},
    "Fashion": {"icon": "bi-bag", "text": "Everyday clothing and shoes"},
    "Home Appliances": {"icon": "bi-house", "text": "Small appliances for the home"},
    "Accessories": {"icon": "bi-watch", "text": "Bags, watches, and wallets"},
    "Sports and Fitness": {"icon": "bi-bicycle", "text": "Gear for training days"},
}
