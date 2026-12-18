#!/usr/bin/env python3
"""
The tutorial "Disable the notification e-mail", carried out on NG in the NG notation.

    python3 tests/ng-tutorial-email-notification.py NG_URL MAIL_DIR

NG_URL is a scratch installation with the backend account Temp whose PHP keeps
outgoing mail as files, one per message, in MAIL_DIR (see
tests/ng-tutorial-conference.py for a sendmail replacement that does).
A form sends up to three messages: a notice to the owner of the site, the
answers to the visitor, and the answers to the address of the organiser.
Each has a switch; the test sends the form with none, one and all of them off.
The pages and records it creates start with "zzt"; the pages are deleted at the end.
"""
import email, email.header, glob, os, sys, time
from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip('/'); MAILS = sys.argv[2]
checks = []
def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))

def mails(since):
    out = []
    for f in sorted(glob.glob(os.path.join(MAILS, '*.eml'))):
        if os.path.getmtime(f) < since: continue
        m = email.message_from_bytes(open(f, 'rb').read())
        body = m.get_payload(decode=True) if not m.is_multipart() else m.get_payload(0).get_payload(decode=True)
        out.append(((m['To'] or '').strip(), str(email.header.make_header(email.header.decode_header(m['Subject'] or ''))), (body or b'').decode('utf-8', 'replace')))
    return out

tag = str(int(time.time()))[-5:]
OFFICE, VISITOR = f'office{tag}@example.org', f'visitor{tag}@example.org'
def form(name, switches):
    return name, f"""# Order
:::form
:::fields
thanks = thanks
ouremail = {OFFICE}
{switches}Name*: text
E-mail*: email as youremail
send: submit
:::
:::"""
FORMS = [form('zztmailall' + tag, ''), form('zztmailnocu' + tag, 'em2cu = off\n'), form('zztmailnome' + tag, 'em2me = off\n'),
         form('zztmailnomy' + tag, 'in2my = off\n'), form('zztmailnone' + tag, 'in2my = off\nem2cu = off\nem2me = off\n'),
         form('zztmailline' + tag, 'mail: visitor\n'), form('zztmailoff' + tag, 'mail: none\n')]
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
records = """n=>fetch('api.php?a=records&form='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json())"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 860}, locale='en-GB')
    page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    for name, src in FORMS:
        page.evaluate(post, ['create', {'name': name, 'typ': 'p'}])
        page.goto(BASE + '/u5/?edit=' + name); page.wait_for_selector('#code', timeout=15000)
        page.fill('#code', src); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)

    anon = browser.new_context(locale='en-GB'); ap = anon.new_page()
    def send(name):
        t0 = time.time() - 1
        ap.goto(BASE + '/index.php?c=' + name + '&l=en'); ap.wait_for_selector('form[name=u5form]', timeout=15000)
        ap.fill('[name=name_mandatory]', 'Ada ' + name); ap.fill('[name=youremail_mandatory]', VISITOR); ap.click('form[name=u5form] input[type=submit]')
        ap.wait_for_url('**c=thanks**', timeout=20000); time.sleep(1.5)
        got = mails(t0)
        return {'owner': [m for m in got if 'Formdata concerning ' + name in m[1]], 'visitor': [m for m in got if m[0] == VISITOR], 'office': [m for m in got if m[0] == OFFICE], 'all': got}

    m = send(FORMS[0][0])
    ok('no switch: the owner of the site gets a notice that names the form', len(m['owner']) == 1 and 'u5admin/formdata.php' in m['owner'][0][2], m['all'])
    ok('no switch: the visitor gets the answers', len(m['visitor']) == 1 and 'Ada ' + FORMS[0][0] in m['visitor'][0][2], m['all'])
    ok('no switch: the organiser gets the same answers', len(m['office']) == 1 and 'Ada ' + FORMS[0][0] in m['office'][0][2], m['all'])
    ok('no switch: three messages in all', len(m['all']) == 3, [(x[0], x[1]) for x in m['all']])
    m = send(FORMS[1][0])
    ok('em2cu = off: no message to the visitor, the other two as before', len(m['visitor']) == 0 and len(m['office']) == 1 and len(m['owner']) == 1 and len(m['all']) == 2, [(x[0], x[1]) for x in m['all']])
    m = send(FORMS[2][0])
    ok('em2me = off: no message to the organiser, the other two as before', len(m['office']) == 0 and len(m['visitor']) == 1 and len(m['owner']) == 1 and len(m['all']) == 2, [(x[0], x[1]) for x in m['all']])
    m = send(FORMS[3][0])
    ok('in2my = off: no notice to the owner, the other two as before', len(m['owner']) == 0 and len(m['visitor']) == 1 and len(m['office']) == 1 and len(m['all']) == 2, [(x[0], x[1]) for x in m['all']])
    m = send(FORMS[4][0])
    ok('all three off: no message at all', len(m['all']) == 0, [(x[0], x[1]) for x in m['all']])
    m = send(FORMS[5][0])
    ok('one line "mail: visitor": the visitor gets the answers, nobody else a message', len(m['visitor']) == 1 and len(m['all']) == 1, [(x[0], x[1]) for x in m['all']])
    m = send(FORMS[6][0])
    ok('one line "mail: none": no message at all', len(m['all']) == 0, [(x[0], x[1]) for x in m['all']])
    page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on')
    stored = [page.evaluate(records, name)['total'] for name, _ in FORMS]
    ok('with or without messages, every answer is stored', stored == [1] * 7, stored)

    anon.close()
    for name, _ in FORMS: page.evaluate(post, ['delete', {'name': name}])
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
    ok('no JavaScript errors', not errors, errors[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print(f'--- {len(checks) - len(failed)} passed, {len(failed)} failed ---')
sys.exit(1 if failed else 0)
