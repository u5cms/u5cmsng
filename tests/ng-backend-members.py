#!/usr/bin/env python3
"""The members of the intranet, managed in the NG backend, and proven by a member's sign-in.

    python3 tests/ng-backend-members.py NG_URL MAIL_DIR [SHOTS]

On a site whose list is kept by hand: an administrator pastes a text with addresses into the
card of the System view; the new ones become members. One of them gets the sign-in by e-mail,
reads an intranet page with it that a visitor cannot read, and can no longer do so after being
removed. The journal lists the changes and gives an earlier list back; at the end the list is
the one the site had.

On a site whose list follows the enrolment form (records of "getaloginstep1"): the card says
so, leads to the records and refuses a change by hand.

MAIL_DIR is the folder where the site's mail program leaves the messages (one file each).
The test makes one intranet page of its own (!zztm…) and deletes it again; it changes no other
object. Needs Playwright (Chromium).
"""
import glob, os, re, sys, time
from playwright.sync_api import sync_playwright

if len(sys.argv) < 3: sys.exit(__doc__)
BASE, MAILS = sys.argv[1].rstrip('/'), sys.argv[2]
SHOTS = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] else None
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:700]))

tag = str(int(time.time()))[-5:]
PAGE = '!zztm' + tag
SECRET = 'Nur für Mitglieder ' + tag
ADA, BOB = 'ada.zzt' + tag + '@example.org', 'bob.zzt' + tag + '@example.org'
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json().then(j=>Object.assign(j,{http:r.status})))"""
get = "q=>fetch('api.php?a='+q,{credentials:'same-origin'}).then(r=>r.json().then(j=>Object.assign(j,{http:r.status})))"

def mails_since(t0, needle):
    out = []
    for f in glob.glob(os.path.join(MAILS, '*')):
        if os.path.getmtime(f) >= t0:
            text = open(f, encoding='utf-8', errors='replace').read()
            if needle in text: out.append(text)
    return out

def addresses(page):
    return sorted(m['address'] for m in page.evaluate(get, 'members')['members'])

def system(page):
    page.goto(BASE + '/u5/?view=system'); page.wait_for_selector('#members #memsum', timeout=20000)

def visitor_reads(browser, user=None, password=None):
    ctx = browser.new_context(); v = ctx.new_page()
    for attempt in range(4):
        v.goto(BASE + '/index.php?c=' + PAGE); v.wait_for_load_state('networkidle')
        # the site pauses sign-ins from an address after several wrong ones (this test makes three): wait the pause out
        if 'Too many login attempts' not in v.inner_text('body'): break
        print('     (the site pauses sign-ins after wrong attempts; waiting a minute)'); time.sleep(62)
    v.wait_for_selector('form.loginform input[name=u]', timeout=15000)
    before = SECRET in v.content()
    after = None
    if user:
        v.fill('form.loginform input[name=u]', user); v.fill('form.loginform input[name=p]', password)
        v.click('form.loginform input[type=submit]'); v.wait_for_load_state('networkidle')
        if 'c=' + PAGE.replace('!', '%21') not in v.url and 'c=' + PAGE not in v.url: v.goto(BASE + '/index.php?c=' + PAGE)
        v.wait_for_load_state('networkidle')
        after = SECRET in v.content()
    ctx.close()
    return before, after

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 900}, locale='en-GB')
    page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li', timeout=15000)
    first = page.evaluate(get, 'members')
    original = sorted(m['address'] for m in first['members'])

    if first['enrolled']:
        # ---- the list follows the enrolment form
        system(page)
        ok('the card says that the list follows the enrolment form, and how many records feed it',
           page.locator('#memauto').count() == 1 and str(first['enrolled']) in page.inner_text('#memauto') and first['enrolment'] in page.inner_text('#memauto'), page.inner_text('#members')[:300])
        ok('there is no field to add members by hand and no button to remove one', page.locator('#mempaste').count() == 0 and page.locator('.mem-remove').count() == 0)
        ok('the members are listed', page.locator('#memlist li').count() == min(300, len(original)) and len(original) > 0, len(original))
        tried = page.evaluate(post, ['memberssave', {'add': [ADA]}])
        ok('a change by hand is refused with the reason', not tried.get('ok') and first['enrolment'] in tried.get('error', ''), tried)
        page.click('#memautoopen'); page.wait_for_selector('#formmain .records, #formmain table', timeout=15000)
        ok('the card leads to the records of the enrolment form', page.locator('#form-' + first['enrolment'] + '.on, #form-' + first['enrolment'] + '.active, #form-' + first['enrolment'] + '[aria-current]').count() == 1
           or first['enrolment'] in page.inner_text('#formmain')[:400], page.inner_text('#formmain')[:200])
        ok('the list is unchanged', addresses(page) == original)
        ok('no script error', not errors, errors)
    else:
        # ---- the list kept by hand
        try:
            made = page.evaluate(post, ['create', {'name': PAGE, 'typ': 'p'}])
            o = page.evaluate(get, 'object&name=' + PAGE.replace('!', '%21'))
            saved = page.evaluate(post, ['save', {'name': PAGE, 'lastmut': (o.get('object') or {}).get('lastmut'), 'fields': {'content_1': '# Intern\n' + SECRET, 'title_1': 'Intern ' + tag}}])
            before, _ = visitor_reads(browser)
            ok('an intranet page made in the backend is not readable by a visitor, who is asked to sign in', made.get('ok') and saved.get('ok') and before is False, [made, saved, before])

            system(page)
            n0 = len(original)
            ok('the card shows the number of members and of intranet pages', str(n0) + ' members' in page.inner_text('#memsum') and page.locator('#memlist li').count() == min(300, n0) or (n0 == 0 and page.locator('#memempty').count() == 1), page.inner_text('#memsum'))
            known = original[0] if original else None
            text = 'Dear all,\nplease let in Ada <' + ADA.replace('ada', 'Ada') + '>; and "Bob" (' + BOB.upper() + ').\nNot an address: info@ or @example.org or www.example.org.' + (' Known: ' + known + '.' if known else '')
            page.fill('#mempaste', text)
            page.wait_for_function("document.getElementById('memfound').textContent.indexOf('2') >= 0", timeout=5000)
            ok('pasted text is read for addresses: two new ones, the known one recognised, the rest ignored',
               '2 new' in page.inner_text('#memfound') and (('1 already' in page.inner_text('#memfound')) if known else True) and page.inner_text('#memadd') == 'Add 2', page.inner_text('#memfound'))
            page.click('#memadd'); page.wait_for_selector('.toast:has-text("added")', timeout=30000); toast = page.inner_text('.toast:has-text("added")')
            page.wait_for_selector('#memlist li[data-member="' + ADA + '"]', timeout=20000)
            now = addresses(page)
            ok('both become members, in small letters; nobody else is touched', now == sorted(original + [ADA, BOB]) and '2 added' in toast, [toast, now[:8]])
            if SHOTS:
                page.fill('#memfilter', 'example.org')
                page.fill('#mempaste', 'Minutes, item 4: new on the board are Carol <carol@example.org> and dave@example.org.\nLeaving at the end of the year: ' + BOB + '.')
                page.wait_for_function("!document.getElementById('memdrop').hidden", timeout=5000)
                page.locator('#members').scroll_into_view_if_needed(); page.locator('#members').screenshot(path=os.path.join(SHOTS, 'members.png'))
                page.fill('#mempaste', ''); page.fill('#memfilter', '')
            hist = page.evaluate(get, 'members')['history']
            ok('the change is in the journal with the signed-in user and the numbers', hist and hist[0]['n'] == n0 + 2 and hist[0]['by'].lower() == 'temp', hist[:2])

            t0 = time.time() - 1
            page.click('#memlist li[data-member="' + ADA + '"] .mem-send'); page.wait_for_selector('.toast:has-text("Sign-in sent")', timeout=30000)
            time.sleep(1.5)
            got = mails_since(t0, ADA)
            m = re.search(r'Password:\s*\n\s*(\S+)', got[0]) if got else None
            ok('the sign-in is sent to the member: the address as the name, a password, the address of the site', bool(got) and m and re.search(r'Username:\s*\n\s*' + re.escape(ADA), got[0]) and BASE.split('//')[1] in got[0], (got[0][:700] if got else os.listdir(MAILS)[-3:]))
            password = m.group(1) if m else ''
            before, after = visitor_reads(browser, ADA, password)
            ok('with it the member reads the intranet page', before is False and after is True, [before, after])
            _, wrong = visitor_reads(browser, ADA, password + '1')
            _, other = visitor_reads(browser, 'carol.zzt' + tag + '@example.org', password)
            ok('a wrong password and an address that is not a member are refused', wrong is False and other is False, [wrong, other])
            sent = page.evaluate(post, ['memberslogin', {'address': 'carol.zzt' + tag + '@example.org'}])
            ok('a sign-in is only sent to a member', not sent.get('ok') and 'not a member' in sent.get('error', ''), sent)

            page.click('#memlist li[data-member="' + ADA + '"] .mem-remove'); page.wait_for_selector('.modal', timeout=5000)
            asked = page.inner_text('.modal')
            page.click('.modal .danger'); page.wait_for_selector('.toast:has-text("removed")', timeout=30000)
            page.wait_for_function("!document.querySelector('#memlist li[data-member=\"" + ADA + "\"]')", timeout=20000)
            _, after = visitor_reads(browser, ADA, password)
            ok('a removed member is asked first, leaves the list, and can no longer sign in', ADA in asked and addresses(page) == sorted(original + [BOB]) and after is False, [asked[:120], after])

            page.fill('#mempaste', BOB + '\n' + ADA)
            page.wait_for_function("!document.getElementById('memdrop').hidden", timeout=5000)
            ok('pasted members can be removed together; a pasted address that is no member is offered for adding', page.inner_text('#memdrop') == 'Remove 1' and page.inner_text('#memadd') == 'Add 1', page.inner_text('#memfound'))
            page.click('#memdrop'); page.click('.modal .danger'); page.wait_for_selector('.toast:has-text("removed")', timeout=30000)
            page.wait_for_function("!document.querySelector('#memlist li[data-member=\"" + BOB + "\"]')", timeout=20000)
            ok('after that the list is the one the site had', addresses(page) == original, addresses(page)[:8])

            page.wait_for_selector('#memhistory', timeout=10000)
            page.click('#memhistory summary')
            entries = page.locator('#memhistory li').count()
            target = page.locator('#memhistory li', has_text=str(n0 + 2) + ' members').first
            ok('the journal lists the three changes, newest first, with what was added and removed', entries >= 3 and '(+0 −1)' in page.locator('#memhistory li').nth(0).inner_text() and '(+2 −0)' in target.inner_text(), page.inner_text('#memhistory')[:400])
            target.locator('.mem-restore').click(); page.click('.modal .primary'); page.wait_for_selector('.toast:has-text("added")', timeout=30000)
            page.wait_for_selector('#memlist li[data-member="' + BOB + '"]', timeout=20000)
            ok('an earlier list is taken again from the journal', addresses(page) == sorted(original + [ADA, BOB]), addresses(page)[:8])
            page.fill('#memfilter', 'bob.zzt' + tag)
            ok('the filter narrows the list', page.locator('#memlist li').count() == 1 and page.locator('#memlist li').get_attribute('data-member') == BOB)
            # addresses with letters beyond ASCII, an apostrophe and a plus sign: into the list and out of it again, as written
            special = ['zzt' + tag + '.jörg@bücher.example', 'zzt' + tag + '@łódź.example', "zzt" + tag + ".o'neil@example.org", 'zzt' + tag + '+news@example.org']
            page.fill('#memfilter', ''); page.fill('#mempaste', ' '.join(special)); page.wait_for_function("!document.getElementById('memadd').hidden", timeout=5000)
            label = page.inner_text('#memadd')
            page.click('#memadd'); page.wait_for_selector('.toast:has-text("4 added")', timeout=30000)
            with_special = addresses(page)
            page.wait_for_selector('#mempaste', timeout=10000)
            page.fill('#mempaste', ' '.join(special)); page.wait_for_function("!document.getElementById('memdrop').hidden", timeout=5000)
            page.click('#memdrop'); page.click('.modal .danger'); page.wait_for_selector('.toast:has-text("4 removed")', timeout=30000)
            ok('addresses with umlauts, letters beyond Western European, an apostrophe and a plus sign are kept as written and can be removed again',
               label == 'Add 4' and with_special == sorted(original + [ADA, BOB] + special) and addresses(page) == sorted(original + [ADA, BOB]), [label, with_special])
            bad = page.evaluate(post, ['memberssave', {'add': ['not an address', 'x@y']}])
            same = page.evaluate(post, ['memberssave', {'add': [BOB]}])
            ok('what is no address is refused, and so is a change that changes nothing', not bad.get('ok') and 'Not an e-mail address' in bad.get('error', '') and not same.get('ok') and 'Nothing changes' in same.get('error', ''), [bad, same])
        finally:
            # the list the site had, and the page of the test away
            if addresses(page) != original:
                x = page.evaluate(post, ['memberssave', {'list': original}]) if original else page.evaluate(post, ['memberssave', {'remove': addresses(page)}])
                if x.get('ok'):
                    page.evaluate("([u,b])=>fetch(u,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:b}).then(r=>r.text())", [x['url'], x['body']])
                    page.evaluate("()=>fetch('../u5admin/intranetmembershtaccess.php',{credentials:'same-origin'}).then(r=>r.text())")
            gone = page.evaluate(post, ['delete', {'name': PAGE}])
            ok('at the end the list is the one the site had, and the page of the test is deleted', addresses(page) == original and gone.get('ok'), [addresses(page)[:6], gone])
        ok('no script error', not errors, errors)
    browser.close()

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
