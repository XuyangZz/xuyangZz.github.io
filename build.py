#!/usr/bin/env python3
"""Build the XuyangZz site into _site/.

Notes are <name>.md files in essays/ (and posts/), projects/ and daily/. Front
matter is optional when the file name holds the date (2026-12-23.md):

---
title: My title
subtitle: One sentence shown under the title.   # optional
summary: A sentence or two for the lists.       # optional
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

# The home page.
BIO = "I make a small robot arm do what I ask, and write down what breaks."
ABOUT = """
<p>I am a second-year graduate student, and my research interest is embodied AI for robots. I want a robot that can take any command a person gives, in any setting, and carry it out reliably, safely, efficiently and to a high standard.</p>
"""
LINKS = [("GitHub", "https://github.com/XuyangZz", "fa-brands fa-github"),
         ("X", "https://x.com/sharpricha65871", "fa-brands fa-x-twitter"),
         ("RSS", "feed.xml", "fa-solid fa-rss")]
PHOTO = "images/me.jpg"  # shown in the sidebar when the file exists
ICONS = "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css"

# "dir" is the folder in this repository, "url" the folder on the site.
SECTIONS = [
    {"dir": "essays", "url": "writing", "title": "Writing", "feed": True, "also": ["posts"],
     "blurb": "My current thinking on one question or topic, written to be read."},
    {"dir": "projects", "url": "projects", "title": "Projects", "feed": True,
     "blurb": "Build logs: what I made, what broke, and how I fixed it."},
    {"dir": "daily", "url": "daily", "title": "Daily Log", "feed": False,
     "blurb": "Raw notes on what I learn each day. Unpolished, mostly for me."},
]
LANGS = {"zh": ("Chinese", "中文", "zh-CN"), "en": ("English", "English", "en")}
UI = {
    "en": {"intro": "Introduction", "contents": "Contents", "read": "{} min read", "cite": "Cite this post",
           "copy": "Copy BibTeX", "done": "Copied", "reply": "Reply on X ↗", "top": "Back to top ↑"},
    "zh": {"intro": "开头", "contents": "目录", "read": "约 {} 分钟读完", "cite": "引用这篇",
           "copy": "复制 BibTeX", "done": "已复制", "reply": "在 X 上回复 ↗", "top": "回到顶部 ↑"},
}
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".avif")

CSS = """
:root{color-scheme:light;--ink:#171717;--body:#252525;--mut:#6f6f6b;--line:#e4e4e1;--acc:#c8661f}
*{box-sizing:border-box;min-width:0}
html{scroll-behavior:smooth}
body{margin:0;background:#fff;color:var(--body);font:16px/1.64 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,"PingFang SC","Hiragino Sans GB","Noto Sans SC","Microsoft YaHei",sans-serif;-webkit-font-smoothing:antialiased;overflow-x:clip}
a{color:inherit}
a:focus-visible,button:focus-visible,summary:focus-visible{outline:2px solid var(--acc);outline-offset:3px;border-radius:2px}
/* home: a fixed sidebar and a column of sections */
body.home{background:#f6f8fb;color:#3e4750;font-size:14.5px;line-height:1.6}
.grid{max-width:1000px;margin:0 auto;padding:48px 20px 64px;display:grid;grid-template-columns:240px minmax(0,1fr);grid-template-rows:auto 1fr;grid-template-areas:"side nav" "side main";column-gap:60px}
.side{grid-area:side;position:sticky;top:48px;align-self:start;font-size:13.5px}
.side h1{font-size:23px;line-height:1.4;font-weight:600;color:#1c2128;margin:0 0 12px}
.side img{display:block;width:100%;max-width:220px;border-radius:4px;margin:0 0 12px}
.side ul{list-style:none;margin:0 0 14px;padding:0}
.side li a{display:flex;align-items:center;gap:10px;padding:2px 0;text-decoration:none}
.side li a:hover{color:var(--acc)}
.side i{width:16px;text-align:center;color:#8a949c}
.side p{margin:0 0 12px}
.side .updated{color:#8a949c;font-size:12.5px;margin-top:28px}
.tabs{grid-area:nav;display:flex;flex-wrap:wrap;gap:6px 24px;margin:0 0 26px;font-size:14px;font-weight:600}
.tabs a{text-decoration:none;color:#1c2128;border-bottom:2px solid transparent}
.tabs a[aria-current]{border-color:var(--acc)}
.grid main{grid-area:main}
.grid section{margin:0 0 36px}
.grid h2{display:flex;justify-content:space-between;align-items:baseline;gap:12px;font-size:20px;font-weight:600;color:#1c2128;margin:0 0 12px;padding:0 0 6px;border-bottom:1px solid #e3e6ea}
.grid h2 a{font-size:13px;font-weight:400}
.grid main p{margin:0 0 10px}
.grid main b{color:#1c2128}
.grid main a{color:var(--acc);text-decoration:none}
.grid main a:hover{text-decoration:underline}
.grid main ul{list-style:none;margin:0;padding:0}
.grid main li{padding:8px 0;border-bottom:1px solid #e3e6ea}
.dated li{display:flex;gap:18px;align-items:baseline}
.dated time,.rows .yr{flex:none;color:#8a949c;font-size:13px;font-variant-numeric:tabular-nums}
.dated time{width:88px}
.rows li{display:grid;grid-template-columns:40px minmax(0,1fr);gap:16px}
.rows .yr{padding-top:2px}
.grid main li a{color:#1c2128;font-weight:600}
.grid main li a:hover{color:var(--acc);text-decoration:none}
.rows p{font-size:13.5px;margin:2px 0 0!important}
.none{color:#8a949c}
@media(max-width:760px){.grid{grid-template-columns:minmax(0,1fr);grid-template-areas:"nav" "side" "main";grid-template-rows:none;padding-top:24px}.side{position:static;margin-bottom:28px;padding-bottom:6px;border-bottom:1px solid #e3e6ea}.side .updated{margin-top:8px}.dated li{display:block}.dated time{display:block;width:auto}}
/* other pages: one narrow column */
.page{max-width:768px;margin:0 auto;padding:32px 24px 0}
.mast{display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px 24px;margin:0 0 36px;font-size:14px}
.mast .brand{font-size:16px;font-weight:700;color:var(--ink);text-decoration:none}
.mast nav{display:flex;flex-wrap:wrap;gap:6px 22px}
.mast nav a{text-decoration:none;color:#55555a;border-bottom:2px solid transparent}
.mast nav a[aria-current]{color:var(--ink);border-color:var(--acc)}
.index h1{font-size:34px;line-height:1.25;color:var(--ink);margin:0 0 12px}
.blurb{font-size:17px;color:#545452;margin:0 0 20px}
.entry{border-top:1px solid #dedede;padding:24px 0 28px}
.entry h2{font-size:24px;line-height:1.32;font-weight:650;margin:0 0 8px}
.entry h2 a{color:var(--ink);text-decoration:none}
.entry h2 a:hover{color:var(--acc)}
.entry p{margin:0 0 12px;color:#41413f}
.meta{color:var(--mut);font-size:14px}
.subscribe{border-top:1px solid #dedede;padding-top:18px;font-size:14px}
.foot{max-width:720px;width:calc(100% - 48px);margin:40px auto 0;padding:18px 0 32px;border-top:1px solid #dedede;display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px;font-size:14px;color:var(--mut)}
.foot a{text-decoration:none}
.foot a:hover{color:var(--acc)}
.foot span{display:flex;flex-wrap:wrap;gap:16px}
/* article */
article h1{font-size:34px;line-height:1.22;font-weight:700;letter-spacing:-.01em;color:#1f1f1e;margin:0}
.lede{font:italic 18px/1.5 "Iowan Old Style",Palatino,Georgia,serif;color:#64645f;margin:12px 0 16px}
:lang(zh) .lede{font-style:normal;font-family:"Songti SC","Noto Serif CJK SC","Source Han Serif SC",serif}
article .meta{display:flex;flex-wrap:wrap;gap:4px 8px;margin:14px 0 30px}
.langs{margin-left:auto;display:flex;gap:12px}
.langs a{text-decoration:none}
.langs span{color:var(--ink);font-weight:600}
article p,article ul,article ol{margin:0 0 20px}
article li{margin-bottom:6px}
article h2{font-size:25px;line-height:1.3;font-weight:665;color:var(--ink);margin:46px 0 17px}
article h3{font-size:19px;line-height:1.35;font-weight:620;color:var(--ink);margin:30px 0 14px}
article h2,article h3,.cite{scroll-margin-top:56px}
article a{text-decoration:underline;text-decoration-color:#bdbdb8;text-underline-offset:3px;overflow-wrap:anywhere}
article a:hover{text-decoration-color:var(--acc)}
article mark{background:color-mix(in srgb,var(--acc) 22%,transparent);color:inherit;padding:0 2px}
article math[display=block]{overflow-x:auto;overflow-y:hidden;margin:0 0 20px;padding:4px 0}
article blockquote{margin:0 0 22px;padding:2px 0 2px 16px;border-left:2px solid var(--acc);color:#4c4c48}
article code{font:13.5px/1.6 ui-monospace,SFMono-Regular,Menlo,monospace;background:#f4f4f1;border-radius:4px;padding:1px 5px;overflow-wrap:anywhere}
article pre{background:#f7f7f5;border-radius:8px;padding:13px 16px;overflow-x:auto}
article pre code{background:none;padding:0;overflow-wrap:normal}
article figure{margin:28px 0}
article img,article video{display:block;max-width:100%;height:auto;margin:0 auto;border-radius:6px}
article figcaption{font-size:13.5px;line-height:1.55;color:#63635f;text-align:center;margin:9px 20px 0}
article figure.miss{border:1px dashed var(--line);border-radius:8px;padding:18px 16px}
.tbl{overflow-x:auto;margin:0 0 24px}
article table{width:100%;border-collapse:collapse;font-size:14px;line-height:1.55}
article th,article td{border-bottom:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top}
article th{font-weight:600}
article hr{border:0;border-top:1px solid var(--line);margin:40px 0}
.timeline{list-style:none;margin:8px 0 26px;padding:0}
article .timeline li{display:grid;grid-template-columns:112px 9px minmax(0,1fr);column-gap:12px;margin:0;padding:0 0 12px;position:relative}
.timeline time{grid-column:1;grid-row:1;text-align:right;color:var(--mut);font-size:14px;font-variant-numeric:tabular-nums}
.timeline li::before{content:"";grid-column:2;grid-row:1;width:9px;height:9px;border-radius:50%;background:#c4c4bf;margin-top:8px;z-index:1}
.timeline li:not(:last-child)::after{content:"";position:absolute;left:128px;top:19px;bottom:-6px;width:1px;background:var(--line)}
.timeline li:last-child::before{background:var(--acc)}
.timeline span{grid-column:3;grid-row:1}
details.more{margin:36px 0;border:1px solid var(--line);border-radius:8px;padding:0 16px}
details.more>summary{cursor:pointer;padding:12px 0;font-weight:600;color:var(--ink)}
details.more[open]>summary{border-bottom:1px solid var(--line);margin-bottom:16px}
details.more h4{margin:20px 0 10px;font-size:15.5px;color:var(--ink)}
.cite{margin:48px 0 0;border-top:1px solid var(--line)}
.cite p{font-size:14px}
.cite button{font:inherit;font-size:13px;background:#fff;border:1px solid var(--line);border-radius:6px;padding:5px 12px;cursor:pointer}
.reply{margin-top:28px;font-size:14px}
/* contents: a bar on narrow screens, a rail beside the text on wide ones */
.rail{position:sticky;top:0;z-index:5;background:rgba(255,255,255,.96);border-bottom:1px solid var(--line);font-size:13px}
.rail button{all:unset;box-sizing:border-box;display:flex;justify-content:flex-end;gap:8px;width:100%;padding:9px 24px;cursor:pointer;color:var(--ink)}
.rail button b{font-weight:500;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.rail ol{display:none;list-style:none;margin:0;padding:0 24px 10px;max-height:70vh;overflow-y:auto}
.rail.open ol{display:block}
.rail a{display:block;text-decoration:none;color:#55554f;line-height:1.35;padding:5px 0 5px 10px;border-left:2px solid transparent}
.rail li.sub a{padding-left:22px;color:#7c7c76}
.rail a.on{color:var(--acc);border-left-color:var(--acc)}
@media(min-width:1180px){.rail{position:fixed;top:50%;transform:translateY(-50%);left:calc(50% + 392px);width:178px;background:none;border:0}.rail button{display:none}.rail ol{display:block;padding:0;max-height:84vh}}
@media(max-width:520px){article h1{font-size:27px}.index h1{font-size:28px}article .timeline li{grid-template-columns:76px 9px minmax(0,1fr);column-gap:10px}.timeline li:not(:last-child)::after{left:90px}.timeline time{font-size:13px}.langs{margin-left:0;width:100%}}
"""

JS = """<script>
addEventListener('DOMContentLoaded',()=>{
const rail=document.getElementById('rail');
if(rail){const links=[...rail.querySelectorAll('a')],heads=links.map(a=>document.getElementById(decodeURIComponent(a.hash.slice(1)))),crumb=rail.querySelector('b'),button=rail.querySelector('button');
const mark=()=>{let k=0;heads.forEach((h,i)=>{if(h&&i&&h.getBoundingClientRect().top<140)k=i});links.forEach((a,i)=>a.classList.toggle('on',i===k));crumb.textContent=links[k].textContent};
button.addEventListener('click',()=>button.setAttribute('aria-expanded',rail.classList.toggle('open')));
links.forEach(a=>a.addEventListener('click',()=>rail.classList.remove('open')));
addEventListener('scroll',mark,{passive:true});mark()}
const copy=document.getElementById('copy-bib');
if(copy)copy.addEventListener('click',()=>navigator.clipboard.writeText(document.getElementById('bib').textContent).then(()=>copy.textContent=copy.dataset.done));
});
</script>
"""

def page(title, body, desc="", code="en", cls="", head=""):
    return f"""<!DOCTYPE html>
<html lang="{LANGS[code][2]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="alternate" type="application/rss+xml" title="{AUTHOR}" href="{SITE_URL}/feed.xml">
{head}<style>{CSS}</style>
<script data-goatcounter="https://xuyangzz.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</head>
<body class="{cls}" id="top">
{body}
{JS}</body>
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

def long_date(iso, code="en"):
    d = datetime.date.fromisoformat(iso)
    return f"{d.year} 年 {d.month} 月 {d.day} 日" if code == "zh" else f"{d:%B} {d.day}, {d.year}"

def short_date(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d:%b} {d.day}, {d.year}"

def clip(text, limit=200):
    """Shorten a first paragraph for the lists without stopping inside a word."""
    if len(text) <= limit:
        return text
    cut = text[:limit]
    stop = max(cut.rfind(m) for m in ("。", "！", "？", ". ", "! ", "? "))
    if stop > limit // 3:
        return cut[:stop + 1]
    soft = max(cut.rfind(m) for m in (" ", "，", "；", "、"))
    return cut[:soft if soft > 0 else limit].rstrip(" ,;，；、") + "…"


def minutes(md):
    """Reading time of the text itself; folded details and code are left out."""
    text = re.sub(r"<details[\s\S]*?</details>|```[\s\S]*?```|<[^>]+>|\]\([^)]*\)", " ", md)
    chinese = len(re.findall(r"[\u4e00-\u9fff]", text))
    words = len(re.findall(r"[A-Za-z0-9]+", text))
    return max(1, round(chinese / 400 + words / 230))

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

def mast(current=""):
    links = "".join(f'<a href="../{s["url"]}/"{" aria-current=page" if s["url"] == current else ""}>{html.escape(s["title"])}</a>'
                    for s in SECTIONS)
    return f'<header class="mast"><a class="brand" href="../">{AUTHOR}</a><nav>{links}</nav></header>'

def foot(code="en"):
    others = "".join(f'<a href="{u if "//" in u else "../" + u}">{n}</a>' for n, u, _ in LINKS)
    return f'<footer class="foot"><a href="../">{AUTHOR} ↗</a><span>{others}<a href="#top">{UI[code]["top"]}</a></span></footer>'

def shown(note):
    """The version that lists and the feed point to: English if there is one."""
    return note["versions"].get("en", note["versions"][note["lang"]])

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

                def version(p, m, text, suffix=""):
                    return {"path": p, "md": text, "meta": m, "title": note_title(m, text, path),
                            "url": f'{sec["url"]}/{path.stem}{suffix}.html', "old": f"{folder}/{path.stem}{suffix}.html"}

                note = {"section": sec, "lang": code, "date": note_date(meta, path), "versions": {code: version(path, meta, md)}}
                translation = path.with_name(f"{path.stem}.{other}.md")
                if translation.is_file():
                    note["versions"][other] = version(translation, *read_note(translation), suffix=f".{other}")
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
    """Links between the two languages of a note; nothing when there is only one."""
    if len(note["versions"]) < 2:
        return ""
    parts = []
    for c, v in sorted(note["versions"].items(), key=lambda kv: kv[0] != note["lang"]):
        name = LANGS[c][1]
        href = quote(pathlib.Path(v["url"]).name)
        parts.append(f'<span aria-current="page">{name}</span>' if c == code
                     else f'<a href="{href}" hreflang="{LANGS[c][2]}">{name}</a>')
    return f'<span class="langs">{"".join(parts)}</span>'

def redirect(old, new):
    """A stub at an address that was published before."""
    target = "../" + quote(new)
    (OUT / old).parent.mkdir(parents=True, exist_ok=True)
    (OUT / old).write_text(f'<!DOCTYPE html>\n<meta charset="utf-8">\n<title>Moved</title>\n'
                           f'<link rel="canonical" href="{SITE_URL}/{quote(new)}">\n'
                           f'<script>location.replace("{target}"+location.hash)</script>\n'
                           f'<meta http-equiv="refresh" content="0; url={target}">\n'
                           f'<a href="{target}">This page has moved.</a>\n', encoding="utf-8")

def build_version(note, code, index):
    v, ui = note["versions"][code], UI[code]
    art = render(obsidian(v["md"], v["path"], index, code))
    # drop a hand-written contents section; the rail replaces it
    art = re.sub(r'<h2 id="(?:目-录|contents)">.*?</h2>\s*<ul>.*?</ul>\s*', '', art, count=1, flags=re.S)
    # the header built below replaces the title heading
    art = re.sub(r"\A\s*<h1[^>]*>.*?</h1>\s*", "", art, flags=re.S)
    outline = re.sub(r"<details[\s\S]*?</details>", "", art)
    plain = re.search(r"<p>(.*?)</p>", outline, re.S)
    first = clip(html.unescape(re.sub(r"<[^>]+>", "", plain[1]))) if plain else ""
    v["summary"] = v["meta"].get("summary") or v["meta"].get("subtitle") or first
    v["minutes"] = minutes(v["md"])
    lede = f'<p class="lede">{html.escape(v["meta"]["subtitle"])}</p>\n' if v["meta"].get("subtitle") else ""
    header = (f'<h1>{html.escape(v["title"])}</h1>\n{lede}<div class="meta"><time datetime="{note["date"]}">'
              f'{long_date(note["date"], code)}</time>·<span>{ui["read"].format(v["minutes"])}</span>·<span>{AUTHOR}</span>'
              f'{switcher(note, code)}</div>\n')

    url = f'{SITE_URL}/{quote(v["url"])}'
    tail = ""
    if note["section"]["feed"]:
        day = datetime.date.fromisoformat(note["date"])
        key = f'xuyangzz{day.year}' + re.sub(r"[^a-z0-9]", "", v["path"].stem.split(".")[0].lower())
        bib = (f"@misc{{{key},\n  author = {{{AUTHOR}}},\n  title  = {{{{{v['title']}}}}},\n  year   = {{{day.year}}},\n"
               f"  month  = {day.strftime('%b').lower()},\n  url    = {{{url}}}\n}}")
        tail = (f'<section class="cite" id="cite"><h2>{ui["cite"]}</h2>\n'
                f'<pre><code id="bib">{html.escape(bib)}</code></pre>\n'
                f'<button type="button" id="copy-bib" data-done="{ui["done"]}">{ui["copy"]}</button></section>\n'
                f'<p class="reply"><a href="https://x.com/intent/post?text={quote(v["title"])}&amp;url={quote(url)}">{ui["reply"]}</a></p>\n')

    heads = re.findall(r'<h([23]) id="([^"]+)">(.*?)</h\1>', outline, re.S)
    rail = ""
    if len(heads) >= 3:
        items = f'<li><a href="#top">{ui["intro"]}</a></li>' + "".join(
            f'<li class="{"sub" if n == "3" else "major"}"><a href="#{i}">{re.sub(r"<[^>]+>", "", t)}</a></li>' for n, i, t in heads)
        if tail:
            items += f'<li class="major"><a href="#cite">{ui["cite"]}</a></li>'
        rail = (f'<nav class="rail" id="rail" aria-label="{ui["contents"]}"><button type="button" aria-expanded="false">'
                f'<b>{ui["intro"]}</b><span aria-hidden="true">⌄</span></button><ol>{items}</ol></nav>\n')

    body = (f'{rail}<div class="page">\n{mast(note["section"]["url"])}\n<article>\n{header}{art}\n{tail}</article>\n</div>\n{foot(code)}')
    (OUT / v["url"]).parent.mkdir(parents=True, exist_ok=True)
    (OUT / v["url"]).write_text(page(f'{v["title"]} · {AUTHOR}', body, v["summary"], code), encoding="utf-8")
    if v["old"] != v["url"]:
        redirect(v["old"], v["url"])

def index_page(sec, mine):
    entries = "".join(
        f'<div class="entry"><h2{lang(v["title"])}><a href="../{quote(v["url"])}">{html.escape(v["title"])}</a></h2>'
        f'<p{lang(v["summary"])}>{html.escape(v["summary"])}</p>'
        f'<div class="meta"><time datetime="{n["date"]}">{long_date(n["date"])}</time> · {v["minutes"]} min read · {AUTHOR}</div></div>\n'
        for n in mine for v in [shown(n)]) or '<div class="entry"><p>Nothing here yet.</p></div>\n'
    more = '<p class="subscribe"><a href="../feed.xml">Subscribe via RSS</a></p>\n' if sec["feed"] else ""
    body = (f'<div class="page index">\n{mast(sec["url"])}\n<main>\n<h1>{html.escape(sec["title"])}</h1>\n'
            f'<p class="blurb">{html.escape(sec["blurb"])}</p>\n{entries}{more}</main>\n</div>\n{foot()}')
    (OUT / sec["url"]).mkdir(exist_ok=True)
    (OUT / sec["url"] / "index.html").write_text(
        page(f'{sec["title"]} · {AUTHOR}', body, sec["blurb"]), encoding="utf-8")
    if sec["dir"] != sec["url"]:
        redirect(f'{sec["dir"]}/index.html', f'{sec["url"]}/index.html')

def home_page(notes):
    by = {s["url"]: [n for n in notes if n["section"] is s] for s in SECTIONS}

    def dated(mine):
        return '<ul class="dated">' + "".join(
            f'<li><time datetime="{n["date"]}">{short_date(n["date"])}</time><a{lang(v["title"])} href="{quote(v["url"])}">{html.escape(v["title"])}</a></li>'
            for n in mine for v in [shown(n)]) + "</ul>"

    def rows(mine):
        return '<ul class="rows">' + "".join(
            f'<li><span class="yr">{n["date"][:4]}</span><div><a{lang(v["title"])} href="{quote(v["url"])}">{html.escape(v["title"])}</a>'
            f'<p{lang(v["summary"])}>{html.escape(v["summary"])}</p></div></li>' for n in mine for v in [shown(n)]) + "</ul>"

    sections = f'<section id="about"><h2>About</h2>{ABOUT}</section>\n'
    for sec in SECTIONS:
        mine = by[sec["url"]]
        listing = (rows(mine) if sec["url"] == "projects" else dated(mine[:5])) if mine else '<p class="none">Nothing here yet.</p>'
        more = f'<a href="{sec["url"]}/">All →</a>' if mine else ""
        sections += f'<section id="{sec["url"]}"><h2>{html.escape(sec["title"])}{more}</h2>\n{listing}</section>\n'

    photo = f'<img src="{PHOTO}" alt="{AUTHOR}">\n' if (ROOT / PHOTO).is_file() else ""
    links = "".join(f'<li><a href="{u}"><i class="{icon}" aria-hidden="true"></i>{n}</a></li>' for n, u, icon in LINKS)
    today = long_date(datetime.date.today().isoformat())
    tabs = '<a href="./" aria-current="page">Home</a>' + "".join(f'<a href="{s["url"]}/">{html.escape(s["title"])}</a>' for s in SECTIONS)
    body = (f'<div class="grid">\n<nav class="tabs">{tabs}</nav>\n'
            f'<aside class="side">\n<h1>{AUTHOR}</h1>\n{photo}<ul>{links}</ul>\n<p>{html.escape(BIO)}</p>\n'
            f'<p class="updated">Last updated {today}.</p>\n</aside>\n<main>\n{sections}</main>\n</div>')
    head = f'<link rel="stylesheet" href="{ICONS}">\n'
    (OUT / "index.html").write_text(page(AUTHOR, body, BIO, cls="home", head=head), encoding="utf-8")

def light_only(svg):
    """The site has one, light, look: drop the dark-mode rules from a diagram."""
    while m := re.search(r"@media\s*\(\s*prefers-color-scheme\s*:\s*dark\s*\)\s*\{", svg):
        depth, i = 1, m.end()
        while i < len(svg) and depth:
            depth += {"{": 1, "}": -1}.get(svg[i], 0)
            i += 1
        svg = svg[:m.start()] + svg[i:]
    return svg

def feed(notes):
    items = []
    for n in (n for n in notes if n["section"]["feed"]):
        v = shown(n)
        link = f'{SITE_URL}/{quote(v["url"])}'
        # The address an entry was first published under stays its identity.
        guid = f'{SITE_URL}/{quote(v["old"])}'
        when = datetime.datetime.fromisoformat(n["date"] + "T12:00:00+00:00")
        items.append(f'<item><title>{html.escape(v["title"])}</title><link>{link}</link><guid isPermaLink="false">{guid}</guid>'
                     f'<pubDate>{email.utils.format_datetime(when)}</pubDate>'
                     f'<category>{html.escape(n["section"]["title"])}</category>'
                     f'<description>{html.escape(v["summary"])}</description></item>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
            f'<title>{AUTHOR}</title><link>{SITE_URL}/</link><description>{html.escape(BIO)}</description>\n'
            + "\n".join(items) + "\n</channel></rss>\n")

def main():
    notes, index = collect()
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    if (ROOT / "images").is_dir():
        shutil.copytree(ROOT / "images", OUT / "images")
        for f in (OUT / "images").rglob("*.svg"):
            f.write_text(light_only(f.read_text(encoding="utf-8")), encoding="utf-8")
    for n in notes:
        for code in n["versions"]:
            build_version(n, code, index)
    for sec in SECTIONS:
        index_page(sec, [n for n in notes if n["section"] is sec])
    home_page(notes)
    (OUT / "feed.xml").write_text(feed(notes), encoding="utf-8")
    print(f"built {len(notes)} note(s) into {OUT.name}/")

if __name__ == "__main__":
    main()
