import requests
from urllib.parse import urlparse
import time

# Clickjacking protection (X-Frame-Options or CSP headers)
def check_clickjacking_protection(headers):
    return "X-Frame-Options" in headers or "Content-Security-Policy" in headers

# Open redirect detection via query string
def detect_open_redirect(url):
    parsed = urlparse(url)
    return any(key in parsed.query.lower() for key in ["redirect=", "url="])

# CSRF token detection in forms
def detect_csrf(form):
    inputs = form.find_all("input")
    csrf_tokens = [i for i in inputs if 'csrf' in (i.get("name") or "").lower()]
    return len(csrf_tokens) > 0

# Command injection payload testing
def detect_command_injection(url):
    payloads = [
        "'; ls", '$(ls)', 'echo $(ls)', '| ls', '"`ls`"',
        '&& ls', '| cat /etc/passwd', '; cat /etc/passwd'
    ]
    
    for payload in payloads:
        test_url = url + payload
        try:
            response = requests.get(test_url, timeout=5)
            if response.status_code == 200 and ("root" in response.text or "bash" in response.text):
                return True
        except requests.exceptions.RequestException:
            continue
    return False

# Rate limiting bypass detection by simulating repeated requests
def detect_rate_limit_bypass(url, repeat=5, delay=0.2):
    suspicious = 0
    try:
        for _ in range(repeat):
            resp = requests.get(url, timeout=3)
            if resp.status_code == 200:
                suspicious += 1
            time.sleep(delay)  # Simulate attacker waiting slightly
        return suspicious == repeat
    except Exception:
        return False

# Main page scan
def scan_page_security(url, form=None):
    try:
        response = requests.get(url, timeout=5)
        headers = response.headers

        clickjack_safe = check_clickjacking_protection(headers)
        redirect_risk = detect_open_redirect(url)
        csrf_safe = detect_csrf(form) if form else False
        command_injection_risk = detect_command_injection(url)
        rate_limit_bypass = detect_rate_limit_bypass(url)

        return {
            "clickjacking_protected": clickjack_safe,
            "csrf_token_present": csrf_safe,
            "open_redirect_risk": redirect_risk,
            "command_injection_risk": command_injection_risk,
            "rate_limiting_missing": rate_limit_bypass
        }

    except Exception as e:
        return {
            "clickjacking_protected": False,
            "csrf_token_present": False,
            "open_redirect_risk": False,
            "command_injection_risk": False,
            "rate_limiting_missing": False,
            "error": str(e)
        }
