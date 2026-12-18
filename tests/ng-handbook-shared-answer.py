#!/usr/bin/env python3
"""
One answer that all users of a page share, and one answer per user
(docs/ng/edit-own-data.md), with two signed-in users.

    python3 tests/ng-handbook-shared-answer.py NG_URL MAIL_DIR

NG_URL is a scratch installation with the conference starting site, the
backend account Temp, $waitsecondsbetweenintranetpworders=0 and PHP that keeps
outgoing mail as files in MAIL_DIR (see tests/ng-tutorial-conference.py): the
second user orders a login by e-mail.
The pages and records it creates start with "!zzt"; the pages are deleted at the end.
"""
import email, glob, os, re, sys, time
from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip('/'); MAILS = sys.argv[2]
checks = []
def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))
def password_for(address, since):
    for f in sorted(glob.glob(os.path.join(MAILS, '*.eml')), reverse=True):
        if os.path.getmtime(f) < since: continue
        m = email.message_from_bytes(open(f, 'rb').read())
        body = (m.get_payload(decode=True) if not m.is_multipart() else m.get_payload(0).get_payload(decode=True) or b'').decode('utf-8', 'replace')
        if address in (m['To'] or '') and 'Password' in body:
            got = re.search(r'Password:\s*\n\s*(\S+)', body.replace('\r', ''))
            if got: return got.group(1)
    return None

tag = str(int(time.time()))[-5:]
SHARED, OWN = '!zztshared' + tag, '!zztown' + tag
WHO = f'second{tag}@example.org'
def form(mark): return f"""# Shopping list
:::form
:::fields
thanks = thanks
mail: none
firstsaverwins =
What to buy*: textarea as list
save: submit
:::
{mark}
:::"""
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
records = """n=>fetch('api.php?a=records&form='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json())"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB')
    page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e))); page.on('dialog', lambda d: d.accept())
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    for name, mark in ((SHARED, ':editable-shared[]'), (OWN, ':editable[]')):
        page.evaluate(post, ['create', {'name': name, 'typ': 'p'}])
        page.goto(BASE + '/u5/?edit=' + name.replace('!', '%21')); page.wait_for_selector('#code', timeout=15000)
        page.fill('#code', form(mark)); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)

    # the second user orders a login and signs in
    other = browser.new_context(locale='en-GB'); op = other.new_page(); oerr = []
    op.on('pageerror', lambda e: oerr.append(str(e))); op.on('dialog', lambda d: d.accept())
    t0 = time.time() - 1
    op.goto(BASE + '/index.php?c=getaloginstep1&l=en'); op.wait_for_selector('form[name=u5form]', timeout=15000)
    op.fill('[name=youremail_mandatory]', WHO); op.fill('[name=youremail2_mandatory]', WHO); op.fill('[name=cliving_mandatory]', '99')
    op.click('form[name=u5form] input[type=submit]'); op.wait_for_url('**getaloginstep2**', timeout=20000)
    fr = None
    for _ in range(60):
        found = [f for f in op.frames if f != op.main_frame and f.locator('#email').count()]
        if found: fr = found[0]; break
        op.wait_for_timeout(250)
    fr.fill('#email', WHO); fr.click('input[type=submit]')
    pw = None
    for _ in range(60):
        pw = password_for(WHO, t0)
        if pw: break
        op.wait_for_timeout(250)
    op.goto(BASE + '/index.php?c=' + SHARED + '&l=en'); op.wait_for_selector('input[type=password]', timeout=15000)
    ok('the page asks a visitor for a login; a second user gets one by e-mail', bool(pw))
    op.fill('input[name=u]', WHO); op.fill('input[type=password]', pw or 'x'); op.locator('input[type=password]').press('Enter')
    op.wait_for_function("location.href.indexOf('_login') < 0", timeout=15000)

    def opened(pg, name):       # the form as this user gets it, after the site has filled it in
        pg.goto(BASE + '/index.php?c=' + name + '&l=en'); pg.wait_for_selector('form[name=u5form]', timeout=15000); pg.wait_for_timeout(2200)
        return pg.input_value('[name=list_mandatory]')
    def send(pg, name, text):
        opened(pg, name); pg.fill('[name=list_mandatory]', text); pg.click('form[name=u5form] input[type=submit]'); pg.wait_for_url('**c=thanks**', timeout=20000)

    # ---- one answer for all
    ok('shared: the first user finds the form empty', opened(page, SHARED) == '')
    send(page, SHARED, 'Milk, bread')
    ok('shared: the second user finds what the first wrote', opened(op, SHARED) == 'Milk, bread', opened(op, SHARED))
    send(op, SHARED, 'Milk, bread, eggs')
    ok('shared: the first user finds what the second changed', opened(page, SHARED) == 'Milk, bread, eggs', opened(page, SHARED))
    page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on')
    recs = page.evaluate(records, SHARED)['records']
    ok('shared: Form data has the current answer as new and the earlier one as earlier version, each with its author',
       sorted((r['status'], r['fields']['list_mandatory'], r['authuser'].lower()) for r in recs) == [(1, 'Milk, bread, eggs', WHO), (6, 'Milk, bread', 'temp')], [(r['status'], r['fields'], r['authuser']) for r in recs])

    # two users open the form, one saves, the other sends the older copy
    opened(page, SHARED); opened(op, SHARED)
    page.fill('[name=list_mandatory]', 'Milk, bread, eggs, tea'); page.click('form[name=u5form] input[type=submit]'); page.wait_for_url('**c=thanks**', timeout=20000)
    op.fill('[name=list_mandatory]', 'Only coffee'); op.click('form[name=u5form] input[type=submit]'); op.wait_for_timeout(3000)
    now = opened(page, SHARED)
    ok('shared: of two users who save at once the first keeps the change; the later one is not stored over it', now == 'Milk, bread, eggs, tea' and 'c=thanks' not in op.url, [now, op.url])

    # ---- one answer per user
    send(page, OWN, 'Mine: tea')
    ok('own: the second user finds the form empty, not the answer of the first', opened(op, OWN) == '', opened(op, OWN))
    send(op, OWN, 'Mine: coffee')
    ok('own: each user finds the own answer', opened(page, OWN) == 'Mine: tea' and opened(op, OWN) == 'Mine: coffee', [opened(page, OWN), opened(op, OWN)])
    anon = browser.new_context(locale='en-GB'); ap = anon.new_page()
    ap.goto(BASE + '/index.php?c=' + SHARED + '&l=en'); ap.wait_for_selector('#content', timeout=15000)
    ok('a visitor without a login gets neither form nor answer', 'Milk' not in ap.content() and ap.locator('[name=list_mandatory]').count() == 0)
    anon.close(); other.close()

    page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on')
    for name in (SHARED, OWN): page.evaluate(post, ['delete', {'name': name}])
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
    ok('no JavaScript errors', not errors and not oerr, (errors + oerr)[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print(f'--- {len(checks) - len(failed)} passed, {len(failed)} failed ---')
sys.exit(1 if failed else 0)
