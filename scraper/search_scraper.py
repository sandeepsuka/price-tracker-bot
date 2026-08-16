import os
import requests
from bs4 import BeautifulSoup
from difflib import SequenceMatcher
from serpapi import GoogleSearch
from dotenv import load_dotenv

load_dotenv()

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept-Language": "en-IN,en;q=0.9"
}

SERPAPI_KEY = os.getenv("SERPAPI_KEY")


# -----------------------------
# CLEAN PRICE
# -----------------------------
def clean_price(text):
    try:
        return float(
            text.replace("₹", "")
                .replace(",", "")
                .strip()
        )
    except:
        return None


# -----------------------------
# FILTER BAD RESULTS
# -----------------------------
def is_valid_product(name):
    bad_words = ["sell", "used", "refurbished", "exchange"]

    name = name.lower()
    return not any(word in name for word in bad_words)


# -----------------------------
# SERPAPI (MAIN)
# -----------------------------
def search_serpapi(query):

    results = []

    try:
        params = {
            "engine": "google_shopping",
            "q": query,
            "hl": "en",
            "gl": "in",
            "api_key": SERPAPI_KEY
        }

        search = GoogleSearch(params)
        data = search.get_dict()

        items = data.get("shopping_results", [])

        for item in items[:10]:

            name = item.get("title", "")
            price = clean_price(item.get("price", ""))

            if not name or not price:
                continue

            if not is_valid_product(name):
                continue

            results.append({
                "site": item.get("source", "Store"),
                "name": name,
                "price": price,
                "link": item.get("link"),
                "image": item.get("thumbnail")
            })

        return results

    except Exception as e:
        print("❌ SerpAPI error:", e)
        return []


# -----------------------------
# AI BEST VALUE
# -----------------------------
def get_best_value(products):

    if not products:
        return None

    for p in products:
        score = 0
        name = p["name"].lower()

        if "128" in name: score += 2
        if "256" in name: score += 3
        if "5g" in name: score += 2
        if "pro" in name: score += 2

        if "sell" in name: score -= 10

        score += max(0, 50000 - p["price"]) / 5000
        p["score"] = score

    return sorted(products, key=lambda x: x["score"], reverse=True)[0]


# -----------------------------
# MAIN FUNCTION
# -----------------------------
def compare_prices(query):

    print(f"\n🔍 Searching: {query}")

    results = search_serpapi(query)

    if not results:
        return {"top3": [], "best": None}

    results.sort(key=lambda x: x["price"])

    best = get_best_value(results)

    return {
        "top3": results[:3],
        "best": best
    }
