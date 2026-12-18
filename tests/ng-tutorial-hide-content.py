#!/usr/bin/env python3
"""
The tutorial "Hide content and comments", carried out on NG in the NG notation,
and the note for editors that NG adds.

    python3 tests/ng-tutorial-hide-content.py NG_URL [SHOTS_DIR]

NG_URL is a scratch installation with the standard seed and the backend
account Temp (the test switches the texts to the NG notation and back);
PHP in pages must be switched on ($executephp='onallpages').
Five ways to keep text from the visitor are written on one page. For each the
test looks at four places: the page a visitor sees, the source of that page,
the title of the page, and the search of the site.
The page it creates starts with "zzt" and is deleted at the end.
"""
import os, re, sys, time
from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip('/')
SHOTS = sys.argv[2] if len(sys.argv) > 2 else None
checks = []
def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))

tag = str(int(time.time()))[-5:]
PAGE = 'zzthide' + tag
letters = ''.join(chr(97 + int(d)) for d in tag)      # the search reads a number at the end of a word as a word of its own
W = {k: k + letters for k in ('veilword', 'htmlword', 'extword', 'phpword', 'noteword', 'spanword', 'ranword', 'openword')}
source = f"""# Hiding {tag}
{W['openword']} first. :veil[{W['veilword']} in a veil] After the veil.
<!-- {W['htmlword']} in an HTML comment -->
<!--<: {W['extword']} in an extended comment :>-->
<?php /* {W['phpword']} in a PHP comment */ ?>
:::comment
{W['noteword']}: ask Ada [see mail] <b>before</b> --> the launch, 100% sure. <?php echo '{W['ranword']}'; ?>
[[nosuchpage{tag}]] is not a reference here.
:::
Between. :comment[{W['spanword']} price \\[2027\\]] After the note.
Last line."""
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB')
    page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    page.evaluate(post, ['create', {'name': PAGE, 'typ': 'p'}])
    page.goto(BASE + '/u5/?edit=' + PAGE); page.wait_for_selector('#code', timeout=15000)
    page.fill('#code', source); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
    page.wait_for_timeout(1500)
    if SHOTS: os.makedirs(SHOTS, exist_ok=True); page.screenshot(path=os.path.join(SHOTS, 'hide-editor.png'))
    preview = page.frame(name='u5preview').locator('#content').inner_html()
    ok('the editor keeps the page as typed, notes included', page.input_value('#code') == source)
    ok('the live preview shows the page as a visitor gets it, without the notes', W['openword'] in preview and W['noteword'] not in preview and W['spanword'] not in preview, preview[:400])

    anon = browser.new_context(locale='en-GB'); ap = anon.new_page()
    html = anon.request.get(BASE + '/index.php?c=' + PAGE + '&l=de').text()
    ap.goto(BASE + '/index.php?c=' + PAGE + '&l=de'); ap.wait_for_selector('#content', timeout=15000)
    seen = ap.locator('#content').inner_text(); title = ap.title()
    def found(word):       # does the search of the site lead to the page by this word?
        r = anon.request.get(BASE + '/index.php?c=_search&l=de&q=' + word).text()
        r = r[r.find('function isterm2'):]
        return ('c=' + PAGE) in r and 'Keine Treffer' not in r      # with no hit the search proposes the nearest word it knows
    ok('what is not hidden is on the page and found by the search', W['openword'] in seen and 'After the veil.' in seen and 'Last line.' in seen and found(W['openword']), seen)

    where = {k: (W[k] in seen, W[k] in html, W[k] in title, found(W[k])) for k in ('veilword', 'htmlword', 'extword', 'phpword', 'noteword', 'spanword')}
    ok(':veil[] - not seen on the page, but in its source, in the search and at the start of a text in the title', where['veilword'] == (False, True, True, True), where['veilword'])
    ok('HTML comment - only in the source of the page', where['htmlword'] == (False, True, False, False), where['htmlword'])
    ok('extended comment - only in the source of the page', where['extword'] == (False, True, False, False), where['extword'])
    ok('PHP comment - nowhere (PHP in pages switched on)', where['phpword'] == (False, False, False, False), where['phpword'])
    ok(':::comment - nowhere', where['noteword'] == (False, False, False, False), where['noteword'])
    ok(':comment[] - nowhere', where['spanword'] == (False, False, False, False), where['spanword'])
    ok('nothing in a note is carried out or read: no PHP, no HTML, no mark of the compiled form', W['ranword'] not in html and 'u5ng-comment' not in html and '<b>before</b>' not in html)
    body = ap.locator('#content').inner_html()
    ok('a note block leaves no empty line behind, a note in a line leaves the line', re.search(r'-->\s*(<br ?/?>\s*){2}Between\.', body) is not None and 'Between.  After the note.' in body.replace('&nbsp;', ' '), body[-400:])

    page.click('.views button:nth-child(3)'); page.wait_for_selector('.sitecheck, #sitecheck, main', timeout=15000); page.wait_for_timeout(2500)
    check = page.evaluate("fetch('api.php?a=check',{credentials:'same-origin'}).then(r=>r.text())")
    ok('the site check does not read a reference inside a note', ('nosuchpage' + tag) not in check, check[:300])

    stored = page.evaluate("n=>fetch('api.php?a=object&raw=1&name='+n,{credentials:'same-origin'}).then(r=>r.json())", PAGE)
    flat = str(stored)
    ok('stored, a note is an HTML comment in which nothing can act', '<!--u5ng-comment:' in flat and '%5Bsee mail%5D' in flat and '%3C?php' in flat, flat[:500])

    anon.close()
    page.evaluate(post, ['delete', {'name': PAGE}])
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
    ok('no JavaScript errors', not errors, errors[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print(f'--- {len(checks) - len(failed)} passed, {len(failed)} failed ---')
sys.exit(1 if failed else 0)
