from scraper.price_scraper import get_product_price
from database.db_manager import (
    create_tables,
    insert_price,
    get_last_price,
    get_stats,
    get_price_history
)


def main():

    # Ensure tables exist
    create_tables()

    url = input("Enter product URL: ")

    product = get_product_price(url)

    if not product:
        print("❌ Scraping failed")
        return

    name = product["name"]
    price = product["price"]

    print("\n🛒 Product:", name)
    print("💰 Current Price: ₹", price)

    last_price = get_last_price(url)

    if last_price:
        if price < last_price:
            drop = last_price - price
            print(f"📉 Price dropped by ₹{drop}")
        elif price > last_price:
            increase = price - last_price
            print(f"📈 Price increased by ₹{increase}")

    # Save price
    insert_price(url, name, price)

    # Get updated stats
    stats = get_stats(url)

    print("\n📊 Stats")
    print("Current Price:", stats["current"])
    print("Lowest Price:", stats["lowest"])
    print("Highest Price:", stats["highest"])
    print("Average Price:", stats["average"])

    # Price history
    history = get_price_history(url)

    print("\n📜 Price History:")

    for row in history:
        price, time = row
        print(f"{time} → ₹{price}")


if __name__ == "__main__":
    main()
