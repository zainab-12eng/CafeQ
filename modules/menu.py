"""Module 2: Menu browsing and menu management."""
import base64
from io import BytesIO

from flask import Blueprint, flash, g, redirect, render_template, request

from PIL import Image

import db
from common import role

bp = Blueprint("menu", __name__)


@bp.route("/")
def home():
    if not g.user:
        return render_template("home.html")
    search, cat = request.args.get("q", ""), request.args.get("cat", "")
    items = [i for i in db.data.menu.find().sort("name")
             if search.lower() in i["name"].lower() and cat in ("", i["category"])]
    for item in items:
        stars = [line["rating"] for o in db.data.orders.find({"lines.item_id": item["id"]})
                 for line in o["lines"] if line["item_id"] == item["id"] and line["rating"]]
        item["stars"] = round(sum(stars) / len(stars), 1) if stars else None
    items.sort(key=lambda i: -i["special"])
    return render_template("menu.html", items=items, search=search, cat=cat,
                           cats=sorted(db.data.menu.distinct("category")))


def save_upload(file):
    try:
        image = Image.open(file.stream).convert("RGB")
    except OSError:
        flash("Photo not saved: use JPG, PNG or WEBP.")
        return ""
    image.thumbnail((600, 600))
    buffer = BytesIO()
    image.save(buffer, "JPEG", quality=80)
    return "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode()


@bp.route("/admin", methods=["GET", "POST"])
@role("admin")
def admin():
    if request.method == "POST":
        f = request.form
        if "old" in f:
            db.data.menu.update_many({"category": f["old"]},
                                     {"$set": {"category": f["new"].strip() or f["old"]}})
        elif "delete" in f:
            db.data.menu.delete_one({"_id": int(f["delete"])})
        else:
            upload = request.files.get("file")
            photo = upload and upload.filename and save_upload(upload)
            item = {
                "name": f["name"].strip(), "category": f["category"].strip(),
                "price": max(0, f.get("price", 0, type=float)),
                "stock": max(0, f.get("stock", 0, type=int)),
                "low_at": max(0, f.get("low_at", 5, type=int)),
                "photo": photo or f.get("photo", "").strip(),
                "discount": max(0, min(90, f.get("discount", 0, type=int))),
                "special": int("special" in f)}
            if f.get("id"):
                db.data.menu.update_one({"_id": int(f["id"])}, {"$set": item})
            else:
                db.add(db.data, "menu", {**item, "available": 1})
        flash("Menu saved.")
        return redirect("/admin")
    return render_template("admin.html", items=list(db.data.menu.find().sort("name")),
                           cats=sorted(db.data.menu.distinct("category")))
