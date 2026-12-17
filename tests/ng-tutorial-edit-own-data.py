#!/usr/bin/env python3
"""
The tutorial "Let users edit their data", carried out on NG in the NG notation.

    python3 tests/ng-tutorial-edit-own-data.py NG_URL [SHOTS_DIR]

NG_URL is a scratch installation with the standard seed and the backend
account Temp (the test switches the texts to the NG notation and back).
Scenario 1: a form in the intranet that its user can open again, filled in
with what was sent, and send again; the earlier answer is kept as a version.
Scenario 2: a list with entries a user adds, changes and deletes - first with
the links written by hand, then with one line of the NG notation.
The pages and records it creates start with "!zzt"; the pages are deleted at the end.
"""
import os, sys, time
from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip('/')
SHOTS = sys.argv[2] if len(sys.argv) > 2 else None
checks = []
def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:500]))
def shot(page, name):
    if SHOTS: os.makedirs(SHOTS, exist_ok=True); page.screenshot(path=os.path.join(SHOTS, name + '.png'))

tag = str(int(time.time()))[-5:]
PROFILE, JFORM, JLIST = '!zztprofile' + tag, '!zztjform' + tag, '!zztjlist' + tag
mail_off = '<input type="hidden" name="in2my" value="off" /><input type="hidden" name="em2cu" value="off" /><input type="hidden" name="em2me" value="off" />'
profile_src = f"""# Your profile
:::form
:::fieldset Your data
:auth[You are signed in as]
:::html
<input type="hidden" name="thanks" value="thanks" />
{mail_off}
<label>Town*</label><input type="text" name="town_mandatory" />
<label>Instrument</label><select name="instrument"><option value="">please select</option><option>piano</option><option>bass</option><option>drums</option></select>
<input type="submit" value="save" />
:::
:::
:editable[]
:::"""
jform_src = f"""# A joke
:::form
:::fieldset Your joke
:auth[You are signed in as]
:::html
<input type="hidden" name="thanks" value="{JLIST}" />
{mail_off}
<input type="hidden" name="firstsaverwins" />
<label>Name*</label><input type="text" name="name_mandatory" />
<label>Joke*</label><textarea name="joke_mandatory"></textarea>
<input type="submit" value="save" /> <a href="index.php?c={JLIST}">cancel</a>
<!-- TOEDITITEMS_LOGINS_SAME_AS_[{JFORM}] -->
<!-- TODELETEITEMS_LOGINS_SAME_AS_[{JFORM}] -->
:::
:::
:::"""
jlist_by_hand = f"""# Jokes
[[{JFORM}|add|button]]
`<table id="jokes">`{{=html}}
{{{{dat fields="name*,joke*" form="{JFORM}" id="ALL" status="1" before="<tr><td>" after="</td><td><a href=\\"e?n={JFORM}&id=$id\\">edit</a> <a href=\\"d?n={JFORM}&id=$id\\">delete</a></td></tr>" between="</td><td>" sort="id desc"}}}}
`</table>`{{=html}}"""
jlist_one_line = f"""# Jokes
[[{JFORM}|add|button]]
{{{{dat fields="name*,joke*" form="{JFORM}" id="ALL" status="1" sort="id desc" table="Name,Joke" actions="edit=change,delete=remove"}}}}"""
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 860}, locale='en-GB')
    page = ctx.new_page(); errors = []; said = []
    page.on('pageerror', lambda e: errors.append(str(e) + ' @ ' + (e.stack or '').replace(chr(10), ' ')[:200]))
    page.on('dialog', lambda d: (said.append(d.message), d.accept()))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)

    def write(name, source):
        page.goto(BASE + '/u5/?edit=' + name.replace('!', '%21')); page.wait_for_selector('#code', timeout=15000)
        page.fill('#code', source); page.keyboard.press('Control+s')
        page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
    def visit(name):
        page.goto(BASE + '/index.php?c=' + name + '&l=de'); page.wait_for_selector('#content', timeout=15000)
    def send():
        page.click('form[name=u5form] input[type=submit]')

    # ---- scenario 1: a form its user can open again
    ok('scenario 1: a page in the intranet is created and gets the logins of the intranet', page.evaluate(post, ['create', {'name': PROFILE, 'typ': 'p'}]).get('ok')
       and page.evaluate("n=>fetch('api.php?a=object&name='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json())", PROFILE)['object']['logins'].strip() != '')
    write(PROFILE, profile_src)
    visit(PROFILE); page.wait_for_selector('form[name=u5form]')
    who = page.frame_locator('iframe[src*=authuser]').locator('body').inner_text()
    ok('scenario 1: the form tells who is signed in', 'You are signed in as' in who and 'Temp' in who, who)
    page.fill('[name=town_mandatory]', 'Bern'); page.select_option('[name=instrument]', 'bass'); send()
    page.wait_for_url('**c=thanks**', timeout=15000)
    visit(PROFILE); page.wait_for_function("document.forms.u5form && document.forms.u5form.town_mandatory.value !== ''", timeout=15000)
    ok('scenario 1: opened again, the form holds what was sent', page.input_value('[name=town_mandatory]') == 'Bern' and page.input_value('[name=instrument]') == 'bass',
       [page.input_value('[name=town_mandatory]'), page.input_value('[name=instrument]')])
    shot(page, 'e1-prefilled')
    page.fill('[name=town_mandatory]', 'Biel'); send(); page.wait_for_url('**c=thanks**', timeout=15000)
    visit(PROFILE); page.wait_for_function("document.forms.u5form && document.forms.u5form.town_mandatory.value !== ''", timeout=15000)
    ok('scenario 1: sent again, the new answer is the one shown', page.input_value('[name=town_mandatory]') == 'Biel')
    page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on'); page.click('.views button:nth-child(2)')
    page.wait_for_selector('[id="form-' + PROFILE + '"]', timeout=15000); page.locator('[id="form-' + PROFILE + '"]').click()
    page.wait_for_function("n => document.querySelector('.ed-bar h1') && document.querySelector('.ed-bar h1').textContent.indexOf(n) === 0 && document.querySelectorAll('table.records tr').length >= 2", arg=PROFILE, timeout=15000)
    status = lambda town: page.locator('table.records tr', has_text=town).locator('select').input_value()
    ok('scenario 1: the backend shows the current answer as new and keeps the earlier one as a version', page.locator('table.records tr').count() == 3 and status('Biel') == '1' and status('Bern') == '6',
       page.locator('table.records').inner_text()[:300])

    # ---- scenario 2: a list with entries to add, change and delete
    for n in (JFORM, JLIST): page.evaluate(post, ['create', {'name': n, 'typ': 'p'}])
    write(JFORM, jform_src); write(JLIST, jlist_by_hand)
    def add(name, joke):
        visit(JLIST); page.click('.buttonDiv'); page.wait_for_selector('form[name=u5form]', timeout=15000)
        page.fill('[name=name_mandatory]', name); page.fill('[name=joke_mandatory]', joke); send()
        page.wait_for_url('**' + JLIST.replace('!', '') + '**', timeout=15000)
    add('Ada', 'Why did the page cross the site?'); add('Ben', 'A table walks into a bar chart.')
    rows = page.locator('#jokes tr')
    ok('scenario 2: two entries are added from the list and shown newest first', rows.count() == 2 and 'Ben' in rows.nth(0).inner_text() and 'Ada' in rows.nth(1).inner_text(), page.locator('#content').inner_text()[:300])
    page.locator('#jokes tr', has_text='Ada').locator('a', has_text='edit').click(); page.wait_for_selector('[name=joke_mandatory]', timeout=15000)
    page.wait_for_function("document.querySelector('[name=joke_mandatory]').value !== ''", timeout=15000)
    ok('scenario 2: the link to edit opens the form with the entry', page.input_value('[name=name_mandatory]') == 'Ada' and 'cross the site' in page.input_value('[name=joke_mandatory]'))
    page.fill('[name=joke_mandatory]', 'To get to the other slide.'); send(); page.wait_for_url('**' + JLIST.replace('!', '') + '**', timeout=15000)
    ok('scenario 2: the changed entry is in the list once', page.locator('#jokes tr').count() == 2 and 'other slide' in page.locator('#jokes tr', has_text='Ada').inner_text(), page.locator('#content').inner_text()[:300])
    shot(page, 'e2-list-by-hand')

    # the same list from one line of the NG notation
    write(JLIST, jlist_one_line)
    page.wait_for_timeout(1500)
    pv = page.frame(name='u5preview')
    ok('scenario 2: one line gives the table with titles and the links', pv.locator('table.table th').count() == 3 and pv.locator('a.u5recordedit', has_text='change').count() == 2 and pv.locator('a.u5recorddelete', has_text='remove').count() == 2,
       pv.locator('#content').inner_html()[:400])
    shot(page, 'e2-one-line')
    visit(JLIST)
    page.locator('table.table tr', has_text='Ben').locator('a.u5recorddelete').click(); page.wait_for_selector('form[name=u5form] input[type=submit]', timeout=15000)
    shot(page, 'e2-delete')
    send(); page.wait_for_url('**' + JLIST.replace('!', '') + '**', timeout=15000)
    left = page.locator('table.table').inner_text()
    ok('scenario 2: the link to delete removes the entry after a confirmation', 'Ben' not in left and 'Ada' in left, left)
    page.locator('table.table tr', has_text='Ada').locator('a.u5recordedit').click(); page.wait_for_selector('[name=joke_mandatory]', timeout=15000)
    page.wait_for_function("document.querySelector('[name=joke_mandatory]').value !== ''", timeout=15000)
    ok('scenario 2: and its link to edit opens the entry', 'other slide' in page.input_value('[name=joke_mandatory]'))
    page.goto(BASE + '/u5/?edit=' + JLIST.replace('!', '%21')); page.wait_for_selector('#code')
    ok('scenario 2: the line is still there as typed', 'actions="edit=change,delete=remove"' in page.input_value('#code'), page.input_value('#code'))

    # someone who is not signed in gets neither the list nor the form
    anon = browser.new_context(); ap = anon.new_page()
    body = ''
    for n in (JLIST, JFORM):
        ap.goto(BASE + '/index.php?c=' + n + '&l=de'); body += ap.content()
    ok('without signing in, neither the list nor the form shows an entry', 'other slide' not in body and 'name="joke_mandatory"' not in body)
    anon.close()

    for n in (PROFILE, JFORM, JLIST): page.evaluate(post, ['delete', {'name': n}])
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
    ok('no JavaScript errors', not errors, errors[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print(f'--- {len(checks) - len(failed)} passed, {len(failed)} failed ---')
sys.exit(1 if failed else 0)
