#!/usr/bin/env python3
"""
The tutorial "Forms: Ctrl+S shortcut", carried out on NG in the NG notation.

    python3 tests/ng-tutorial-form-ctrl-s.py NG_URL

NG_URL is a scratch installation with the standard seed and the backend
account Temp (the test switches the texts to the NG notation and back).
One form with the two script lines of the tutorial written into the text,
one with the option of the NG notation ("save: submit ctrl+s").
The pages and records it creates start with "zzt"; the pages are deleted at the end.
"""
import sys, time
from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip('/')
checks = []
def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))

tag = str(int(time.time()))[-5:]
BYHAND, BYLINE = 'zztkeyhand' + tag, 'zztkeyline' + tag
byhand = """<script src="u5admin/shortcut.js"></script>
<script>shortcut.add("Ctrl+S",function() {document.u5form.submit();})</script>
# Note
:::form
:::fields
thanks = thanks
mail: none
Name*: text
Note: textarea
save: submit
:::
:::"""
byline = """# Note
:::form
:::fields
thanks = thanks
mail: none
Name*: text
Note: textarea
save: submit ctrl+s
:::
:::"""
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
records = """n=>fetch('api.php?a=records&form='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json())"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB')
    page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    for name, src in ((BYHAND, byhand), (BYLINE, byline)):
        page.evaluate(post, ['create', {'name': name, 'typ': 'p'}])
        page.goto(BASE + '/u5/?edit=' + name); page.wait_for_selector('#code', timeout=15000)
        page.fill('#code', src); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
    ok('the two script lines of the tutorial stand in the text as they are', page.goto(BASE + '/u5/?edit=' + BYHAND) and page.wait_for_selector('#code') and page.input_value('#code') == byhand)

    anon = browser.new_context(locale='en-GB'); ap = anon.new_page(); aerr = []
    ap.on('pageerror', lambda e: aerr.append(str(e)))
    def total(name): return page.evaluate(records, name)['total']
    def visit(name): ap.goto(BASE + '/index.php?c=' + name + '&l=en'); ap.wait_for_selector('form[name=u5form]', timeout=15000)

    visit(BYHAND); ap.fill('[name=name_mandatory]', 'Ada'); ap.fill('[name=note]', 'by hand'); ap.keyboard.press('Control+s')
    ap.wait_for_url('**c=thanks**', timeout=20000)
    ok('written by hand: Ctrl+S in a field sends the form', total(BYHAND) == 1, total(BYHAND))

    visit(BYLINE); ap.fill('[name=note]', 'no name yet'); ap.keyboard.press('Control+s'); ap.wait_for_timeout(2000)
    ok('one option: Ctrl+S with an empty mandatory field does not send the form', 'c=thanks' not in ap.url and total(BYLINE) == 0, [ap.url, total(BYLINE)])
    ap.fill('[name=name_mandatory]', 'Ben'); ap.keyboard.press('Control+s'); ap.wait_for_url('**c=thanks**', timeout=20000)
    ok('one option: Ctrl+S sends the complete form', total(BYLINE) == 1, total(BYLINE))
    visit(BYLINE); ap.fill('[name=name_mandatory]', 'Cleo'); ap.click('h1'); ap.keyboard.press('Control+s'); ap.wait_for_url('**c=thanks**', timeout=20000)
    ok('one option: it works wherever on the page the cursor is', total(BYLINE) == 2, total(BYLINE))
    visit(BYLINE)
    ok('one option: the button says so', ap.get_attribute('form[name=u5form] input[type=submit]', 'title') == 'Ctrl+S')
    ap.fill('[name=name_mandatory]', 'Dan'); ap.click('form[name=u5form] input[type=submit]'); ap.wait_for_url('**c=thanks**', timeout=20000)
    ok('one option: the button still sends the form', total(BYLINE) == 3, total(BYLINE))

    anon.close()
    for name in (BYHAND, BYLINE): page.evaluate(post, ['delete', {'name': name}])
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
    ok('no JavaScript errors', not errors and not aerr, (errors + aerr)[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print(f'--- {len(checks) - len(failed)} passed, {len(failed)} failed ---')
sys.exit(1 if failed else 0)
