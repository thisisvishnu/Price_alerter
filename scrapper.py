import requests
from bs4 import BeautifulSoup
import re

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}

def fetch_price(url):
    try:
        page = requests.get(url, headers=HEADERS, timeout=10)
    except Exception as e:
        print("Error fetching page:", e)
        return None

    soup = BeautifulSoup(page.text, "html.parser")
    text = soup.get_text(" ", strip=True)

    prices = re.findall(r"₹\s*[\d,]+", text)
    if not prices:
        print("Price not found.")
        return None

    clean = int(re.sub(r"[^\d]", "", prices[0]))
    return clean
