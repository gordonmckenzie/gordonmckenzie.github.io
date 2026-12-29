"""Add search metadata and visitor analytics to every page, and write sitemap.xml, feed.xml and robots.txt.

Usage: python scripts/seo.py
Safe to run repeatedly. Run it after adding, editing or regenerating a post.
A post is only treated as published once it has an entry in POSTS below. Until then
it is marked noindex and left out of the sitemap and feed.
"""
import json
import re
from datetime import date
from html import escape, unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://gordonmckenzie.uk/"
PERSON = {"@type": "Person", "@id": SITE + "#person", "name": "Gordon McKenzie", "url": SITE}
HOME_TITLE = "Gordon McKenzie - AI leader, founder and former ENT surgeon"
BLOG_TITLE = "At home with Claude - Gordon McKenzie's blog"
# Cloudflare Web Analytics. The token is public by design. 404.html carries its own copy of this tag.
ANALYTICS = ('<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" '
             'data-cf-beacon=\'{"token": "2189576573444815a9e51e4b89ee5aa7"}\'></script>')

# slug: search title, search description, published, last changed in substance.
# The headline on the page stays as written; these are what search results show.
POSTS = {
    "how-i-use-claude-at-home": (
        "How I use Claude at home: projects, connectors and scheduled tasks",
        "How I set up Claude projects, connectors, skills and scheduled tasks to help run my home, and the five rules I'd give anyone starting.",
        "2026-12-29", "2026-12-29"),
    "car-charge-reminder": (
        "Volvo EX30 charging reminders with Claude and MCP",
        "Claude checks my Volvo EX30's battery every evening and tells me when to plug it in. How I built it with Volvo's API, an MCP server and Cloudflare Workers.",
        "2026-12-29", "2026-12-29"),
    "family-meal-plan": (
        "A family meal plan with Claude and Google Calendar",
        "How Claude plans our family dinners around the calendar, with one food shop per block and a phone widget that says what's for dinner.",
        "2026-12-29", "2026-12-29"),
    "claude-in-the-slicer": (
        "Fixing a bad 3D print with Claude, OrcaSlicer and MCP",
        "I gave Claude the G-code from a failed 3D print. It found my mistakes with supports, stringing and fit. How it connects to OrcaSlicer and OctoPi.",
        "2026-12-29", "2026-12-29"),
    "3d-printing-with-claude": (
        "Designing a 3D print with Claude by describing it",
        "How I described a part to Claude and got a 3D-printable design with real tolerances, and the brief I'd use next time.",
        "2026-12-29", "2026-12-29"),
    "marvel-with-my-son": (
        "Avengers: Doomsday, reviewed second-hand",
        "My son saw Avengers: Doomsday with a grandad. I got the verdict afterwards.",
        "2026-12-29", "2026-12-29"),
}


def sub(pattern: str, new: str, text: str) -> str:
    text, found = re.subn(pattern, lambda _: new, text, count=1, flags=re.S)
    if not found:
        raise SystemExit(f"Could not find {pattern!r}")
    return text


def meta(page: str, key: str) -> str:
    return unescape(re.search(rf'<meta (?:property|name)="{key}" content="([^"]*)"', page)[1])


def finish(page: str, tags: list[str], graph: list[dict]) -> str:
    """Replace the generated block at the end of <head>, and tidy links and images."""
    page = re.sub(r"<!-- seo:start.*?<!-- seo:end -->\n", "", page, flags=re.S)
    tags = [
        '<meta name="author" content="Gordon McKenzie">',
        '<meta property="og:site_name" content="Gordon McKenzie">',
        '<meta property="og:locale" content="en_GB">',
        f'<link rel="alternate" type="application/atom+xml" title="Gordon McKenzie\'s blog" href="{SITE}feed.xml">',
        *tags,
    ]
    if graph:
        data = json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=1, ensure_ascii=False)
        tags.append('<script type="application/ld+json">\n' + data.replace("<", "\\u003c") + "\n</script>")
    tags.append(ANALYTICS)
    block = "<!-- seo:start (written by scripts/seo.py) -->\n" + "\n".join(tags) + "\n<!-- seo:end -->\n"
    page = sub(r"</head>", block + "</head>", page)
    # Link to the canonical addresses, not to index.html copies of them.
    page = re.sub(r'href="((?:\.\./)?blog/|\.\./)index\.html', r'href="\1', page)
    # The first picture may be on screen at once; the rest can wait.
    seen = iter(range(999))
    return re.sub(r'<img (?!loading)', lambda m: m[0] if next(seen) == 0 else '<img loading="lazy" ', page)


def crumbs(*trail: tuple[str, str]) -> dict:
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": name, "item": url} for i, (name, url) in enumerate(trail, 1)]}


