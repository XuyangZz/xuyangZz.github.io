#!/usr/bin/env python3
"""Build the XuyangZz blog into _site/.

Put each note in daily/, essays/ or projects/ as <name>.md. Front matter is
optional when the file name holds the date (2026-12-23.md):

---
title: My title
date: 2026-12-23
lang: zh        # optional: zh or en, guessed from the text if left out
draft: false
---

Every note is published in Chinese and English. <name>.md is the original;
put the translation next to it as <name>.en.md or <name>.zh.md.

Then run `python3 build.py` (needs pandoc). GitHub Actions runs it on every
push to master. See README.md for the Obsidian syntax that works.
"""
import datetime, email.utils, html, pathlib, re, shutil, subprocess, sys
from urllib.parse import quote

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "_site"
SITE_URL = "https://xuyangzz.github.io"
AUTHOR = "XuyangZz"
INTRO = "Notes on what I learn, think through, and build."

# To rename a section, change "title". "dir" is the folder and the URL.
SECTIONS = [
    {"dir": "essays", "title": "Essays", "feed": True, "also": ["posts"],
     "blurb": "My current thinking on one question or topic, written to be read."},
    {"dir": "projects", "title": "Projects", "feed": True,
     "blurb": "Build logs: what I made, what broke, and how I fixed it."},
    {"dir": "daily", "title": "Daily Log", "feed": False,
     "blurb": "Raw notes on what I learn each day. Unpolished, mostly for me."},
]
LANGS = {"zh": ("Chinese", "中文", "zh-CN"), "en": ("English", "English", "en")}
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".avif")

