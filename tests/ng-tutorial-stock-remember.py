#!/usr/bin/env python3
"""
The tutorials "Count items so an order cannot exceed the stock" and "Store
form data in cookies", carried out on NG in the NG notation.

    python3 tests/ng-tutorial-stock-remember.py NG_URL [SHOTS_DIR]

NG_URL is a scratch installation with the standard seed and the backend
account Temp (the test switches the texts to the NG notation and back).
Stock: an order form with two articles of which only so many can be ordered,
in all and by one user. Remember: two forms whose fields the browser fills in
with what the visitor typed before.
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
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))

tag = str(int(time.time()))[-5:]
FRUIT, KEEP_A, KEEP_B = 'zztfruit' + tag, 'zztkeepa' + tag, 'zztkeepb' + tag
fruit_src = """# Fruit
:::form
:::fields
thanks = thanks
mail: none
Name*: text
Apples: stock 5
Pears: stock 6 each 2
order: submit
:::
:::"""
keep_a = """# Newsletter
:::form
:::fields
thanks = thanks
mail: none
Name*: text remember
First name: text remember as firstname
Town: select Bern | Biel | Thun remember
Remark: text
send: submit
:::
:::"""
keep_b = """# Course
:::form
:::fields
thanks = thanks
mail: none
Name*: text remember
Town: text remember
Course: text
send: submit
:::
:::"""
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
records = """n=>fetch('api.php?a=records&form='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json())"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB')
    page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    for name, src in ((FRUIT, fruit_src), (KEEP_A, keep_a), (KEEP_B, keep_b)):
        page.evaluate(post, ['create', {'name': name, 'typ': 'p'}])
        page.goto(BASE + '/u5/?edit=' + name); page.wait_for_selector('#code', timeout=15000)
        page.fill('#code', src); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
    def total(): return page.evaluate(records, FRUIT)['total']

    # ---------------------------------------------------------------- stock
    anon = browser.new_context(locale='en-GB'); ap = anon.new_page(); aerr = []
    ap.on('pageerror', lambda e: aerr.append(str(e)))
    APPLES, PEARS = '[name=apples_MAX_1234_5]', '[name=pear_MAX_1234_6_2], [name=pears_MAX_1234_6_2]'
    def left(pg, field):      # what stands beside the field: R = pieces left, U = left for this user
        pg.wait_for_selector(field + ' + span iframe', timeout=15000)
        fr = pg.locator(field + ' + span iframe').element_handle().content_frame(); fr.wait_for_load_state()
        return fr.locator('body').inner_text().replace('\xa0', ' ').strip()
    def order(pg, name, apples='', pears='', expect_ok=True):
        pg.goto(BASE + '/index.php?c=' + FRUIT + '&l=en'); pg.wait_for_selector('form[name=u5form]', timeout=15000)
        pg.fill('[name=name_mandatory]', name)
        if apples != '': pg.fill(APPLES, apples); pg.locator(APPLES).dispatch_event('change')
        if pears != '': pg.fill(PEARS, pears); pg.locator(PEARS).dispatch_event('change')
        pg.click('form[name=u5form] input[type=submit]')
        if expect_ok: pg.wait_for_url('**c=thanks**', timeout=20000)
        else: pg.wait_for_timeout(2500)
        return 'c=thanks' in pg.url

    ap.goto(BASE + '/index.php?c=' + FRUIT + '&l=en'); ap.wait_for_selector('form[name=u5form]', timeout=15000)
    ok('stock: beside each article stands how many pieces are left', left(ap, APPLES) == 'R=5' and left(ap, PEARS).startswith('R=6'), [left(ap, APPLES), left(ap, PEARS)])
    ap.fill(APPLES, '2 kg'); ap.locator(APPLES).dispatch_event('change'); ap.wait_for_timeout(300)
    ok('stock: the field takes digits only', ap.input_value(APPLES) == '2', ap.input_value(APPLES))
    if SHOTS: os.makedirs(SHOTS, exist_ok=True); ap.screenshot(path=os.path.join(SHOTS, 'stock-form.png'))
    ok('stock: an order within the stock is accepted', order(ap, 'Ada', apples='3') and total() == 1)
    ap.goto(BASE + '/index.php?c=' + FRUIT + '&l=en'); ap.wait_for_selector('form[name=u5form]', timeout=15000)
    ok('stock: the next visitor sees what is left', left(ap, APPLES) == 'R=2', left(ap, APPLES))
    refused = not order(ap, 'Ben', apples='3', expect_ok=False)
    ok('stock: an order for more than is left is not accepted, the field is marked', refused and total() == 1 and 'yellow' in ap.locator(APPLES).evaluate("e => e.style.background"), [ap.url, total()])
    body = urlencode({'thanks': 'thanks', 'in2my': 'off', 'em2cu': 'off', 'em2me': 'off', 'name_mandatory': 'Direct', 'apples_MAX_1234_5': '4', 'pears_MAX_1234_6_2': ''}, encoding='cp1252')
    anon.request.post(BASE + '/formsave.php?n=' + FRUIT + '&l=en', data=body, headers={'Referer': BASE + '/index.php?c=' + FRUIT + '&l=en', 'Content-Type': 'application/x-www-form-urlencoded'})
    ok('stock: sent straight to the site, such an order is refused as well', total() == 1, total())
    ok('stock: the rest can still be ordered', order(ap, 'Ben', apples='2') and total() == 2)
    ap.goto(BASE + '/index.php?c=' + FRUIT + '&l=en'); ap.wait_for_selector('form[name=u5form]', timeout=15000)
    ok('stock: sold out is shown as R=0', left(ap, APPLES) == 'R=0', left(ap, APPLES))
    ok('stock: of a sold-out article nothing more can be ordered', not order(ap, 'Cleo', apples='1', expect_ok=False) and total() == 2)
    first = [r for r in page.evaluate(records, FRUIT)['records'] if r['fields'].get('name_mandatory') == 'Ada'][0]['id']
    page.evaluate(post, ['record', {'id': first, 'status': 5}])
    ap.goto(BASE + '/index.php?c=' + FRUIT + '&l=en'); ap.wait_for_selector('form[name=u5form]', timeout=15000)
    ok('stock: an order set to status 5 gives its pieces back', left(ap, APPLES) == 'R=3', left(ap, APPLES))

    # the limit for one user: the visitor without a login and the signed-in user are two users
    ok('each: one user orders up to the limit', order(ap, 'Dan', pears='2') and total() == 3)
    ap.goto(BASE + '/index.php?c=' + FRUIT + '&l=en'); ap.wait_for_selector('form[name=u5form]', timeout=15000)
    ok('each: for that user nothing is left, though the stock is not used up', left(ap, PEARS) == 'R=4 U=0', left(ap, PEARS))
    ok('each: a further order of that user is not accepted', not order(ap, 'Dan', pears='1', expect_ok=False) and total() == 3)
    page.goto(BASE + '/index.php?c=' + FRUIT + '&l=en'); page.wait_for_selector('form[name=u5form]', timeout=15000)
    ok('each: another user still has the full limit', left(page, PEARS) == 'R=4 U=2', left(page, PEARS))
    ok('each: and can order up to it', order(page, 'Temp', pears='2'))
    page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on')
    ok('each: four orders are stored in all', total() == 4, total())

    # ---------------------------------------------------------------- remember
    ap.goto(BASE + '/index.php?c=' + KEEP_A + '&l=en'); ap.wait_for_selector('form[name=u5form]', timeout=15000)
    ap.fill('[name=name_mandatory]', 'Zoë Müller & Co'); ap.locator('[name=name_mandatory]').dispatch_event('change')
    ap.fill('[name=firstname]', 'Zoë'); ap.locator('[name=firstname]').dispatch_event('change')
    ap.select_option('[name=town]', 'Biel'); ap.fill('[name=remark]', 'not kept')
    cookies = {c['name']: c['value'] for c in anon.cookies()}
    ok('remember: leaving a field stores its answer in the browser, under the name of the field', cookies.get('firstname') == 'Zo%EB' and 'name_mandatory' in cookies and cookies.get('town') == 'Biel' and 'remark' not in cookies, cookies)
    ap.goto(BASE + '/index.php?c=' + KEEP_A + '&l=en'); ap.wait_for_selector('form[name=u5form]', timeout=15000); ap.wait_for_timeout(400)
    ok('remember: opened again, the form holds the answers, signs and accents included', ap.input_value('[name=name_mandatory]') == 'Zoë Müller & Co' and ap.input_value('[name=firstname]') == 'Zoë' and ap.input_value('[name=town]') == 'Biel',
       [ap.input_value('[name=name_mandatory]'), ap.input_value('[name=firstname]'), ap.input_value('[name=town]')])
    ok('remember: a field without the word is empty again', ap.input_value('[name=remark]') == '')
    ap.goto(BASE + '/index.php?c=' + KEEP_B + '&l=en'); ap.wait_for_selector('form[name=u5form]', timeout=15000); ap.wait_for_timeout(400)
    ok('remember: another form with fields of the same names is filled in as well', ap.input_value('[name=name_mandatory]') == 'Zoë Müller & Co' and ap.input_value('[name=town]') == 'Biel' and ap.input_value('[name=course]') == '',
       [ap.input_value('[name=name_mandatory]'), ap.input_value('[name=town]')])
    fresh = browser.new_context(locale='en-GB'); fp = fresh.new_page()
    fp.goto(BASE + '/index.php?c=' + KEEP_A + '&l=en'); fp.wait_for_selector('form[name=u5form]', timeout=15000); fp.wait_for_timeout(400)
    ok('remember: another browser knows nothing of it', fp.input_value('[name=name_mandatory]') == '' and fp.input_value('[name=town]') == '')
    fresh.close()

    anon.close()
    for name in (FRUIT, KEEP_A, KEEP_B): page.evaluate(post, ['delete', {'name': name}])
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
    ok('no JavaScript errors', not errors and not aerr, (errors + aerr)[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print(f'--- {len(checks) - len(failed)} passed, {len(failed)} failed ---')
sys.exit(1 if failed else 0)
