# gordonmckenzie.github.io

My personal page: plain HTML, CSS and one small script, with no build step.

- `index.html`: the page.
- `assets/thread.js`: draws the rope. The page reads the same without it.
- `scripts/latest.py`: fills the latest pieces from [The Upthread](https://theupthread.com/)'s RSS feed.
  `.github/workflows/latest.yml` runs it daily and commits any change.

To view it locally, run `python3 -m http.server` and open http://localhost:8000.
