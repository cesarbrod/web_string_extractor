# Web String Extractor

Recursively crawls a website, extracts all text strings,
sorts them alphabetically, removes duplicates, and saves to a file.

pip install requests beautifulsoup4

Usage:

python web_string_extractor.py https://example.com -o results.txt -m 100

-o output.txt — custom output filename (default: strings.txt)
-m 50 — limit to 50 pages (default: unlimited)
