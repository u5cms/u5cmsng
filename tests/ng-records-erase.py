#!/usr/bin/env python3
"""Erase deleted form records for good, in Form data of the NG backend.

    python3 tests/ng-records-erase.py NG_URL [DOCROOT]

Three people send a form; one answer is corrected once, so that it has an earlier version. Two
records are set to "deleted". With the status "deleted" and a search for one name, Erase for
good removes that record, its earlier version and the file only it names. The other deleted
record, the record that stays, and a file both name are kept. With DOCROOT the files are
looked for on the disk. Needs Playwright (Chromium).
"""
import os, sys, time
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright

if len(sys.argv) < 2: sys.exit(__doc__)
BASE = sys.argv[1].rstrip('/'); ROOT = sys.argv[2].rstrip('/') if len(sys.argv) > 2 else None
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))

tag = str(int(time.time()))[-5:]
FORM = 'zzterase' + tag
OWN, SHARED = 'zzt%sown.txt' % tag, 'zzt%sshared.txt' % tag
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
get = "q=>fetch('api.php?a='+q,{credentials:'same-origin'}).then(r=>r.json())"
up = 'fileversions/useruploads/'

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB')
    page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    try:
        page.evaluate(post, ['create', {'name': FORM, 'typ': 'p'}])
        page.goto(BASE + '/u5/?edit=' + FORM); page.wait_for_selector('#code', timeout=15000)
        page.fill('#code', '# Anmeldung\n:::form\n:::fields\nthanks = thanks\nmail: none\nName*: text\nTown: text\nDoc: text\nDoc2: text\nSend: submit\n:::\n:::'); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
        if ROOT:
            os.makedirs(ROOT + '/' + up, exist_ok=True)
            for f in (OWN, SHARED): open(ROOT + '/' + up + f, 'w').write('test')
        anon = browser.new_context()
        for name, town, doc, doc2 in (('Ada' + tag, 'Bern', up + OWN, up + SHARED), ('Ben' + tag, 'Biel', up + SHARED, ''), ('Cleo' + tag, 'Chur', '', '')):
            anon.request.post(BASE + '/formsave.php?n=' + FORM + '&l=en', data=urlencode({'thanks': 'thanks', 'in2my': 'off', 'em2cu': 'off', 'em2me': 'off', 'name_mandatory': name, 'town': town, 'doc': doc, 'doc2': doc2}),
                              headers={'Referer': BASE + '/index.php?c=' + FORM + '&l=en', 'Content-Type': 'application/x-www-form-urlencoded'})
        anon.close()
        recs = lambda q='': page.evaluate(get, 'records&form=' + FORM + q)['records']
        ids = {r['fields']['name_mandatory'][:3]: r['id'] for r in recs()}
        ok('three records are stored', len(ids) == 3, ids)

        # one correction, the way the classic view offers it: the record keeps its number, the old text becomes an earlier version
        ep = ctx.new_page(); ep.goto(BASE + '/formdataedit.php?n=' + FORM + '&a=1&id=%d' % ids['Ada']); ep.wait_for_selector('[name=town]', timeout=15000)
        ep.wait_for_function("document.querySelector('[name=town]').value === 'Bern'", timeout=15000)
        ep.fill('[name=town]', 'Basel'); ep.locator('form[name=u5form] input[type=submit]').click(); ep.wait_for_timeout(2500); ep.close()
        versions = [r for r in recs('&status=6') if r['fields'].get('name_mandatory') == 'Ada' + tag]
        now = [r for r in recs() if r['id'] == ids['Ada'] and r['status'] != 6]
        ok('a correction leaves an earlier version behind', len(versions) == 1 and versions[0]['fields'].get('town') == 'Bern' and now and now[0]['fields'].get('town') == 'Basel', [versions, now])

        for who in ('Ada', 'Cle'): page.evaluate(post, ['record', {'id': ids[who], 'status': 5}])
        page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on'); page.click('.views button:nth-child(2)')
        page.wait_for_selector('[id="form-' + FORM + '"]', timeout=15000); page.locator('[id="form-' + FORM + '"]').click(); page.wait_for_selector('#recsearch', timeout=15000)
        ok('Erase for good is not offered among the records in use', page.locator('#recerase').count() == 0)
        page.locator('.ed-bar select').first.select_option('5'); page.wait_for_function("document.getElementById('reccount').textContent.indexOf('2 ') === 0", timeout=15000)
        ok('with the status "deleted" it is offered', page.locator('#recerase').count() == 1)
        page.fill('#recsearch', 'Ada' + tag); page.wait_for_function("document.getElementById('reccount').textContent.indexOf('1 ') === 0 && document.getElementById('reccount').dataset.find.length > 0", timeout=15000)
        stale = page.evaluate(post, ['recordserase', {'form': FORM, 'find': '', 'expect': 1}])
        ok('the server refuses when the number of records is not the number that was shown', not stale.get('ok') and '2 now' in stale.get('error', ''), stale)
        page.click('#recerase'); page.wait_for_selector('.modal', timeout=10000); asked = page.inner_text('.modal')
        ok('it asks, with the number, the form and what goes with the records', '1 deleted records' in asked and FORM in asked and 'earlier version' in asked and 'backup' in asked, asked)
        page.locator('.modal button.danger').click()
        page.wait_for_function("document.querySelector('#formmain .empty') || (document.getElementById('reccount') && document.getElementById('reccount').textContent.indexOf('0 ') === 0)", timeout=15000)
        left = recs() + recs('&status=5') + recs('&status=6')
        names = sorted(set((r['fields'].get('name_mandatory', '')[:3], r['status']) for r in left))
        ok('the record and its earlier version are gone from the database', not [r for r in left if r['fields'].get('name_mandatory') == 'Ada' + tag], names)
        ok('the other deleted record and the record in use are still there', ('Cle', 5) in names and ('Ben', 1) in names, names)
        if ROOT:
            ok('the file only the erased record named is gone from the disk', not os.path.exists(ROOT + '/' + up + OWN))
            ok('a file another record names is kept', os.path.exists(ROOT + '/' + up + SHARED))
        log = page.evaluate(get, 'log')
        ok('the log says that records were erased, without their content', any('erase formdata ' + FORM in str(x) for x in (log.get('entries') or log.get('log') or [])) and 'Ada' + tag not in str(log), str(log)[:300])
        again = page.evaluate(post, ['recordserase', {'form': FORM, 'find': 'Ben' + tag, 'expect': 1}])
        ok('a record that is not deleted cannot be erased', not again.get('ok') and len([r for r in recs() if r['fields'].get('name_mandatory') == 'Ben' + tag]) == 1, again)
        ok('no script error', not errors, errors[:2])
    finally:
        for r in page.evaluate(get, 'records&form=' + FORM).get('records', []): page.evaluate(post, ['record', {'id': r['id'], 'status': 5}])
        n = len(page.evaluate(get, 'records&form=' + FORM + '&status=5').get('records', []))
        if n: page.evaluate(post, ['recordserase', {'form': FORM, 'expect': n}])
        page.evaluate(post, ['delete', {'name': FORM}])
        if ROOT:
            for f in (OWN, SHARED):
                if os.path.exists(ROOT + '/' + up + f): os.remove(ROOT + '/' + up + f)
        if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
        browser.close()

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
