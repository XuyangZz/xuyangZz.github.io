#!/usr/bin/env python3
"""Smoke test: build the blog, serve it, check every page, local link and anchor."""
import functools, html.parser, http.server, pathlib, subprocess, sys, threading, urllib.request
from urllib.parse import quote, unquote, urlsplit

ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = ROOT / "_site"


class Page(html.parser.HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links, self.ids = [], set()
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(a["id"])
        self.links += [a[k] for k in ("href", "src", "poster") if a.get(k)]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


build = subprocess.run([sys.executable, str(ROOT / "build.py")], capture_output=True, text=True)
print(build.stdout + build.stderr, end="")
if build.returncode:
    sys.exit("FAIL: build")

errors = [line for line in build.stdout.splitlines() if line.startswith("::warning::")]
pages = {p.resolve(): Page(p) for p in OUT.rglob("*.html")}
for path, page in pages.items():
    for link in page.links:
        u = urlsplit(link)
        if u.scheme or u.netloc:
            continue  # external links are not checked
        target = (path.parent / unquote(u.path)).resolve() if u.path else path
        if target.is_dir():
            target = target / "index.html"
        where = f"{path.relative_to(OUT)}: {unquote(link)}"
        if not target.is_file():
            errors.append(f"missing file  {where}")
        elif u.fragment and target in pages and unquote(u.fragment) not in pages[target].ids:
            errors.append(f"missing anchor  {where}")

server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(OUT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
urls = [p.relative_to(OUT).as_posix() for p in pages] + ["feed.xml"]
for url in urls:
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{server.server_port}/{quote(url)}").read()
    except OSError as e:
        errors.append(f"HTTP  {url}: {e}")
server.shutdown()

print("\n".join(errors))
print(f"{'FAIL' if errors else 'PASS'}: {len(pages)} pages, {len(errors)} problem(s)")
sys.exit(1 if errors else 0)
