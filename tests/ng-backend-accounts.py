#!/usr/bin/env python3
"""Backend users and their rights, in the System view of the NG backend.

    python3 tests/ng-backend-accounts.py NG_URL MAIL_DIR

An administrator invites a new backend user; the test reads the e-mail with the first password
and signs in as that user. It then looks at what an account without higher admin rights can do
in the NG backend and what is refused, has the administrator grant and withdraw the rights and
delete the account, and checks each change from the user's side. MAIL_DIR is the folder in
which a test installation keeps its e-mails as *.eml. Needs Playwright (Chromium).
"""
import email, glob, os, re, sys, time
from playwright.sync_api import sync_playwright

if len(sys.argv) < 3: sys.exit(__doc__)
BASE, MAILS = sys.argv[1].rstrip('/'), sys.argv[2]
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))

def mail_to(address, since):
    for f in sorted(glob.glob(os.path.join(MAILS, '*.eml'))):
        if os.path.getmtime(f) < since: continue
        m = email.message_from_bytes(open(f, 'rb').read())
        if address not in (m['To'] or ''): continue
        part = m
        while part.is_multipart(): part = part.get_payload(0)
        return re.sub(r'<[^>]+>', ' ', (part.get_payload(decode=True) or b'').decode(part.get_content_charset() or 'utf-8', 'replace'))
    return None

