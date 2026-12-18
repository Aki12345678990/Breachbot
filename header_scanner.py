from urllib.parse import urlparse
import requests

# Function to validate if the URL is correct
def is_valid_url(url):
    parsed_url = urlparse(url)
    return bool(parsed_url.scheme) and bool(parsed_url.netloc)

def scan_security_headers(url):
    # Validate the URL format before sending the request
    if not is_valid_url(url):
        return {
            "error": "Invalid URL format",
            "headers_found": {},
            "headers_missing": []
        }

    try:
        # Send a request to the provided URL
        response = requests.get(url, timeout=5)

        # Ensure a successful response (status code 200)
        if response.status_code != 200:
            return {
                "error": f"Failed to fetch URL. Status Code: {response.status_code}",
                "headers_found": {},
                "headers_missing": []
            }

        headers = response.headers

        # Define the security headers to check
        security_headers = {
            "Content-Security-Policy": headers.get("Content-Security-Policy"),
            "Strict-Transport-Security": headers.get("Strict-Transport-Security"),
            "X-Frame-Options": headers.get("X-Frame-Options"),
            "X-Content-Type-Options": headers.get("X-Content-Type-Options"),
            "Referrer-Policy": headers.get("Referrer-Policy"),
            "Permissions-Policy": headers.get("Permissions-Policy"),
            "X-XSS-Protection": headers.get("X-XSS-Protection")
        }

        # Find missing security headers
        missing = [k for k, v in security_headers.items() if v is None]

        return {
            "headers_found": {k: v for k, v in security_headers.items() if v},
            "headers_missing": missing
        }

    except requests.exceptions.RequestException as e:
        # Handle errors during the request (e.g., connection issues, timeouts)
        return {
            "error": f"Request failed: {str(e)}",
            "headers_found": {},
            "headers_missing": []
        }
