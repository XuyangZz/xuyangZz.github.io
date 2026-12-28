---
name: run-blog
description: Build, serve, test and screenshot this blog. Use to run or preview the site, or to verify a change to build.py, a note or an image before pushing.
---

# Run and test the blog

Static site: `build.py` turns the Markdown in `essays/`, `posts/`, `projects/` and `daily/` into `_site/`.

## Requirements

Python 3 and pandoc. No Python packages. If pandoc is missing: `sudo apt-get update && sudo apt-get install -y pandoc`.

## Test

```
python3 .claude/skills/run-blog/check.py
```

Run from the repository root. It builds, fails on build warnings (missing image or translation), checks local links, images and anchors, and requests every page over a local server. It ends with `PASS` or `FAIL`. External links are not checked. The repository has no unit tests.

The scripts in `posts/rl-survey-code/` belong to an essay and are not part of the site.

## Preview

```
python3 build.py
python3 -m http.server -d _site 8000
```

Open http://localhost:8000. Rebuild after each edit.

## Check the look

For a change to CSS or layout, also open the changed page in a browser (Playwright if available) at 1280px and 390px wide, and in both light and dark color schemes.

## Before pushing

A push to `master` deploys the live site.
