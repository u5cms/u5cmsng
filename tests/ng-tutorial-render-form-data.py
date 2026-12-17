#!/usr/bin/env python3
"""
The tutorial "Show data entered in a form on a page", carried out on NG in the NG notation.

    python3 tests/ng-tutorial-render-form-data.py NG_URL [SHOTS_DIR]

NG_URL is a scratch installation with the standard seed, the backend account
Temp and the texts in the NG notation (the test switches to it and back).
Steps: 1 build a form with a name, an address, a choice and an upload;
2 three visitors send it, one with a picture; 3 the records appear in the
backend, one is released; 4 a second page shows them: one field, by status,
with a separator, with the picture, several fields, as a table written by
hand; 5 the same table with one line of the NG notation; 6 the form once more with
its fields written one per line.
The pages and records it creates stay on the installation under names that
start with "zzt".
"""
import struct, sys, time, zlib, os, tempfile
from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip('/')
SHOTS = sys.argv[2] if len(sys.argv) > 2 else None
checks = []
def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:500]))
def shot(page, name):
    if SHOTS: os.makedirs(SHOTS, exist_ok=True); page.screenshot(path=os.path.join(SHOTS, name + '.png'))

def png(path, w=40, h=30, rgb=(200, 60, 30)):
    raw = b''.join(b'\x00' + bytes(rgb) * w for _ in range(h))
    chunk = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))

