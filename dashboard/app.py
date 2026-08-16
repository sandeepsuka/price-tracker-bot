import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, render_template, jsonify, request

from database.db_manager import (
    get_tracked_products,
    get_stats,
    get_chart_data,
    add_product,
    insert_price
)

from scraper.price_scraper import get_product_price

# 🔥 SEARCH ENGINE
from scraper.search_scraper import compare_prices

# 🔥 AI ENGINE
from utils.ai_engine import predict_price, get_recommendation, get_trend

app = Flask(__name__)


# -----------------------------
# DASHBOARD PAGE
# -----------------------------
@app.route("/")
def index():

    products = get_tracked_products()

    default_product = products[0] if products else None

    stats = {
        "current": 0,
        "lowest": 0,
        "highest": 0,
        "average": 0
    }

    chart_labels = []
    chart_prices = []

    if default_product:
        url = default_product[0]
        stats = get_stats(url) or stats
        chart_labels, chart_prices = get_chart_data(url)

    return render_template(
        "index.html",
        products=products,
        stats=stats,
        chart_labels=chart_labels,
        chart_prices=chart_prices
    )


# -----------------------------
# API: PRODUCT DATA + AI
# -----------------------------
@app.route("/product/<path:url>")
def product(url):

    stats = get_stats(url) or {
        "current": 0,
        "lowest": 0,
        "highest": 0,
        "average": 0
    }

    chart_labels, chart_prices = get_chart_data(url)

    # 🔥 AI SAFE
    if len(chart_prices) >= 2:
        prediction = predict_price(chart_prices)
        recommendation = get_recommendation(chart_prices, prediction)
        trend = get_trend(chart_prices)
    else:
        prediction = None
        recommendation = "Not enough data"
        trend = "Stable"

    return jsonify({
        "dates": chart_labels,
        "prices": chart_prices,
        "current": stats["current"],
        "lowest": stats["lowest"],
        "highest": stats["highest"],
        "average": stats["average"],
        "prediction": prediction,
        "recommendation": recommendation,
        "trend": trend
    })


# -----------------------------
# API: SEARCH (FIXED + DEBUG)
# -----------------------------
@app.route("/search")
def search():

    query = request.args.get("q")

    print(f"\n🔍 SEARCH QUERY: {query}")

    if not query:
        return jsonify({
            "top3": [],
            "best": None
        })

    try:
        data = compare_prices(query)

        print("✅ SEARCH RESULT:", data)

        return jsonify({
            "top3": data.get("top3", []),
            "best": data.get("best", None)
        })

    except Exception as e:
        print("❌ SEARCH ERROR:", e)

        return jsonify({
            "top3": [],
            "best": None
        })


# -----------------------------
# API: ADD PRODUCT + SCRAPE
# -----------------------------
@app.route("/add_product", methods=["POST"])
def add_product_route():

    data = request.get_json()

    url = data.get("url")
    name = data.get("name")

    if not url or not name:
        return jsonify({
            "status": "error",
            "message": "Missing data"
        }), 400

    add_product(url, name)

    # 🔥 SCRAPE IMMEDIATELY
    product = get_product_price(url)

    if not product:
        return jsonify({
            "status": "error",
            "message": "Scraping failed"
        })

    price = product["price"]

    insert_price(url, name, price)

    return jsonify({
        "status": "success",
        "price": price
    })


# -----------------------------
# RUN
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)
