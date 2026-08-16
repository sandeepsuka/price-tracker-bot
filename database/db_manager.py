import sqlite3
from datetime import datetime

DB_PATH = "data/prices.db"


# -----------------------------
# CONNECT (with row factory)
# -----------------------------
def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# -----------------------------
# CREATE TABLES
# -----------------------------
def create_tables():

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS price_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_url TEXT,
        product_name TEXT,
        price REAL,
        checked_at TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tracked_products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_url TEXT UNIQUE,
        product_name TEXT
    )
    """)

    # 🔥 PERFORMANCE INDEX (important for speed)
    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_price_url_time
    ON price_history(product_url, checked_at)
    """)

    conn.commit()
    conn.close()


# -----------------------------
# TRACK PRODUCTS
# -----------------------------
def add_product(product_url, product_name):

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT OR IGNORE INTO tracked_products (product_url, product_name)
    VALUES (?, ?)
    """, (product_url, product_name))

    conn.commit()
    conn.close()


def get_tracked_products():

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT product_url, product_name
    FROM tracked_products
    ORDER BY id DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    return [(row["product_url"], row["product_name"]) for row in rows]


# -----------------------------
# INSERT PRICE
# -----------------------------
def insert_price(product_url, product_name, price):

    if price is None:
        return  # 🔥 safety

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO price_history (product_url, product_name, price, checked_at)
    VALUES (?, ?, ?, ?)
    """, (
        product_url,
        product_name,
        float(price),
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()


# -----------------------------
# LAST PRICE
# -----------------------------
def get_last_price(product_url):

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT price
    FROM price_history
    WHERE product_url = ?
    ORDER BY datetime(checked_at) DESC
    LIMIT 1
    """, (product_url,))

    row = cursor.fetchone()
    conn.close()

    return float(row["price"]) if row else None


# -----------------------------
# PRICE HISTORY
# -----------------------------
def get_price_history(product_url):

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT price, checked_at
    FROM price_history
    WHERE product_url = ?
    ORDER BY datetime(checked_at)
    """, (product_url,))

    rows = cursor.fetchall()
    conn.close()

    return [(row["price"], row["checked_at"]) for row in rows]


# -----------------------------
# STATS (SAFE + FAST)
# -----------------------------
def get_stats(product_url):

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT MIN(price) as lowest,
           MAX(price) as highest,
           AVG(price) as average
    FROM price_history
    WHERE product_url = ?
    """, (product_url,))

    result = cursor.fetchone()

    if not result or result["lowest"] is None:
        conn.close()
        return {
            "current": 0,
            "lowest": 0,
            "highest": 0,
            "average": 0
        }

    lowest = result["lowest"]
    highest = result["highest"]
    average = result["average"]

    # 🔥 latest price
    cursor.execute("""
    SELECT price
    FROM price_history
    WHERE product_url = ?
    ORDER BY datetime(checked_at) DESC
    LIMIT 1
    """, (product_url,))

    row = cursor.fetchone()
    conn.close()

    current = row["price"] if row else 0

    return {
        "current": round(current, 2),
        "lowest": round(lowest, 2),
        "highest": round(highest, 2),
        "average": round(average, 2)
    }


# -----------------------------
# CHART DATA
# -----------------------------
def get_chart_data(product_url):

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT price, checked_at
    FROM price_history
    WHERE product_url = ?
    ORDER BY datetime(checked_at)
    """, (product_url,))

    rows = cursor.fetchall()
    conn.close()

    labels = [row["checked_at"] for row in rows]
    prices = [row["price"] for row in rows]

    return labels, prices
