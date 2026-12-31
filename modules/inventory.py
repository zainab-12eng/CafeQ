"""Module 5: Inventory (item availability)."""
from flask import Blueprint, redirect, request

import db
from common import role

bp = Blueprint("inventory", __name__)


@bp.post("/toggle")
@role("staff", "admin")
def toggle():
    item = db.data.menu.find_one({"_id": int(request.form["item"])})
    if item:
        db.data.menu.update_one({"_id": item["_id"]},
                                {"$set": {"available": 1 - item["available"]}})
    return redirect("/staff")
