import schedule
import time
import json
import os

from scrapper import fetch_price
from email_sender import send_email
from config import SUBSCRIPTIONS_FILE, CHECK_INTERVAL_HOURS

BASE_DIR = os.path.dirname(__file__)


def load_subscriptions():
    path = os.path.join(BASE_DIR, SUBSCRIPTIONS_FILE)
    if not os.path.exists(path):
        return []

    with open(path, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
            return data
        except Exception:
            return []


def check_price_for_subscription(sub):
    email = sub.get("email")
    product_url = sub.get("product_url")
    target = sub.get("target_price")

    print(f"Checking {product_url} for {email} (target ₹{target})...")
    price = fetch_price(product_url)

    if price is None:
        print(f"Failed to fetch price for {product_url}")
        return

    print(f"Current Price: ₹{price}")

    if price <= target:
        send_email(
            subject="Price Drop Alert!",
            body=f"Product price dropped to ₹{price}\n\nLink: {product_url}",
            to_email=email,
        )
        print("Alert sent!")
    else:
        print("No drop yet.")


def check_all():
    subs = load_subscriptions()
    if not subs:
        print("No subscriptions found.")
        return

    for s in subs:
        try:
            check_price_for_subscription(s)
        except Exception as e:
            print("Error checking subscription:", e)


def run_agent():
    print(f"Agent started. Checking every {CHECK_INTERVAL_HOURS} hour(s).")

    check_all()  # first run immediately
    schedule.every(CHECK_INTERVAL_HOURS).hours.do(check_all)

    while True:
        schedule.run_pending()
        time.sleep(1)


if __name__ == "__main__":
    run_agent()
