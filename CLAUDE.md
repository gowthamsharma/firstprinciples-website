# firstprinciples.courses

- The site is built with `python3 build_site.py` (run `npm install` first so formulas are rendered at build time) and published by GitHub Actions from the `main` branch.
- Six pages are hand-finished and kept in `pages_frozen/`: `index.html`, `blog.html`, `cfa-level-1-all.html`, `cfa-level-2-all.html`, `cfa-level-3-all.html` and `most-searched.html`. The build copies them over its own output, so edit them in `pages_frozen/`, not in `build_site.py`.
- A new post is not listed on those pages automatically. When you add one, add its link by hand to `pages_frozen/blog.html` (and to the level hub or `most-searched.html` if it belongs there), then build.
- Before pushing, run a build and check that `git status` shows only the changes you meant to make.
