#!/usr/bin/env python3
"""The search index kept up by the visits of the site.

    python3 tests/ng-index-visits.py NG_URL DOCROOT

A page is saved in the NG backend. A visitor then opens the site: within the quiet period
after a save no rebuild starts and the search says that its index is not fully up to date;
with the quiet period over, the visit starts the rebuild, the open page carries it to its end,
and the notice is gone. With the automatic start switched off a visit starts nothing.
Needs Playwright (Chromium) and the right to write DOCROOT/config.php, which is restored.
Only for a test site; takes about two minutes.
"""
import re, sys, time
from playwright.sync_api import sync_playwright

if len(sys.argv) < 3: sys.exit(__doc__)
BASE, ROOT = sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/')
CONFIG = ROOT + '/config.php'
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))

tag = str(int(time.time()))[-5:]
letters = ''.join(chr(97 + int(d)) for d in tag)
PAGE, WORD, WORD2 = 'zztvisit' + tag, 'Nussgipfel' + letters, 'Mandelgipfel' + letters
NOTICE = 'not yet fully up to date'
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
original = open(CONFIG, encoding='latin-1').read()

def settings(quiet, block='no'):
    lines = "\n$waitsecondstillindexingsincelastsave=%d;$blockautoincluderefresherforhtaccessandindex='%s';\n" % (quiet, block)
    body = original.rstrip()
    open(CONFIG, 'w', encoding='latin-1').write(body[:-2] + lines + '?>' if body.endswith('?>') else body + lines)
    time.sleep(3)       # a PHP that caches its scripts looks at a file again after two seconds

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB')
    page = ctx.new_page()
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)

    def write(text):        # in the editor, as an editor does: the save tells the index about this page
        page.goto(BASE + '/u5/?edit=' + PAGE); page.wait_for_selector('#code', timeout=15000); page.fill('#code', text)
        with page.expect_response(lambda r: 'indexer.php?n=' + PAGE in r.url, timeout=20000) as named:
            page.keyboard.press('Control+s')
        page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
        return named.value.status

    def visit(seconds, until_done=False):
        """A visitor who is not signed in opens the homepage and stays; returns the worker's requests and its last answer."""
        vp = browser.new_context(viewport={'width': 1200, 'height': 700}, locale='de-CH').new_page(); calls, last = [], [None]
        def answered(r):
            if 'indexer.php?u5index' in r.url:
                calls.append(r.url[r.url.find('indexer.php'):])
                try: last[0] = r.json().get('state')
                except Exception: last[0] = 'unreadable'
        vp.on('response', answered)
        vp.goto(BASE + '/index.php?l=de'); vp.wait_for_selector('#content', timeout=15000)
        end = time.time() + seconds
        while time.time() < end and not (until_done and last[0] == 'done'): vp.wait_for_timeout(500)
        vp.context.close()
        return calls, last[0]

    def searched(word):
        sp = browser.new_context(locale='de-CH').new_page()
        sp.goto(BASE + '/index.php?c=_search&l=de&q=' + word); sp.wait_for_selector('#content', timeout=15000)
        text = re.sub(r'\s+', ' ', sp.locator('#content').inner_text()); hit = sp.locator('#content a[href*="c=%s&"]' % PAGE).count() > 0
        sp.context.close()
        return hit, NOTICE in text, text[:200]

    try:
        settings(0); visit(240, True)                         # a clean start: any rebuild that is due runs to its end
        page.evaluate(post, ['create', {'name': PAGE, 'typ': 'p'}])
        settings(1800)
        ok('saving a page updates the index for this page', write(f'# Znüni\nHeute gibt es {WORD}.') == 200)
        calls, state = visit(6)
        ok('within the quiet period after a save a visit starts no rebuild', calls == [], calls)
        hit, notice, text = searched(WORD)
        ok('the saved page is found all the same', hit, text)
        ok('and the search says that its index is not fully up to date, with the date of the last complete rebuild', notice and re.search(r'20\d\d-\d\d-\d\d \d\d:\d\d', text), text)

        settings(0)
        calls, state = visit(240, True)
        ok('with the quiet period over, a visit starts the rebuild', calls[:1] == ['indexer.php?u5indexauto=1'], calls[:3])
        ok('the open page carries it to its end, in portions (%d requests)' % len(calls), state == 'done' and len(calls) > 1 and all('u5indexcontinue=1' in c for c in calls[1:]), [state, calls[-3:]])
        hit, notice, text = searched(WORD)
        ok('after that the notice is gone and the page is still found', hit and not notice, text)
        calls, state = visit(5)
        ok('a later visit starts nothing: no save since the rebuild', calls == [], calls)

        settings(0, 'yes')
        write(f'# Znüni\nHeute gibt es {WORD2}.')
        calls, state = visit(6)
        ok('with $blockautoincluderefresherforhtaccessandindex="yes" a visit starts no rebuild', calls == [], calls)
        hit, notice, text = searched(WORD2)
        ok('the changed page is found by its new word: saving still updates this page', hit, text)
        settings(0)
        calls, state = visit(240, True)
        ok('and with the switch off again the next visit catches up', state == 'done', [state, calls[-3:]])
    finally:
        open(CONFIG, 'w', encoding='latin-1').write(original)
        page.evaluate(post, ['delete', {'name': PAGE}])
        if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
        browser.close()

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
