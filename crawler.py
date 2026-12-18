import requests
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor

# Validate if URL is well-formed
def is_valid(url):
    parsed = urlparse(url)
    return bool(parsed.netloc) and bool(parsed.scheme)

# Extract forms from a page
def extract_forms(url):
    try:
        soup = BeautifulSoup(requests.get(url, timeout=5).content, "html.parser")
        return soup.find_all("form")
    except:
        return []

# Extract all links from a page
def extract_links(url):
    links = set()
    try:
        soup = BeautifulSoup(requests.get(url, timeout=5).content, "html.parser")
        for tag in soup.find_all("a", href=True):
            link = urljoin(url, tag["href"])
            if is_valid(link):
                links.add(link)
    except:
        pass
    return links

# Main crawler function
def crawl(url, depth=1):
    visited = set()
    to_visit = [url]
    results = []

    with ThreadPoolExecutor(max_workers=5) as executor:
        while to_visit and depth > 0:
            current_batch = to_visit[:]
            to_visit = []

            # Concurrently extract links from current batch
            futures = list(executor.map(extract_links, current_batch))

            for page_url, links in zip(current_batch, futures):
                if page_url not in visited:
                    visited.add(page_url)
                    forms = extract_forms(page_url)
                    results.append((page_url, forms))

                for link in links:
                    if link not in visited:
                        to_visit.append(link)

            depth -= 1

    return results
