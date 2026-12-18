#!/usr/bin/env python3
"""
The tutorial "Multipage surveys", carried out on NG in the NG notation.

    python3 tests/ng-tutorial-multipage-survey.py NG_URL [SHOTS_DIR]

NG_URL is a scratch installation with the standard seed and the backend
account Temp (the test switches the texts to the NG notation and back).
A survey of two pages, each a form of its own that leads to the next; both ask
for the e-mail address, which the browser remembers. Three people start, two
finish. In the backend the answers of the second page are shown beside the
records of the first, matched by the address, and exported as one file.
The pages and records it creates start with "zzt"; the pages are deleted at the end.
"""
import os, sys, time
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip('/')
SHOTS = sys.argv[2] if len(sys.argv) > 2 else None
checks = []
def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:700]))

tag = str(int(time.time()))[-5:]
ONE, TWO, DONE, OTHER = 'zztstepone' + tag, 'zztsteptwo' + tag, 'zztdone' + tag, 'zztother' + tag
one_src = f"""# 1 of 2. Choose a workshop
:::form
:::fields
thanks = {TWO}
mail: none
E-mail*: email remember as youremail
Workshop*: select Map reading | Bookbinding
Save and continue: submit
:::
:::"""
two_src = f"""# 2 of 2. How will you attend?
:::form
:::fields
thanks = {DONE}
mail: none
E-mail*: email remember as youremail
First name*: text
Attendance*: select Online | In person
Finish survey: submit
:::
:::"""
other_src = """# Colours
:::form
:::fields
thanks = thanks
mail: none
Colour: text
send: submit
:::
:::"""
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
records = """n=>fetch('api.php?a=records&form='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json())"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 640}, locale='en-GB', accept_downloads=True)
    page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    for name, src in ((DONE, '# Survey complete\nThank you.'), (TWO, two_src), (ONE, one_src), (OTHER, other_src)):
        page.evaluate(post, ['create', {'name': name, 'typ': 'p'}])
        page.goto(BASE + '/u5/?edit=' + name); page.wait_for_selector('#code', timeout=15000)
        page.fill('#code', src); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)

    def person(address, workshop, first=None, attendance=None):
        c = browser.new_context(locale='en-GB'); pg = c.new_page(); seen = {}
        pg.goto(BASE + '/index.php?c=' + ONE + '&l=en'); pg.wait_for_selector('form[name=u5form]', timeout=15000)
        pg.click('[name=youremail_mandatory]'); pg.keyboard.type(address); pg.keyboard.press('Tab')
        pg.select_option('[name=workshop_mandatory]', workshop); pg.click('form[name=u5form] input[type=submit]')
        pg.wait_for_url('**' + TWO + '**', timeout=20000); pg.wait_for_selector('form[name=u5form]', timeout=15000); pg.wait_for_timeout(400)
        seen['prefilled'] = pg.input_value('[name=youremail_mandatory]')
        if first:
            pg.fill('[name=firstname_mandatory]', first); pg.select_option('[name=attendance_mandatory]', attendance); pg.click('form[name=u5form] input[type=submit]')
            pg.wait_for_url('**' + DONE + '**', timeout=20000); seen['end'] = pg.locator('#content').inner_text()
        c.close(); return seen

    alex = person('alex+workshop@example.org', 'Map reading', 'Alex', 'Online')
    ok('the first page leads to the second, where the address is already filled in', alex['prefilled'] == 'alex+workshop@example.org', alex)
    ok('the second page leads to the end of the survey', 'Survey complete' in alex.get('end', ''), alex)
    person('Jo@example.org', 'Bookbinding', 'Jo', 'In person')
    lee = person('lee@example.org', 'Map reading')
    ok('someone may stop after the first page', lee['prefilled'] == 'lee@example.org' and 'end' not in lee)
    anon = browser.new_context(locale='en-GB')
    anon.request.post(BASE + '/formsave.php?n=' + OTHER + '&l=en', data=urlencode({'thanks': 'thanks', 'in2my': 'off', 'em2cu': 'off', 'em2me': 'off', 'colour': 'green'}),
                      headers={'Referer': BASE + '/index.php?c=' + OTHER + '&l=en', 'Content-Type': 'application/x-www-form-urlencoded'})
    # Jo answers the second page once more, with the address in small letters: the later answer is the one that counts
    anon.request.post(BASE + '/formsave.php?n=' + TWO + '&l=en', data=urlencode({'thanks': DONE, 'in2my': 'off', 'em2cu': 'off', 'em2me': 'off', 'youremail_mandatory': 'jo@example.org', 'firstname_mandatory': 'Jo', 'attendance_mandatory': 'Online'}),
                      headers={'Referer': BASE + '/index.php?c=' + TWO + '&l=en', 'Content-Type': 'application/x-www-form-urlencoded'})
    anon.close()

    page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on')
    ok('each page keeps its own records: three starts, three answers to the second page', page.evaluate(records, ONE)['total'] == 3 and page.evaluate(records, TWO)['total'] == 3,
       [page.evaluate(records, ONE)['total'], page.evaluate(records, TWO)['total']])

    # ---- the two forms side by side
    page.click('.views button:nth-child(2)'); page.wait_for_selector('[id="form-' + ONE + '"]', timeout=15000); page.locator('[id="form-' + ONE + '"]').click()
    page.wait_for_function("n => document.querySelector('.ed-bar h1') && document.querySelector('.ed-bar h1').textContent.indexOf(n) === 0 && document.querySelectorAll('table.records tbody tr').length === 3", arg=ONE, timeout=15000)
    page.select_option('#recwith', TWO); page.wait_for_function("n => document.getElementById('reccount').dataset.with === n", arg=TWO, timeout=15000)
    heads = page.locator('table.records thead th').all_inner_texts()
    ok('Form data: the answers of the second page are added as columns named after their form', TWO + ': firstname*' in heads and TWO + ': attendance*' in heads and heads.count('youremail*') == 1, heads)
    ok('Form data: it says how many records have a partner and by which field they are matched', '2 with answers in ' + TWO + ' (matched by youremail*)' in page.inner_text('#reccount'), page.inner_text('#reccount'))
    row = lambda who: page.locator('table.records tbody tr', has_text=who).locator('td').all_inner_texts()
    col = lambda name: heads.index(name)
    ok('Form data: who finished has the answers of both pages in one row', row('alex+workshop')[col(TWO + ': firstname*')] == 'Alex' and row('alex+workshop')[col(TWO + ': attendance*')] == 'Online' and row('alex+workshop')[col('workshop*')] == 'Map reading', row('alex+workshop'))
    ok('Form data: who stopped has empty cells there', row('lee@')[col(TWO + ': firstname*')] == '' and row('lee@')[col(TWO + ': attendance*')] == '', row('lee@'))
    ok('Form data: capitals in the address do not matter, and of two answers the later one counts', row('Jo@example.org')[col(TWO + ': attendance*')] == 'Online', row('Jo@example.org'))
    if SHOTS: os.makedirs(SHOTS, exist_ok=True); page.screenshot(path=os.path.join(SHOTS, 'survey-joined.png'))
    with page.expect_download() as dl: page.click('#csvexport')
    lines = open(dl.value.path(), 'rb').read()[3:].decode('utf-8').split('\r\n')
    ok('CSV: one file with the columns of both pages', lines[0] == f'ID;Status;Notes;User;youremail*;workshop*;{TWO}: firstname*;{TWO}: attendance*;in2my;em2cu;em2me;Sent;IP' and len(lines) == 5, lines[0])
    ok('CSV: the row of someone who finished, and of someone who stopped', any(';alex+workshop@example.org;Map reading;Alex;Online;' in l for l in lines) and any(';lee@example.org;Map reading;;;' in l for l in lines), lines)
    page.fill('#recsearch', 'online'); page.wait_for_function("document.getElementById('reccount').dataset.find === 'online' && document.querySelectorAll('table.records tbody tr').length === 2", timeout=15000)
    ok('search reads the added answers as well', True)
    page.fill('#recsearch', ''); page.wait_for_function("document.getElementById('reccount').dataset.find === '' && document.querySelectorAll('table.records tbody tr').length === 3", timeout=15000)
    page.click('#recsummary'); page.wait_for_selector('.summary .sum', timeout=15000)
    card = page.locator('.summary .sum', has=page.locator('h2', has_text=TWO + ': attendance'))
    ok('summary: how many of those who started answered the second page, and what', '2 of 3 answered' in card.inner_text() and card.locator('.bars li .v').all_inner_texts() == ['Online', 'In person'] and card.locator('.bars li .n').all_inner_texts() == ['2 · 100 %', '0 · 0 %'], card.inner_text())
    page.click('#recsummary'); page.wait_for_selector('table.records', timeout=15000)
    page.select_option('#recwith', OTHER); page.wait_for_function("document.getElementById('reccount') && document.getElementById('reccount').dataset.with === '' && document.getElementById('recwith').value === ''", timeout=15000)
    ok('two forms without a common field are not put together, and the view says why', 'no field in common' in page.inner_text('#toast, .toast'), page.inner_text('#toast, .toast'))

    for name in (ONE, TWO, DONE, OTHER): page.evaluate(post, ['delete', {'name': name}])
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
    ok('no JavaScript errors', not errors, errors[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print(f'--- {len(checks) - len(failed)} passed, {len(failed)} failed ---')
sys.exit(1 if failed else 0)
