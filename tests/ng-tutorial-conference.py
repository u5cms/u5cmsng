#!/usr/bin/env python3
"""
The conference site (seed u5conference.sql) used from end to end on NG.

    python3 tests/ng-tutorial-conference.py NG_URL MAIL_DIR [SHOTS_DIR]

NG_URL is a fresh installation from the full package with u5conference.sql,
updated, with the backend account Temp. Its PHP writes outgoing mail to
MAIL_DIR, one file per message, for example with
    php -d sendmail_path="/path/to/script -t" -S 127.0.0.1:8084 -t SITE
where the script stores its input as MAIL_DIR/<time>.eml. Its config.php
sets $waitsecondsbetweenintranetpworders=0, because the test orders three
logins in a row.

A participant orders a login by e-mail, signs in, submits an abstract with a
file and registers for the conference. The organiser assigns a reviewer in
the backend. The reviewer orders a login, finds the abstract on the review
list and scores it. The organiser accepts the abstract; it appears on the
public page of abstracts.
"""
import email, email.header, glob, os, re, sys, time
from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip('/'); MAILS = sys.argv[2]
SHOTS = sys.argv[3] if len(sys.argv) > 3 else None
checks = []
def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))
def shot(page, name):
    if SHOTS: os.makedirs(SHOTS, exist_ok=True); page.screenshot(path=os.path.join(SHOTS, name + '.png'), full_page=True)

def mails(to=None, since=0):
    out = []
    for f in sorted(glob.glob(os.path.join(MAILS, '*.eml'))):
        if os.path.getmtime(f) < since: continue
        m = email.message_from_bytes(open(f, 'rb').read())
        body = m.get_payload(decode=True) if not m.is_multipart() else m.get_payload(0).get_payload(decode=True)
        subject = str(email.header.make_header(email.header.decode_header(m['Subject'] or '')))
        if to is None or to in (m['To'] or ''): out.append((m['To'], subject, (body or b'').decode('utf-8', 'replace')))
    return out

