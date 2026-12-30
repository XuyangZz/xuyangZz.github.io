# XuyangZz

My blog: https://xuyangzz.github.io

| Folder | Section | What goes there | In RSS |
| --- | --- | --- | --- |
| `essays/` | Writing | Finished thinking on one topic | Yes |
| `projects/` | Projects | Build logs: process, problems, fixes (one file per project) | Yes |
| `daily/` | Daily Log | Raw notes on what I learned that day | No |

(`posts/` holds the first essay, kept there so its link does not change.)

## Two languages

Every note is published in Chinese and English, and the page says which one it was written in.

- `my-note.md` is the original.
- `my-note.en.md` (for a Chinese original) or `my-note.zh.md` (for an English one) is the translation, with its own `title:`.

The build does not translate. Claude writes the translation file when publishing. If it is missing, the note goes up in the original language only and the build prints a warning. When you edit an original, update its translation too. The language is guessed from the text; set `lang: zh` or `lang: en` if the guess is wrong.

## Publish

1. Save a `.md` file in one of the folders.
2. Put pictures in `images/`.
3. Push to `master`. GitHub Actions builds and deploys the site.

Front matter is optional if the file name holds the date (`2026-12-23.md`). Otherwise:

```
---
title: My title
date: 2026-12-23
subtitle: One sentence shown under the title   # optional
summary: A sentence or two for the lists       # optional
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
