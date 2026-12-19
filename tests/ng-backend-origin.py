#!/usr/bin/env python3
"""An action of the backend can only be started from a page of the backend.

    python3 tests/ng-backend-origin.py NG_URL

A signed-in editor has a form record and a saved message. The address of an action that changes
something (the status of a record, the deletion of a message, a cookie, a backup) is then opened the way
a prepared link would open it: typed into the address bar, and clicked on a page that is not
the backend. Nothing may change. The same actions started from the backend itself must work.
Needs Playwright (Chromium) and a site reached as http://127.0.0.1 or https, where the browser
says where a request comes from.
"""
import re, sys, time
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright

if len(sys.argv) < 2: sys.exit(__doc__)
BASE = sys.argv[1].rstrip('/')
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))

tag = str(int(time.time()))[-5:]
FORM = 'zztorigin' + tag
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
get = "q=>fetch('api.php?a='+q,{credentials:'same-origin'}).then(r=>r.json())"
REFUSED = 'only be started from within the backend'

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB')
    page = ctx.new_page()
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    job = None
    try:
        page.evaluate(post, ['create', {'name': FORM, 'typ': 'p'}])
        page.goto(BASE + '/u5/?edit=' + FORM); page.wait_for_selector('#code', timeout=15000)
        page.fill('#code', '# Form\n:::form\n:::fields\nthanks = thanks\nmail: none\nName*: text\nSend: submit\n:::\n:::'); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
        anon = browser.new_context()
        anon.request.post(BASE + '/formsave.php?n=' + FORM + '&l=en', data=urlencode({'thanks': 'thanks', 'in2my': 'off', 'em2cu': 'off', 'em2me': 'off', 'name_mandatory': 'Ada'}),
                          headers={'Referer': BASE + '/index.php?c=' + FORM + '&l=en', 'Content-Type': 'application/x-www-form-urlencoded'})
        rid = page.evaluate(get, 'records&form=' + FORM)['records'][0]['id']
        job = page.evaluate(post, ['mailsave', {'subject': 'Origin test ' + tag, 'message': 'x'}])['job']['id']
        status = lambda: page.evaluate(get, 'records&form=' + FORM)['records'][0]['status']
        listed = lambda: job in [j['id'] for j in page.evaluate(get, 'mailing&form=' + FORM)['jobs']]

        # ---- typed into the address bar (or opened from an e-mail program)
        typed = ctx.new_page()
        r = typed.goto(BASE + '/u5admin/statussave.php?status=5&id=%d' % rid)
        ok('the address that changes the status of a record, opened by itself, is refused', r.status == 403 and REFUSED in typed.content() and status() == 1, [r.status, status()])
        r = typed.goto(BASE + '/u5admin/maildelete.php?id=%d' % job)
        ok('so is the address that deletes a message', REFUSED in typed.content() and listed(), [r.status, listed()])
        r = typed.goto(BASE + '/u5admin/cookie.php?a=i1_l&b=5')
        ok('and the address that sets a cookie', REFUSED in typed.content() and not [c for c in ctx.cookies() if c['name'] == 'i1_l' and c['value'] == '5'], r.status)

        # ---- a link on a page that is not the backend
        typed.goto('about:blank')
        typed.set_content('<a id="x" href="%s/u5admin/statussave.php?status=5&id=%d">a prepared link</a>' % (BASE, rid))
        with typed.expect_navigation(): typed.click('#x')
        ok('a link on a page elsewhere is refused as well, though the browser sends the editor\'s session with it', REFUSED in typed.content() and status() == 1, [typed.content()[:120], status()])
        typed.goto('about:blank')
        typed.set_content('<form id="f" method="post" action="%s/u5admin/notesave.php?id=%d"><input name="note" value="planted"></form>' % (BASE, rid))
        with typed.expect_navigation(): typed.evaluate("document.getElementById('f').submit()")
        ok('a form elsewhere cannot write a note into a record', page.evaluate(get, 'records&form=' + FORM)['records'][0]['notes'] == '', page.evaluate(get, 'records&form=' + FORM)['records'][0]['notes'])
        # ---- a backup is not made by following a link
        made = lambda: len(page.evaluate(get, 'backups').get('files') or [])
        before = made()
        typed.goto('about:blank')
        typed.set_content('<a id="x" href="%s/u5admin/backup.php">a prepared link</a>' % BASE)
        with typed.expect_navigation(): typed.click('#x')
        typed.wait_for_load_state('networkidle'); time.sleep(2)
        asks = typed.locator('#startbackup').count() == 1 and typed.locator('iframe').count() == 0
        r = typed.goto(BASE + '/u5admin/backupdb.php')
        ok('the backup page reached by a link from elsewhere asks before it starts, and the address that makes the backup, opened by itself, is refused', asks and r.status == 403 and REFUSED in typed.content() and made() == before, [asks, r.status, made(), before])
        typed.close()

        # ---- from the backend itself
        cp = ctx.new_page(); cp.goto(BASE + '/u5admin/formdata2.php?n=' + FORM); cp.wait_for_selector('#sel%d' % rid, timeout=15000)
        cp.select_option('#sel%d' % rid, '2')
        for _ in range(40):
            if status() == 2: break
            time.sleep(0.25)
        ok('in the classic view of the records the status is changed as before', status() == 2, status())
        cp.close()
        page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on'); page.click('.views button:nth-child(2)')
        page.wait_for_selector('[id="form-' + FORM + '"]', timeout=15000); page.locator('[id="form-' + FORM + '"]').click()
        page.wait_for_selector('#recmail', timeout=15000); page.click('#recmail'); page.wait_for_selector('#mailjobs', timeout=15000)
        page.select_option('#mailjobs', str(job)); page.wait_for_selector('#maildelete', timeout=15000)
        page.once('dialog', lambda d: d.accept()); page.click('#maildelete')
        for _ in range(40):
            if not listed(): break
            time.sleep(0.25)
        ok('and in the NG backend a message is deleted as before', not listed())
        job = None
    finally:
        if job: page.evaluate(post, ['maildelete', {'id': job}])
        for r in page.evaluate(get, 'records&form=' + FORM).get('records', []): page.evaluate(post, ['record', {'id': r['id'], 'status': 9}])
        page.evaluate(post, ['delete', {'name': FORM}])
        if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
        browser.close()

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