tag = str(int(time.time()))[-5:]
WHO = f'editor{tag}@example.org'
PAGE = 'zztacc' + tag
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json().then(j=>Object.assign(j,{http:r.status})))"""
get = "q=>fetch('api.php?a='+q,{credentials:'same-origin'}).then(r=>r.json().then(j=>Object.assign(j,{http:r.status})).catch(()=>({http:r.status})))"

with sync_playwright() as p:
    browser = p.chromium.launch()
    actx = browser.new_context(viewport={'width': 1360, 'height': 860}, locale='en-GB')
    admin = actx.new_page(); errors = []
    admin.on('pageerror', lambda e: errors.append(str(e)))
    admin.goto(BASE + '/u5/'); admin.fill('input[name=u]', 'Temp'); admin.fill('input[name=p]', 'FirstPassword7'); admin.click('button[type=submit]')
    admin.wait_for_selector('.objects li.on', timeout=15000)
    def card():
        admin.goto(BASE + '/u5/'); admin.wait_for_selector('.objects li.on', timeout=15000)
        admin.locator('.views button', has_text='System').click(); admin.wait_for_selector('#accounts table', timeout=15000)
    row = lambda: admin.locator('#accounts tr[data-account="%s"]' % WHO)
    try:
        card()
        own = admin.locator('#accounts tr', has_text='Temp').first.inner_text()
        ok('System lists the backend users; the administrator sees the own account marked, with its rights', 'you' in own and 'higher admin rights' in own, own)
        ok('the own account offers neither to delete it nor to withdraw its rights', admin.locator('#accounts tr', has_text='Temp').first.locator('button').count() == 0)

        admin.fill('#accmail', 'not an address'); admin.click('#accinvite')
        refused = admin.locator('.toast', has_text='not an e-mail address'); refused.first.wait_for(timeout=10000)
        ok('an invitation needs an e-mail address', row().count() == 0 and refused.count() >= 1)
        t0 = time.time(); admin.fill('#accmail', WHO); admin.click('#accinvite'); admin.wait_for_selector('#accpassword', timeout=30000)
        shown = admin.inner_text('#accpassword').strip(); admin.locator('.modal-bar button').first.click()
        admin.wait_for_selector('#accounts tr[data-account="%s"]' % WHO, timeout=15000)
        ok('Invite makes the account, as an editor without higher rights', 'editor' in row().locator('.acc-kind').inner_text(), row().inner_text())
        body = None
        for _ in range(40):
            body = mail_to(WHO, t0)
            if body: break
            time.sleep(0.25)
        m = re.search(r'Username:\s*(\S+)\s+Password:\s*(\S+)', body or '')
        ok('the new user gets the sign-in name and a first password by e-mail; the administrator is shown the same password', m is not None and m.group(1) == WHO and m.group(2) == shown and len(shown) >= 8, [body, shown])
        twice = admin.evaluate(post, ['accountrun', {'do': 'invite', 'mail': WHO}])
        ok('the same address cannot be invited twice', not twice.get('ok') and 'already' in twice.get('error', ''), twice)

        # ---- as the new user: an editor without higher admin rights
        uctx = browser.new_context(viewport={'width': 1360, 'height': 860}, locale='en-GB'); user = uctx.new_page()
        user.goto(BASE + '/u5/'); user.fill('input[name=u]', WHO); user.fill('input[name=p]', shown); user.click('button[type=submit]')
        user.wait_for_selector('.objects li', timeout=15000)
        boot = user.evaluate(get, 'boot')
        ok('the new user signs in to the backend as an editor', boot.get('user', '').lower() == WHO and boot.get('admin') is False and not any(boot.get('may', {}).values()), boot.get('may'))
        made = user.evaluate(post, ['create', {'name': PAGE, 'typ': 'p'}])
        o = user.evaluate(get, 'object&name=' + PAGE)
        saved = user.evaluate(post, ['save', {'name': PAGE, 'lastmut': (o.get('object') or {}).get('lastmut'), 'fields': {'content_1': '# Seite\nVon der Redaktion.'}}])
        ok('an editor creates and saves a page', made.get('ok') and saved.get('ok'), [made, saved])
        refused = {a: user.evaluate(get, a) for a in ('forms', 'records&form=x', 'mailing&form=contact', 'accounts', 'backups', 'members', 'membersversion&id=1', 'log', 'settings', 'site')}
        refused.update({a: user.evaluate(post, [a, b]) for a, b in (('recordserase', {'form': 'x', 'expect': 1}), ('recordsimport', {'form': 'zzzz', 'columns': ['a'], 'rows': [['b']]}),
                        ('recordsstatus', {'form': 'x', 'to': 5, 'expect': 1}), ('notation', {'to': 'classic'}), ('accountrun', {'do': 'invite', 'mail': 'x@example.org'}), ('homepage', {'name': PAGE}), ('backupsclear', {}),
                        ('memberssave', {'add': ['x@example.org']}), ('sitesave', {'what': 'title', 'title': ['x']}), ('memberslogin', {'address': 'x@example.org'}), ('mailtest', {}))})
        ok('form data, its import and erasing, the list of users, inviting, backups, the intranet members, the test message, the activity log, the settings in force, the notation of the site and the homepage are refused to an editor',
           all(v.get('http') == 403 and not v.get('ok') for v in refused.values()), {k: (v.get('http'), v.get('error')) for k, v in refused.items() if v.get('http') != 403 or v.get('ok')})
        # a code object: the attempt sends the text the object has, so that a site is unchanged even if the save were let through
        code = [c['name'] for c in (admin.evaluate(get, 'list').get('objects') or []) if c['typ'] == 'c' and not c['archived']][:1]
        if code:
            co = admin.evaluate(get, 'object&name=' + code[0])['object']
            tried = user.evaluate(post, ['save', {'name': code[0], 'lastmut': co['lastmut'], 'fields': {'content_1': co['fields'].get('content_1', '')}, 'classic': ['content_1']}])
            ok('a code object cannot be saved by an editor', not tried.get('ok') and tried.get('http') == 403, tried)
            seen = user.evaluate(get, 'object&name=' + code[0])
            ok('nor read in the editor', not seen.get('ok') and seen.get('http') == 403, [seen.get('http'), seen.get('ok')])
        user.locator('.views button', has_text='Form data').click(); user.wait_for_selector('#formmain .empty', timeout=15000)
        ok('the Form data view says that it needs higher admin rights', 'higher admin rights' in user.inner_text('#formmain'), user.inner_text('#formmain'))
        user.locator('.views button', has_text='System').click(); user.wait_for_selector('.cards .card', timeout=15000); user.wait_for_timeout(800)
        ok('System shows an editor no list of users', user.locator('#accounts').count() == 0)

        # ---- grant, withdraw, delete
        card(); row().locator('.acc-rights').click(); admin.wait_for_function("w => { const r = document.querySelector('#accounts tr[data-account=\"' + w + '\"] .acc-kind'); return r && r.textContent.indexOf('higher') === 0; }", arg=WHO, timeout=15000)
        boot = user.evaluate(get, 'boot'); forms = user.evaluate(get, 'forms')
        ok('with higher admin rights granted, the user opens form data and sees the users', boot.get('admin') is True and forms.get('ok') and user.evaluate(get, 'accounts').get('ok'), [boot.get('may'), forms.get('http')])
        row().locator('.acc-rights').click(); admin.wait_for_function("w => { const r = document.querySelector('#accounts tr[data-account=\"' + w + '\"] .acc-kind'); return r && r.textContent.indexOf('editor') === 0; }", arg=WHO, timeout=15000)
        ok('with the rights withdrawn, form data is refused again', user.evaluate(get, 'forms').get('http') == 403)
        me = [a for a in admin.evaluate(get, 'accounts')['accounts'] if a['me']][0]
        own_del = admin.evaluate(post, ['accountrun', {'do': 'delete', 'id': me['id']}]); own_down = admin.evaluate(post, ['accountrun', {'do': 'withdraw', 'id': me['id']}])
        ok('the server refuses to delete the own account or to withdraw the own rights', not own_del.get('ok') and not own_down.get('ok'), [own_del, own_down])
        row().locator('.acc-delete').click(); admin.wait_for_selector('.modal', timeout=10000); asked = admin.inner_text('.modal'); admin.locator('.modal button.danger').click()
        admin.wait_for_function("w => document.querySelector('#accounts table') && !document.querySelector('#accounts tr[data-account=\"' + w + '\"]')", arg=WHO, timeout=15000)
        after = user.evaluate(get, 'boot')
        ok('Delete asks, removes the account, and the user is signed out at the next step', WHO in asked and after.get('http') in (401, 403) and not after.get('ok'), [asked, after])
        user.goto(BASE + '/u5/'); user.fill('input[name=u]', WHO); user.fill('input[name=p]', shown); user.click('button[type=submit]'); user.wait_for_timeout(1500)
        ok('and cannot sign in again', user.locator('input[name=p]').count() == 1 and user.locator('.objects li').count() == 0)
        ok('no script error', not errors, errors[:2])
    finally:
        left = [a for a in admin.evaluate(get, 'accounts').get('accounts', []) if a['name'].lower() == WHO]
        for a in left:
            x = admin.evaluate(post, ['accountrun', {'do': 'delete', 'id': a['id']}])
            if x.get('url'): admin.evaluate("u=>fetch(u,{credentials:'same-origin'}).then(r=>r.status)", x['url'])
        admin.evaluate(post, ['delete', {'name': PAGE}])
        browser.close()

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
