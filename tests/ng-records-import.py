#!/usr/bin/env python3
"""Records from a spreadsheet or a CSV file, in Form data of the NG backend.

    python3 tests/ng-records-import.py NG_URL [SHOTS_DIR]

Cells as a spreadsheet puts them on the clipboard (tabs, a quoted cell with a line break) are
pasted and imported into a new form; a second table without names takes the names of the form;
a CSV file with semicolons in the old Western character set follows. The test reads the stored
records back, opens the message to the senders for the imported records, gives the records
found by a search one status, and looks at what the import refuses. Needs Playwright (Chromium).
"""
import os, sys, time
from playwright.sync_api import sync_playwright

if len(sys.argv) < 2: sys.exit(__doc__)
BASE = sys.argv[1].rstrip('/'); SHOTS = sys.argv[2] if len(sys.argv) > 2 else None
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:700]))

tag = str(int(time.time()))[-5:]
FORM = 'zztimp' + tag
TSV = ('E-mail*\tFirst name\tAttendance\tRemark\n'
       f'alex{tag}@example.org\tAlex\tOnline\tbrings a guest; vegetarian\n'
       f'zoe{tag}@example.org\tZoë\tIn person\t"first line\nsecond line"\n'
       '\n'
       f'lukasz{tag}@example.org\tŁukasz\tOnline\t=1+1\n')
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
get = "q=>fetch('api.php?a='+q,{credentials:'same-origin'}).then(r=>r.json())"

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 860}, locale='en-GB')
    page = ctx.new_page(); errors = []; popups = []
    page.on('pageerror', lambda e: errors.append(str(e))); page.on('popup', lambda w: popups.append(w.url))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    recs = lambda q='': page.evaluate(get, 'records&form=' + FORM + q)
    def open_import():
        page.locator('#recmore > button').click(); page.click('#recimport'); page.wait_for_selector('#imptext', timeout=10000)
    try:
        page.click('.views button:nth-child(2)'); page.wait_for_selector('#recmore', timeout=15000)
        open_import()
        page.fill('#imptarget', 'Zzt Imp' + tag)
        ok('the form name takes small letters and digits', page.input_value('#imptarget') == FORM, page.input_value('#imptarget'))
        ok('nothing can be imported before there is a table', page.is_disabled('#impgo'))
        page.fill('#imptext', TSV); page.wait_for_selector('#impfacts', timeout=10000)
        facts = page.inner_text('#impfacts'); heads = page.locator('#imppreview th').all_inner_texts(); first = page.locator('#imppreview tbody tr').first.locator('td').all_inner_texts()
        ok('pasted cells are shown as a table: three rows, four columns, the empty line left out', '3 rows with 4 columns' in facts and heads == ['E-mail*', 'First name', 'Attendance', 'Remark'] and first[1] == 'Alex', [facts, heads, first])
        if SHOTS: os.makedirs(SHOTS, exist_ok=True); page.screenshot(path=os.path.join(SHOTS, 'import.png'))
        page.fill('#impnotes', 'spring list'); page.click('#impgo')
        page.wait_for_function("f => document.getElementById('reccount') && document.querySelector('.ed-bar h1').textContent.indexOf(f) === 0 && document.getElementById('reccount').textContent.indexOf('3 ') === 0", arg=FORM, timeout=20000)
        ok('after the import the form is open with its three imported records', page.locator('.ed-bar select').first.input_value() == '7' and page.locator('table.records tbody tr').count() == 3)
        got = {r['fields'].get('Firstname'): r for r in recs().get('records', [])}
        zoe, luk, alex = got.get('Zoë'), got.get('Łukasz'), got.get('Alex')
        ok('the columns are stored as fields: a star makes a mandatory field, a name loses its space and its hyphen', zoe is not None and sorted(zoe['fields']) == ['Attendance', 'Email_mandatory', 'Firstname', 'Remark'], zoe and sorted(zoe['fields']))
        ok('the cells are stored as they were: accents, a letter beyond the Western ones, a semicolon, a line break, a formula as text',
           zoe and luk and alex and zoe['fields']['Email_mandatory'] == f'zoe{tag}@example.org' and zoe['fields']['Remark'].replace('\r\n', '\n') == 'first line\nsecond line'
           and alex['fields']['Remark'] == 'brings a guest; vegetarian' and luk['fields']['Remark'] == '=1+1', [zoe and zoe['fields'], alex and alex['fields'], luk and luk['fields']])
        ok('with the status "imported", the note given and the editor as user', zoe and zoe['status'] == 7 and zoe['notes'] == 'spring list' and zoe['authuser'].lower() == 'temp', zoe and [zoe['status'], zoe['notes'], zoe['authuser']])

        # ---- the message to the senders reaches imported records
        page.click('#recmail'); page.wait_for_selector('#mail-message', timeout=15000)
        ok('Message addresses the imported records by their e-mail column', '3 records' in page.inner_text('#mailfacts') and page.input_value('#mail-to') == '[Email*]' and '[Firstname]' in page.locator('#mailvars button').all_inner_texts(), [page.inner_text('#mailfacts'), page.input_value('#mail-to')])
        page.click('#recmail'); page.wait_for_selector('#recmore', timeout=15000)

        # ---- a table without names takes the fields of the form
        open_import(); page.fill('#imptarget', FORM); page.uncheck('#imphead')
        page.fill('#imptext', f'kim{tag}@example.org\tKim\tOnline\tlate arrival\n'); page.wait_for_function("document.querySelectorAll('#imppreview th').length === 4", timeout=10000)
        heads = page.locator('#imppreview th').all_inner_texts()
        ok('without names in the table the columns take the fields of the form, in their order', heads == ['Email*', 'Firstname', 'Attendance', 'Remark'], heads)
        page.click('#impgo'); page.wait_for_function("document.getElementById('reccount') && document.getElementById('reccount').textContent.indexOf('4 ') === 0", timeout=20000)
        kim = [r for r in recs().get('records', []) if r['fields'].get('Firstname') == 'Kim']
        ok('and the record has the same fields as the others', len(kim) == 1 and kim[0]['fields'].get('Email_mandatory') == f'kim{tag}@example.org' and kim[0]['fields'].get('Remark') == 'late arrival', kim)

        # ---- a CSV file with semicolons, saved in the old Western character set
        open_import(); page.fill('#imptarget', FORM)
        csv = ('E-mail*;First name;Attendance;Remark\r\n' + f'rene{tag}@example.org;René;"In person";"said ""yes""; twice"\r\n').encode('cp1252')
        page.set_input_files('#impfile', {'name': 'list.csv', 'mimeType': 'text/csv', 'buffer': csv}); page.wait_for_selector('#impfacts', timeout=10000)
        row = page.locator('#imppreview tbody tr').first.locator('td').all_inner_texts()
        ok('a CSV file is read: semicolons, quoted cells, and the accents of the old character set', row == [f'rene{tag}@example.org', 'René', 'In person', 'said "yes"; twice'], row)
        page.click('#impgo'); page.wait_for_function("document.getElementById('reccount') && document.getElementById('reccount').textContent.indexOf('5 ') === 0", timeout=20000)
        rene = [r for r in recs().get('records', []) if r['fields'].get('Firstname') == 'René']
        ok('and stored with them', len(rene) == 1 and rene[0]['fields'].get('Remark') == 'said "yes"; twice', rene)

        # ---- one status for the records a search finds
        page.fill('#recsearch', 'Online'); page.wait_for_function("document.getElementById('reccount').textContent.indexOf('3 ') === 0 && document.getElementById('reccount').dataset.find === 'Online'", timeout=15000)
        page.locator('#recmore > button').click(); label = page.inner_text('#recmass'); page.click('#recmass'); page.wait_for_selector('#massto', timeout=10000)
        page.select_option('#massto', '2'); asked = page.inner_text('.modal'); page.locator('.modal button.primary').click()
        page.wait_for_function("document.querySelector('#formmain .empty') || document.getElementById('reccount').textContent.indexOf('0 ') === 0", timeout=15000)
        by = {}
        for r in recs().get('records', []): by.setdefault(r['status'], []).append(r['fields'].get('Firstname'))
        ok('More offers one status for the records shown, and asks with their number', '3' in label and '3 records' in asked and FORM in asked, [label, asked])
        ok('the three records found get it, the two others keep theirs', sorted(by.get(2, [])) == ['Alex', 'Kim', 'Łukasz'] and sorted(by.get(7, [])) == ['René', 'Zoë'], by)

        # ---- what is refused
        twice = page.evaluate(post, ['recordsimport', {'form': FORM, 'columns': ['Name', 'name ', 'Name'], 'rows': [['a', 'b', 'c']]}])
        switch = page.evaluate(post, ['recordsimport', {'form': FORM, 'columns': ['thanks', 'x'], 'rows': [['a', 'b']]}])
        noname = page.evaluate(post, ['recordsimport', {'form': FORM, 'columns': ['???', 'x'], 'rows': [['a', 'b']]}])
        ok('two columns of the same name, a column named like a switch of a form, and a name without a letter are refused; nothing is stored',
           not twice.get('ok') and 'same name' in twice.get('error', '') and not switch.get('ok') and not noname.get('ok') and recs().get('total') == 5, [twice, switch, noname, recs().get('total')])
        ok('no script error and no extra window', not errors and not popups, [errors[:2], popups])
    finally:
        for r in recs().get('records', []): page.evaluate(post, ['record', {'id': r['id'], 'status': 5}])
        n = recs('&status=5').get('total', 0)
        if n: page.evaluate(post, ['recordserase', {'form': FORM, 'expect': n}])
        browser.close()

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
