"""Shopping cart routes. Prices and stock are checked on the server."""

from bson import ObjectId
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from utils import (
    current_user_oid,
    get_cart,
    hydrate_cart,
    login_required,
    parse_quantity,
    save_cart,
)

cart_bp = Blueprint("cart", __name__)


def _items_from_cart(cart):
    items = []
    for item in cart.get("items", []):
        product_id = item.get("product_id")
        quantity = int(item.get("quantity") or 0)
        if product_id is not None and quantity > 0:
            items.append({"product_id": product_id, "quantity": quantity})
    return items


@cart_bp.route("/cart")
@login_required
def view_cart():
    user_oid = current_user_oid()
    cart = get_cart(g.db, user_oid)
    lines, total = hydrate_cart(g.db, cart, persist=True)
    return render_template("cart.html", lines=lines, total=total)


@cart_bp.route("/add-to-cart/<product_id>", methods=["POST"])
@login_required
def add_to_cart(product_id):
    if not ObjectId.is_valid(product_id):
        abort(404)
    product = g.db.products.find_one({"_id": ObjectId(product_id)})
    if not product:
        abort(404)
    stock = int(product.get("stock") or 0)
    detail_url = url_for("catalog.product_detail", product_id=product_id)
    if stock < 1:
        flash("This product is out of stock.", "warning")
        return redirect(detail_url)
    requested = parse_quantity(request.form.get("quantity"))
    if requested is None or requested < 1:
        flash("Enter a valid quantity.", "warning")
        return redirect(detail_url)

    user_oid = current_user_oid()
    cart = get_cart(g.db, user_oid)
    items = _items_from_cart(cart)
    found = False
    for item in items:
        if item["product_id"] != product["_id"]:
            continue
        found = True
        combined = item["quantity"] + requested
        if combined > stock:
            if item["quantity"] >= stock:
                flash("You already have the maximum available quantity in your cart.", "warning")
            else:
                flash(f"Only {stock} are available. Your cart was adjusted to the available stock.", "warning")
            item["quantity"] = stock
        else:
            item["quantity"] = combined
            flash("Added to cart.", "success")
        break
    if not found:
        quantity = requested
        if quantity > stock:
            quantity = stock
            flash(f"Only {stock} are available. Added {stock} to your cart.", "warning")
        else:
            flash("Added to cart.", "success")
        items.append({"product_id": product["_id"], "quantity": quantity})
    save_cart(g.db, user_oid, items)
    return redirect(url_for("cart.view_cart"))


@cart_bp.route("/update-cart", methods=["POST"])
@login_required
def update_cart():
    product_id = request.form.get("product_id", "")
    if not ObjectId.is_valid(product_id):
        abort(404)
    product = g.db.products.find_one({"_id": ObjectId(product_id)})
    user_oid = current_user_oid()
    cart = get_cart(g.db, user_oid)
    items = _items_from_cart(cart)
    if not product:
        items = [item for item in items if str(item["product_id"]) != product_id]
        save_cart(g.db, user_oid, items)
        flash("That product is no longer available.", "warning")
        return redirect(url_for("cart.view_cart"))

    current = parse_quantity(request.form.get("quantity"))
    if current is None:
        flash("Enter a valid quantity.", "warning")
        return redirect(url_for("cart.view_cart"))
    action = request.form.get("action") or "set"
    if action == "increase":
        quantity = current + 1
    elif action == "decrease":
        quantity = current - 1
    else:
        quantity = current

    stock = int(product.get("stock") or 0)
    updated = False
    kept = []
    for item in items:
        if item["product_id"] != product["_id"]:
            kept.append(item)
            continue
        updated = True
        if quantity < 1:
            flash("Item removed from cart.", "success")
            continue
        if quantity > stock:
            quantity = stock
            flash(f"Only {stock} available for {product['name']}.", "warning")
        else:
            flash("Cart updated.", "success")
        if quantity > 0:
            kept.append({"product_id": product["_id"], "quantity": quantity})
    if not updated:
        flash("That item is not in your cart.", "warning")
    save_cart(g.db, user_oid, kept)
    return redirect(url_for("cart.view_cart"))


@cart_bp.route("/remove-from-cart/<product_id>", methods=["POST"])
@login_required
def remove_from_cart(product_id):
    if not ObjectId.is_valid(product_id):
        abort(404)
    user_oid = current_user_oid()
    cart = get_cart(g.db, user_oid)
    target = ObjectId(product_id)
    items = [item for item in _items_from_cart(cart) if item["product_id"] != target]
    save_cart(g.db, user_oid, items)
    flash("Item removed from cart.", "success")
    return redirect(url_for("cart.view_cart"))
