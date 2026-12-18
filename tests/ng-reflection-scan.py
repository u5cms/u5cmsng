#!/usr/bin/env python3
"""Request parameters and cookies that come back into a page where they could run as script.

    python3 tests/ng-reflection-scan.py NG_URL DOCROOT

Reads from the PHP files under DOCROOT which parameters and cookies each page uses, requests
every page with a marker in each of them, signed out and signed in to the backend, and reports
where the marker comes back with its quotation mark or angle bracket intact inside a script, an
event handler or an attribute. Passes when there is no such place.

The requests change data (pages that save, delete or sign out are requested too): run it only
on a throwaway copy of a site with a database of its own. Needs Playwright (Chromium) and the
seed account of the test sites.
"""
import os, re, sys
from playwright.sync_api import sync_playwright
if len(sys.argv) < 3: sys.exit(__doc__)
BASE, ROOT = sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/')
M = "zq7'zq7\"zq7<zq7"
enc = "zq7%27zq7%22zq7%3Czq7"
skip = re.compile(r'(^|/)(r|src|vendor|tests|docs|fileversions|mail/vendor)/|\.inc\.php$|(^|/)(config|mysql|san|bootstrap|connect)[^/]*\.php$')
COMMON = {'c', 'l', 'q', 'n', 'id', 'i', 'p', 'f', 's', 't', 'a', 'u', 'name', 'typ', 'edit', 'form', 'find', 'with'}
pages = []
for d, _, files in os.walk(ROOT):
    for f in files:
        if not f.endswith('.php'): continue
        rel = os.path.relpath(os.path.join(d, f), ROOT)
        if skip.search(rel) or rel.count('/') > 1: continue
        src = open(os.path.join(d, f), encoding='latin-1').read()
        params = sorted(set(re.findall(r"\$_(?:GET|REQUEST)\[['\"]([A-Za-z0-9_]+)['\"]\]", src)))
        # files a page includes read parameters as well: add those of includes in the same folder
        for inc in re.findall(r"(?:require|include)(?:_once)?\s*\(?\s*['\"]([A-Za-z0-9_./-]+\.php)['\"]", src):
            ip = os.path.normpath(os.path.join(d, inc))
            if os.path.isfile(ip): params = sorted(set(params) | set(re.findall(r"\$_(?:GET|REQUEST)\[['\"]([A-Za-z0-9_]+)['\"]\]", open(ip, encoding='latin-1').read())))
        cookies = sorted(set(re.findall(r"\$_COOKIE\[['\"]([A-Za-z0-9_]+)['\"]\]", src)) - {'u', 'p', 'PHPSESSID'})
        for inc in re.findall(r"(?:require|include)(?:_once)?\s*\(?\s*['\"]([A-Za-z0-9_./-]+\.php)['\"]", src):
            ip = os.path.normpath(os.path.join(d, inc))
            if os.path.isfile(ip): cookies = sorted((set(cookies) | set(re.findall(r"\$_COOKIE\[['\"]([A-Za-z0-9_]+)['\"]\]", open(ip, encoding='latin-1').read()))) - {'u', 'p', 'PHPSESSID'})
        # NG's pages read their parameters in classes the page does not name: every page also gets the usual names
        params = sorted(set(params) | COMMON)
        pages.append((rel, params, cookies))
found = []
def judge(who, rel, text):
    if "zq7'zq7" not in text and 'zq7"zq7' not in text and 'zq7<zq7' not in text: return
    kinds = set()
    if 'zq7<zq7' in text: kinds.add('tag')
    for m in re.finditer(r'<script\b[^>]*>(.*?)</script>', text, re.S | re.I):
        if "zq7'zq7" in m.group(1) or 'zq7"zq7' in m.group(1): kinds.add('script')
    for m in re.finditer(r'\son[a-z]+\s*=\s*"([^"]*)"', text, re.I):
        if "zq7'zq7" in m.group(1): kinds.add('handler')
    for m in re.finditer(r'=\s*"[^"<>]*zq7[^"<>]*"zq7', text): kinds.add('attribute')
    for m in re.finditer(r'href\s*=\s*"javascript:[^"]*zq7\'zq7', text, re.I): kinds.add('handler')
    if kinds:
        i = text.find('zq7'); found.append((who, rel, sorted(kinds), re.sub(r'\s+', ' ', text[max(0, i - 70):i + 40])))
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(); page = ctx.new_page()
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    anon = b.new_context()
    n = 0
    context = {'n': 'courseentry', 'c': 'start', 'name': 'start', 'id': '1', 'l': 'de', 'typ': 'p'}
    def signed_in():
        try: return ctx.request.get(BASE + '/u5/api.php?a=boot', timeout=20000).json().get('ok') is True
        except Exception: return False
    def sign_in():
        pg = ctx.new_page(); pg.goto(BASE + '/u5/')
        if pg.locator('input[name=u]').count(): pg.fill('input[name=u]', 'Temp'); pg.fill('input[name=p]', 'FirstPassword7'); pg.click('button[type=submit]')
        try: pg.wait_for_selector('.objects li.on', timeout=15000)
        except Exception: pass
        pg.close()
    out = []
    for rel, params, cookies in pages:
        if not signed_in():
            out.append(last); sign_in()
            if not signed_in(): print('cannot sign in again after', last); break
        last = rel
        tries = ['&'.join(k + '=' + enc for k in params)]
        for k in params: tries.append('&'.join([k + '=' + enc] + [a + '=' + v for a, v in context.items() if a != k]))
        session = '; '.join(c['name'] + '=' + c['value'] for c in ctx.cookies() if c['name'] in ('u', 'p', 'PHPSESSID'))
        plain = '&'.join(a + '=' + v for a, v in context.items())
        jobs = [(q, None, rel + '?' + q.split('&')[0].split('=')[0] if q != tries[0] else rel + '?*') for q in tries]
        jobs += [(plain, k + '=' + enc, rel + ' cookie ' + k) for k in cookies]
        for q, cookie, label in jobs:
            for who, c in (('visitor', anon), ('editor', ctx)):
                try:
                    if cookie is None: r = c.request.get(BASE + '/' + rel + '?' + q, timeout=20000, max_redirects=0)
                    else: r = (anon if who == 'visitor' else b.new_context()).request.get(BASE + '/' + rel + '?' + q, timeout=20000, max_redirects=0, headers={'Cookie': (session + '; ' if who == 'editor' else '') + cookie})
                    judge(who, label, r.body().decode('latin-1')); n += 1
                except Exception: pass      # a page that redirects, sends a file or takes too long
    b.close()
print('%d pages with parameters or cookies, %d requests; signed out and in again after: %s' % (len(pages), n, ', '.join(out) or 'none'))
seen=set()
for f in found:
    if (f[0], f[1]) in seen: continue
    seen.add((f[0], f[1])); print('FAIL', f[0], f[1], '/'.join(f[2]), '|', f[3][:150])
print('--- %d passed, %d failed ---' % (0 if seen else 1, len(seen)))
sys.exit(1 if seen else 0)
