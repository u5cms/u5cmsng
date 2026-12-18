#!/usr/bin/env python3
"""
Form data in the NG backend: search across the answers, the summary per field,
and the CSV file of what is shown.

    python3 tests/ng-records-browser.py NG_URL [SHOTS_DIR]

NG_URL is a scratch installation with the standard seed and the backend
account Temp (the test switches the texts to the NG notation and back).
It writes a survey form, sends six answers to it and reads them in the backend.
The page and records it creates start with "zzt"; the page is deleted at the end.
"""
import os, sys, time
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip('/')
SHOTS = sys.argv[2] if len(sys.argv) > 2 else None
checks = []
def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))
def shot(page, name):
    if SHOTS: os.makedirs(SHOTS, exist_ok=True); page.screenshot(path=os.path.join(SHOTS, name + '.png'))

tag = str(int(time.time()))[-5:]
FORM = 'zztsurvey' + tag
form_src = """# Survey
:::form
:::fields
thanks = thanks
in2my = off
em2cu = off
em2me = off
Name*: text
Town: select Bern | Biel | Thun
Age: number
Comment: textarea
send: submit
:::
:::"""
ANSWERS = [('Ada', 'Bern', '31', 'Good course, long breaks'), ('Ben', 'Biel', '24', ''), ('Cléo', 'Bern', '45', 'Zu kurz; gerne länger'),
           ('Dan', 'Bern', '24', 'good room'), ('Eva', 'Thun', '', 'No comment'), ('Finn', 'Biel', '38', 'Good course')]
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
get = """q=>fetch('api.php?a=records&'+q,{credentials:'same-origin'}).then(r=>r.json())"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 700}, locale='en-GB', accept_downloads=True)
    page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e) + ' @ ' + (e.stack or '').replace(chr(10), ' ')[:200]))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    page.evaluate(post, ['create', {'name': FORM, 'typ': 'p'}])
    page.goto(BASE + '/u5/?edit=' + FORM); page.wait_for_selector('#code', timeout=15000)
    page.fill('#code', form_src); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)

    anon = browser.new_context(locale='en-GB')
    for name, town, age, comment in ANSWERS:
        # as a browser sends the form: in the character set the form asks for
        body = urlencode({'thanks': 'thanks', 'in2my': 'off', 'em2cu': 'off', 'em2me': 'off', 'name_mandatory': name, 'town': town, 'age': age, 'comment': comment}, encoding='cp1252')
        anon.request.post(BASE + '/formsave.php?n=' + FORM + '&l=en', data=body,
                          headers={'Referer': BASE + '/index.php?c=' + FORM + '&l=en', 'Content-Type': 'application/x-www-form-urlencoded'})
    all_ = page.evaluate(get, 'form=' + FORM)
    ok('six answers are stored', all_['total'] == 6, all_.get('total'))
    ids = {r['fields']['name_mandatory']: r['id'] for r in all_['records']}
    page.evaluate(post, ['record', {'id': ids['Ben'], 'status': 4}]); page.evaluate(post, ['record', {'id': ids['Ada'], 'notes': 'call back; urgent'}])

    page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on'); page.click('.views button:nth-child(2)')
    page.wait_for_selector('[id="form-' + FORM + '"]', timeout=15000); page.locator('[id="form-' + FORM + '"]').click()
    rows = lambda: page.locator('table.records tbody tr')
    def shown(n, find=None):      # n rows, and they are the answer to this search text
        page.wait_for_function("([n, f]) => document.querySelectorAll('table.records tbody tr').length === n && document.querySelector('.ed-bar h1').textContent.indexOf('" + FORM + "') === 0"
                               " && (f === null || document.getElementById('reccount').dataset.find === f)", arg=[n, find], timeout=15000)
    def find(text, n): page.fill('#recsearch', text); shown(n, text)
    shown(6)

    # ---- search
    page.click('#recsearch'); page.keyboard.type('bern', delay=40); shown(3)
    ok('search: a word finds the records with it in any answer, whatever the capitals', sorted(rows().locator('td:nth-child(6)').all_inner_texts()) == ['Ada', 'Cléo', 'Dan'] and '3 records' in page.inner_text('#reccount'),
       page.locator('table.records').inner_text()[:300])
    ok('search: the field keeps the cursor while the list changes', page.evaluate("document.activeElement.id") == 'recsearch' and page.input_value('#recsearch') == 'bern')
    page.keyboard.type(' good', delay=40); shown(2)
    ok('search: two words find the records that have both', sorted(rows().locator('td:nth-child(6)').all_inner_texts()) == ['Ada', 'Dan'])
    shot(page, 'r1-search')
    with page.expect_download() as dl: page.click('#csvexport')
    lines = open(dl.value.path(), 'rb').read()[3:].decode('utf-8').split('\r\n')
    ok('search: the CSV file holds the records found', len(lines) == 4 and ';Ada;Bern;31;' in lines[1] and ';Dan;Bern;24;' in lines[2], lines)
    find('länger', 1)
    ok('search: letters with accents and umlauts are found', rows().locator('td:nth-child(6)').all_inner_texts() == ['Cléo'])
    page.fill('#recsearch', '"x" & co'); page.wait_for_selector('#formmain .empty', timeout=15000)
    find('kurz; gerne', 1)
    ok('search: signs in the search text are taken as typed', rows().locator('td:nth-child(6)').all_inner_texts() == ['Cléo'])
    find('urgent', 1)
    ok('search: staff notes are searched as well', rows().locator('td:nth-child(6)').all_inner_texts() == ['Ada'])
    page.fill('#recsearch', 'nosuchword'); page.wait_for_selector('#formmain .empty', timeout=15000)
    ok('search: nothing found is said so', 'No record matches' in page.inner_text('#formmain .empty') and page.locator('table.records').count() == 0)
    find('', 6)
    page.select_option('.ed-bar select', '1'); shown(5); find('biel', 1)
    ok('search and status together', rows().locator('td:nth-child(6)').all_inner_texts() == ['Finn'])
    find('', 5); page.select_option('.ed-bar select', ''); shown(6)

    # ---- summary
    page.click('#recsummary'); page.wait_for_selector('.summary .sum', timeout=15000)
    card = lambda field: page.locator('.summary .sum', has=page.locator('h2', has_text=field))
    town = card('town')
    ok('summary: a field with few different answers shows how often each was given, most frequent first',
       town.locator('.bars li .v').all_inner_texts() == ['Bern', 'Biel', 'Thun'] and town.locator('.bars li .n').all_inner_texts() == ['3 · 50 %', '2 · 33.3 %', '1 · 16.7 %'], town.inner_text())
    ok('summary: the bar has the length of the share', town.locator('.bars li .bar i').first.evaluate("e => e.style.width") == '50%')
    age = card('age')
    ok('summary: a field left empty is counted as not answered', '5 of 6 answered' in age.inner_text() and '6 of 6 answered' in card('name').inner_text(), age.inner_text())
    ok('summary: numbers get range, mean, median and deviation', '24 to 45 · mean 32.4 · median 31 · deviation 9.13' in age.inner_text(), age.inner_text())
    ok('summary: the answers of a scale stand in the order of the scale', age.locator('.bars li .v').all_inner_texts() == ['24', '31', '38', '45'] and age.locator('.bars li .n').first.inner_text() == '2 · 40 %', age.inner_text())
    ok('summary: a field with free text says how many different answers there are', '5 different answers' in card('comment').inner_text() and card('comment').locator('.bars').count() == 0, card('comment').inner_text())
    ok('summary: the switches a form sends along are left out', page.locator('.summary .sum h2', has_text='in2my').count() == 0)
    shot(page, 'r2-summary')
    page.fill('#recsearch', 'bern'); page.wait_for_function("document.querySelector('#reccount').textContent.indexOf('3 ') === 0", timeout=15000)
    ok('summary: it describes the records found', card('town').locator('.bars li .n').all_inner_texts() == ['3 · 100 %', '0 · 0 %', '0 · 0 %'] and '24 to 45' in card('age').inner_text(), card('town').inner_text())
    page.fill('#recsearch', ''); page.wait_for_function("document.querySelector('#reccount').textContent.indexOf('6 ') === 0", timeout=15000)
    page.click('#recsummary'); shown(6)
    ok('summary: the button leads back to the records', page.locator('.summary').count() == 0 and rows().count() == 6)

    r = anon.request.get(BASE + '/u5/api.php?a=records&summary=1&form=' + FORM)
    ok('nobody gets the summary without signing in to the backend', r.status == 401, r.status)
    anon.close()
    page.evaluate(post, ['delete', {'name': FORM}])
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
    ok('no JavaScript errors', not errors, errors[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print(f'--- {len(checks) - len(failed)} passed, {len(failed)} failed ---')
sys.exit(1 if failed else 0)
