"""Product listing, search, filters, and product details."""

import re

from bson import ObjectId
from flask import Blueprint, abort, g, render_template, request

from config import CATEGORIES, PRODUCTS_PER_PAGE
from utils import product_view

catalog_bp = Blueprint("catalog", __name__)

SORTS = {
    "newest": [("created_at", -1), ("_id", 1)],
    "popularity": [("popularity", -1), ("_id", 1)],
    "price_asc": [("selling_price", 1), ("_id", 1)],
    "price_desc": [("selling_price", -1), ("_id", 1)],
}


def _optional_price(value):
    if value is None or str(value).strip() == "":
        return None
    try:
        number = float(value)
    except ValueError:
        return None
    if number < 0:
        return None
    return number


def catalog_context():
    category = (request.args.get("category") or "").strip()
    if category not in CATEGORIES:
        category = ""
    keyword = (request.args.get("q") or "").strip()[:80]
    min_price = _optional_price(request.args.get("min_price"))
    max_price = _optional_price(request.args.get("max_price"))
    sort_key = request.args.get("sort") or "newest"
    if sort_key not in SORTS:
        sort_key = "newest"
    try:
        page = int(request.args.get("page") or 1)
    except ValueError:
        page = 1
    page = max(page, 1)

    query = {}
    if category:
        query["category"] = category
    if keyword:
        pattern = re.escape(keyword)
        query["$or"] = [
            {"name": {"$regex": pattern, "$options": "i"}},
            {"description": {"$regex": pattern, "$options": "i"}},
            {"category": {"$regex": pattern, "$options": "i"}},
        ]
    price_query = {}
    if min_price is not None:
        price_query["$gte"] = min_price
    if max_price is not None:
        price_query["$lte"] = max_price
    if price_query:
        query["selling_price"] = price_query

    total = g.db.products.count_documents(query)
    pages = max((total + PRODUCTS_PER_PAGE - 1) // PRODUCTS_PER_PAGE, 1)
    if page > pages:
        page = pages
    docs = (
        g.db.products.find(query)
        .sort(SORTS[sort_key])
        .skip((page - 1) * PRODUCTS_PER_PAGE)
        .limit(PRODUCTS_PER_PAGE)
    )

    def display_price(number):
        if number is None:
            return ""
        if float(number).is_integer():
            return str(int(number))
        return str(number)

    return {
        "products": [product_view(doc) for doc in docs],
        "category": category,
        "q": keyword,
        "min_price": display_price(min_price),
        "max_price": display_price(max_price),
        "sort": sort_key,
        "page": page,
        "pages": pages,
        "total": total,
    }


@catalog_bp.route("/products")
def products():
    return render_template("products.html", **catalog_context())


@catalog_bp.route("/search")
def search():
    return render_template("products.html", **catalog_context())


@catalog_bp.route("/product/<product_id>")
def product_detail(product_id):
    if not ObjectId.is_valid(product_id):
        abort(404)
    doc = g.db.products.find_one({"_id": ObjectId(product_id)})
    if not doc:
        abort(404)
    product = product_view(doc)
    related_docs = (
        g.db.products.find({"category": product["category"], "_id": {"$ne": doc["_id"]}})
        .sort([("popularity", -1)])
        .limit(4)
    )
    related = [product_view(item) for item in related_docs]
    return render_template("product_details.html", product=product, related=related)
