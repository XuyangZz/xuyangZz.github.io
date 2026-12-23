# XuyangZz

My blog: https://xuyangzz.github.io

| Folder | Section | What goes there | In RSS |
| --- | --- | --- | --- |
| `daily/` | Daily Log | Raw notes on what I learned that day | No |
| `essays/` | Essays | Finished thinking on one topic | Yes |
| `projects/` | Projects | Build logs: process, problems, fixes (one file per project) | Yes |

(`posts/` holds the first essay, kept there so its link does not change.)

## Publish

1. Save a `.md` file in one of the folders.
2. Put pictures in `images/`.
3. Push to `master`. GitHub Actions builds and deploys the site.

Front matter is optional if the file name holds the date (`2026-12-23.md`). Otherwise:

```
---
title: My title
date: 2026-12-23
draft: true   # leaves it off the site
---
```

Everything pushed to this repository is public, drafts included.

## Obsidian syntax

| You write | On the site |
| --- | --- |
| `$x^2$`, `$$...$$` | Math |
| `![[pic.png]]`, `![[pic.png\|300]]` | Picture from `images/`, optional width |
| `[[Note]]`, `[[Note\|text]]` | Link if that note is published, plain text if not |
| `==text==` | Highlight |
| `%%comment%%` | Removed from the page (still visible in the repository) |

## Preview locally

```
python3 build.py        # needs pandoc
python3 -m http.server -d _site
```

Section names and the home page intro are at the top of `build.py`.
