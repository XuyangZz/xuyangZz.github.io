#!/usr/bin/env python3
"""Build the XuyangZz blog.

Write each post as posts/<name>.md, starting with:

---
title: 文章标题
date: 2026-12-11
---

Then run `python3 build.py` (needs pandoc). It writes posts/<name>.html
and the homepage index.html. Put pictures in images/ and link them as
../images/<file>.png from the post.
"""
import html, pathlib, re, subprocess

ROOT = pathlib.Path(__file__).resolve().parent
INTRO = "这里记录我的思考：技术、学习，和生活里慢慢想明白的事。"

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
.back{display:inline-block;font-size:15px;color:var(--mut);margin-bottom:36px}
.back:hover{color:var(--acc)}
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

def page(title, body, desc=""):
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@500;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
{body}
<footer>© {YEAR} XuyangZz</footer>
</div>
</body>
</html>
"""

def read_post(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    meta = dict(l.split(":", 1) for l in m.group(1).splitlines() if ":" in l)
    meta = {k.strip(): v.strip() for k, v in meta.items()}
    return meta, text[m.end():]

def render(md):
    out = subprocess.run(["pandoc", "-f", "gfm", "-t", "html5", "--wrap=none"],
                         input=md, capture_output=True, text=True, check=True).stdout
    out = re.sub(r"<table>", '<div class="tbl"><table>', out)
    out = out.replace("</table>", "</table></div>")
    out = re.sub(r'<p><img src="([^"]*)" alt="([^"]*)" /></p>',
                 lambda m: f'<figure><img loading="lazy" onerror="this.parentNode.classList.add(\'miss\');this.remove()" src="{m[1]}" alt="{m[2]}"><figcaption>{m[2]}</figcaption></figure>', out)
    return out

posts = []
for p in sorted((ROOT / "posts").glob("*.md")):
    meta, md = read_post(p)
    posts.append((meta["date"], meta["title"], p.stem, md))
posts.sort(reverse=True)
YEAR = max([d[:4] for d, *_ in posts] or ["2026"])

for date, title, slug, md in posts:
    art = render(md)
    # drop the hand-written 目录 section; the sidebar replaces it
    art = re.sub(r'<h2 id="目-录">.*?</h2>\s*<ul>.*?</ul>\s*', '', art, count=1, flags=re.S)
    heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', art)
    toc = ""
    if len(heads) >= 3:
        links = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in heads)
        toc = f'<details class="toc" id="toc"><summary>目录</summary><nav aria-label="目录"><ol>{links}</ol></nav></details>\n' + TOC_JS
    body = f'<a class="back" href="../">← XuyangZz</a>\n<article>\n{art}\n</article>'
    body = body.replace("</h1>", f'</h1>\n<p class="meta">{date}</p>', 1)
    body = body.replace("<h2", toc + "<h2", 1)
    (ROOT / "posts" / f"{slug}.html").write_text(page(f"{title} · XuyangZz", body, title), encoding="utf-8")

items = []
for year in sorted({d[:4] for d, *_ in posts}, reverse=True):
    rows = "".join(f'<li><a href="posts/{s}.html"><time datetime="{d}">{d[5:].replace("-", "/")}</time><span>{html.escape(t)}</span></a></li>'
                   for d, t, s, _ in posts if d.startswith(year))
    items.append(f'<h2 class="yr">{year}</h2><ul class="list">{rows}</ul>')
home = f"""<header style="margin-bottom:56px">
<h1 class="name"><a href="./">XuyangZz</a></h1>
<p class="intro">{INTRO}</p>
<a class="gh" href="https://github.com/XuyangZz">GitHub</a>
</header>
<main>
{''.join(items)}
</main>"""
(ROOT / "index.html").write_text(page("XuyangZz", home, INTRO), encoding="utf-8")
print(f"built {len(posts)} post(s)")
