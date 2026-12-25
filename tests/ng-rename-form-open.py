#!/usr/bin/env python3
"""A form that a visitor had open while its page was renamed.

    python3 tests/ng-rename-form-open.py NG_URL

A visitor opens the form on `walks` and fills it in. An editor renames the page to `trails`.
The visitor presses Send: the form still posts to the old name. The answer must be stored
with the renamed form, where the editor looks for it, and the visitor must arrive at the
thanks page without an error. Once a public page has taken the old name, an answer sent
there is no longer passed on. Works only with its own zzt… pages, and removes them at the end.
Needs Playwright (Chromium).
"""
import sys, time
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright

if len(sys.argv) < 2: sys.exit(__doc__)
BASE = sys.argv[1].rstrip('/')
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))

tag = str(int(time.time()))[-5:]
WALKS, TRAILS, NEVER = 'zztfwalks' + tag, 'zztftrails' + tag, 'zztfnever' + tag
src = """# Sign up
:::form
:::fields
thanks = thanks
mail: none
Your name*: text as person
Send: submit
:::
:::"""
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
recs = "n=>fetch('api.php?a=records&form='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json())"

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB').new_page()
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    if page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)") != 'ng':
        page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    names = lambda form: sorted(r['fields'].get('person_mandatory') for r in page.evaluate(recs, form).get('records', []))
    def save_as(name, text):
        page.evaluate(post, ['create', {'name': name, 'typ': 'p'}]); page.goto(BASE + '/u5/?edit=' + name); page.wait_for_selector('#code', timeout=15000)
        page.fill('#code', text); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
    try:
        save_as(WALKS, src)
        vctx = browser.new_context(locale='en-GB'); v = vctx.new_page(); said = []
        v.on('dialog', lambda d: (said.append(d.message), d.accept()))
        def fill(person):
            v.goto(BASE + '/index.php?c=' + WALKS + '&l=en'); v.wait_for_selector('form[name=u5form]', timeout=15000); v.fill('[name=person_mandatory]', person)
        def send():
            v.click('form[name=u5form] input[type=submit]'); v.wait_for_url('**c=thanks**', timeout=20000)
        fill('Before'); send()
        ok('before the rename, an answer is stored with the form', names(WALKS) == ['Before'], names(WALKS))

        fill('During')   # the visitor has the form open and filled in …
        page.goto(BASE + '/u5/?edit=' + WALKS); page.wait_for_selector('.ed-bar h1', timeout=15000)   # … while the editor renames the page
        page.locator('.menu > button').click(); page.locator('.menu-list button', has_text='Rename').first.click()
        page.wait_for_selector('.modal #newname', timeout=10000); page.fill('#newname', TRAILS); page.locator('.modal button.primary').click()
        page.wait_for_function("n => !document.querySelector('.modal') && document.querySelector('.ed-bar h1') && document.querySelector('.ed-bar h1').textContent.indexOf(n) === 0", arg=TRAILS, timeout=30000)
        ok('the form in the visitor\'s window still posts to the old name', WALKS in v.get_attribute('form[name=u5form]', 'action'), v.get_attribute('form[name=u5form]', 'action'))
        arrived = True
        try: send()
        except Exception as e: arrived = str(e)[:200]
        ok('sent after the rename, the visitor arrives at the thanks page and sees no error', arrived is True and not said, [arrived, said])
        ok('the answer is stored with the renamed form, beside the earlier one, where the editor looks for it', names(TRAILS) == ['Before', 'During'], names(TRAILS))
        ok('and nothing is stored under the old name', names(WALKS) == [], names(WALKS))

        r = vctx.request.post(BASE + '/formsave.php?n=' + NEVER + '&l=en', data=urlencode({'thanks': 'thanks', 'person_mandatory': 'Nobody'}),
                              headers={'Referer': BASE + '/index.php?c=' + NEVER + '&l=en', 'Content-Type': 'application/x-www-form-urlencoded'})
        ok('a name that never was a form is refused as before', 'Source form does not exist' in r.text() and names(NEVER) == [], r.text()[-200:])

        # a new page takes the old name: offline at first (the answer still goes to the renamed form), then public (it does not)
        page.evaluate(post, ['create', {'name': WALKS, 'typ': 'p'}])
        data = urlencode({'thanks': 'thanks', 'in2my': 'off', 'em2cu': 'off', 'em2me': 'off', 'person_mandatory': 'Draft'})
        head = {'Referer': BASE + '/index.php?c=' + WALKS + '&l=en', 'Content-Type': 'application/x-www-form-urlencoded'}
        vctx.request.post(BASE + '/formsave.php?n=' + WALKS + '&l=en', data=data, headers=head)
        ok('while a new page under the old name is a draft, an answer sent to the old name still reaches the renamed form', names(TRAILS) == ['Before', 'Draft', 'During'], names(TRAILS))
        page.goto(BASE + '/u5/?edit=' + WALKS); page.wait_for_selector('#code', timeout=15000); page.fill('#code', '# New walks\n')
        page.locator('button', has_text='Access').first.click(); page.select_option('.form select', '0')
        page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
        vctx.request.post(BASE + '/formsave.php?n=' + WALKS + '&l=en', data=data.replace('Draft', 'Late'), headers=head)
        ok('once the new page is public it has the name: an answer sent there is no longer passed to the renamed form', names(TRAILS) == ['Before', 'Draft', 'During'], names(TRAILS))
    finally:
        for n in (WALKS, TRAILS):
            try: page.evaluate(post, ['redirectremove', {'old': n}])
            except Exception: pass
            try: page.evaluate(post, ['delete', {'name': n}])
            except Exception: pass
        browser.close()

passed = sum(1 for _, c in checks if c)
print(f'--- {passed} passed, {len(checks) - passed} failed ---')
sys.exit(0 if passed == len(checks) else 1)
