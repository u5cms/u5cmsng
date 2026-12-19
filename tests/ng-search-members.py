#!/usr/bin/env python3
"""The search of a member of the intranet, from the invitation to the marked word.

    python3 tests/ng-search-members.py NG_URL MAIL_DIR

An administrator adds an address to the intranet members in the System view and sends it the
sign-in. The member signs in with what the e-mail says and searches from a page of the
intranet: site and intranet together, with the excerpt, a proposal for a misspelt word, and
the hit marked and in view on a long page. A visitor finds none of it, and the address of the
members' search asks for the sign-in. Once removed from the list, the member's search asks
for the sign-in again.

NG_URL is a site with the list of members kept by hand, German as first language and the
backend account Temp; MAIL_DIR is where its mail program leaves the messages. The test makes
two pages (zztms…, !zztms…) and one member, and removes them. Needs Playwright (Chromium).
"""
import glob, os, re, sys, time
from playwright.sync_api import sync_playwright

if len(sys.argv) < 3: sys.exit(__doc__)
BASE, MAILS = sys.argv[1].rstrip('/'), sys.argv[2]
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:700]))

tag = str(int(time.time()))[-5:]
letters = ''.join(chr(97 + int(d)) for d in tag)
PUBLIC, INTRA = 'zztms' + tag, '!zztms' + tag
MEMBER = 'vera.zzt' + tag + '@example.org'
PUBWORD, INTRAWORD, NEXT, ACCENT = 'Sommerfest' + letters, 'Dienstplan' + letters, 'Pikettliste' + letters, 'Café' + letters
intra_text = '# Intern\n' + '\n\n'.join('Absatz %d: Hier steht, was nur das Team wissen muss, in ruhigen Worten.' % i for i in range(1, 40)) \
    + f'\n\nGanz unten hängt der {INTRAWORD} neben der {NEXT}, gleich beim {ACCENT}.'
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
get = "q=>fetch('api.php?a='+q,{credentials:'same-origin'}).then(r=>r.json())"
classic = "([u,b])=>fetch(u,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:b}).then(r=>r.text()).then(()=>fetch('../u5admin/intranetmembershtaccess.php',{credentials:'same-origin'})).then(r=>r.text())"

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB')
    page = ctx.new_page()
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li', timeout=15000)
    first = page.evaluate(get, 'members')
    if first.get('enrolled'): sys.exit('this site enrols its members by form; the test needs a list kept by hand')
    original = sorted(m['address'] for m in first['members'])
    notation0 = page.evaluate(get, 'boot')['notation']
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li', timeout=15000)

    def members(): return sorted(m['address'] for m in page.evaluate(get, 'members')['members'])
    def change(body):
        x = page.evaluate(post, ['memberssave', body])
        if x.get('ok'): page.evaluate(classic, [x['url'], x['body']])
        return x

    def search(who, q, start, kind):
        who.goto(BASE + '/index.php?c=' + start.replace('!', '%21') + '&l=de'); who.wait_for_selector('form[name=fsearch] input[name=q]', timeout=15000)
        who.fill('form[name=fsearch] input[name=q]', q); who.locator('form[name=fsearch] input[name=q]').press('Enter')
        who.wait_for_url('**c=' + kind + '&**', timeout=15000); who.wait_for_load_state('networkidle'); who.wait_for_timeout(500)
        asks = who.locator('form.loginform input[name=p]').count() > 0
        text = re.sub(r'\s+', ' ', who.locator('#content').inner_text()) if who.locator('#content').count() else ''
        return {'intra': who.locator('#content a[href*="c=%s&"]' % INTRA).count() > 0, 'public': who.locator('#content a[href*="c=%s&"]' % PUBLIC).count() > 0,
                'asks': asks, 'text': text[-500:], 'url': who.url}

    try:
        obj = "n=>fetch('api.php?a=object&name='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.object)"
        for name, text in ((PUBLIC, f'# Öffentlich\nDas {PUBWORD} findet im Hof statt.'), (INTRA, intra_text)):
            page.evaluate(post, ['create', {'name': name, 'typ': 'p'}])
            saved = page.evaluate(post, ['save', {'name': name, 'lastmut': page.evaluate(obj, name)['lastmut'], 'fields': {'content_1': text}}])
            if not saved.get('ok'): sys.exit('the page could not be saved: %s' % saved)
            page.evaluate("n=>fetch('../indexer.php?n='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.status)", name)

        # ---- a visitor
        anon = browser.new_context(viewport={'width': 1200, 'height': 700}, locale='de-CH'); ap = anon.new_page()
        r = search(ap, INTRAWORD, 'start', '_search')
        r2 = search(ap, INTRAWORD.replace('plan', 'pllan'), 'start', '_search')
        ok('a visitor does not find the intranet page, and its word is not proposed for a misspelt one', not r['intra'] and INTRAWORD not in r['text'] and INTRAWORD not in r2['text'], [r, r2])
        ap.goto(BASE + '/index.php?c=_searchsi&l=de&q=' + INTRAWORD); ap.wait_for_load_state('networkidle'); ap.wait_for_timeout(800)
        ok('the address of the members\' search, opened by a visitor, asks for the sign-in and shows nothing of the page',
           ap.locator('form.loginform input[name=p]').count() == 1 and NEXT not in ap.content() and INTRA not in ap.locator('body').inner_text(), ap.url)

        # ---- the administrator lets the member in and sends the sign-in
        added = change({'add': [MEMBER]})
        t0 = time.time() - 1
        sent = page.evaluate(post, ['memberslogin', {'address': MEMBER}]); time.sleep(1.5)
        mails = [open(f, encoding='utf-8', errors='replace').read() for f in glob.glob(os.path.join(MAILS, '*')) if os.path.getmtime(f) >= t0]
        mails = [m for m in mails if MEMBER in m]
        pw = re.search(r'Password:\s*\n\s*(\S+)', mails[0]) if mails else None
        ok('an address added to the members receives its sign-in by e-mail', added.get('ok') and sent.get('ok') and pw is not None, [added.get('error'), sent, len(mails)])

        # ---- the member
        mctx = browser.new_context(viewport={'width': 1200, 'height': 700}, locale='de-CH'); mp = mctx.new_page(); errors = []
        mp.on('pageerror', lambda e: errors.append(str(e)))
        mp.goto(BASE + '/index.php?c=' + INTRA.replace('!', '%21') + '&l=de'); mp.wait_for_selector('form.loginform input[name=p]', timeout=15000)
        mp.fill('form.loginform input[name=u]', MEMBER); mp.fill('form.loginform input[name=p]', pw.group(1) if pw else 'x'); mp.locator('form.loginform input[name=p]').press('Enter')
        mp.wait_for_function("location.href.indexOf('_login') < 0", timeout=15000); mp.wait_for_selector('#content', timeout=15000)
        ok('with the address and the password of the e-mail the member reads the intranet page', INTRAWORD in mp.locator('#content').inner_text(), mp.url)
        r = search(mp, INTRAWORD, INTRA, '_searchsi')
        ok('the search field of the intranet page finds the page, with the sentence the word stands in', r['intra'] and not r['asks'] and NEXT in r['text'], r)
        mp.locator('#content a[href*="c=%s&"]' % INTRA).first.click(); mp.wait_for_selector('#content', timeout=15000); mp.wait_for_timeout(1800)
        mark = mp.locator('#content .hitshilite')
        box = mark.first.bounding_box() if mark.count() else None
        ok('the page it leads to marks the word and has moved to it, at the end of a long page',
           mark.count() >= 1 and INTRAWORD in mark.all_inner_texts() and mp.evaluate('scrollY') > 300 and box is not None and 0 <= box['y'] <= 700, [mark.all_inner_texts()[:3], mp.evaluate('scrollY'), box])
        r = search(mp, PUBWORD, INTRA, '_searchsi')
        ok('the same field finds the public page: site and intranet are searched together', r['public'] and PUBWORD in r['text'], r)
        r = search(mp, INTRAWORD.replace('plan', 'pllan'), INTRA, '_searchsi')
        ok('a misspelt word: the word of the intranet page is proposed to the member, with the page', INTRAWORD in r['text'] and r['intra'], r)
        r = search(mp, ACCENT.replace('é', 'e').lower(), INTRA, '_searchsi')
        ok('typed without the accent and in small letters, the word with the accent is found', r['intra'], r)
        mp.locator('#content a[href*="c=%s&"]' % INTRA).first.click(); mp.wait_for_selector('#content', timeout=15000); mp.wait_for_timeout(1800)
        ok('and marked on the page as it is written there', ACCENT in mp.locator('#content .hitshilite').all_inner_texts(), mp.locator('#content .hitshilite').all_inner_texts()[:4])
        r = search(mp, INTRAWORD, 'start', '_search')
        ok('from a public page the member searches as a visitor does', not r['intra'], r)

        # ---- no longer a member
        removed = change({'remove': [MEMBER]})
        r = search(mp, INTRAWORD, 'start', '_search')
        mp.goto(BASE + '/index.php?c=_searchsi&l=de&q=' + INTRAWORD); mp.wait_for_load_state('networkidle'); mp.wait_for_timeout(800)
        ok('removed from the list, the former member is asked to sign in by the members\' search and sees nothing of the page',
           removed.get('ok') and mp.locator('form.loginform input[name=p]').count() == 1 and NEXT not in mp.content(), [removed.get('error'), mp.url])
        ok('no script error on the pages of the member', not errors, errors[:3])
    finally:
        if members() != original: change({'list': original} if original else {'remove': members()})
        for name in (PUBLIC, INTRA): page.evaluate(post, ['delete', {'name': name}])
        if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
        ok('at the end the list of members is the one the site had', members() == original, members()[:6])
        browser.close()

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
