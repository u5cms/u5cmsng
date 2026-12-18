#!/usr/bin/env python3
"""
The form tutorials (file uploads, pseudo captcha, date picker, text with a
character counter) carried out on NG with fields written one per line.

    python3 tests/ng-tutorial-form-fields.py NG_URL [SHOTS_DIR]

NG_URL is a scratch installation with the standard seed and the backend
account Temp (the test switches the texts to the NG notation and back).
One form with every kind of field is built; a visitor fills it in wrongly in
several ways and then correctly; the stored record is read in the backend.
The page starts with "zzt" and is deleted at the end; its records stay.
"""
import os, struct, sys, tempfile, time, zlib
from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip('/')
SHOTS = sys.argv[2] if len(sys.argv) > 2 else None
checks = []
def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:500]))
def shot(page, name):
    if SHOTS: os.makedirs(SHOTS, exist_ok=True); page.screenshot(path=os.path.join(SHOTS, name + '.png'), full_page=True)
def png(path, w=40, h=30, rgb=(30, 120, 200)):
    raw = b''.join(b'\x00' + bytes(rgb) * w for _ in range(h))
    chunk = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))

FORM = 'zztfields' + str(int(time.time()))[-5:]
SOURCE = """# Workshop
:::form
:::fieldset Your booking
:::fields
thanks = thanks
em2cu = off
em2me = off
in2my = off
Name*: text
Seats*: number 1..4
Day*: date 2027-03-01..2027-03-31
Meal*: radio meat | fish | vegetarian
I accept the rules*: checkbox
Newsletter: checkbox
Why do you want to come?*: textarea 40..200 as motivation
Portrait*: upload
Poster: upload
How much is hundred minus one (enter digits)?: captcha
book: submit
:::
:::
:::"""
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 900}, locale='en-GB')
    page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    page.evaluate(post, ['create', {'name': FORM, 'typ': 'p'}])
    page.goto(BASE + '/u5/?edit=' + FORM); page.wait_for_selector('#code', timeout=15000)
    page.fill('#code', SOURCE); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
    page.wait_for_timeout(1500); shot(page, 'f1-editor')

    vctx = browser.new_context(viewport={'width': 1100, 'height': 1000}); v = vctx.new_page(); said = []; verr = []
    v.on('dialog', lambda d: (said.append(d.message), d.accept())); v.on('pageerror', lambda e: verr.append(str(e)))
    def open_form():
        v.goto(BASE + '/index.php?c=' + FORM + '&l=de'); v.wait_for_selector('form[name=u5form]', timeout=15000)
    def send():
        v.click('form[name=u5form] input[type=submit]'); v.wait_for_timeout(1800); return 'c=thanks' in v.url
    def upload(index, path):
        frame = v.frame(name='iuserupload%d' % (index + 1)) or v.frame(name='iuserupload%d_mandatory' % (index + 1))
        frame.set_input_files('input[type=file]', path)
        v.wait_for_function("i => (document.forms.u5form['userupload' + i] || document.forms.u5form['userupload' + i + '_mandatory']).value.indexOf('portrait') >= 0", arg=index + 1, timeout=15000)
    pic = os.path.join(tempfile.mkdtemp(), 'portrait.png'); png(pic)
    open_form()
    kinds = v.evaluate("[...document.forms.u5form.elements].filter(e => e.name && e.type !== 'hidden').map(e => e.name + ':' + e.type)")
    ok('every kind of field is in the form', all(k in kinds for k in ['name_mandatory:text', 'seats_mandatory:number', 'day_mandatory:date', 'meal_mandatory:radio',
        'newsletter:checkbox', 'motivation_mandatory:textarea', 'userupload1_mandatory:text', 'cliving_mandatory:text']) and len([f for f in v.frames if 'upload.php' in f.url]) == 2, kinds)
    ok('number and date carry their range', v.get_attribute('[name=seats_mandatory]', 'max') == '4' and v.get_attribute('[name=day_mandatory]', 'min') == '2027-03-01')
    shot(v, 'f2-form')

    def fill(seats='2', day='2027-03-14', motivation='I want to learn how pages are written and kept by many hands.', captcha='99', portrait=True, accept=True):
        open_form()
        v.fill('[name=name_mandatory]', 'Ada Example'); v.fill('[name=seats_mandatory]', seats); v.fill('[name=day_mandatory]', day)
        v.check('[name=meal_mandatory][value=fish]')
        if accept: v.locator('label', has_text='I accept the rules').locator('input[type=checkbox]').check()
        v.fill('[name=motivation_mandatory]', motivation); v.fill('[name=cliving_mandatory]', captcha)
        if portrait: upload(0, pic)
        v.wait_for_timeout(300)

    fill(motivation='Too short.')
    counter = v.locator('.u5fcount').inner_text()
    ok('counted text: the counter shows the length and the range', counter.startswith('10 / 40') and '200' in counter, counter)
    ok('counted text: a text that is too short is not accepted', not send(), v.url)
    fill(captcha='98')
    ok('captcha: a wrong answer is not accepted', not send(), v.url)
    fill(portrait=False)
    ok('upload: a form without the mandatory file is not accepted', not send(), v.url)
    fill(accept=False)
    ok('checkbox: a form without the mandatory tick is not accepted', not send(), v.url)
    fill(seats='9')
    ok('number: a value outside the range is not accepted', not send(), v.url)
    fill(); upload(1, pic)
    counter = v.locator('.u5fcount').inner_text()
    ok('counted text: in range, the counter says so', counter.startswith('61 / 40'), counter)
    shot(v, 'f3-filled')
    ok('filled in correctly, the form is accepted', send(), [v.url, said[-2:]])
    ok('no JavaScript errors on the form page', not verr, verr[:3])

    r = page.evaluate("n=>fetch('api.php?a=records&form='+encodeURIComponent(n)+'&offset=0&limit=10',{credentials:'same-origin'}).then(r=>r.json())", FORM)
    rows = r.get('records') or []
    f = rows[0]['fields'] if rows else {}
    ok('one record is stored', len(rows) == 1, r)
    ok('the record holds the answers under the field names', f.get('name_mandatory') == 'Ada Example' and f.get('seats_mandatory') == '2' and f.get('day_mandatory') == '2027-03-14' and f.get('meal_mandatory') == 'fish'
       and f.get('iaccepttherules_mandatory') == 'yes' and 'many hands' in f.get('motivation_mandatory', '') and f.get('motivationlength_mandatory') == 'ok', f)
    ok('the record holds both files', 'portrait' in f.get('userupload1_mandatory', '') and 'portrait' in f.get('userupload2', ''), [f.get('userupload1_mandatory'), f.get('userupload2')])
    ok('the box that was not ticked is empty', f.get('newsletter', '') == '', f.get('newsletter'))

    # the record in Form data: an uploaded picture is shown small and opens the file
    page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on'); page.click('.views button:nth-child(2)')
    page.wait_for_selector('[id="form-' + FORM + '"]', timeout=15000); page.locator('[id="form-' + FORM + '"]').click()
    page.wait_for_selector('table.records a.upload img', timeout=15000)
    page.wait_for_function("[].every.call(document.querySelectorAll('table.records a.upload img'), i => i.complete)", timeout=15000)
    pics = page.locator('table.records a.upload img')
    ok('Form data shows both uploaded pictures as small pictures', pics.count() == 2 and all(pics.nth(i).evaluate('i => i.naturalWidth') > 0 for i in range(2)), pics.count())
    href = page.locator('table.records a.upload').first.get_attribute('href')
    got = ctx.request.get(BASE + '/u5/' + href)
    ok('the picture is a link to the file itself', got.status == 200 and got.body()[:4] == b'\x89PNG', [href, got.status])
    shot(page, 'f4-form-data')

    page.evaluate(post, ['delete', {'name': FORM}])
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
    ok('no JavaScript errors in the backend', not errors, errors[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print(f'--- {len(checks) - len(failed)} passed, {len(failed)} failed ---')
sys.exit(1 if failed else 0)
