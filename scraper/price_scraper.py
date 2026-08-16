import time
import re

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager


# -----------------------------
# DRIVER (CREATE ONCE)
# -----------------------------
def create_driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--start-maximized")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")

    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=options)


driver = create_driver()   # 🔥 only once


# -----------------------------
# CLEAN PRICE (SAFE)
# -----------------------------
def clean_price(text):

    match = re.search(r"\d[\d,]*", text)

    if not match:
        return None

    return float(match.group().replace(",", ""))


# -----------------------------
# AMAZON
# -----------------------------
def get_amazon_price(url):

    try:
        driver.get(url)
        time.sleep(4)

        # TITLE
        try:
            name = driver.find_element(By.ID, "productTitle").text
        except:
            name = "Amazon Product"

        # PRICE (STRICT)
        price = None

        try:
            price = driver.find_element(
                By.CSS_SELECTOR,
                "span.a-price span.a-offscreen"
            ).text
        except:
            pass

        # fallback: only valid ₹ numbers
        if not price:
            elements = driver.find_elements(By.XPATH, "//*[contains(text(),'₹')]")

            for el in elements:
                text = el.text.strip()

                # ✅ filter junk
                if "₹" in text and re.search(r"\d{3,}", text):
                    price = text
                    break

        if not price:
            print("❌ Amazon price not found")
            return None

        price = clean_price(price)

        if not price:
            print("❌ Invalid Amazon price")
            return None

        return {
            "name": name,
            "price": price
        }

    except Exception as e:
        print("❌ Amazon Selenium error:", e)
        return None


# -----------------------------
# FLIPKART
# -----------------------------
def get_flipkart_price(url):

    try:
        driver.get(url)
        time.sleep(4)

        # TITLE
        try:
            name = driver.find_element(By.CLASS_NAME, "B_NuCI").text
        except:
            name = "Flipkart Product"

        price = None

        for cls in ["_30jeq3", "_16Jk6d"]:
            try:
                price = driver.find_element(By.CLASS_NAME, cls).text
                if price:
                    break
            except:
                continue

        # fallback
        if not price:
            elements = driver.find_elements(By.XPATH, "//*[contains(text(),'₹')]")

            for el in elements:
                text = el.text.strip()

                if "₹" in text and re.search(r"\d{3,}", text):
                    price = text
                    break

        if not price:
            print("❌ Flipkart price not found")
            return None

        price = clean_price(price)

        if not price:
            print("❌ Invalid Flipkart price")
            return None

        return {
            "name": name,
            "price": price
        }

    except Exception as e:
        print("❌ Flipkart Selenium error:", e)
        return None


# -----------------------------
# MAIN
# -----------------------------
def get_product_price(url):

    if "amazon" in url or "amzn" in url:
        return get_amazon_price(url)

    elif "flipkart" in url:
        return get_flipkart_price(url)

    else:
        print("❌ Unsupported site")
        return None
