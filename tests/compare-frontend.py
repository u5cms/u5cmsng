#!/usr/bin/env python3
"""Compare visitor pages of a classic (12.10.x) and an NG installation that use
the same database. Both outputs are decoded (Windows-1252 / UTF-8), HTML
entities are resolved and deliberate, documented differences are normalised
away. Usage:

    compare-frontend.py CLASSIC_URL NG_URL [--names a,b] [--show N] [--db NAME] [--dbuser USER] [--langs de,en,fr]
                        [--queries "c=_search&l=de&q=x c=_sitemap&l=en"] [--login user:password]

Exit status 1 when a page differs.
"""
import difflib, html, re, subprocess, sys, urllib.error, urllib.request, urllib.parse

COOKIES = {}

def sign_in(base, login):
    """Backend sign-in through the classic handler; the session cookies also open protected pages."""
    user, pw = login.split(":", 1)
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k): return None
    opener = urllib.request.build_opener(NoRedirect)
    data = urllib.parse.urlencode({"u": user, "p": pw}).encode()
    try:
        r = opener.open(urllib.request.Request(base + "/loginsave.php?u=u5admin", data=data), timeout=60)
        headers = r.headers.get_all("Set-Cookie") or []
    except urllib.error.HTTPError as e:
        headers = e.headers.get_all("Set-Cookie") or []
    jar = {}
    for h in headers:
        k, _, v = h.split(";", 1)[0].partition("=")
        jar[k.strip()] = v.strip()
    if not jar.get("u") or not jar.get("p"): raise SystemExit("sign-in failed on " + base)
    COOKIES[base] = "; ".join(k + "=" + v for k, v in jar.items())

def fetch(url):
    headers = {"Accept-Language": "de"}
    for base, cookie in COOKIES.items():
        if url.startswith(base): headers["Cookie"] = cookie
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read()
        ctype = r.headers.get("Content-Type", "")
    enc = "utf-8" if "utf-8" in ctype.lower() else "cp1252"
    return raw.decode(enc, errors="replace")

# Responsive layout (object cssresponsive "on"): NG adds a class, two stylesheets and the
# navigation bar, replaces the classic mobile script by a stub and writes media sizes as
# preferred maximum sizes. Wide windows render pixel-identically (tests/ng-responsive-browser.py).
RESPONSIVE = [
    (r'<html class="u5r"', "<html"),
    (r'<meta name="theme-color" content="[^"]*" media="[^"]*">', ""),
    (r'<link rel="stylesheet" href="css/u5ng-responsive\.css\?\d*" media="[^"]*">(<link rel="stylesheet" href="r/cssresponsive\.css\?\d*">|<style>.*?</style>)', ""),
    (r'<input type="checkbox" id="u5r-toggle".*?</nav><script>.*?</script>', ""),
    (r'<script>/\* u5CMS NG: small screens are laid out by r/cssresponsive\.css \*/.*?</script>', "<MOBILESCRIPT>"),
    (r'<script src="r/jsmobilespecific\.css\?\d+"></script>', "<MOBILESCRIPT>"),
    (r'style="width:min\(100%,(\d+)px\);height:auto;aspect-ratio:\d+/(\d+)"', r'style="width:\1px;height:\2px"'),
    (r'style="width:min\(100%,(\d+)px\);height:(\d+)px"', r'style="width:\1px;height:\2px"'),
    (r' class="u5-video-frame" style="width:\d+px;height:\d+px"', ""),
]

DROP = RESPONSIVE + [
    (r'<script charset="windows-1252"', "<script"),             # local scripts keep the encoding they were read with
    (r"<!-- This site runs with u5CMS[^>]*-->", ""),
    (r'<div id="u5clkycrnr".*?</div>', ""),
    (r"<script>if\(!opener&&top===self\).*?</script><script defer src=\"js/u5-background-work.js\"></script>", ""),
    (r'<meta http-equiv="Content-Type" content="text/html; charset=WINDOWS-1252" />', '<meta charset="UTF-8" />'),
    (r'<script>/\* u5CMS NG: forms post Windows-1252 to the classic handlers \*/.*?</script>', ""),
    (r' accept-charset="windows-1252"', ""),
    (r'(<form\b[^>]*\baction="formsave\.php\?[^"]*?)&g=\d+"', r'\1"'),   # a form says when it was drawn (the number of the last rename)
    (r'<embed src="m/mediaplayer.swf"[^>]*/>', ""),          # Flash fallback not emitted by NG
    (r"</html><!---->", "</html><!--"),                         # throttle page: mail marker depends on request order
    (r"http://127\.0\.0\.1:\d+/", "http://HOST/"),
    (r"df\.php\?([^\"']*?)f=[0-9a-f]{40}_URL", r"df.php?\1f=HASH_URL"),
    (r"\?t=\d+", "?t=T"), (r"&t=\d+", "&t=T"), (r"\?\d{9,10}\"", "?T\""),
]

# Differences that also exist between two classic installations: address, time stamps.
VOLATILE = [
    (r"<script>if\(!opener&&top===self\).*?</script><script defer src=\"js/u5-background-work.js\"></script>", ""),   # pending background work
    (r"</html><!---->", "</html><!--"),                         # throttle page: mail marker depends on request order
    (r"http://127\.0\.0\.1:\d+", "http://HOST"),
    (r"<!-- This site runs with u5CMS[^>]*-->\s*", ""),          # version comment (copy-over from an older release)
] + DROP[-4:]
EXACT = False

def norm(s):
    if EXACT:                                                   # both sides classic: byte-identical apart from address and time
        for a, b in VOLATILE:
            s = re.sub(a, b, s, flags=re.S)
        return s.rstrip()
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
    db, dbuser, langs = "u5legacy", None, None
    queries = None
    login = None
    args = sys.argv[3:]
    while args:
        k = args.pop(0)
        if k == "--names": names = args.pop(0).split(",")
        elif k == "--show": show = int(args.pop(0))
        elif k == "--db": db = args.pop(0)
        elif k == "--dbuser": dbuser = args.pop(0)
        elif k == "--langs": langs = args.pop(0).split(",")
        elif k == "--queries": queries = args.pop(0).split(" ")
        elif k == "--login": login = args.pop(0)
        elif k == "--exact":
            global EXACT
            EXACT = True
    if queries is not None:
        names = []
    elif names is None:
        cmd = ["mariadb", "-N"] + (["-u" + dbuser, "-h127.0.0.1"] if dbuser else []) + [db, "-e",
            "SELECT name FROM resources WHERE deleted!=1 AND typ NOT IN ('c') ORDER BY name"]
        out = subprocess.check_output(cmd).decode()
        names = [n for n in out.split("\n") if n]
    if login:
        sign_in(a, login); sign_in(b, login)
    if langs is None:
        cmd = ["mariadb", "-N"] + (["-u" + dbuser, "-h127.0.0.1"] if dbuser else []) + [db, "-e", "SELECT lan1na,lan2na,lan3na,lan4na,lan5na FROM languages"]
        langs = [c for c in subprocess.check_output(cmd).decode().strip().split("\t") if c and c != "NULL"] or ["de"]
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
    print(f"{total - bad}/{total} identical" + (" (exact)" if EXACT else " after normalisation"))
    sys.exit(1 if bad else 0)

main()