tag = str(int(time.time()))[-5:]
FORM, LIST = 'zztsurvey' + tag, 'zztpeople' + tag
form_src = f"""# Jazz survey
:::form
:::fieldset Your answer
:::html
<input type="hidden" name="thanks" value="thanks" />
<label>Name* <input type="text" name="name_mandatory" /></label>
<label>E-mail* <input type="text" name="youremail_mandatory" /></label>
<label>Do you like jazz?*
<select name="LikeJazz_mandatory"><option value="">please select</option><option>+1</option><option>+2</option><option>+3</option><option>+4</option><option>+5</option></select></label>
<label>Your photo <script src="upload"></script></label>
<input type="submit" value="send" />
:::
:::
:::"""
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 860}, locale='en-GB')
    page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e) + ' @ ' + (e.stack or '').replace(chr(10), ' ')[:300]))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)

    def write(name, source, title=None):
        """Open the object in the editor, replace its text, save with Ctrl+S."""
        page.goto(BASE + '/u5/?edit=' + name); page.wait_for_selector('#code', timeout=15000)
        page.fill('#code', source); page.keyboard.press('Control+s')
        page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
    def live(name, extra=''):
        return ctx.request.get(BASE + '/index.php?c=' + name + '&l=de' + extra).text()
    def content(html):
        a = html.find('id="content"'); return html[a:html.find('id="footer"', a) if html.find('id="footer"', a) > 0 else a + 6000]

    # ---- 1. the form
    ok('step 1: a page for the form is created', page.evaluate(post, ['create', {'name': FORM, 'typ': 'p'}]).get('ok'))
    write(FORM, form_src)
    page.wait_for_timeout(1500)
    pv = page.frame(name='u5preview')
    ok('step 1: the preview shows the form with its group, fields and upload', pv.locator('fieldset legend', has_text='Your answer').count() == 1 and pv.locator('[name=name_mandatory]').count() == 1
       and pv.locator('select[name=LikeJazz_mandatory] option').count() == 6, pv.locator('#content').inner_html()[:300])
    shot(page, 't1-form-in-editor')

    # ---- 2. three visitors send it
    pic = os.path.join(tempfile.mkdtemp(), 'photo.png'); png(pic)
    people = [('Ada Example', 'ada@example.org', '+4', True), ('Ben Sample', 'ben@example.org', '+1', False), ('Cleo Test', 'cleo@example.org', '+5', False)]
    sent = 0
    for name, mail, jazz, with_photo in people:
        vctx = browser.new_context(viewport={'width': 1280, 'height': 800}); vp = vctx.new_page()
        vp.on('dialog', lambda d: d.accept())                      # the scratch installation has no mail transport: the notice about the e-mail is expected
        vp.goto(BASE + '/index.php?c=' + FORM + '&l=de'); vp.wait_for_selector('form[name=u5form]', timeout=15000)
        vp.fill('input[name=name_mandatory]', name); vp.fill('input[name=youremail_mandatory]', mail); vp.select_option('select[name=LikeJazz_mandatory]', jazz)
        if with_photo:
            up = [f for f in vp.frames if 'upload.php' in f.url][0]
            up.set_input_files('input[type=file]', pic)
            vp.wait_for_function("document.forms.u5form.userupload1.value.indexOf('photo.png') > 0", timeout=15000)
        vp.click('form[name=u5form] input[type=submit]')
        try: vp.wait_for_url('**c=thanks**', timeout=15000); sent += 1
        except Exception as e: print('     not sent:', name, str(e)[:120])
        vctx.close()
    ok('step 2: three visitors send the form and reach the thanks page', sent == 3, sent)
    vctx = browser.new_context(); vp = vctx.new_page(); said = []
    vp.on('dialog', lambda d: (said.append(d.message), d.accept()))
    vp.goto(BASE + '/index.php?c=' + FORM + '&l=de'); vp.wait_for_selector('form[name=u5form]'); vp.click('form[name=u5form] input[type=submit]'); vp.wait_for_timeout(1500)
    ok('step 2: an empty form is not accepted', 'c=thanks' not in vp.url, vp.url); vctx.close()

    # ---- 3. the records in the backend
    page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on'); page.click('.views button:nth-child(2)')
    page.wait_for_selector('#form-' + FORM, timeout=15000); page.click('#form-' + FORM); page.wait_for_function("n => document.querySelector('.ed-bar h1') && document.querySelector('.ed-bar h1').textContent.indexOf(n) === 0 && document.querySelectorAll('table.records tr').length >= 4", arg=FORM, timeout=15000)
    rows = page.locator('table.records tr').count() - 1
    text = page.locator('table.records').inner_text()
    ok('step 3: the column of the record status is called Status', 'Status' in page.locator('table.records th').nth(1).inner_text() and 'Publicity' not in page.locator('table.records th').nth(1).inner_text(), page.locator('table.records th').nth(1).inner_text())
    ok('step 3: the backend lists the three records with their fields', rows == 3 and 'Ada Example' in text and 'cleo@example.org' in text and '+5' in text, text[:300])
    shot(page, 't3-records')
    row = page.locator('table.records tr', has_text='Cleo Test')
    row.locator('select').select_option('4'); page.wait_for_timeout(1200)
    page.click('.views button:nth-child(1)'); page.click('.views button:nth-child(2)'); page.wait_for_selector('#form-' + FORM, timeout=15000); page.click('#form-' + FORM); page.wait_for_function("n => document.querySelector('.ed-bar h1') && document.querySelector('.ed-bar h1').textContent.indexOf(n) === 0 && document.querySelectorAll('table.records tr').length >= 4", arg=FORM, timeout=15000)
    ok('step 3: a record is released (status 4) and stays so', page.locator('table.records tr', has_text='Cleo Test').locator('select').input_value() == '4')

    # ---- 4. a page that shows the records
    ok('step 4: a page for the list is created', page.evaluate(post, ['create', {'name': LIST, 'typ': 'p'}]).get('ok'))
    write(LIST, f'# People\n{{{{dat fields="name*" form="{FORM}"}}}}')
    c = content(live(LIST))
    ok('step 4: one field of every record', all(n in c for n in ['Ada Example', 'Ben Sample', 'Cleo Test']) and 'ada@example.org' not in c, c[:400])
    write(LIST, f'# People\n{{{{dat fields="name*" form="{FORM}" status="1"}}}}')
    c = content(live(LIST))
    ok('step 4: only new records (status 1)', 'Ada Example' in c and 'Ben Sample' in c and 'Cleo Test' not in c, c[:400])
    write(LIST, f'# People\n{{{{dat fields="name*" form="{FORM}" status="4"}}}}')
    c = content(live(LIST))
    ok('step 4: only released records (status 4)', 'Cleo Test' in c and 'Ada Example' not in c, c[:400])
    write(LIST, f'# People\n{{{{dat fields="name*" form="{FORM}" status="1" before="<i class=sep>·</i> "}}}}')
    c = content(live(LIST))
    ok('step 4: something before each record', c.count('<i class=sep>') == 2, c[:400])
    write(LIST, f'# People\n{{{{dat fields="name*,userupload1" form="{FORM}" status="1" before="<br>" images="0x100"}}}}')
    c = content(live(LIST))
    ok('step 4: the uploaded picture, 100 pixels high, beside the record that has one', c.count('class="formdataimg"') == 1 and 'max-height:100px' in c and c.find('Ada Example') < c.find('formdataimg') < c.find('Ben Sample'), c[:600])
    write(LIST, f'# People\n{{{{dat fields="name*,youremail*,LikeJazz*" form="{FORM}" status="1" before="<br>"}}}}')
    c = content(live(LIST))
    ok('step 4: several fields', 'ada@example.org' in c and '+4' in c and 'ben@example.org' in c, c[:400])
    by_hand = f'# People\n<table class="JazzTable"><tr><th>Name</th><th>E-mail</th><th>Jazz</th></tr>\n{{{{dat fields="name*,youremail*,LikeJazz*" form="{FORM}" status="1" before="<tr><td>" after="</td></tr>" between="</td><td>"}}}}\n</table>\nA line with a <b>bold</b> word and a break<br>in it.'
    write(LIST, by_hand)
    c = content(live(LIST))
    ok('step 4: a table written by hand: lines of HTML around the command, cells from its separators', 'class="JazzTable"' in c and c.count('<tr><td>') == 2 and '<td>ada@example.org</td>' in c.replace(' ', ''), c[:600])
    ok('step 4: tags typed in a sentence are HTML', '<b>bold</b>' in c and 'break<br>in it' in c, c[-300:])

    # ---- 5. the same in one line
    write(LIST, f'# People\n{{{{dat fields="name*,youremail*,LikeJazz*" form="{FORM}" status="1" table="Name,E-mail,Jazz"}}}}')
    page.wait_for_timeout(1500)
    c = content(live(LIST))
    ok('step 5: the table from one line of the NG notation', '<th>Name</th><th>E-mail</th><th>Jazz</th>' in c and c.count('<tr><td>') == 2 and 'Ben Sample' in c, c[:600])
    pv = page.frame(name='u5preview')
    ok('step 5: the preview shows it while typing', pv.locator('table.table th').count() == 3 and pv.locator('table.table td', has_text='Ada Example').count() == 1)
    shot(page, 't5-table')
    page.goto(BASE + '/u5/?edit=' + LIST); page.wait_for_selector('#code')
    ok('step 5: the line is still there as typed', 'table="Name,E-mail,Jazz"' in page.input_value('#code'), page.input_value('#code'))
    helpers = page.evaluate("[...document.querySelectorAll('.toolbar .tool')].map(b => b.textContent)")
    ok('the syntax helpers offer the record command', 'records' in helpers, helpers)

    # ---- 6. the form again, its fields written one per line
    FORM2 = 'zztsurveyb' + tag
    page.evaluate(post, ['create', {'name': FORM2, 'typ': 'p'}])
    write(FORM2, '''# Jazz survey
:::form
:::fieldset Your answer
:::fields
thanks = thanks
Name*: text
E-mail*: email as youremail
Do you like jazz?*: select +1 | +2 | +3 | +4 | +5 as LikeJazz
Your photo: upload
send: submit
:::
:::
:::''')
    page.wait_for_timeout(1500)
    pv = page.frame(name='u5preview')
    ok('step 6: fields written one per line give the same form', pv.locator('fieldset legend', has_text='Your answer').count() == 1 and pv.locator('input[name=name_mandatory]').count() == 1
       and pv.locator('input[type=email][name=youremail_mandatory]').count() == 1 and pv.locator('select[name=LikeJazz_mandatory] option').count() == 6, pv.locator('#content').inner_html()[:500])
    shot(page, 't6-fields')
    vctx = browser.new_context(viewport={'width': 1280, 'height': 800}); vp = vctx.new_page(); vp.on('dialog', lambda d: d.accept())
    vp.goto(BASE + '/index.php?c=' + FORM2 + '&l=de'); vp.wait_for_selector('form[name=u5form]', timeout=15000)
    vp.locator('label', has_text='Name').click()
    ok('step 6: a label leads to its field', vp.evaluate("document.activeElement.name") == 'name_mandatory', vp.evaluate("document.activeElement.name"))
    vp.fill('input[name=name_mandatory]', 'Dora Line'); vp.fill('input[name=youremail_mandatory]', 'dora@example.org'); vp.select_option('select[name=LikeJazz_mandatory]', '+3')
    up = [f for f in vp.frames if 'upload.php' in f.url][0]; up.set_input_files('input[type=file]', pic)
    vp.wait_for_function("document.forms.u5form.userupload1.value.indexOf('photo.png') > 0", timeout=15000)
    vp.click('form[name=u5form] input[type=submit]'); vp.wait_for_url('**c=thanks**', timeout=15000); vctx.close()
    write(LIST, f'# People\n{{{{dat fields="name*,youremail*,LikeJazz*,userupload1" form="{FORM2}" table="Name,E-mail,Jazz,Photo" images="0x60"}}}}')
    c = content(live(LIST))
    ok('step 6: its records are stored under the same field names', 'Dora Line' in c and 'dora@example.org' in c and '+3' in c and 'formdataimg' in c, c[:600])
    page.goto(BASE + '/u5/?edit=' + FORM2); page.wait_for_selector('#code')
    ok('step 6: the field lines are still there as typed', 'E-mail*: email as youremail' in page.input_value('#code'))

    for n in (FORM, LIST, FORM2): page.evaluate(post, ['delete', {'name': n}])
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
    ok('no JavaScript errors in the backend', not errors, errors[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print(f'--- {len(checks) - len(failed)} passed, {len(failed)} failed ---')
sys.exit(1 if failed else 0)
