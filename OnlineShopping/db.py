"""MongoDB Atlas connection, indexes, and connection errors."""

from pymongo import ASCENDING, DESCENDING, MongoClient, TEXT
from pymongo.errors import PyMongoError

from config import Config


class DatabaseError(Exception):
    """Raised when ShopEase cannot use the configured database."""


_client = None
_indexes_ready = False


def get_client():
    """Return a connected MongoClient, or raise DatabaseError with a safe message."""
    global _client
    uri = Config.MONGO_URI
    if not uri:
        raise DatabaseError(
            "MONGO_URI is not configured. Copy .env.example to .env and paste your MongoDB Atlas connection string."
        )
    if not uri.startswith(("mongodb://", "mongodb+srv://")):
        raise DatabaseError("MONGO_URI must start with mongodb:// or mongodb+srv://.")
    if _client is None:
        try:
            client = MongoClient(uri, serverSelectionTimeoutMS=8000)
            client.admin.command("ping")
        except PyMongoError as exc:
            raise DatabaseError(
                "Could not connect to MongoDB Atlas. Check the connection string, database user, password, and Network Access IP allowlist."
            ) from exc
        _client = client
    return _client


def ensure_indexes(db):
    """Create the indexes ShopEase relies on. Safe to call more than once."""
    db.users.create_index([("email", ASCENDING)], unique=True, name="users_email_unique")
    db.products.create_index([("sku", ASCENDING)], unique=True, name="products_sku_unique")
    db.products.create_index([("category", ASCENDING)], name="products_category")
    db.products.create_index([("selling_price", ASCENDING)], name="products_selling_price")
    db.products.create_index([("created_at", DESCENDING)], name="products_created_at")
    db.products.create_index([("popularity", DESCENDING)], name="products_popularity")
    db.products.create_index(
        [("name", TEXT), ("description", TEXT), ("category", TEXT)],
        name="products_text",
    )
    db.carts.create_index([("user_id", ASCENDING)], unique=True, name="carts_user_unique")
    db.orders.create_index(
        [("user_id", ASCENDING), ("order_date", DESCENDING)],
        name="orders_user_date",
    )
    db.orders.create_index([("order_number", ASCENDING)], unique=True, name="orders_number_unique")
    db.orders.create_index(
        [("checkout_token", ASCENDING)],
        unique=True,
        sparse=True,
        name="orders_checkout_token_unique",
    )


def get_db():
    """Return the application database and ensure indexes exist."""
    global _indexes_ready
    client = get_client()
    database = client[Config.MONGO_DB_NAME]
    if not _indexes_ready:
        try:
            ensure_indexes(database)
        except PyMongoError as exc:
            raise DatabaseError(
                "Connected to MongoDB, but the required indexes could not be created."
            ) from exc
        _indexes_ready = True
    return database
