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
    # If we reached here, try a JS-rendered fallback with Playwright (if available)
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        print("Price not found for:", url)
        print("Playwright not installed or failed to import — skipping JS-render fallback.")
        return None

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(user_agent=HEADERS.get("User-Agent"))
            page = context.new_page()
            try:
                page.goto(url, wait_until="networkidle", timeout=30000)
            except Exception:
                # fallback to load if networkidle times out
                try:
                    page.goto(url, wait_until="load", timeout=30000)
                except Exception as e:
                    print("Playwright navigation error:", e)
            html = page.content()
            browser.close()

        soup2 = BeautifulSoup(html, "html.parser")

        # Repeat extraction on rendered HTML
        for extractor in (
            _extract_from_jsonld,
            _extract_from_meta,
            _extract_from_attributes,
            _extract_from_common_selectors,
        ):
            try:
                v = extractor(soup2)
            except Exception:
                v = None
            if v is not None:
                return v

        text2 = soup2.get_text(" ", strip=True)
        v = _regex_fallback(text2)
        if v is not None:
            return v

        print("Price not found even after Playwright render for:", url)
        return None
    except Exception as e:
        print("Playwright fallback failed:", e)
        return None
