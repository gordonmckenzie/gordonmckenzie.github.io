# gordonmckenzie.github.io

My personal page: plain HTML, CSS and one small script, with no build step.

- `index.html`: the page.
- `blog/`: one HTML file per post, plus the list in `blog/index.html`. Copy a post to start a new one, and add it to the list and to `index.html`.
  Share images are in `assets/blog/`. Anything marked `gap` or `slot` is a draft note: `grep -rE '"[^"]*(gap|slot)"' blog/` must find nothing before publishing.
- `scripts/seo.py`: writes titles, descriptions, dates, structured data, `sitemap.xml`, `feed.xml` and `robots.txt`, and adds the Cloudflare Web Analytics script.
  Add each new post to `POSTS` in it, then run it after any change to a post. A post that isn't listed is marked noindex.
- `assets/thread.js`: draws the rope. The page reads the same without it.
- `scripts/latest.py`: fills the latest pieces from [The Upthread](https://theupthread.com/)'s RSS feed.
  `.github/workflows/latest.yml` runs it daily and commits any change.

To view it locally, run `python3 -m http.server` and open http://localhost:8000.
