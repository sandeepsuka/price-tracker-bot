import smtplib
import os
from email.mime.text import MIMEText
from dotenv import load_dotenv

load_dotenv()

EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")
RECEIVER_EMAIL = os.getenv("RECEIVER_EMAIL")


def send_price_drop_email(product_name, old_price, new_price):

    subject = f"🔥 Price Drop Alert: {product_name}"

    body = f"""
Price dropped!

Product: {product_name}

Old Price: ₹{old_price}
New Price: ₹{new_price}

Check it now!
"""

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = EMAIL_USER
    msg["To"] = RECEIVER_EMAIL

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(EMAIL_USER, EMAIL_PASS)

        server.send_message(msg)
        server.quit()

        print("📧 Email sent successfully!")

    except Exception as e:
        print("❌ Email failed:", e)
