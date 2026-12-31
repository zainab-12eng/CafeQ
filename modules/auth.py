"""Module 1: Authentication and user management."""
from flask import Blueprint, flash, g, redirect, render_template, request, session
from werkzeug.security import check_password_hash, generate_password_hash

import db
from common import role

bp = Blueprint("auth", __name__)


@bp.route("/signup")
def signup():
    return render_template("login.html", signup=True)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")
    f = request.form
    email = f["email"].strip().lower()
    user = db.data.users.find_one({"email": email})
    if f["action"] == "register":
        if user or len(f["password"]) < 6 or not f["name"].strip():
            flash("Use your name, a new email and a password of 6+ characters.")
            return redirect("/signup")
        uid = db.add(db.data, "users", {
            "name": f["name"].strip(), "email": email, "role": "customer",
            "password": generate_password_hash(f["password"])})
    elif user and check_password_hash(user["password"], f["password"]):
        uid = user["id"]
    else:
        flash("Wrong email or password.")
        return redirect("/login")
    session.clear()
    session["uid"] = uid
    return redirect("/")


@bp.post("/logout")
def logout():
    session.clear()
    return redirect("/")


@bp.route("/users", methods=["GET", "POST"])
@role("admin")
def users():
    if request.method == "POST":
        f = request.form
        uid = int(f["id"])
        change = {}
        if uid != g.user["id"] and f["role"] in ("customer", "staff", "admin"):
            change["role"] = f["role"]
        if len(f["password"]) >= 6:
            change["password"] = generate_password_hash(f["password"])
        if change:
            db.data.users.update_one({"_id": uid}, {"$set": change})
        flash("User saved.")
        return redirect("/users")
    return render_template("users.html", users=list(db.data.users.find().sort("_id")))
