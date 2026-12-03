import re
import requests
from collections import deque
from urllib.parse import urljoin, urlparse, urldefrag
from bs4 import BeautifulSoup
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/130.0.0.0 Safari/537.36"
    )
}
EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
TIMEOUT = 15
MAX_PAGES = 15
CONTACT_KEYWORDS = ("contact","about","team","support","company","reach-us","contact-us",)
def normalize_url(url):
    """Remove URL fragments without changing query parameters."""
    return urldefrag(url.strip())[0]
def is_same_domain(url, base_url):
    return (urlparse(url).netloc.lower() == urlparse(base_url).netloc.lower())
def extract_emails(content):
    """Extract emails from raw HTML, JS, or visible text."""
    return {
        email.lower()
        for email in EMAIL_PATTERN.findall(content or "")
    }
def fetch_page(session, url):
    try:
        response = session.get(url,headers=HEADERS,timeout=TIMEOUT,)
        # print(f"Checking: {url} | Status: {response.status_code}")
        if response.ok:
            return response.url, response.text
    except requests.RequestException:
        # Silently handle website request errors.
        # print(f"Request failed: {url} | {exc}")
        pass
    return url, ""
def get_page_links(html, page_url, base_url):
    """Find relevant internal pages, prioritizing contact/about."""
    soup = BeautifulSoup(html, "html.parser")
    priority_links = []
    other_links = []
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"].strip()

        if not href or href.startswith(("mailto:", "tel:", "javascript:", "#")):continue
        link = normalize_url(urljoin(page_url, href))
        parsed = urlparse(link)
        if parsed.scheme not in ("http", "https"):continue
        if not is_same_domain(link, base_url): continue
        # Ignore common non-page URLs.
        if parsed.path.lower().endswith(
            (
                ".jpg", ".jpeg", ".png", ".gif", ".svg",
                ".pdf", ".zip", ".mp4", ".css", ".js",
            )
        ):
            continue
        path = parsed.path.lower()
        if any(keyword in path for keyword in CONTACT_KEYWORDS):priority_links.append(link)
        else:other_links.append(link)
    return list(dict.fromkeys(priority_links + other_links))
def get_js_urls(html, page_url):
    """Discover JavaScript files linked by a page's HTML."""
    soup = BeautifulSoup(html, "html.parser")
    js_urls = []
    for script in soup.find_all("script", src=True):
        src = script["src"].strip()
        if src.startswith("data:"):continue
        js_url = normalize_url(urljoin(page_url, src))
        if urlparse(js_url).scheme in ("http", "https"):js_urls.append(js_url)
    return list(dict.fromkeys(js_urls))
def fetch_emails_from_js(session, js_urls):
    """Fetch each unique JavaScript bundle once."""
    emails = set()
    visited_js = set()

    for js_url in js_urls:
        if js_url in visited_js:continue
        visited_js.add(js_url)
        try:
            response = session.get(js_url,headers=HEADERS,timeout=TIMEOUT,)
            # print(
            #     f"Checking JS: {js_url} | "
            #     f"Status: {response.status_code}"
            # )
            if response.ok:emails.update(extract_emails(response.text))
        except requests.RequestException:
            # Silently handle JavaScript request errors.
            # print(f"JS request failed: {js_url} | {exc}")
            pass

    return emails
def fetch_email_from_website(website_url):
    if not website_url:return ""
    website_url = website_url.strip()
    if not website_url.startswith(("http://", "https://")):
        website_url = "https://" + website_url
    base_url = normalize_url(website_url)
    session = requests.Session()
    queue = deque([base_url])
    visited_pages = set()
    all_js_urls = []
    try:
        # 1. Scan homepage and relevant internal pages.
        while queue and len(visited_pages) < MAX_PAGES:
            current_url = normalize_url(queue.popleft())
            if current_url in visited_pages:continue
            visited_pages.add(current_url)
            final_url, html = fetch_page(session, current_url)
            if not html:continue
            final_url = normalize_url(final_url)
            if not is_same_domain(final_url, base_url):continue
            # Search raw HTML and mailto attributes.
            emails = extract_emails(html)
            soup = BeautifulSoup(html, "html.parser")
            for link in soup.select('a[href^="mailto:"]'):
                mailto = link.get("href", "")[7:].split("?")[0]
                emails.update(extract_emails(mailto))
            if emails:
                # Return the first alphabetically sorted email found.
                return sorted(emails)[0]
            # Collect JS bundles from every scanned page.
            all_js_urls.extend(get_js_urls(html, final_url))
            # Add internal pages, with contact/about first.
            for link in get_page_links(html, final_url, base_url):
                if link not in visited_pages and link not in queue:
                    queue.append(link)
        # 2. Search all discovered JavaScript bundles.
        js_emails = fetch_emails_from_js(session,list(dict.fromkeys(all_js_urls)),)
        if js_emails:return sorted(js_emails)[0]
        # No email found; return an empty string silently.
        # print("No email found in checked HTML pages or JS bundles.")
        return ""
    finally:session.close()
if __name__ == "__main__":
    url = input("Enter website URL: ").strip()
    email = fetch_email_from_website(url)
    # Keep output only when running this file directly.
    if email:print(f"\nFinal Email: {email}")
    else:print("\nEmail not found.")
