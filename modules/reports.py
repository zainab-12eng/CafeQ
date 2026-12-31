"""Module 6: Sales reports."""
from collections import Counter
from datetime import timedelta

from flask import Blueprint, render_template

import db
import services as sv
from common import role

bp = Blueprint("reports", __name__)


@bp.route("/reports")
@role("admin")
def reports():
    today = sv.now().date()
    week = (today - timedelta(days=6)).isoformat()
    orders = list(db.data.orders.find(
        {"day": {"$gte": week}, "status": {"$ne": "Cancelled"}}).sort("_id"))
    daily, best, hours = Counter(), Counter(), Counter()
    for o in orders:
        daily[o["day"]] += o["total"]
        hours[o["created"][11:13] + ":00"] += 1
        for line in o["lines"]:
            best[line["name"]] += line["qty"]

    def chart(pairs):
        return {"labels": [k for k, _ in pairs], "values": [v for _, v in pairs]}

    charts = {"Daily sales (Rs)": chart(sorted(daily.items())),
              "Best-selling items": chart(best.most_common(8)),
              "Peak hours (orders)": chart(sorted(hours.items()))}
    todays = [o["total"] for o in orders if o["day"] == today.isoformat()]
    summary = [(len(todays), sum(todays)), (len(orders), sum(o["total"] for o in orders))]
    feedback = [x for o in reversed(orders) for x in o["lines"] if x["rating"]][:15]
    return render_template("reports.html", charts=charts, summary=summary, feedback=feedback)
