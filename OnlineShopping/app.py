"""ShopEase Flask application."""

import os

from flask import Flask, flash, g, redirect, render_template, request, session, url_for
from flask_wtf.csrf import CSRFError, CSRFProtect
from pymongo.errors import PyMongoError

from config import CATEGORIES, CATEGORY_META, Config
from db import DatabaseError, get_db
from utils import cart_count_for, current_user_oid, format_currency, safe_next

csrf = CSRFProtect()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.url_map.strict_slashes = False
    csrf.init_app(app)

    @app.before_request
    def open_db():
        if request.endpoint in {None, "static"}:
            return None
        try:
            g.db = get_db()
        except DatabaseError as exc:
            return render_template("db_error.html", message=str(exc)), 503
        return None

    @app.context_processor
    def inject_globals():
        count = 0
        if hasattr(g, "db"):
            try:
                count = cart_count_for(g.db, current_user_oid())
            except PyMongoError:
                count = 0
        return {
            "current_user": session.get("user"),
            "cart_count": count,
            "categories": CATEGORIES,
            "category_meta": CATEGORY_META,
        }

    @app.template_filter("inr")
    def inr(value):
        return format_currency(value)

    @app.after_request
    def secure_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "img-src 'self' https: data:; "
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; "
            "font-src 'self' https://cdn.jsdelivr.net https://fonts.gstatic.com data:; "
            "script-src 'self' https://cdn.jsdelivr.net; "
            "connect-src 'self'; "
            "frame-ancestors 'none'; "
            "base-uri 'self'; "
            "form-action 'self'"
        )
        if request.endpoint != "static":
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(_error):
        return render_template("500.html"), 500

    @app.errorhandler(CSRFError)
    def csrf_error(_error):
        flash("Your form session expired. Please try again.", "warning")
        target = safe_next(request.referrer) or url_for("main.index")
        return redirect(target)

    from routes.auth import auth_bp
    from routes.cart import cart_bp
    from routes.catalog import catalog_bp
    from routes.main import main_bp
    from routes.orders import orders_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(catalog_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(orders_bp)
    return app


app = create_app()


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "0") == "1"
    app.run(host="127.0.0.1", port=port, debug=debug)
