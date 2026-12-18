#!/usr/bin/env python3
"""
The tutorial "Intranet: automatic inscriptions", carried out on NG in the NG notation.

    python3 tests/ng-tutorial-auto-intranet.py NG_URL MAIL_DIR

NG_URL is a scratch installation with the conference starting site (it has the
pages getaloginstep1 and getaloginstep2 and intranet pages), the backend
account Temp, $waitsecondsbetweenintranetpworders=0 and PHP that keeps
outgoing mail as files in MAIL_DIR (see tests/ng-tutorial-conference.py).
The first page is written anew as field lines; a visitor orders a login, gets
the password by e-mail and opens a page of the intranet with it.
The page is put back as it was at the end.
"""
import email, email.header, glob, os, re, sys, time
from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip('/'); MAILS = sys.argv[2]
checks = []
def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))
def mails(to, since):
    out = []
    for f in sorted(glob.glob(os.path.join(MAILS, '*.eml'))):
        if os.path.getmtime(f) < since: continue
        m = email.message_from_bytes(open(f, 'rb').read())
        body = m.get_payload(decode=True) if not m.is_multipart() else m.get_payload(0).get_payload(decode=True)
        if to in (m['To'] or ''): out.append((str(email.header.make_header(email.header.decode_header(m['Subject'] or ''))), (body or b'').decode('utf-8', 'replace')))
    return out

tag = str(int(time.time()))[-6:]
WHO = f'member{tag}@example.org'
step1 = """# Get a login
:::form
:::fields
thanks = getaloginstep2
mail: owner
E-mail*: email as youremail
E-mail once more*: email as youremail2
How much is hundred minus one (enter digits)?: captcha
next step: submit
:::
:::"""
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB')
    page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    def lang(code):       # the English text of the page
        b = page.locator('.langs button', has_text=code)
        if b.count(): b.first.click(); page.wait_for_timeout(500)
    page.goto(BASE + '/u5/?edit=getaloginstep1'); page.wait_for_selector('#code', timeout=15000); lang('EN')
    before = page.input_value('#code')
    ok('the site has the two pages of the tutorial, the second with the frame that sends the login', 'getaloginstep2' in before
       and 'autointranet.php' in page.evaluate("fetch('api.php?a=object&name=getaloginstep2',{credentials:'same-origin'}).then(r=>r.text())"), before[:200])
    page.fill('#code', step1); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)

    try:
        anon = browser.new_context(locale='en-GB'); ap = anon.new_page(); aerr = []
        ap.on('pageerror', lambda e: aerr.append(str(e)))
        ap.goto(BASE + '/index.php?c=!uploadabstract&l=en'); ap.wait_for_selector('#content', timeout=15000)
        ok('a page of the intranet asks a visitor for a login', ap.locator('input[type=password]').count() == 1)
        def step_one(answer):
            ap.goto(BASE + '/index.php?c=getaloginstep1&l=en'); ap.wait_for_selector('form[name=u5form]', timeout=15000)
            ap.fill('[name=youremail_mandatory]', WHO); ap.fill('[name=youremail2_mandatory]', WHO); ap.fill('[name=cliving_mandatory]', answer)
            ap.click('form[name=u5form] input[type=submit]')
        step_one('98'); ap.wait_for_timeout(2500)
        ok('step 1 written as field lines: a wrong answer to the question is not accepted', 'getaloginstep2' not in ap.url, ap.url)
        t0 = time.time() - 1
        step_one('99'); ap.wait_for_url('**getaloginstep2**', timeout=20000)
        ok('step 1: the right answer leads to step 2', True)
        fr = None
        for _ in range(60):
            found = [f for f in ap.frames if f != ap.main_frame and f.locator('#email').count()]
            if found: fr = found[0]; break
            ap.wait_for_timeout(250)
        ok('step 2 asks for the address once more', fr is not None)
        ap.on('dialog', lambda d: d.accept())
        fr.fill('#email', WHO); fr.click('input[type=submit]')
        got = []
        for _ in range(60):
            got = [m for m in mails(WHO, t0) if 'Password' in m[1]]
            if got: break
            ap.wait_for_timeout(250)
        m = re.search(r'Password:\s*\n\s*(\S+)', got[0][1].replace('\r', '')) if got else None
        ok('the login arrives by e-mail: the address as user name and a password', bool(m) and WHO in got[0][1], got[:1])
        ap.goto(BASE + '/index.php?c=!uploadabstract&l=en'); ap.wait_for_selector('input[type=password]', timeout=15000)
        ap.fill('input[name=u]', WHO); ap.fill('input[type=password]', m.group(1) if m else 'x'); ap.locator('input[type=password]').press('Enter')
        ap.wait_for_function("location.href.indexOf('_login') < 0", timeout=15000); ap.wait_for_selector('#content', timeout=15000)
        ok('with it the page of the intranet opens', ap.locator('input[type=password]').count() == 0 and ap.locator('form[name=u5form]').count() == 1, ap.url)
        rec = page.evaluate("n=>fetch('api.php?a=records&form=getaloginstep1&find='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json())", WHO)
        ok('the address is a record of the form of step 1', rec.get('total') == 1, rec.get('total'))
        anon.close()
    finally:      # the page goes back as it was, whatever happened
        page.goto(BASE + '/u5/?edit=getaloginstep1'); page.wait_for_selector('#code', timeout=15000); lang('EN')
        page.fill('#code', before); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
    ok('no JavaScript errors', not errors and not aerr, (errors + aerr)[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print(f'--- {len(checks) - len(failed)} passed, {len(failed)} failed ---')
sys.exit(1 if failed else 0)
