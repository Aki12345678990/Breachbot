import requests
import random
import time
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# Common rate-limiting header sets to rotate (simulate IP spoofing)
HEADER_SETS = [
    {"X-Forwarded-For": f"192.168.1.{i}"} for i in range(10, 110)
] + [
    {"X-Real-IP": f"10.0.0.{i}"} for i in range(10, 110)
] + [
    {"Client-IP": f"172.16.0.{i}"} for i in range(10, 110)
]

# Detect simple CAPTCHA presence (image or iframe with 'captcha' in src or name)
def detect_captcha(response_text):
    soup = BeautifulSoup(response_text, "html.parser")
    for tag in soup.find_all(["img", "iframe", "script", "div", "input"]):
        attrs = [str(v).lower() for k, v in tag.attrs.items()]
        if any("captcha" in val for val in attrs):
            return True
    return False

# Simulates rate-limiting bypass by making multiple requests with rotated headers
def detect_login_bypass(url, max_attempts=5):
    bypassable = False
    captcha_present = False

    try:
        for i in range(max_attempts):
            headers = random.choice(HEADER_SETS)
            response = requests.get(url, headers=headers, timeout=5)

            if detect_captcha(response.text):
                captcha_present = True

            # Check if the page lets you through or not (basic heuristic)
            if response.status_code == 200 and "login" not in response.url.lower():
                bypassable = True
                break  # Stop once bypass is successful

            time.sleep(1)  # Simulate human pause

    except Exception:
        pass

    return {
        "bypassable": bypassable,
        "attempts": max_attempts,
        "captcha": captcha_present
    }