CSS = """
:root{color-scheme:light dark;--bg:light-dark(#faf9f5,#1f1e1d);--ink:light-dark(#141413,#f0eee6);--mut:light-dark(#73726c,#a3a198);--line:light-dark(#e6e2d6,#34322f);--acc:light-dark(#c15f3c,#e08a68);--zone:light-dark(#f0eee6,#2a2826)}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.8 Inter,"PingFang SC","Noto Sans SC",system-ui,sans-serif;overflow-x:clip;-webkit-font-smoothing:antialiased}
.wrap{max-width:720px;margin:0 auto;padding:clamp(48px,10vw,104px) 20px 56px}
a{color:inherit;text-decoration:none}
a:focus-visible{outline:2px solid var(--acc);outline-offset:3px;border-radius:2px}
h1.name{margin:0 0 14px;font:700 clamp(34px,6vw,44px)/1.1 'Noto Serif SC',serif;letter-spacing:-.01em}
.intro{margin:0 0 14px;color:var(--mut)}
.gh{font-size:15px;border-bottom:1px solid var(--line)}
.yr{font:500 15px Inter,sans-serif;color:var(--mut);margin:40px 0 8px}
ul.list{list-style:none;margin:0;padding:0}
ul.list a{display:flex;gap:24px;align-items:baseline;padding:9px 0;border-bottom:1px solid var(--line)}
ul.list time{flex:none;width:52px;color:var(--mut);font-size:15px;font-variant-numeric:tabular-nums}
ul.list a:hover span{color:var(--acc)}
nav.top{display:flex;flex-wrap:wrap;gap:6px 20px;font-size:15px;color:var(--mut);margin-bottom:36px}
nav.top a:hover,nav.top a[aria-current]{color:var(--acc)}
nav.top a:first-child{margin-right:auto;color:var(--ink);font-weight:600}
.links{display:flex;gap:18px}
section.sec{margin-top:48px}
section.sec h2{font:700 22px/1.4 'Noto Serif SC',serif;margin:0 0 2px}
section.sec h2 a:hover,.more:hover{color:var(--acc)}
.blurb{margin:0 0 8px;color:var(--mut);font-size:15px}
.more{display:inline-block;margin-top:8px;font-size:15px;color:var(--mut)}
.lang{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;margin:-24px 0 36px;font-size:14px;color:var(--mut)}
article .lang a,article .lang span{border:1px solid var(--line);border-radius:999px;padding:2px 12px;color:var(--mut)}
article .lang a:hover{color:var(--acc)}
article .lang span{background:var(--zone);color:var(--ink)}
article mark{background:color-mix(in srgb,var(--acc) 25%,transparent);color:inherit;padding:0 2px}
article math[display=block]{overflow-x:auto;overflow-y:hidden;margin:0 0 20px;padding:4px 0}
.meta{color:var(--mut);font-size:15px;margin:-8px 0 36px}
article h1{font:700 clamp(28px,5vw,36px)/1.25 'Noto Serif SC',serif;margin:0 0 16px}
article h2{font:700 24px/1.4 'Noto Serif SC',serif;margin:56px 0 16px}
article h3{font:700 19px/1.5 'Noto Serif SC',serif;margin:36px 0 12px}
article p,article ul,article ol{margin:0 0 20px}
article li{margin-bottom:6px}
article a{color:var(--acc);border-bottom:1px solid currentColor;overflow-wrap:anywhere}
article blockquote{margin:0 0 28px;padding:10px 16px;border-left:3px solid var(--acc);background:rgba(127,127,127,.07);border-radius:0 6px 6px 0;font-size:15px;color:var(--mut)}
article blockquote p{margin:0}
article code{font:14px/1.6 ui-monospace,SFMono-Regular,Menlo,monospace;background:var(--zone);padding:1px 5px;border-radius:4px;overflow-wrap:anywhere}
article pre{background:var(--zone);border-radius:8px;padding:14px 16px;overflow-x:auto}
article pre code{background:none;padding:0;overflow-wrap:normal}
article figure{margin:28px 0}
article img{display:block;max-width:100%;height:auto;margin:0 auto;border-radius:6px}
article figcaption{font-size:14px;color:var(--mut);text-align:center;margin-top:8px}
article figure.miss{border:1px dashed var(--line);border-radius:8px;padding:18px 16px}
article figure.miss figcaption{margin:0}
.tbl{overflow-x:auto;margin:0 0 24px}
article table{border-collapse:collapse;width:100%;font-size:15px;line-height:1.6}
article th,article td{border-bottom:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
article th{font-weight:600}
article hr{border:0;border-top:1px solid var(--line);margin:40px 0}
.toc{margin:0 0 36px;font-size:15px;line-height:1.5}
.toc summary{cursor:pointer;color:var(--mut);padding:8px 0;border-bottom:1px solid var(--line);list-style:none}
.toc summary::-webkit-details-marker{display:none}
.toc summary::after{content:" ▾"}
.toc[open] summary::after{content:" ▴"}
.wrap .toc ol{list-style:none;margin:8px 0 0;padding:0}
.wrap .toc a{border-bottom:0;display:block;padding:5px 0 5px 12px;border-left:2px solid transparent;color:var(--mut)}
.wrap .toc a:hover{color:var(--ink)}
.wrap .toc a.on{color:var(--acc);border-left-color:var(--acc)}
html{scroll-behavior:smooth}
article h2,article h3{scroll-margin-top:24px}
@media(min-width:900px){
.wrap:has(.toc){margin-left:max(280px,calc(50% - 360px));margin-right:auto}
.toc{position:fixed;top:96px;left:max(24px,calc(50% - 360px - 260px));width:220px;max-height:calc(100vh - 140px);overflow-y:auto;margin:0;font-size:14px}
.toc summary{display:none}
}
footer{margin-top:72px;font-size:14px;color:var(--mut)}
@media(max-width:480px){ul.list a{gap:16px}ul.list time{width:46px}article table{font-size:14px}}
"""

TOC_JS = """<script>
addEventListener('DOMContentLoaded',()=>{const d=document.getElementById('toc'),mq=matchMedia('(min-width:900px)');
const sync=()=>{if(mq.matches)d.open=true};sync();mq.addEventListener('change',sync);
const links=[...d.querySelectorAll('a')],hs=links.map(a=>document.getElementById(decodeURIComponent(a.hash.slice(1))));
d.addEventListener('click',e=>{if(e.target.tagName==='A'&&!mq.matches)d.open=false});
const on=()=>{let k=0;hs.forEach((h,i)=>{if(h&&h.getBoundingClientRect().top<120)k=i});links.forEach((a,i)=>a.classList.toggle('on',i===k))};
addEventListener('scroll',on,{passive:true});on()});
</script>
"""

