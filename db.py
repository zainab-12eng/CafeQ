"""Data layer: MongoDB connection, ids and sample data."""
import os

from pymongo import MongoClient, ReturnDocument
from werkzeug.security import generate_password_hash

URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
data = MongoClient(URI, serverSelectionTimeoutMS=10000)["cafeq"]

MENU = [("Chicken Biryani", "Meals", 250), ("Samosa", "Snacks", 40),
        ("Chicken Samosa", "Snacks", 60), ("Macaroni Samosa", "Snacks", 50),
        ("Zinger Burger", "Fast Food", 320), ("French Fries", "Fast Food", 150),
        ("Chicken Shawarma", "Fast Food", 220), ("Sandwich", "Fast Food", 180),
        ("Chai", "Drinks", 60), ("Coffee", "Drinks", 150), ("Cold Drink", "Drinks", 80)]


def next_id(d, key):
    return d.counters.find_one_and_update(
        {"_id": key}, {"$inc": {"n": 1}}, upsert=True,
        return_document=ReturnDocument.AFTER)["n"]


def add(d, collection, doc):
    doc["id"] = doc["_id"] = next_id(d, collection)
    d[collection].insert_one(doc)
    return doc["id"]


def new_item(name, category, price, stock=30):
    return {"name": name, "category": category, "price": price, "stock": stock, "low_at": 5,
            "photo": "", "available": 1, "discount": 0, "special": 0}


def seed(d):
    if not d.users.count_documents({}):
        for name, role in (("Admin", "admin"), ("Cashier", "staff")):
            password = os.environ.get(f"{role.upper()}_PASSWORD", f"{role}123")
            add(d, "users", {"name": name, "email": f"{role}@cafeq.local", "role": role,
                             "password": generate_password_hash(password)})
    if not d.menu.count_documents({}):
        for row in MENU:
            add(d, "menu", new_item(*row))
