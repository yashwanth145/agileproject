"""Homepage and the demonstration newsletter form."""

import re

from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from utils import product_view

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    featured_docs = (
        g.db.products.find({"rating": {"$gte": 4.6}}).sort([("rating", -1), ("name", 1)]).limit(4)
    )
    bestseller_docs = g.db.products.find().sort([("popularity", -1), ("name", 1)]).limit(4)
    offer_docs = (
        g.db.products.find({"discount": {"$gt": 0}}).sort([("discount", -1), ("name", 1)]).limit(4)
    )
    return render_template(
        "index.html",
        featured=[product_view(doc) for doc in featured_docs],
        bestsellers=[product_view(doc) for doc in bestseller_docs],
        offers=[product_view(doc) for doc in offer_docs],
    )


@main_bp.route("/newsletter", methods=["POST"])
def newsletter():
    email = (request.form.get("email") or "").strip().lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) or len(email) > 120:
        flash("Enter a valid email address to subscribe.", "warning")
    else:
        flash(
            "Thanks for subscribing. This demonstration form does not store email addresses.",
            "success",
        )
    return redirect(url_for("main.index") + "#newsletter")
