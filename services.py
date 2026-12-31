"""Business logic: prices, stock, tokens and order status."""
from datetime import datetime, timedelta, timezone

import db

PKT = timezone(timedelta(hours=5))
FLOW = {"Received": "Preparing", "Preparing": "Ready", "Ready": "Collected"}


def now():
    return datetime.now(PKT)


def final_price(item):
    return round(item["price"] * (100 - item["discount"]) / 100, 2)


def cart_lines(d, cart):
    result = []
    for item_id, qty in cart.items():
        item = d.menu.find_one({"_id": int(item_id)})
        if item:
            result.append((item, qty, final_price(item)))
    return result


def cart_total(lines):
    return round(sum(qty * price for _, qty, price in lines), 2)


def pickup_slots(start=None):
    start = start or now()
    base = start.replace(second=0, microsecond=0) + timedelta(minutes=15 - start.minute % 15)
    return [(base + timedelta(minutes=15 * i)).strftime("%I:%M %p") for i in range(8)]


def restock(d, lines):
    for line in lines:
        d.menu.update_one({"_id": line["item_id"]}, {"$inc": {"stock": line["qty"]}})


def place_order(d, user_id, cart, pickup):
    """Reserve stock item by item; undo if any item fails. Returns the token."""
    lines = cart_lines(d, cart)
    if not lines or len(lines) != len(cart):
        raise ValueError("Your cart is empty or an item was removed.")
    taken = []
    for n, (item, qty, price) in enumerate(lines, 1):
        ok = qty > 0 and d.menu.update_one(
            {"_id": item["id"], "available": 1, "stock": {"$gte": qty}},
            {"$inc": {"stock": -qty}}).modified_count
        if not ok:
            restock(d, taken)
            raise ValueError(f"Not enough stock for {item['name']}.")
        taken.append({"id": n, "item_id": item["id"], "name": item["name"], "price": price,
                      "qty": qty, "rating": None, "comment": ""})
    day = now().date().isoformat()
    token = db.next_id(d, f"token:{day}")
    db.add(d, "orders", {"user_id": user_id, "day": day, "token": token, "pickup": pickup,
                         "status": "Received", "total": cart_total(lines),
                         "created": now().isoformat(), "lines": taken})
    return token


def cancel_order(d, order_id, user_id):
    """Cancel only before preparation, and put the stock back."""
    order = d.orders.find_one_and_update(
        {"_id": order_id, "user_id": user_id, "status": "Received"},
        {"$set": {"status": "Cancelled"}})
    if order:
        restock(d, order["lines"])
    return bool(order)
