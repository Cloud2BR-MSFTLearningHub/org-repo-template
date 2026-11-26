#!/usr/bin/env python3
"""Verify the organization branding in every built MkDocs page."""

import re
import sys
from html.parser import HTMLParser
from pathlib import Path

LOGO = "https://avatars.githubusercontent.com/u/195347873?v=4"


class BrandingParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.icons = []
        self.logos = []
        self.in_header_logo = False
        self.text = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "link" and "icon" in attrs.get("rel", "").lower().split():
            self.icons.append(attrs.get("href"))
        if tag == "a" and "md-header__button" in attrs.get("class", "").split():
            self.in_header_logo = "md-logo" in attrs.get("class", "").split()
        if tag == "img" and self.in_header_logo:
            self.logos.append(attrs.get("src"))

    def handle_endtag(self, tag):
        if tag == "a":
            self.in_header_logo = False

    def handle_data(self, data):
        self.text.append(data)


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python scripts/check_pages_branding.py SITE_DIRECTORY")
    pages = list(Path(sys.argv[1]).rglob("*.html"))
    if not pages:
        raise SystemExit("No built HTML pages found.")
    failures = []
    for path in pages:
        parser = BrandingParser()
        parser.feed(path.read_text(encoding="utf-8"))
        if LOGO not in parser.icons:
            failures.append(f"{path}: missing organization favicon")
        if LOGO not in parser.logos:
            failures.append(f"{path}: missing organization header logo")
        if re.search(r"Made with\s+Material for MkDocs", " ".join(parser.text), re.I):
            failures.append(f"{path}: unwanted Material for MkDocs footer")
    if failures:
        raise SystemExit("\n".join(failures))
    print(f"Verified organization branding in {len(pages)} HTML pages.")


if __name__ == "__main__":
    main()