def page(title, body, desc="", year=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="alternate" type="application/rss+xml" title="{AUTHOR}" href="{SITE_URL}/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@500;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
{body}
<footer>\u00a9 {year} {AUTHOR}</footer>
</div>
</body>
</html>
"""

def lang(text):
    """Mark Chinese text so browsers pick Chinese glyphs on an English page."""
    return ' lang="zh-CN"' if re.search(r"[\u4e00-\u9fff]", text) else ""

def read_note(path):
    text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    meta = {}
    m = re.match(r"---\n(.*?)\n?---[ \t]*(\n|$)", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line and not line.startswith((" ", "\t", "-")):
                k, v = line.split(":", 1)
                meta[k.strip().lower()] = v.strip().strip("\"'")
        text = text[m.end():]
    return meta, text

def guess_lang(md):
    text = re.sub(r"```[\s\S]*?```|`[^`\n]*`|https?://\S+", "", md)
    return "zh" if len(re.findall(r"[\u4e00-\u9fff]", text)) > len(re.findall(r"[A-Za-z]+", text)) else "en"

def note_date(meta, path):
    found = re.search(r"\d{4}-\d{2}-\d{2}", meta.get("date") or path.stem)
    if not found:
        sys.exit(f"{path.relative_to(ROOT)}: add 'date: YYYY-MM-DD' to the front matter")
    return datetime.date.fromisoformat(found[0]).isoformat()

def note_title(meta, md, path):
    heading = re.match(r"\s*# (.+)", md)
    return meta.get("title") or (heading[1].strip() if heading else path.stem)

# One pass, left to right: code and math are matched first so nothing inside
# them is rewritten.
OBSIDIAN = re.compile(
    r"(?P<keep>^[ \t]*(?P<fence>`{3,}|~{3,})[\s\S]*?(?:^[ \t]*(?P=fence)[`~]*[ \t]*$|\Z)"
    r"|(?P<tick>`+)(?:(?!\n\n)[\s\S])+?(?P=tick)"
    r"|\$\$[\s\S]+?\$\$"
    r"|\$(?!\s)(?:\\.|[^$\\\n])+?(?<!\s)\$)"
    r"|(?P<comment>%%[\s\S]*?(?:%%|\Z))"
    r"|(?P<embed>!)?\[\[(?P<link>[^\[\]\n]+)\]\]"
    r"|(?<!=)==(?=[^\s=])(?P<mark>[^\n]+?)(?<=[^\s=])==(?!=)",
    re.M)

def anchor(heading):
    return re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")

def find_image(name, note):
    for f in [note.parent / name, ROOT / name, *sorted((ROOT / "images").rglob(pathlib.Path(name).name))]:
        if f.is_file() and f.resolve().is_relative_to(ROOT / "images"):
            return f.resolve().relative_to(ROOT).as_posix()

def obsidian(md, note, index, code):
    def swap(m):
        if m["keep"]:
            return m["keep"]
        if m["comment"]:
            return ""
        if m["mark"]:
            return f'<mark>{obsidian(m["mark"], note, index, code)}</mark>'
        target, *label = re.split(r"\\?\|", m["link"], maxsplit=1)
        label = label[0].strip() if label else ""
        name, _, heading = target.strip().partition("#")
        if m["embed"] and name.lower().endswith(IMAGE_EXT):
            found = find_image(name, note)
            if not found:
                print(f"::warning::{note.relative_to(ROOT)}: image '{name}' is not in images/")
            src = "../" + quote(found or f"images/{pathlib.Path(name).name}")
            size = re.fullmatch(r"(\d+)(x\d+)?", label)
            if size:
                # The span stops Markdown from reading the next lines as raw HTML.
                return f'<span><img loading="lazy" src="{src}" alt="" width="{size[1]}"></span>'
            return f"![{label}]({src})"
        text = label or " > ".join(x for x in (name, heading) if x)
        frag = "#" + quote(anchor(heading)) if heading and not heading.startswith("^") else ""
        if not name:
            return f"[{text}]({frag})"
        found = index.get(pathlib.Path(name).name.removesuffix(".md").lower())
        # A note that is not published stays plain text.
        if not found:
            return text
        url = found["versions"].get(code, found["versions"][found["lang"]])["url"]
        return f"[{text}](../{quote(url)}{frag})"
    return OBSIDIAN.sub(swap, md)

def render(md):
    out = subprocess.run(["pandoc", "-f", "gfm+tex_math_dollars+hard_line_breaks", "-t", "html5",
                          "--mathml", "--wrap=none"],
                         input=md, capture_output=True, text=True, check=True).stdout
    out = re.sub(r"<table>", '<div class="tbl"><table>', out)
    out = out.replace("</table>", "</table></div>")
    def figure(m):
        caption = f"<figcaption>{m[2]}</figcaption>" if m[2] else ""
        return f'<figure><img loading="lazy" onerror="this.parentNode.classList.add(\'miss\');this.remove()" src="{m[1]}" alt="{m[2]}">{caption}</figure>'
    return re.sub(r'<p><img src="([^"]*)" alt="([^"]*)" /></p>', figure, out)

def nav(current="", base="../"):
    links = "".join(f'<a href="{base}{s["dir"]}/"{" aria-current=page" if s["dir"] == current else ""}>{html.escape(s["title"])}</a>'
                    for s in SECTIONS)
    return f'<nav class="top"><a href="{base}">{AUTHOR}</a>{links}</nav>'

def shown(note):
    """The version that lists and the feed point to: English if there is one."""
    return note["versions"].get("en", note["versions"][note["lang"]])

def rows(notes, base):
    return "".join(
        f'<li><a href="{base}{quote(v["url"])}"><time datetime="{n["date"]}">{n["date"][5:].replace("-", "/")}</time>'
        f'<span{lang(v["title"])}>{html.escape(v["title"])}</span></a></li>' for n in notes for v in [shown(n)])

def by_year(notes, base):
    years = sorted({n["date"][:4] for n in notes}, reverse=True)
    return "".join(f'<h2 class="yr">{y}</h2><ul class="list">{rows([n for n in notes if n["date"].startswith(y)], base)}</ul>'
                   for y in years) or '<p class="blurb">Nothing here yet.</p>'

def collect():
    notes, index = [], {}
    for sec in SECTIONS:
        for folder in [sec["dir"], *sec.get("also", [])]:
            paths = sorted((ROOT / folder).glob("*.md"))
            originals = {p.stem for p in paths if not re.search(r"\.(zh|en)$", p.stem)}
            for path in paths:
                if re.search(r"\.(zh|en)$", path.stem):
                    if path.stem[:-3] not in originals:
                        sys.exit(f"{path.relative_to(ROOT)}: translation without an original {path.stem[:-3]}.md")
                    continue
                meta, md = read_note(path)
                if path.stem.lower() == "readme" or meta.get("draft", "").lower() == "true":
                    continue
                code = meta.get("lang", "").lower()[:2] or guess_lang(md)
                if code not in LANGS:
                    sys.exit(f"{path.relative_to(ROOT)}: lang must be zh or en")
                other = "en" if code == "zh" else "zh"
                note = {"section": sec, "lang": code, "date": note_date(meta, path), "versions": {
                    code: {"path": path, "md": md, "url": f"{folder}/{path.stem}.html",
                           "title": note_title(meta, md, path)}}}
                translation = path.with_name(f"{path.stem}.{other}.md")
                if translation.is_file():
                    t_meta, t_md = read_note(translation)
                    note["versions"][other] = {"path": translation, "md": t_md, "url": f"{folder}/{path.stem}.{other}.html",
                                               "title": note_title(t_meta, t_md, path)}
                else:
                    print(f"::warning::{path.relative_to(ROOT)}: no translation ({translation.name}), publishing {LANGS[code][0]} only")
                notes.append(note)
                index.setdefault(path.stem.lower(), note)
    for n in notes:
        for v in n["versions"].values():
            index.setdefault(v["title"].lower(), n)
    notes.sort(key=lambda n: (n["date"], n["versions"][n["lang"]]["url"]), reverse=True)
    return notes, index

def switcher(note, code):
    """Says which language the note was written in and links to the other one."""
    parts = [f'Originally written in {LANGS[note["lang"]][0]} ·' if len(note["versions"]) > 1
             else f'Originally written in {LANGS[note["lang"]][0]}']
    if len(note["versions"]) > 1:
        for c, v in sorted(note["versions"].items(), key=lambda kv: kv[0] != note["lang"]):
            name = f'{LANGS[c][1]} ({"original" if c == note["lang"] else "translation"})'
            href = quote(pathlib.Path(v["url"]).name)
            parts.append(f'<span aria-current="page">{name}</span>' if c == code
                         else f'<a href="{href}" hreflang="{LANGS[c][2]}">{name}</a>')
    return f'<div class="lang">{"".join(parts)}</div>'

def build_version(note, code, index, year):
    v = note["versions"][code]
    art = render(obsidian(v["md"], v["path"], index, code))
    # drop a hand-written contents section; the sidebar replaces it
    art = re.sub(r'<h2 id="(?:目-录|contents)">.*?</h2>\s*<ul>.*?</ul>\s*', '', art, count=1, flags=re.S)
    if not art.lstrip().startswith("<h1"):
        art = f'<h1>{html.escape(v["title"])}</h1>\n{art}'
    plain = re.search(r"<p>(.*?)</p>", art, re.S)
    v["summary"] = html.unescape(re.sub(r"<[^>]+>", "", plain[1]))[:200] if plain else ""
    art = art.replace("</h1>", f'</h1>\n<p class="meta">{note["date"]}</p>\n{switcher(note, code)}', 1)
    heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', art)
    if len(heads) >= 3:
        links = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in heads)
        toc = f'<details class="toc" id="toc"><summary>Contents</summary><nav aria-label="Contents"><ol>{links}</ol></nav></details>\n' + TOC_JS
        art = art.replace("<h2", toc + "<h2", 1)
    body = f'{nav(note["section"]["dir"])}\n<article lang="{LANGS[code][2]}">\n{art}\n</article>'
    (OUT / v["url"]).parent.mkdir(parents=True, exist_ok=True)
    (OUT / v["url"]).write_text(page(f'{v["title"]} · {AUTHOR}', body, v["title"], year), encoding="utf-8")

def feed(notes):
    items = []
    for n in (n for n in notes if n["section"]["feed"]):
        v = shown(n)
        link = f'{SITE_URL}/{quote(v["url"])}'
        when = datetime.datetime.fromisoformat(n["date"] + "T12:00:00+00:00")
        items.append(f'<item><title>{html.escape(v["title"])}</title><link>{link}</link><guid>{link}</guid>'
                     f'<pubDate>{email.utils.format_datetime(when)}</pubDate>'
                     f'<category>{html.escape(n["section"]["title"])}</category>'
                     f'<description>{html.escape(v["summary"])}</description></item>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
            f'<title>{AUTHOR}</title><link>{SITE_URL}/</link><description>{html.escape(INTRO)}</description>\n'
            + "\n".join(items) + "\n</channel></rss>\n")

def main():
    notes, index = collect()
    year = max([n["date"][:4] for n in notes] or [str(datetime.date.today().year)])
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    if (ROOT / "images").is_dir():
        shutil.copytree(ROOT / "images", OUT / "images")
    for n in notes:
        for code in n["versions"]:
            build_version(n, code, index, year)

    home = ""
    for sec in SECTIONS:
        mine = [n for n in notes if n["section"] is sec]
        listing = f'<ul class="list">{rows(mine[:5], "")}</ul>' if mine else '<p class="blurb">Nothing here yet.</p>'
        more = f'<a class="more" href="{sec["dir"]}/">All {len(mine)} →</a>' if len(mine) > 5 else ""
        home += (f'<section class="sec"><h2><a href="{sec["dir"]}/">{html.escape(sec["title"])}</a></h2>'
                 f'<p class="blurb">{html.escape(sec["blurb"])}</p>{listing}{more}</section>\n')
        body = (f'{nav(sec["dir"])}\n<header><h1 class="name">{html.escape(sec["title"])}</h1>'
                f'<p class="intro">{html.escape(sec["blurb"])}</p></header>\n<main>{by_year(mine, "../")}</main>')
        (OUT / sec["dir"]).mkdir(exist_ok=True)
        (OUT / sec["dir"] / "index.html").write_text(
            page(f'{sec["title"]} · {AUTHOR}', body, sec["blurb"], year), encoding="utf-8")

    header = (f'<header>\n<h1 class="name"><a href="./">{AUTHOR}</a></h1>\n<p class="intro">{html.escape(INTRO)}</p>\n'
              f'<div class="links"><a class="gh" href="https://github.com/XuyangZz">GitHub</a>'
              f'<a class="gh" href="feed.xml">RSS</a></div>\n</header>')
    (OUT / "index.html").write_text(page(AUTHOR, f"{header}\n<main>\n{home}</main>", INTRO, year), encoding="utf-8")
    (OUT / "feed.xml").write_text(feed(notes), encoding="utf-8")
    print(f"built {len(notes)} note(s) into {OUT.name}/")

if __name__ == "__main__":
    main()
