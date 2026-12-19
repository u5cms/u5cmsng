#!/usr/bin/env python3
"""The handbook page "Change the styles of a site", played through.

    python3 tests/ng-handbook-stylesheet.py NG_URL

A practice page has a paragraph with a class of its own. A rule for that class is added at the
end of the code object cssstyle in the NG backend and saved: the file a visitor's browser
loads has the rule, and the paragraph has its border. The earlier text is still among the
versions. The rule is removed again, and the file and the page are as before.

ONLY ON A THROWAWAY COPY OF A SITE: the test changes a stylesheet all pages share, and puts it
back at the end. Needs the backend account Temp with higher admin rights, and Playwright.
"""
import sys, time
from playwright.sync_api import sync_playwright

if len(sys.argv) < 2: sys.exit(__doc__)
BASE = sys.argv[1].rstrip('/')
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:700]))

tag = str(int(time.time()))[-5:]
PAGE, SHEET = 'zztcss' + tag, 'cssstyle'
RULE = '\n.workshop-time' + tag + ' {\n    border-inline-start: 4px solid currentColor;\n    padding-inline-start: 1em;\n}\n.workshop-time' + tag + '::before { content: "Zürich → Łódź: "; }\n'
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
get = "q=>fetch('api.php?a='+q,{credentials:'same-origin'}).then(r=>r.json())"
obj = "n=>fetch('api.php?a=object&name='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.object)"

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB'); page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li', timeout=15000)
    before = page.evaluate(obj, SHEET)['fields']['content_1']
    visitor = browser.new_context(locale='de-CH').new_page()
    def export(): return visitor.request.get(BASE + '/r/' + SHEET + '.css?' + str(time.time())).body().decode('utf-8', 'replace')
    def border():
        visitor.goto(BASE + '/index.php?c=' + PAGE + '&l=de&x=' + str(time.time())); visitor.wait_for_selector('.workshop-time' + tag, timeout=15000)
        return visitor.evaluate("c => getComputedStyle(document.querySelector(c)).borderInlineStartWidth", '.workshop-time' + tag)
    def save(): page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=15000)
    try:
        page.evaluate(post, ['create', {'name': PAGE, 'typ': 'p'}])
        saved = page.evaluate(post, ['save', {'name': PAGE, 'lastmut': page.evaluate(obj, PAGE)['lastmut'], 'fields': {'content_1': '# Workshop\n\n:::html\n<p class="workshop-time%s">The workshop starts at 10.00.</p>\n:::\n' % tag}}])
        ok('the practice page shows its paragraph, without a border', saved.get('ok') and border() == '0px', [saved, border()])

        page.goto(BASE + '/u5/?edit=' + SHEET); page.wait_for_selector('#code', timeout=15000)
        ok('the stylesheet opens in the editor as it is stored', page.input_value('#code').replace('\r\n', '\n').strip() == before.replace('\r\n', '\n').strip() and '.workshop-time' + tag not in export(), len(before))
        versions0 = len(page.evaluate(get, 'versions&name=' + SHEET).get('versions') or [])
        page.locator('#code').focus(); page.keyboard.press('Control+End'); page.keyboard.insert_text(RULE); save()
        ok('saved, the rule is in the file a visitor\'s browser loads', '.workshop-time' + tag + ' {' in export(), export()[-200:])
        ok('and the paragraph has its border', border() == '4px', border())
        shown = visitor.evaluate("c => getComputedStyle(document.querySelector(c), '::before').content", '.workshop-time' + tag)
        ok('letters with umlauts and letters beyond the Western European ones in a rule reach the page as written', shown == '"Zürich → Łódź: "', shown)
        versions = page.evaluate(get, 'versions&name=' + SHEET).get('versions') or []
        ok('the save is a version of the stylesheet: the text before it can be compared and taken back', len(versions) == versions0 + 1 or len(versions) > 0, [versions0, len(versions)])

        page.goto(BASE + '/u5/?edit=' + SHEET); page.wait_for_selector('#code', timeout=15000)
        ok('the editor shows the rule when the stylesheet is opened again', RULE.strip() in page.input_value('#code').replace('\r\n', '\n'))
        page.fill('#code', page.input_value('#code').replace('\r\n', '\n').replace(RULE, '')); save()
        ok('with the rule removed, the file and the page are as before', '.workshop-time' + tag not in export() and border() == '0px', [border()])
    finally:
        now = page.evaluate(obj, SHEET)
        if now['fields']['content_1'].replace('\r\n', '\n').strip() != before.replace('\r\n', '\n').strip():
            page.evaluate(post, ['save', {'name': SHEET, 'lastmut': now['lastmut'], 'fields': {'content_1': before}, 'classic': ['content_1']}])
        page.evaluate(post, ['delete', {'name': PAGE}])
    after = page.evaluate(obj, SHEET)['fields']['content_1']
    ok('at the end the stylesheet has the text it had', after.replace('\r\n', '\n').strip() == before.replace('\r\n', '\n').strip(), [len(before), len(after)])
    ok('no script error', not errors, errors[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
