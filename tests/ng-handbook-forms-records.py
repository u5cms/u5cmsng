#!/usr/bin/env python3
"""
The lesson "a form, its records, a directory with detail pages, an export",
carried out on NG in the NG notation (docs/ng/forms.md, docs/ng/form-records.md).

    python3 tests/ng-handbook-forms-records.py NG_URL [SHOTS_DIR]

NG_URL is a scratch installation with the standard seed and the backend
account Temp (the test switches the texts to the NG notation and back).
A course form that anyone may send; a list whose entries lead to a detail
page; a list of the visitor's own courses; what the form handler refuses;
the records in the backend and as a CSV file.
The pages and records it creates start with "zzt"; the pages are deleted at the end.
"""
import os, sys, time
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
FORM, LIST, DETAIL, MINE = 'zztcourse' + tag, 'zztcourses' + tag, 'zztcoursedetail' + tag, 'zztmycourses' + tag
form_src = f"""# Add a course
:::form
:::fields
thanks = {LIST}
in2my = off
em2cu = off
em2me = off
Course*: text
Town*: text
add: submit
:::
:::"""
list_src = f"""# Courses
{{{{dat fields="course*,town*" form="{FORM}" id="ALL" status="1" sort="id ASC" list=" / " link="{DETAIL}"}}}}

[[{FORM}|Add a course|button]]"""
detail_src = f"""# Course
{{{{dat fields="course*,town*" form="{FORM}" id="?" status="1" between=" in "}}}}

[[{LIST}|All courses]]"""
mine_src = f"""# My courses
{{{{dat fields="course*,town*" form="{FORM}" id="ALL" where="SELF" status="1" table="Course,Town" link="{DETAIL}"}}}}"""
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
records = """n=>fetch('api.php?a=records&form='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json())"""
UNI = 'Zürich – 東京 🙂'

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 860}, locale='en-GB', accept_downloads=True)
    page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e) + ' @ ' + (e.stack or '').replace(chr(10), ' ')[:200]))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)

    def write(name, source):
        page.goto(BASE + '/u5/?edit=' + name); page.wait_for_selector('#code', timeout=15000)
        page.fill('#code', source); page.keyboard.press('Control+s')
        page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
    def count(): return page.evaluate(records, FORM)['total']

    made = [page.evaluate(post, ['create', {'name': n, 'typ': 'p'}]).get('ok') for n in (FORM, LIST, DETAIL, MINE)]
    for n, s in ((FORM, form_src), (LIST, list_src), (DETAIL, detail_src), (MINE, mine_src)): write(n, s)
    page.wait_for_timeout(1200); shot(page, 'h1-own-list-in-editor')
    ok('four pages are created and written in the NG notation', all(made) and 'link="' + DETAIL + '"' in page.input_value('#code'), made)

    # ---- the form: what a visitor must do, and what the handler refuses
    page.goto(BASE + '/index.php?c=' + FORM + '&l=en'); page.wait_for_selector('form[name=u5form]', timeout=15000)
    page.fill('[name=town_mandatory]', 'Bern'); page.click('form[name=u5form] input[type=submit]'); page.wait_for_timeout(1500)
    ok('a form with an empty mandatory field is not sent', FORM in page.url and LIST not in page.url)
    page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on'); ok('and no record is stored', count() == 0, count())
    page.goto(BASE + '/index.php?c=' + FORM + '&l=en'); page.wait_for_selector('form[name=u5form]', timeout=15000)
    page.fill('[name=course_mandatory]', UNI); page.fill('[name=town_mandatory]', 'Bern'); page.click('form[name=u5form] input[type=submit]')
    page.wait_for_url('**' + LIST + '**', timeout=15000)
    ok('a complete form is accepted and leads to the page named by thanks', page.locator('ul.u5records li').count() == 1, page.locator('#content').inner_html()[:300])

    anon = browser.new_context(locale='en-GB'); ap = anon.new_page()
    ap.goto(BASE + '/index.php?c=' + FORM + '&l=en'); ap.wait_for_selector('form[name=u5form]', timeout=15000)
    ap.fill('[name=course_mandatory]', '=1+1; "x"'); ap.fill('[name=town_mandatory]', 'Biel'); ap.click('form[name=u5form] input[type=submit]')
    ap.wait_for_url('**' + LIST + '**', timeout=15000)
    ok('a visitor who is not signed in sends the form as well', ap.locator('ul.u5records li').count() == 2, ap.locator('#content').inner_html()[:300])

    base = {'thanks': LIST, 'in2my': 'off', 'em2cu': 'off', 'em2me': 'off'}
    handler = BASE + '/formsave.php?n=' + FORM + '&l=en'; ref = {'Referer': BASE + '/index.php?c=' + FORM + '&l=en'}
    page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on')
    before = count()
    anon.request.post(handler, form={**base, 'course_mandatory': '', 'town_mandatory': 'Thun'}, headers=ref)
    ok('sent straight to the handler, an empty mandatory field is refused', count() == before, count())
    r = anon.request.post(handler, form={**base, 'course_mandatory': 'Extra', 'town_mandatory': 'Thun', 'admin': '1'}, headers=ref)
    ok('a field the form does not have is refused', count() == before and 'ERROR' in r.text(), r.text()[:200])

    # ---- the directory: a list whose entries lead to a detail page
    page.goto(BASE + '/index.php?c=' + LIST + '&l=en'); page.wait_for_selector('ul.u5records', timeout=15000)
    items = page.locator('ul.u5records li')
    ok('the list shows the records in the order asked for, the fields joined as written', items.count() == 2 and items.nth(0).inner_text() == UNI + ' / Bern' and items.nth(1).inner_text() == '=1+1; "x" / Biel',
       page.locator('ul.u5records').inner_html())
    ok('the first field of each entry is the link', items.nth(1).locator('a.u5recordlink').inner_text() == '=1+1; "x"')
    shot(page, 'h2-list')
    items.nth(0).locator('a.u5recordlink').click(); page.wait_for_url('**' + DETAIL + '**', timeout=15000)
    ok('the link opens the detail page with the number of the record, and the page shows that record', 'id=' in page.url and UNI + ' in Bern' in page.locator('#content').inner_text() and 'Biel' not in page.locator('#content').inner_text(),
       [page.url, page.locator('#content').inner_text()[:200]])
    shot(page, 'h3-detail')

    # ---- order and choice by what was answered
    write(LIST, f"""# Courses
{{{{dat fields="town*,course*" form="{FORM}" id="ALL" sort="~town* DESC" list=": "}}}}

{{{{dat fields="course*" form="{FORM}" id="ALL" where="~town*~=bie" list=""}}}}

{{{{dat fields="course*" form="{FORM}" id="ALL" where="~town*~=b && ~course*~=1+1" list=""}}}}""")
    page.goto(BASE + '/index.php?c=' + LIST + '&l=en'); page.wait_for_selector('ul.u5records', timeout=15000)
    lists = page.locator('ul.u5records')
    ok('sort by an answer: the towns in descending order', lists.nth(0).locator('li').all_inner_texts() == ['Biel: =1+1; "x"', 'Bern: ' + UNI], lists.nth(0).inner_html())
    ok('choose by an answer: only the records whose town contains the text', lists.nth(1).locator('li').all_inner_texts() == ['=1+1; "x"'], lists.nth(1).inner_html())
    ok('choose by two answers at once', lists.nth(2).locator('li').all_inner_texts() == ['=1+1; "x"'], lists.nth(2).inner_html())
    page.goto(BASE + '/index.php?c=' + DETAIL + '&l=en'); page.wait_for_selector('#content', timeout=15000)
    ok('opened without a number, the detail page shows the first record', UNI + ' in Bern' in page.locator('#content').inner_text() and 'Biel' not in page.locator('#content').inner_text(), page.locator('#content').inner_text()[:200])
    page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on'); write(LIST, list_src)

    # ---- own records
    page.goto(BASE + '/index.php?c=' + MINE + '&l=en'); page.wait_for_selector('table.table', timeout=15000)
    mine = page.locator('table.table').inner_text()
    ok('signed in, the list of own records shows what this user sent and nothing else', UNI in mine and 'Biel' not in mine and page.locator('table.table a.u5recordlink').count() == 1, mine)
    ap.goto(BASE + '/index.php?c=' + MINE + '&l=en'); ap.wait_for_selector('#content', timeout=15000)
    theirs = ap.locator('#content').inner_text()
    ok('not signed in, it shows what was sent without signing in, not the records of a user', UNI not in theirs and 'Biel' in theirs, theirs)

    # ---- the records in the backend, and as a file
    page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on'); page.click('.views button:nth-child(2)')
    page.wait_for_selector('[id="form-' + FORM + '"]', timeout=15000); page.locator('[id="form-' + FORM + '"]').click()
    page.wait_for_function("n => document.querySelector('.ed-bar h1') && document.querySelector('.ed-bar h1').textContent.indexOf(n) === 0 && document.querySelectorAll('table.records tbody tr').length >= 2", arg=FORM, timeout=15000)
    heads = page.locator('table.records thead th').all_inner_texts()
    ok('Form data shows the answers before the switches the form sends along', heads.index('course*') < heads.index('in2my') and heads.index('town*') < heads.index('em2cu'), heads)
    ok('Form data shows both records with their text as sent', UNI in page.locator('table.records').inner_text() and '=1+1; "x"' in page.locator('table.records').inner_text(), page.locator('table.records').inner_text()[:300])
    shot(page, 'h4-form-data')
    with page.expect_download() as dl: page.click('#csvexport')
    path = dl.value.path(); raw = open(path, 'rb').read(); text = raw[3:].decode('utf-8'); lines = text.split('\r\n')
    ok('CSV: the button downloads a file named after the form', dl.value.suggested_filename.startswith(FORM + '-') and dl.value.suggested_filename.endswith('.csv'), dl.value.suggested_filename)
    ok('CSV: UTF-8 with a byte order mark, one line of titles, one line per record', raw[:3] == b'\xef\xbb\xbf' and lines[0] == 'ID;Status;Notes;User;course*;town*;in2my;em2cu;em2me;Sent;IP' and len(lines) == 4 and lines[3] == '', lines)
    ok('CSV: text in any script arrives as sent, with the user who sent it', ';temp;' + UNI + ';Bern;off;off;off;' in lines[1], lines[1])
    ok('CSV: a value with a semicolon or quotation marks stays one cell, and one a spreadsheet would calculate is marked as text', ';"\'=1+1; ""x""";Biel;off;' in lines[2], lines[2])
    second = page.evaluate(records, FORM)['records'][0]['id']
    page.evaluate(post, ['record', {'id': second, 'status': 4}])
    page.select_option('.ed-bar select', '4'); page.wait_for_function("document.querySelectorAll('table.records tbody tr').length === 1", timeout=15000)
    with page.expect_download() as dl: page.click('#csvexport')
    lines = open(dl.value.path(), 'rb').read()[3:].decode('utf-8').split('\r\n')
    ok('CSV: with a status chosen, the file holds the records of that status', len(lines) == 3 and ';4;' in lines[1] and 'Biel' in lines[1] and '-status4-' in dl.value.suggested_filename, [lines, dl.value.suggested_filename])
    r = anon.request.get(BASE + '/u5/api.php?a=records&format=csv&form=' + FORM)
    ok('CSV: nobody gets the file without signing in to the backend', r.status == 401 and UNI not in r.text(), [r.status, r.text()[:100]])
    page.goto(BASE + '/index.php?c=' + LIST + '&l=en'); page.wait_for_selector('#content', timeout=15000)
    ok('a record whose status changed leaves the list that asks for status 1', page.locator('ul.u5records li').count() == 1 and 'Biel' not in page.locator('#content').inner_text(), page.locator('#content').inner_text()[:200])
    page.goto(BASE + '/index.php?c=' + DETAIL + '&l=en&id=' + str(second)); page.wait_for_selector('#content', timeout=15000)
    ok('and its detail page no longer shows it', 'Biel' not in page.locator('#content').inner_text(), page.locator('#content').inner_text()[:200])

    anon.close()
    page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on')
    for n in (FORM, LIST, DETAIL, MINE): page.evaluate(post, ['delete', {'name': n}])
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
    ok('no JavaScript errors', not errors, errors[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print(f'--- {len(checks) - len(failed)} passed, {len(failed)} failed ---')
sys.exit(1 if failed else 0)
