"""Checkout, order placement, and order history."""

import re
import secrets
from datetime import datetime, timezone

from bson import ObjectId
from flask import Blueprint, abort, flash, g, redirect, render_template, request, session, url_for
from pymongo.errors import ConfigurationError, DuplicateKeyError, OperationFailure

from config import PAYMENT_METHOD
from db import get_client
from forms import CheckoutForm
from utils import clean_number, current_user_oid, get_cart, hydrate_cart, login_required, order_view, selling_price

orders_bp = Blueprint("orders", __name__)


class CheckoutError(Exception):
    """A checkout problem the shopper can fix."""


class StockError(CheckoutError):
    """Raised when a product does not have enough stock."""


def _cart_summary():
    user_oid = current_user_oid()
    cart = get_cart(g.db, user_oid)
    return hydrate_cart(g.db, cart, persist=True)


def _address_from_form(form):
    return {
        "name": form.name.data,
        "phone": re.sub(r"\D", "", form.phone.data or ""),
        "address": form.address.data,
        "city": form.city.data,
        "state": form.state.data,
        "postal_code": (form.postal_code.data or "").upper(),
    }


def _duplicate_field(exc):
    pattern = (getattr(exc, "details", None) or {}).get("keyPattern") or {}
    if "checkout_token" in pattern:
        return "checkout_token"
    if "order_number" in pattern:
        return "order_number"
    return ""


def _transactions_unsupported(exc):
    message = str(exc).lower()
    code = getattr(exc, "code", None)
    return code in {20, 263} or "transaction" in message


def _load_lines(db, user_oid, mongo_session):
    kwargs = {"session": mongo_session} if mongo_session is not None else {}
    cart = db.carts.find_one({"user_id": user_oid}, **kwargs)
    if not cart or not cart.get("items"):
        raise CheckoutError("Your cart is empty.")
    lines = []
    for item in cart["items"]:
        product = db.products.find_one({"_id": item.get("product_id")}, **kwargs)
        if not product:
            raise CheckoutError("A product in your cart is no longer available.")
        quantity = int(item.get("quantity") or 0)
        stock = int(product.get("stock") or 0)
        if quantity < 1 or quantity > stock:
            raise StockError(product.get("name") or "a product")
        unit = selling_price(product)
        subtotal = clean_number(float(unit) * quantity)
        lines.append(
            {
                "product_id": product["_id"],
                "name": product.get("name", ""),
                "image": product.get("image") or "",
                "unit_price": unit,
                "quantity": quantity,
                "subtotal": subtotal,
            }
        )
    total = clean_number(sum(float(line["subtotal"]) for line in lines))
    if total <= 0:
        raise CheckoutError("Your cart total must be greater than zero.")
    return lines, total


def _apply_order(db, order, lines, user_oid, mongo_session):
    kwargs = {"session": mongo_session} if mongo_session is not None else {}
    decremented = []
    inserted = False
    try:
        for line in lines:
            result = db.products.update_one(
                {"_id": line["product_id"], "stock": {"$gte": line["quantity"]}},
                {"$inc": {"stock": -line["quantity"], "popularity": line["quantity"]}},
                **kwargs,
            )
            if result.modified_count != 1:
                raise StockError(line["name"])
            decremented.append(line)
        db.orders.insert_one(order, **kwargs)
        inserted = True
        db.carts.update_one(
            {"user_id": user_oid},
            {"$set": {"items": [], "updated_at": datetime.now(timezone.utc)}},
            **kwargs,
        )
    except Exception:
        if mongo_session is None and not inserted:
            for line in decremented:
                db.products.update_one(
                    {"_id": line["product_id"]},
                    {"$inc": {"stock": line["quantity"], "popularity": -line["quantity"]}},
                )
        raise


def _place(db, user_oid, address, token):
    last_duplicate = None
    for _attempt in range(3):
        lines, total = _load_lines(db, user_oid, None)
        order = {
            "user_id": user_oid,
            "order_number": "SE" + datetime.now(timezone.utc).strftime("%y%m%d%H%M%S") + secrets.token_hex(2).upper(),
            "items": lines,
            "total_amount": total,
            "delivery_address": address,
            "payment_method": PAYMENT_METHOD,
            "order_date": datetime.now(timezone.utc),
            "status": "Confirmed",
            "checkout_token": token,
        }
        try:
            _commit(db, order, user_oid)
            return order
        except DuplicateKeyError as exc:
            last_duplicate = exc
            if _duplicate_field(exc) == "order_number":
                continue
            raise
    if last_duplicate:
        raise last_duplicate
    raise CheckoutError("We could not place your order. Please try again.")


