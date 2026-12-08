"""Pricing, session, and cart helpers shared by the routes."""

from datetime import datetime, timezone
from functools import wraps
from urllib.parse import urlparse

from bson import ObjectId
from flask import flash, redirect, request, session, url_for
from werkzeug.security import generate_password_hash

# Checked when no account exists so login timing stays similar.
DUMMY_PASSWORD_HASH = generate_password_hash("shopease-dummy-password")


def clean_number(value):
    value = round(float(value or 0), 2)
    if value.is_integer():
        return int(value)
    return value


def selling_price(product):
    """Customer price after the optional discount. Price is the MRP."""
    price = float(product.get("price") or 0)
    discount = float(product.get("discount") or 0)
    if discount <= 0:
        amount = price
    elif discount >= 100:
        amount = 0
    else:
        amount = price * (100 - discount) / 100
    return clean_number(amount)


def format_currency(amount):
    amount = float(amount or 0)
    if abs(amount - round(amount)) < 0.001:
        return f"₹{amount:,.0f}"
    return f"₹{amount:,.2f}"


def star_list(rating):
    rating = float(rating or 0)
    stars = []
    for index in range(1, 6):
        if rating >= index:
            stars.append("full")
        elif rating >= index - 0.5:
            stars.append("half")
        else:
            stars.append("empty")
    return stars


def stock_label(stock):
    stock = int(stock or 0)
    if stock <= 0:
        return "Out of stock"
    if stock <= 5:
        return f"Only {stock} left"
    return "In stock"


def stock_class(stock):
    stock = int(stock or 0)
    if stock <= 0:
        return "stock-out"
    if stock <= 5:
        return "stock-low"
    return "stock-ok"


def product_view(doc):
    price = clean_number(doc.get("price") or 0)
    selling = selling_price(doc)
    discount = int(doc.get("discount") or 0)
    stock = int(doc.get("stock") or 0)
    return {
        "id": str(doc["_id"]),
        "sku": doc.get("sku", ""),
        "name": doc.get("name", ""),
        "description": doc.get("description", ""),
        "category": doc.get("category", ""),
        "price": price,
        "selling_price": selling,
        "discount": discount,
        "saved": clean_number(max(float(price) - float(selling), 0)),
        "image": doc.get("image") or "",
        "stock": stock,
        "stock_label": stock_label(stock),
        "stock_class": stock_class(stock),
        "rating": float(doc.get("rating") or 0),
        "stars": star_list(doc.get("rating") or 0),
        "popularity": int(doc.get("popularity") or 0),
    }


def order_view(doc):
    address = doc.get("delivery_address") or {}
    items = []
    for item in doc.get("items", []):
        items.append(
            {
                "name": item.get("name", ""),
                "image": item.get("image") or "",
                "quantity": int(item.get("quantity") or 0),
                "unit_price": clean_number(item.get("unit_price") or 0),
                "subtotal": clean_number(item.get("subtotal") or 0),
            }
        )
    when = doc.get("order_date")
    if isinstance(when, datetime):
        date_label = when.strftime("%d %b %Y, %I:%M %p UTC")
    else:
        date_label = ""
    return {
        "id": str(doc["_id"]),
        "order_number": doc.get("order_number", ""),
        "items": items,
        "total_amount": clean_number(doc.get("total_amount") or 0),
        "delivery_address": address,
        "payment_method": doc.get("payment_method", ""),
        "date_label": date_label,
        "status": doc.get("status", "Confirmed"),
    }


def safe_next(target):
    """Allow only same-site relative redirects."""
    if not target:
        return None
    parsed = urlparse(target)
    if parsed.netloc and parsed.netloc != request.host:
        return None
    if parsed.scheme and parsed.scheme not in ("http", "https"):
        return None
    path = parsed.path or ""
    if not path.startswith("/") or path.startswith("//"):
        return None
    if parsed.query:
        return f"{path}?{parsed.query}"
    return path


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user"):
            flash("Please log in to continue.", "warning")
            target = safe_next(request.referrer) or url_for("main.index")
            return redirect(url_for("auth.login", next=target))
        return view(*args, **kwargs)

    return wrapped


def current_user_oid():
    user = session.get("user") or {}
    if not ObjectId.is_valid(user.get("id", "")):
        return None
    return ObjectId(user["id"])


def get_cart(db, user_oid):
    cart = db.carts.find_one({"user_id": user_oid})
    if not cart:
        return {"user_id": user_oid, "items": []}
    return cart


def save_cart(db, user_oid, items):
    now = datetime.now(timezone.utc)
    db.carts.update_one(
        {"user_id": user_oid},
        {
            "$set": {"items": items, "updated_at": now},
            "$setOnInsert": {"user_id": user_oid},
        },
        upsert=True,
    )


def hydrate_cart(db, cart, persist=False):
    """Join cart items with live product prices and stock."""
    user_oid = cart.get("user_id")
    lines = []
    cleaned = []
    changed = False
    for item in cart.get("items", []):
        product = db.products.find_one({"_id": item.get("product_id")})
        if not product:
            changed = True
            continue
        quantity = int(item.get("quantity") or 0)
        stock = int(product.get("stock") or 0)
        if stock <= 0 or quantity < 1:
            changed = True
            continue
        if quantity > stock:
            quantity = stock
            changed = True
        unit = selling_price(product)
        subtotal = clean_number(float(unit) * quantity)
        view = product_view(product)
        lines.append(
            {
                "product_id": product["_id"],
                "id": str(product["_id"]),
                "name": view["name"],
                "image": view["image"],
                "category": view["category"],
                "unit_price": unit,
                "quantity": quantity,
                "subtotal": subtotal,
                "stock": stock,
            }
        )
        cleaned.append({"product_id": product["_id"], "quantity": quantity})
    if persist and changed and user_oid is not None:
        save_cart(db, user_oid, cleaned)
    total = clean_number(sum(float(line["subtotal"]) for line in lines))
    return lines, total


def cart_count_for(db, user_oid):
    if user_oid is None:
        return 0
    cart = db.carts.find_one({"user_id": user_oid}, {"items": 1})
    if not cart:
        return 0
    return sum(int(item.get("quantity") or 0) for item in cart.get("items", []))


def parse_quantity(value):
    try:
        number = int(value)
    except (TypeError, ValueError):
        return None
    if number < 0:
        return None
    return number
