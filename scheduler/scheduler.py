import sys
import os

# FIX: allow imports from project root
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import schedule
import time

from scraper.price_scraper import get_product_price
from database.db_manager import (
    get_tracked_products,
    insert_price,
    get_last_price
)

# ✅ EMAIL
from utils.email_sender import send_price_drop_email


# -----------------------------
# MAIN JOB
# -----------------------------
def check_prices():

    print("\n🔄 Running price tracker...")

    products = get_tracked_products()

    for url, name in products:

        product = get_product_price(url)

        if not product:
            print(f"❌ Failed to fetch: {name}")
            continue

        price = product["price"]

        last_price = get_last_price(url)

        # -----------------------------
        # PRICE CHANGE DETECTION
        # -----------------------------
        if last_price:

            change_percent = abs(price - last_price) / last_price

            # 🔥 IGNORE FAKE SPIKES (>50% change)
            if change_percent > 0.5:
                print(f"⚠️ Ignored abnormal price for {name}")
                continue

            # 📉 PRICE DROP
            if price < last_price:

                drop = last_price - price

                print(f"\n📉 PRICE DROP ALERT!")
                print(f"{name}")
                print(f"Old Price: ₹{last_price}")
                print(f"New Price: ₹{price}")
                print(f"Drop: ₹{drop}")

                # ✅ EMAIL ALERT
                send_price_drop_email(name, last_price, price)

            # 📈 PRICE INCREASE
            elif price > last_price:

                increase = price - last_price

                print(f"\n📈 Price Increased:")
                print(f"{name}")
                print(f"+₹{increase}")

        # -----------------------------
        # SAVE PRICE
        # -----------------------------
        insert_price(url, name, price)

        print(f"✔ Updated: {name} → ₹{price}")


# -----------------------------
# START SCHEDULER
# -----------------------------
def start_scheduler():

    # 🔥 DEMO MODE (for viva)
    schedule.every(1).minutes.do(check_prices)

    # ✅ PRODUCTION MODE (use later)
    # schedule.every(1).hours.do(check_prices)

    print("🚀 Price tracker scheduler started...")

    # Run immediately once
    check_prices()

    while True:
        schedule.run_pending()
        time.sleep(10)


# -----------------------------
# RUN
# -----------------------------
if __name__ == "__main__":
    start_scheduler()