def home() -> None:
    path = ROOT / "index.html"
    page = path.read_text(encoding="utf-8")
    page = sub(r"<title>.*?</title>", f"<title>{escape(HOME_TITLE, quote=False)}</title>", page)
    person = PERSON | {
        "image": SITE + "assets/gordon.jpg",
        "description": meta(page, "description"),
        "jobTitle": "Senior Director of AI and Innovation",
        "worksFor": {"@type": "Organization", "name": "BigHand", "url": "https://www.bighand.com/"},
        "alumniOf": {"@type": "CollegeOrUniversity", "name": "Hull York Medical School", "url": "https://www.hyms.ac.uk/"},
        "knowsAbout": ["Artificial intelligence", "Legal technology", "Machine learning", "Software engineering",
                       "Health economics", "Otolaryngology"],
        "identifier": {"@type": "PropertyValue", "propertyID": "ORCID", "value": "0000-0003-0338-3513"},
        "sameAs": [
            "https://www.linkedin.com/in/gordon-a-g-mckenzie",
            "https://github.com/gordonmckenzie",
            "https://orcid.org/0000-0003-0338-3513",
            "https://theupthread.com/author/gordon/",
            "https://www.hyms.ac.uk/about/people/gordon-mckenzie",
            "https://x.com/gagmckenzie",
            "https://www.threads.net/@gordon.mckenzie",
        ],
    }
    me = {"@id": PERSON["@id"]}
    path.write_text(finish(page, [], [
        {"@type": "ProfilePage", "@id": SITE, "url": SITE, "name": HOME_TITLE, "inLanguage": "en-GB",
         "isPartOf": {"@id": SITE + "#website"}, "mainEntity": me},
        person,
        {"@type": "WebSite", "@id": SITE + "#website", "url": SITE, "name": "Gordon McKenzie", "inLanguage": "en-GB",
         "publisher": me},
        {"@type": "Organization", "name": "The Upthread", "url": "https://theupthread.com/", "founder": me},
        {"@type": "Organization", "name": "Ayora", "founder": me, "parentOrganization": person["worksFor"]},
    ]), encoding="utf-8")


def blog_index() -> None:
    path = ROOT / "blog/index.html"
    page = path.read_text(encoding="utf-8")
    page = sub(r"<title>.*?</title>", f"<title>{escape(BLOG_TITLE, quote=False)}</title>", page)
    url = SITE + "blog/"
    path.write_text(finish(page, [], [
        {"@type": "Blog", "@id": url + "#blog", "url": url, "name": "At home with Claude",
         "description": meta(page, "description"), "inLanguage": "en-GB", "author": PERSON,
         "blogPost": [{"@id": f"{url}{slug}.html#post"} for slug in POSTS]},
        crumbs(("Gordon McKenzie", SITE), ("Blog", url)),
    ]), encoding="utf-8")


def post(path: Path) -> dict | None:
    page = path.read_text(encoding="utf-8")
    page = re.sub(r'<p class="byline">.*?</p>\n', "", page)
    if path.stem not in POSTS:
        path.write_text(finish(page, ['<meta name="robots" content="noindex">'], []), encoding="utf-8")
        print(f"Not in POSTS, so marked noindex and left out of the sitemap and feed: {path.name}")
        return None
    title, description, published, modified = POSTS[path.stem]
    headline = meta(page, "og:title")
    url = f"{SITE}blog/{path.name}"
    page = sub(r"<title>.*?</title>", f"<title>{escape(title, quote=False)} - Gordon McKenzie</title>", page)
    page = sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{escape(description)}">', page)
    day = date.fromisoformat(published)
    byline = (f'<p class="byline">By <a rel="author" href="../">Gordon McKenzie</a>, '
              f'<time datetime="{published}">{day.day} {day:%B %Y}</time></p>\n')
    page = sub(r"</header>\n(?=<p class=\"lead\")", byline + "</header>\n", page)
    images = [meta(page, "og:image")] + [
        SITE + src for src in re.findall(r'<img [^>]*?src="\.\./([^"]+\.(?:jpg|png))"', page)]
    path.write_text(finish(page, [
        f'<meta property="article:published_time" content="{published}">',
        f'<meta property="article:modified_time" content="{modified}">',
        f'<meta property="article:author" content="{SITE}">',
    ], [
        {"@type": "BlogPosting", "@id": url + "#post", "url": url, "mainEntityOfPage": url, "headline": headline,
         "description": description, "image": images, "datePublished": published, "dateModified": modified,
         "inLanguage": "en-GB", "author": PERSON, "publisher": PERSON, "isPartOf": {"@id": SITE + "blog/#blog"}},
        crumbs(("Gordon McKenzie", SITE), ("Blog", SITE + "blog/"), (headline, url)),
    ]), encoding="utf-8")
    return {"url": url, "headline": headline, "description": description, "published": published, "modified": modified}


def main() -> None:
    home()
    blog_index()
    pages = {p.stem: p for p in (ROOT / "blog").glob("*.html") if p.stem != "index"}
    if missing := POSTS.keys() - pages.keys():
        raise SystemExit(f"In POSTS but not in blog/: {sorted(missing)}")
    for stem in sorted(pages.keys() - POSTS.keys()):
        post(pages[stem])
    posts = [post(pages[slug]) for slug in POSTS]
    latest = max(p["modified"] for p in posts)

    urls = [(SITE, None), (SITE + "blog/", latest)] + [(p["url"], p["modified"]) for p in posts]
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc>{f'<lastmod>{m}</lastmod>' if m else ''}</url>\n" for u, m in urls)
        + "</urlset>\n", encoding="utf-8")

    entries = "".join(
        f'  <entry>\n    <title>{escape(p["headline"])}</title>\n    <link href="{p["url"]}"/>\n    <id>{p["url"]}</id>\n'
        f'    <published>{p["published"]}T00:00:00Z</published>\n    <updated>{p["modified"]}T00:00:00Z</updated>\n'
        f'    <summary>{escape(p["description"])}</summary>\n  </entry>\n'
        for p in sorted(posts, key=lambda p: p["published"], reverse=True))
    (ROOT / "feed.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="en-GB">\n'
        f'  <title>At home with Claude - Gordon McKenzie</title>\n  <id>{SITE}blog/</id>\n  <link href="{SITE}blog/"/>\n'
        f'  <link rel="self" href="{SITE}feed.xml"/>\n  <updated>{latest}T00:00:00Z</updated>\n'
        f'  <author><name>Gordon McKenzie</name><uri>{SITE}</uri></author>\n{entries}</feed>\n', encoding="utf-8")

    (ROOT / "robots.txt").write_text(
        f"# Search engines and AI assistants are welcome.\nUser-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n",
        encoding="utf-8")


if __name__ == "__main__":
    main()
