"""Registration, login, logout, and session handling."""

from datetime import datetime, timezone

from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for
from pymongo.errors import DuplicateKeyError
from werkzeug.security import check_password_hash, generate_password_hash

from forms import LoginForm, RegisterForm
from utils import DUMMY_PASSWORD_HASH, safe_next

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user"):
        return redirect(url_for("main.index"))
    form = RegisterForm()
    if form.validate_on_submit():
        user = {
            "name": form.name.data,
            "email": form.email.data,
            "password_hash": generate_password_hash(form.password.data),
            "created_at": datetime.now(timezone.utc),
        }
        try:
            g.db.users.insert_one(user)
        except DuplicateKeyError:
            form.email.errors.append("An account with this email already exists.")
            flash("An account with this email already exists.", "danger")
        else:
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("auth.login"))
    elif request.method == "POST":
        flash("Please correct the highlighted fields.", "warning")
    return render_template("register.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user"):
        return redirect(url_for("main.index"))
    form = LoginForm()
    next_url = safe_next(request.args.get("next")) or safe_next(request.form.get("next"))
    if form.validate_on_submit():
        user = g.db.users.find_one({"email": form.email.data})
        password_hash = user["password_hash"] if user else DUMMY_PASSWORD_HASH
        valid = check_password_hash(password_hash, form.password.data)
        if not user or not valid:
            flash("Invalid email or password.", "danger")
        else:
            remember = bool(form.remember.data)
            session.clear()
            session["user"] = {
                "id": str(user["_id"]),
                "name": user["name"],
                "email": user["email"],
            }
            session.permanent = remember
            first_name = user["name"].split()[0]
            flash(f"Welcome back, {first_name}.", "success")
            return redirect(next_url or url_for("main.index"))
    elif request.method == "POST":
        flash("Please correct the highlighted fields.", "warning")
    return render_template("login.html", form=form, next_url=next_url or "")


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.index"))
