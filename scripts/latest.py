"""Fill the "latest" list in index.html from The Upthread's RSS feed.

Usage: python scripts/latest.py [feed URL or file]
"""
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from html import escape
from pathlib import Path

FEED = "https://theupthread.com/rss/"
PAGE = Path(__file__).resolve().parent.parent / "index.html"
BLOCK = re.compile(r"(<!-- latest:start.*?-->\n).*?( *<!-- latest:end -->)", re.S)


def read(source: str) -> bytes:
    if source.startswith("https://"):
        request = urllib.request.Request(source, headers={"User-Agent": "personal-site-feed/1.0"})
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read()
    return Path(source).read_bytes()


def item_html(item: ET.Element) -> str:
    title, link, summary = (escape((item.findtext(tag) or "").strip()) for tag in ("title", "link", "description"))
    if not title or not link.startswith("https://theupthread.com/"):
        raise SystemExit(f"Unexpected feed item: {title!r} {link!r}")
    date = parsedate_to_datetime(item.findtext("pubDate"))
    return (
        f'      <li>\n        <h3><a href="{link}">{title}</a></h3>\n        <p>{summary}</p>\n'
        f'        <time datetime="{date:%Y-%m-%d}">{date.day} {date:%B %Y}</time>\n      </li>\n'
    )


def main() -> None:
    items = ET.fromstring(read(sys.argv[1] if len(sys.argv) > 1 else FEED)).findall("./channel/item")[:2]
    if not items:
        raise SystemExit("The feed has no items; leaving the page alone.")
    block = '    <ul class="latest">\n' + "".join(map(item_html, items)) + "    </ul>\n"
    page = PAGE.read_text(encoding="utf-8")
    page, found = BLOCK.subn(lambda m: m[1] + block + m[2], page)
    if found != 1:
        raise SystemExit("Could not find the latest:start and latest:end markers.")
    PAGE.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
