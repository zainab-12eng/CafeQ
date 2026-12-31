"""Module 4: Billing."""
from flask import Blueprint, abort, render_template

import db
from common import role

bp = Blueprint("billing", __name__)


@bp.route("/bill/<int:oid>")
@role("staff", "admin")
def bill(oid):
    order = db.data.orders.find_one({"_id": oid}) or abort(404)
    return render_template("bill.html", o=order, lines=order["lines"])
