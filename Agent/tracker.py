import schedule
import time

from scrapper import fetch_price
from email_sender import send_email
from config import PRODUCT_URL, TARGET_PRICE, CHECK_INTERVAL_HOURS

def check_price():
    print("Checking price...")
    price = fetch_price(PRODUCT_URL)

    if price is None:
        send_email(
            subject="Price Drop Alert!",
            body=f"The website you want to monitor has blocked permissions to read price try anyother websites\n\nLink: {PRODUCT_URL}"
        )
        print("Failed to get price.")
        return

    print(f"Current Price: ₹{price}")

    if price <= TARGET_PRICE:
        send_email(
            subject="Price Drop Alert!",
            body=f"Product price dropped to ₹{price}\n\nLink: {PRODUCT_URL}"
        )
        print("Alert sent!")
    else:
        print("No drop yet.")

def run_agent():
    print(f"Agent started. Checking every {CHECK_INTERVAL_HOURS} hour(s).")

    check_price()  # first run immediately
    schedule.every(CHECK_INTERVAL_HOURS).hours.do(check_price)

    while True:
        schedule.run_pending()
        time.sleep(1)

if __name__ == "__main__":
    run_agent()
