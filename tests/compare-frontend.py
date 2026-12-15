#!/usr/bin/env python3
"""Compare visitor pages of a classic (12.10.x) and an NG installation that use
the same database. Both outputs are decoded (Windows-1252 / UTF-8), HTML
entities are resolved and deliberate, documented differences are normalised
away. Usage:

    compare-frontend.py CLASSIC_URL NG_URL [--names a,b] [--show N] [--db NAME] [--dbuser USER] [--langs de,en,fr]
                        [--queries "c=_search&l=de&q=x c=_sitemap&l=en"]

Exit status 1 when a page differs.
"""
import difflib, html, re, subprocess, sys, urllib.request, urllib.parse

def fetch(url):
    req = urllib.request.Request(url, headers={"Accept-Language": "de"})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read()
        ctype = r.headers.get("Content-Type", "")
    enc = "utf-8" if "utf-8" in ctype.lower() else "cp1252"
    return raw.decode(enc, errors="replace")

DROP = [
    (r'<script charset="windows-1252"', "<script"),             # local scripts keep the encoding they were read with
    (r"<!-- This site runs with u5CMS[^>]*-->", ""),
    (r'<div id="u5clkycrnr".*?</div>', ""),
    (r"<script>if\(!opener&&top===self\).*?</script><script defer src=\"js/u5-background-work.js\"></script>", ""),
    (r'<meta http-equiv="Content-Type" content="text/html; charset=WINDOWS-1252" />', '<meta charset="UTF-8" />'),
    (r'<script>/\* u5CMS NG: forms post Windows-1252 to the classic handlers \*/.*?</script>', ""),
    (r' accept-charset="windows-1252"', ""),
    (r'<embed src="m/mediaplayer.swf"[^>]*/>', ""),          # Flash fallback not emitted by NG
    (r"</html><!---->", "</html><!--"),                         # throttle page: mail marker depends on request order
    (r"http://127\.0\.0\.1:\d+/", "http://HOST/"),
    (r"\?t=\d+", "?t=T"), (r"&t=\d+", "&t=T"), (r"\?\d{9,10}\"", "?T\""),
]

def norm(s):
    s = html.unescape(s)
    for a, b in DROP:
        s = re.sub(a, b, s, flags=re.S)
    s = s.replace("\r", "")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n\s*", "\n", s)
    return s.strip()

def main():
    a, b = sys.argv[1].rstrip("/"), sys.argv[2].rstrip("/")
    names = None
    show = 0
    db, dbuser, langs = "u5legacy", None, ["de", "en", "fr"]
    queries = None
    args = sys.argv[3:]
    while args:
        k = args.pop(0)
        if k == "--names": names = args.pop(0).split(",")
        elif k == "--show": show = int(args.pop(0))
        elif k == "--db": db = args.pop(0)
        elif k == "--dbuser": dbuser = args.pop(0)
        elif k == "--langs": langs = args.pop(0).split(",")
        elif k == "--queries": queries = args.pop(0).split(" ")
    if queries is not None:
        names = []
    elif names is None:
        cmd = ["mariadb", "-N"] + (["-u" + dbuser, "-h127.0.0.1"] if dbuser else []) + [db, "-e",
            "SELECT name FROM resources WHERE deleted!=1 AND typ NOT IN ('c') ORDER BY name"]
        out = subprocess.check_output(cmd).decode()
        names = [n for n in out.split("\n") if n]
    bad = 0; total = 0
    todo = ["index.php?c=" + urllib.parse.quote(n) + "&l=" + l for n in names for l in langs] + ["index.php?" + q for q in (queries or [])]
    for q in todo:
        if True:
            total += 1
            try:
                x, y = norm(fetch(a + "/" + q)), norm(fetch(b + "/" + q))
            except Exception as e:
                print(f"ERR  {q}: {e}"); bad += 1; continue
            if x == y:
                continue
            bad += 1
            ratio = difflib.SequenceMatcher(None, x, y).quick_ratio()
            print(f"DIFF {q}  similarity={ratio:.3f}")
            if show:
                d = list(difflib.unified_diff(x.split("\n"), y.split("\n"), "classic", "ng", n=0, lineterm=""))
                print("\n".join(d[:show]))
    print(f"{total - bad}/{total} identical after normalisation")
    sys.exit(1 if bad else 0)

main()
