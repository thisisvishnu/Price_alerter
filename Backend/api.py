from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import json

from config import SUBSCRIPTIONS_FILE
from scrapper import fetch_price
from email_sender import send_email

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(__file__)
SUBS_PATH = os.path.join(BASE_DIR, SUBSCRIPTIONS_FILE)


def load_subs():
    if not os.path.exists(SUBS_PATH):
        return []
    with open(SUBS_PATH, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except Exception:
            return []


def save_subs(data):
    with open(SUBS_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


@app.route("/add-product", methods=["POST"])
def add_product():
    body = request.get_json()
    if not body:
        return jsonify({"success": False, "message": "Invalid JSON"}), 400

    email = body.get("email")
    product_url = body.get("product_url")
    target_price = body.get("target_price")

    if not email or not product_url or target_price is None:
        return jsonify({"success": False, "message": "Missing fields"}), 400

    subs = load_subs()
    subs.append({
        "email": email,
        "product_url": product_url,
        "target_price": int(target_price),
    })
    save_subs(subs)

    # Attempt immediate price check and notify if already at/below target
    try:
        current_price = fetch_price(product_url)
        if current_price is None:
            message = "Subscription saved. Could not fetch current price now."
        else:
            if current_price <= int(target_price):
                send_email(
                    subject="Price Drop Alert!",
                    body=f"Product price is currently ₹{current_price} which is at or below your target of ₹{target_price}\n\nLink: {product_url}",
                    to_email=email,
                )
                message = (
                    "Subscription saved. Current price is at/below target — notification sent to your email."
                )
            else:
                message = f"Subscription saved. Current price: ₹{current_price}."
    except Exception as e:
        message = f"Subscription saved. Error checking price: {e}"

    return jsonify({"success": True, "message": message}), 201


@app.route("/subscriptions", methods=["GET"])
def list_subs():
    return jsonify(load_subs())


if __name__ == "__main__":
    # run on port 8000 to match frontend expectations
    app.run(host="0.0.0.0", port=8000, debug=True)
