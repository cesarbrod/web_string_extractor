#!/usr/bin/env python3
"""
Web String Extractor
Recursively crawls a website, extracts all text strings,
sorts them alphabetically, removes duplicates, and saves to a file.
"""

import sys
import re
import argparse
from urllib.parse import urljoin, urlparse
from collections import deque

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("Missing dependencies. Install them with:")
    print("  pip install requests beautifulsoup4")
    sys.exit(1)


def is_same_domain(url: str, base_domain: str) -> bool:
    return urlparse(url).netloc == base_domain


def normalize_url(url: str) -> str:
    parsed = urlparse(url)
    # Strip fragment
    return parsed._replace(fragment="").geturl()


def extract_strings(html: str) -> set[str]:
    soup = BeautifulSoup(html, "html.parser")

    # Remove script and style elements
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    strings = set()
    for text in soup.stripped_strings:
        cleaned = text.strip()
        if cleaned:
            strings.add(cleaned)

    return strings


def crawl(start_url: str, max_pages: int = 0) -> set[str]:
    parsed_start = urlparse(start_url)
    base_domain = parsed_start.netloc

    visited = set()
    queue = deque([normalize_url(start_url)])
    all_strings = set()

    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0 (compatible; WebStringExtractor/1.0)"})

    page_count = 0

    while queue:
        url = queue.popleft()

        if url in visited:
            continue
        if max_pages and page_count >= max_pages:
            break

        visited.add(url)
        page_count += 1
        print(f"[{page_count}] Crawling: {url}")

        try:
            response = session.get(url, timeout=10)
            response.raise_for_status()

            content_type = response.headers.get("Content-Type", "")
            if "text/html" not in content_type:
                continue

            response.encoding = response.apparent_encoding or "utf-8"
            strings = extract_strings(response.text)
            all_strings.update(strings)

            # Find all links on the page
            soup = BeautifulSoup(response.text, "html.parser")
            for tag in soup.find_all("a", href=True):
                href = tag["href"].strip()
                full_url = normalize_url(urljoin(url, href))
                if (
                    is_same_domain(full_url, base_domain)
                    and full_url not in visited
                    and full_url not in queue
                ):
                    queue.append(full_url)

        except requests.RequestException as e:
            print(f"  Warning: Could not fetch {url} — {e}")

    print(f"\nDone. Crawled {page_count} page(s), found {len(all_strings)} unique string(s).")
    return all_strings


def save_strings(strings: set[str], output_file: str) -> None:
    sorted_strings = sorted(strings, key=lambda s: s.lower())
    with open(output_file, "w", encoding="utf-8") as f:
        for s in sorted_strings:
            f.write(s + "\n")
    print(f"Saved to: {output_file}")


def main():
    parser = argparse.ArgumentParser(description="Extract all strings from a website recursively.")
    parser.add_argument("url", help="Starting URL (e.g. https://example.com)")
    parser.add_argument("-o", "--output", default="strings.txt", help="Output file (default: strings.txt)")
    parser.add_argument("-m", "--max-pages", type=int, default=0, help="Max pages to crawl (0 = unlimited)")
    args = parser.parse_args()

    if not args.url.startswith(("http://", "https://")):
        print("Error: URL must start with http:// or https://")
        sys.exit(1)

    strings = crawl(args.url, max_pages=args.max_pages)
    save_strings(strings, args.output)


if __name__ == "__main__":
    main()
