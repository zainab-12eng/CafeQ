"""CafeQ entry point: creates the app and connects the modules."""
import os
import secrets

from flask import Flask, abort, g, request, session

import db
import services as sv
from common import picture
from modules import auth, billing, inventory, menu, orders, reports

BASE = os.path.dirname(os.path.abspath(__file__))
KEY_PATH = os.path.join(BASE, "secret.key")
app = Flask(__name__, static_folder="public/static", static_url_path="/static")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
secret = os.environ.get("SECRET_KEY")
if not secret:
    if not os.path.exists(KEY_PATH):
        with open(KEY_PATH, "w") as f:
            f.write(secrets.token_hex(32))
    with open(KEY_PATH) as f:
        secret = f.read()
app.secret_key = secret
db.seed(db.data)
for module in (auth, menu, orders, billing, inventory, reports):
    app.register_blueprint(module.bp)


@app.before_request
def load_user():
    g.user = db.data.users.find_one({"_id": session.get("uid")})
    if request.method == "POST" and request.form.get("csrf") != session.get("csrf"):
        abort(400)


@app.context_processor
def helpers():
    session.setdefault("csrf", secrets.token_hex(16))
    return {"picture": picture, "price": sv.final_price,
            "cart_count": sum(session.get("cart", {}).values())}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