def _commit(db, order, user_oid):
    client = get_client()
    try:
        with client.start_session() as mongo_session:
            with mongo_session.start_transaction():
                # Reload inside the transaction so stock and totals stay together.
                fresh_lines, total = _load_lines(db, user_oid, mongo_session)
                order["items"] = fresh_lines
                order["total_amount"] = total
                _apply_order(db, order, fresh_lines, user_oid, mongo_session)
    except (OperationFailure, ConfigurationError) as exc:
        if not _transactions_unsupported(exc):
            raise
        fresh_lines, total = _load_lines(db, user_oid, None)
        order["items"] = fresh_lines
        order["total_amount"] = total
        _apply_order(db, order, fresh_lines, user_oid, None)


@orders_bp.route("/checkout", methods=["GET"])
@login_required
def checkout():
    lines, total = _cart_summary()
    if not lines:
        flash("Your cart is empty.", "warning")
        return redirect(url_for("cart.view_cart"))
    form = CheckoutForm()
    user = session.get("user") or {}
    form.name.data = user.get("name", "")
    form.payment_method.data = PAYMENT_METHOD
    token = secrets.token_urlsafe(16)
    session["checkout_token"] = token
    return render_template(
        "checkout.html",
        form=form,
        lines=lines,
        total=total,
        checkout_token=token,
    )


@orders_bp.route("/place-order", methods=["POST"])
@orders_bp.route("/checkout", methods=["POST"])
@login_required
def place_order():
    token = session.get("checkout_token", "")
    posted_token = request.form.get("checkout_token", "")
    if not token or posted_token != token:
        flash("This checkout session is no longer valid. Review your cart and try again.", "warning")
        return redirect(url_for("orders.checkout"))

    form = CheckoutForm()
    lines, total = _cart_summary()
    if not lines:
        flash("Your cart is empty.", "warning")
        return redirect(url_for("cart.view_cart"))
    if not form.validate_on_submit() or form.payment_method.data != PAYMENT_METHOD:
        if form.payment_method.data != PAYMENT_METHOD:
            form.payment_method.errors.append("Cash on Delivery is the available option for this demonstration.")
        flash("Please correct the highlighted fields.", "warning")
        return render_template(
            "checkout.html",
            form=form,
            lines=lines,
            total=total,
            checkout_token=token,
        )

    user_oid = current_user_oid()
    address = _address_from_form(form)
    try:
        order = _place(g.db, user_oid, address, token)
    except StockError as exc:
        flash(f"Not enough stock for {exc}. Update your cart and try again.", "danger")
        return redirect(url_for("cart.view_cart"))
    except CheckoutError as exc:
        flash(str(exc), "danger")
        return redirect(url_for("cart.view_cart"))
    except DuplicateKeyError as exc:
        session.pop("checkout_token", None)
        if _duplicate_field(exc) == "checkout_token":
            existing = g.db.orders.find_one({"checkout_token": token, "user_id": user_oid})
            if existing:
                flash("This order was already placed.", "info")
                return redirect(url_for("orders.order_detail", order_id=existing["order_number"]))
        flash("We could not place your order. Please try again.", "danger")
        return redirect(url_for("orders.checkout"))

    session.pop("checkout_token", None)
    flash("Order placed successfully.", "success")
    return redirect(url_for("orders.order_detail", order_id=order["order_number"], placed=1))


@orders_bp.route("/my-orders")
@login_required
def my_orders():
    user_oid = current_user_oid()
    docs = g.db.orders.find({"user_id": user_oid}).sort("order_date", -1)
    orders = [order_view(doc) for doc in docs]
    return render_template("my_orders.html", orders=orders)


@orders_bp.route("/order/<order_id>")
@login_required
def order_detail(order_id):
    user_oid = current_user_oid()
    query = {"user_id": user_oid}
    if ObjectId.is_valid(order_id) and not order_id.startswith("SE"):
        query["_id"] = ObjectId(order_id)
    else:
        query["order_number"] = order_id
    doc = g.db.orders.find_one(query)
    if not doc:
        abort(404)
    return render_template(
        "order_success.html",
        order=order_view(doc),
        placed=request.args.get("placed") == "1",
    )