tag = str(int(time.time()))[-6:]
AUTHOR, REVIEWER = f'author{tag}@example.org', f'reviewer{tag}@example.org'
TITLE = f'Listening to pages {tag}'
ABSTRACT = ('We study how readers find their way through a site that is written by many hands. ' * 14).strip()
FILL = """(over) => { const f = document.forms.u5form, done = [];
  for (const e of f.elements) { if (!e.name || e.type === 'hidden' || e.type === 'submit') continue;
    if (e.name in over) { e.value = over[e.name]; done.push(e.name); continue; }
    if (e.tagName === 'SELECT') { if (e.options.length > 1 && !e.value) e.selectedIndex = 1; }
    else if (e.type === 'checkbox' || e.type === 'radio') { if (/_mandatory$/.test(e.name) && !f.querySelector('[name="' + e.name + '"]:checked')) e.checked = true; }
    else if (!e.value && /_mandatory$/.test(e.name)) e.value = e.name === 'cliving_mandatory' ? '99' : 'Test ' + e.name.replace('_mandatory', '');
    done.push(e.name); e.dispatchEvent(new Event('change', {bubbles: true})); }
  return done; }"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    def person():
        c = browser.new_context(viewport={'width': 1280, 'height': 900}, locale='en-GB'); pg = c.new_page()
        pg.said = []; pg.on('dialog', lambda d: (pg.said.append(d.message), d.accept()))
        return c, pg
    def order_login(pg, address):
        """Get a Login, steps 1 and 2; the password comes by e-mail."""
        t0 = time.time() - 1
        pg.goto(BASE + '/index.php?c=getaloginstep1&l=en'); pg.wait_for_selector('form[name=u5form]', timeout=15000)
        pg.evaluate(FILL, {'youremail_mandatory': address, 'youremail2_mandatory': address})
        pg.click('form[name=u5form] input[type=submit]'); pg.wait_for_url('**getaloginstep2**', timeout=15000)
        fr = None
        for _ in range(60):
            found = [f for f in pg.frames if f != pg.main_frame and f.locator('#email').count()]
            if found: fr = found[0]; break
            pg.wait_for_timeout(250)
        fr.fill('#email', address); fr.click('input[type=submit]')
        for _ in range(40):
            got = [m for m in mails(address, t0) if 'Password' in m[2]]
            if got: break
            pg.wait_for_timeout(250)
        m = re.search(r'Password:\s*\n\s*(\S+)', got[0][2].replace('\r', '')) if got else None
        return (m.group(1) if m else None), len(got)
    def sign_in(pg, page_name, address, password):
        pg.goto(BASE + '/index.php?c=' + page_name + '&l=en'); pg.wait_for_selector('input[type=password]', timeout=15000)
        pg.fill('input[name=u]', address); pg.fill('input[type=password]', password); pg.locator('input[type=password]').press('Enter')
        pg.wait_for_function("location.href.indexOf('_login') < 0", timeout=15000); pg.wait_for_selector('#content', timeout=15000)

    # ---- the participant
    actx, a = person()
    a.goto(BASE + '/index.php?c=!uploadabstract&l=en'); a.wait_for_selector('#content', timeout=15000)
    ok('a visitor who is not signed in gets the sign-in page instead of the abstract form', a.locator('input[type=password]').count() == 1 and a.locator('[name=abstract_mandatory]').count() == 0)
    pw, n = order_login(a, AUTHOR)
    ok('participant: ordering a login sends the password by e-mail', bool(pw), mails(AUTHOR)[-1:] )
    sign_in(a, '!uploadabstract', AUTHOR, pw or '')
    ok('participant: the login opens the abstract form', a.locator('[name=abstract_mandatory]').count() == 1, a.url)
    upfile = os.path.join(MAILS, 'fullpaper.pdf'); open(upfile, 'wb').write(b'%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n')
    up = [f for f in a.frames if 'upload.php' in f.url]
    if up:
        up[0].set_input_files('input[type=file]', upfile)
        try: a.wait_for_function("document.forms.u5form.userupload1.value.indexOf('fullpaper') > 0", timeout=15000)
        except Exception: pass
    ok('participant: a file is uploaded with the abstract', a.evaluate("document.forms.u5form.userupload1.value").find('fullpaper') > 0, a.evaluate("document.forms.u5form.userupload1.value"))
    t0 = time.time() - 1
    a.evaluate(FILL, {'authors_mandatory': '(1)Example, A.', 'affiliations_mandatory': '(1)University of Somewhere', 'title_mandatory': TITLE, 'abstract_mandatory': ABSTRACT, 'youremail_mandatory': AUTHOR})
    shot(a, 'c1-abstract-form')
    a.click('form[name=u5form] input[type=submit]')
    try: a.wait_for_url('**c=thanks**', timeout=15000); sent = True
    except Exception: sent = False
    ok('participant: the abstract is accepted and the thanks page follows', sent, [a.url, a.said[-2:]])
    a.wait_for_timeout(1500)
    conf = [m for m in mails(AUTHOR, t0) if TITLE in m[2] or 'abstract' in m[1].lower() or 'thank' in m[1].lower()]
    ok('participant: a confirmation with the submitted data arrives by e-mail', bool(conf), [m[1] for m in mails(None, t0)])
    a.goto(BASE + '/index.php?c=!registerforconf&l=en'); a.wait_for_selector('form[name=u5form]', timeout=15000)
    who = a.frame_locator('iframe[src*=authuser]').locator('body').inner_text() if a.locator('iframe[src*=authuser]').count() else ''
    ok('participant: the registration form knows who is signed in', AUTHOR in who, who)
    a.evaluate(FILL, {}); shot(a, 'c2-registration-form')
    a.click('form[name=u5form] input[type=submit]')
    try: a.wait_for_url('**c=!paymenthowto**', timeout=15000); registered = True
    except Exception: registered = False
    ok('participant: the registration is accepted and leads to the payment instructions', registered, [a.url, a.said[-2:]])

    # ---- the organiser assigns a reviewer
    octx, o = person()
    o.goto(BASE + '/u5/'); o.fill('input[name=u]', 'Temp'); o.fill('input[name=p]', 'FirstPassword7'); o.click('button[type=submit]'); o.wait_for_selector('.objects li.on', timeout=15000)
    def records(form):
        o.goto(BASE + '/u5/'); o.wait_for_selector('.objects li.on', timeout=15000); o.click('.views button:nth-child(2)')
        o.wait_for_selector('[id="form-' + form + '"]', timeout=15000); o.locator('[id="form-' + form + '"]').click()
        o.wait_for_function("n => document.querySelector('.ed-bar h1') && document.querySelector('.ed-bar h1').textContent.indexOf(n) === 0 && document.querySelectorAll('table.records tr').length >= 2", arg=form, timeout=15000)
    records('!uploadabstract')
    row = o.locator('table.records tr', has_text=TITLE)
    ok('organiser: the abstract is in the form data, new, with its file', row.count() == 1 and row.locator('select').input_value() == '1' and 'fullpaper' in row.inner_text(), o.locator('table.records').inner_text()[:300])
    row.locator('textarea').fill('(' + REVIEWER + ')'); row.locator('textarea').blur(); o.wait_for_timeout(1500)
    shot(o, 'c3-assign-reviewer')
    records('!registerforconf')
    ok('organiser: the registration of the participant is in the form data', AUTHOR in o.locator('table.records').inner_text(), o.locator('table.records').inner_text()[:300])

    # ---- the reviewer
    rctx, r = person()
    rpw, _ = order_login(r, REVIEWER)
    sign_in(r, '!reviewprocess', REVIEWER, rpw or '')
    link = r.locator('#content a', has_text=TITLE)
    ok('reviewer: the review list shows the abstract assigned to this reviewer', link.count() == 1, r.locator('#content').inner_text()[:400])
    href = link.get_attribute('href') if link.count() else ''
    r.goto(BASE + '/index.php' + href if href.startswith('?') else BASE + '/' + href); r.wait_for_selector('form[name=u5form]', timeout=15000)
    body = r.locator('#content').inner_text()
    ok('reviewer: the scoring page shows authors, title and abstract', TITLE in body and 'Example, A.' in body and 'written by many hands' in body, body[:400])
    r.evaluate(FILL, {}); shot(r, 'c4-score')
    r.click('form[name=u5form] input[type=submit]')
    try: r.wait_for_function("!/[?&]c=!reviewscore/.test(location.href)", timeout=15000); scored = True
    except Exception: scored = False
    ok('reviewer: the score is accepted', scored, [r.url, r.said[-2:]])
    octx2, other = person(); opw, _ = order_login(other, f'other{tag}@example.org'); sign_in(other, '!reviewprocess', f'other{tag}@example.org', opw or '')
    ok('another signed-in user does not see the abstract on the review list', other.locator('#content a', has_text=TITLE).count() == 0)

    # ---- the organiser reads the score and accepts the abstract
    records('!reviewscore')
    ok('organiser: the score of the reviewer is in the form data', REVIEWER in o.locator('table.records').inner_text().lower() or REVIEWER.lower() in o.locator('table.records').inner_text().lower(), o.locator('table.records').inner_text()[:400])
    public = browser.new_context().new_page()
    public.goto(BASE + '/index.php?c=abstracts&l=en')
    ok('the public page of abstracts does not show the abstract before it is accepted', TITLE not in public.content())
    records('!uploadabstract')
    o.locator('table.records tr', has_text=TITLE).locator('select').select_option('4'); o.wait_for_timeout(1500)
    public.goto(BASE + '/index.php?c=abstracts&l=en')
    ok('accepted (status 4), the abstract is on the public page', TITLE in public.content() and 'Example, A.' in public.content())
    shot(public, 'c5-abstracts')
    browser.close()

failed = [n for n, c in checks if not c]
print(f'--- {len(checks) - len(failed)} passed, {len(failed)} failed ---')
sys.exit(1 if failed else 0)
