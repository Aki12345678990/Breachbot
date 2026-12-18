from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import time

def setup_driver():
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--log-level=3")
    driver = webdriver.Chrome(options=options)
    return driver

def get_form_fingerprints(forms):
    """Create simplified signatures of form structures for comparison."""
    fingerprints = []
    for form in forms:
        inputs = form.find_all("input")
        input_types = sorted([inp.get("type", "text") for inp in inputs])
        fingerprints.append(tuple(input_types))
    return set(fingerprints)

def crawl_js_page(url, wait_time=10):
    driver = setup_driver()
    driver.get(url)

    # Snapshot before render
    dom_before = BeautifulSoup(driver.page_source, "html.parser")
    forms_before = dom_before.find_all("form")
    fingerprints_before = get_form_fingerprints(forms_before)

    try:
        WebDriverWait(driver, wait_time).until(EC.presence_of_element_located((By.TAG_NAME, "form")))
        time.sleep(1.5)  # small buffer for late renderers
    except Exception as e:
        print(f"[⚠️] Render wait error: {e}")

    dom_after = BeautifulSoup(driver.page_source, "html.parser")
    forms_after = dom_after.find_all("form")
    fingerprints_after = get_form_fingerprints(forms_after)

    # Find newly added dynamic forms
    new_forms = []
    for form in forms_after:
        sig = tuple(sorted([inp.get("type", "text") for inp in form.find_all("input")]))
        if sig not in fingerprints_before:
            new_forms.append(form)

    driver.quit()

    # Combine unique static + dynamic forms
    all_forms = forms_before + new_forms
    return [(url, all_forms)]
