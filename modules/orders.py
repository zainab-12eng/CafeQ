"""Module 3: Cart, orders and the counter queue."""
from flask import Blueprint, abort, flash, g, redirect, render_template, request, session

import db
import services as sv
from common import role

bp = Blueprint("orders", __name__)


@bp.route("/cart", methods=["GET", "POST"])
@role()
def cart():
    basket = session.get("cart", {})
    if request.method == "POST":
        f = request.form
        if "item" in f:
            qty = max(0, min(20, f.get("qty", 1, type=int)))
            if "add" in f:
                qty = min(20, qty + basket.get(f["item"], 0))
            basket[f["item"]] = qty
            session["cart"] = {k: v for k, v in basket.items() if v}
            flash("Cart updated.")
            return redirect("/" if "add" in f else "/cart")
        try:
            token = sv.place_order(db.data, g.user["id"], basket, f["pickup"])
        except ValueError as error:
            flash(str(error))
            return redirect("/cart")
        session.pop("cart", None)
        flash(f"Order placed. Your token is {token}.")
        return redirect("/orders")
    lines = sv.cart_lines(db.data, basket)
    return render_template("cart.html", lines=lines, total=sv.cart_total(lines),
                           slots=sv.pickup_slots())


@bp.route("/orders")
@role()
def mine():
    rows = list(db.data.orders.find({"user_id": g.user["id"]}).sort("_id", -1).limit(30))
    return render_template("orders.html", orders=[(o, o["lines"]) for o in rows],
                           live=any(o["status"] in sv.FLOW for o in rows))


@bp.post("/order/<int:oid>/<action>")
@role()
def action(oid, action):
    own = db.data.orders.find_one({"_id": oid, "user_id": g.user["id"]}) or abort(404)
    if action == "cancel":
        done = sv.cancel_order(db.data, oid, g.user["id"])
        flash("Order cancelled." if done else "Too late: preparation has started.")
    elif action == "reorder":
        session["cart"] = {str(x["item_id"]): x["qty"] for x in own["lines"]}
        return redirect("/cart")
    elif action == "rate" and own["status"] == "Collected":
        db.data.orders.update_one(
            {"_id": oid, "lines.id": int(request.form["line"])},
            {"$set": {"lines.$.rating": max(1, min(5, request.form.get("rating", 5, type=int))),
                      "lines.$.comment": request.form.get("comment", "")[:200]}})
        flash("Thanks for your feedback.")
    return redirect("/orders")


@bp.route("/staff", methods=["GET", "POST"])
@role("staff", "admin")
def staff():
    if request.method == "POST":
        old = request.form["from"]
        if old in sv.FLOW:
            db.data.orders.update_one({"_id": int(request.form["order"]), "status": old},
                                      {"$set": {"status": sv.FLOW[old]}})
        return redirect("/staff")
    token = request.args.get("token", type=int)
    find = ({"token": token, "day": sv.now().date().isoformat()} if token
            else {"status": {"$in": list(sv.FLOW)}})
    rows = list(db.data.orders.find(find).sort("_id"))
    for o in rows:
        user = db.data.users.find_one({"_id": o["user_id"]})
        o["customer"] = user["name"] if user else "Unknown"
    return render_template("staff.html", orders=[(o, o["lines"]) for o in rows], token=token,
                           flow=sv.FLOW, items=list(db.data.menu.find().sort("name")))
