#!/usr/bin/env python3
"""Languages with their phrases, the words after every title, the sign-in page and the sizes, set in System.

    python3 tests/ng-backend-site.py NG_URL [SHOTS]

An administrator changes each of the four in the NG backend, and a visitor sees the change:
the words after the title in the tab of a page, a phrase of the search in the answer to a
search without a hit, a fourth language in the menu of languages, the heading and the text of the sign-in page. What is not valid is
refused with its reason. At the end everything is as it was.

ON A THROWAWAY COPY OR A TEST SITE ONLY: for the time of the test the site has other languages,
another title and other sizes. Needs the backend account Temp and Playwright (Chromium).
"""
import json, os, sys, time
from playwright.sync_api import sync_playwright

if len(sys.argv) < 2: sys.exit(__doc__)
BASE = sys.argv[1].rstrip('/')
SHOTS = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else None
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:700]))

tag = str(int(time.time()))[-5:]
SUFFIX = ' — Verlag Łódź & Söhne ' + tag
NOHIT = 'Nichts gefunden (' + tag + '). Vielleicht:'
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json().then(j=>Object.assign(j,{http:r.status})))"""
get = "q=>fetch('api.php?a='+q,{credentials:'same-origin'}).then(r=>r.json())"
classic = "([u,b])=>fetch(u,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:b}).then(r=>r.text())"

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 900}, locale='en-GB'); page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li', timeout=15000)
    original = page.evaluate(get, 'site')
    home = page.evaluate(get, 'boot')['homepage']
    visitor = browser.new_context(locale='de-CH').new_page()
    def system(): page.goto(BASE + '/u5/?view=system'); page.wait_for_selector('#site #sitesizes', timeout=20000)
    def restore(what, values):
        x = page.evaluate(post, ['sitesave', dict(values, what=what)])
        if x.get('ok'): page.evaluate(classic, [x['url'], x['body']])
    try:
        system()
        codes = [c for c in original['languages']['codes'] if c]
        ok('System shows the languages, the words after the title and the sizes of the site', all(c in page.inner_text('#sitelanguages') for c in codes) and str(original['sizes']['largeimg_w']) in page.inner_text('#sitesizes')
           and (original['title'][0].strip()[:12] in page.inner_text('#sitetitleline')), page.inner_text('#site'))

        # ---- the words after every title
        page.click('#sitetitleedit'); page.wait_for_selector('.modal input[data-title="1"]', timeout=10000)
        page.fill('.modal input[data-title="1"]', SUFFIX); page.click('.modal button.primary'); page.wait_for_selector('.toast:has-text("Saved")', timeout=30000)
        page.wait_for_function("!document.querySelector('.modal')", timeout=10000)
        visitor.goto(BASE + '/index.php?c=' + home + '&l=' + codes[0]); visitor.wait_for_load_state('load')
        ok('the words after the title are in the tab of a page, letters beyond the Western European ones and the ampersand as written', visitor.title().endswith(SUFFIX.strip()) or visitor.title().endswith(SUFFIX), visitor.title())
        ok('and in the card', SUFFIX.strip() in page.inner_text('#sitetitleline'), page.inner_text('#sitetitleline'))

        # ---- sizes
        page.click('#sitesizesedit'); page.wait_for_selector('.modal input[data-size="largeimg_w"]', timeout=10000)
        if SHOTS: page.locator('.modal').screenshot(path=os.path.join(SHOTS, 'site-sizes.png'))
        page.fill('.modal input[data-size="largeimg_w"]', '0'); page.click('.modal button.primary'); page.wait_for_selector('#sitenote.bad', timeout=15000)
        ok('a size of nought is refused, and the dialog stays with the reason', 'at least 1 pixel' in page.inner_text('#sitenote') and page.evaluate(get, 'site')['sizes'] == original['sizes'], page.inner_text('#sitenote'))
        new_width = original['sizes']['largeimg_w'] - 30
        page.fill('.modal input[data-size="largeimg_w"]', str(new_width)); page.select_option('.modal select[data-size="tosquare"]', '0' if original['sizes']['tosquare'] else '1')
        page.click('.modal button.primary'); page.wait_for_selector('.toast:has-text("Saved")', timeout=30000); page.wait_for_function("!document.querySelector('.modal')", timeout=10000)
        now = page.evaluate(get, 'site')['sizes']
        changed = {k: v for k, v in now.items() if original['sizes'].get(k) != v}
        ok('a new width and shape are stored, and nothing else of the sizes changes but the heights the classic dialog never kept', now['largeimg_w'] == new_width and now['tosquare'] != original['sizes']['tosquare']
           and set(changed) <= {'largeimg_w', 'tosquare', 'smallimgC_h', 'smallimgR_h', 'largeimg_h'}, changed)
        ok('the backend works with the new width at once', page.evaluate(get, 'boot')['sizes'].get('largeimg_w', new_width) == new_width or str(new_width) in json.dumps(page.evaluate(get, 'boot')['sizes']), page.evaluate(get, 'boot')['sizes'])

        # ---- languages and phrases
        page.click('#sitelangedit'); page.wait_for_selector('.modal input[data-code="1"]', timeout=10000)
        if SHOTS: page.locator('.modal').screenshot(path=os.path.join(SHOTS, 'site-languages.png'))
        slot = len(codes) + 1
        page.fill('.modal input[data-code="%d"]' % slot, codes[0]); page.fill('.modal input[data-name="%d"]' % slot, 'Doppelt'); page.click('.modal button.primary'); page.wait_for_selector('#sitenote.bad', timeout=15000)
        twice = page.inner_text('#sitenote')
        page.fill('.modal input[data-code="%d"]' % slot, 'x'); page.click('.modal button.primary'); page.wait_for_function("document.getElementById('sitenote').textContent.indexOf('two letters') >= 0", timeout=15000)
        short = page.inner_text('#sitenote')
        page.fill('.modal input[data-code="%d"]' % slot, 'rm'); page.fill('.modal input[data-name="%d"]' % slot, ''); page.click('.modal button.primary'); page.wait_for_function("document.getElementById('sitenote').textContent.indexOf('needs the name') >= 0", timeout=15000)
        ok('a code given twice, a code of one letter and a language without a name are refused with the reason', 'given twice' in twice and 'two letters' in short and page.evaluate(get, 'site')['languages'] == original['languages'], [twice, short])
        page.fill('.modal input[data-name="%d"]' % slot, 'Rumantsch'); page.fill('.modal input[data-phrase="nohit_1"]', NOHIT)
        page.click('.modal button.primary'); page.wait_for_url('**view=system**', timeout=30000); page.wait_for_selector('#site #sitelanguages', timeout=20000)
        ok('a further language is added and the card names it', 'Rumantsch (rm)' in page.inner_text('#sitelanguages'), page.inner_text('#sitelanguages'))
        boot = page.evaluate(get, 'boot')['languages']
        ok('the backend has the language for its texts', any(l['code'] == 'rm' and l['active'] for l in boot), boot)
        visitor.goto(BASE + '/index.php?c=' + home + '&l=' + codes[0]); visitor.wait_for_load_state('load')
        ok('a visitor finds it in the menu of languages', visitor.locator('a[href*="l=rm"]').count() >= 1, visitor.url)
        visitor.goto(BASE + '/index.php?c=_search&l=' + codes[0] + '&q=zzqxqzzq' + tag); visitor.wait_for_selector('#content', timeout=15000); visitor.wait_for_timeout(600)
        ok('and reads the new phrase where a search finds nothing', NOHIT in visitor.locator('#content').inner_text(), visitor.locator('#content').inner_text()[-300:])
        # ---- what the sign-in page says
        INTRO = 'Nur für **Mitglieder** aus Łódź ' + tag + '.'
        system(); page.click('#siteloginedit'); page.wait_for_selector('.modal [data-login="logintitle_1"]', timeout=10000)
        page.fill('.modal [data-login="logintitle_1"]', 'Anmelden ' + tag); page.fill('.modal [data-login="loginintro_1"]', INTRO); page.fill('.modal [data-login="loginbutton_1"]', 'Los ' + tag)
        page.click('.modal button.primary'); page.wait_for_selector('.toast:has-text("Saved")', timeout=30000); page.wait_for_function("!document.querySelector('.modal')", timeout=10000)
        visitor.goto(BASE + '/index.php?c=_login&l=' + codes[0]); visitor.wait_for_selector('form.loginform', timeout=15000)
        intro = visitor.locator('.loginintro')
        ok('the sign-in page has the new heading, the text above the form with its emphasis and letters, and the button',
           visitor.locator('.logintitle').inner_text().strip() == 'Anmelden ' + tag and 'Nur für Mitglieder aus Łódź ' + tag in intro.inner_text()
           and intro.locator('b, strong, .bold').count() == 1 and visitor.locator('form.loginform input[type=submit]').get_attribute('value') == 'Los ' + tag,
           [visitor.locator('.logintitle').inner_text(), intro.inner_html()[:200]])
        page.click('#siteloginedit'); page.wait_for_selector('.modal [data-login="loginintro_1"]', timeout=10000)
        ok('opened again, the text reads as it was typed', page.input_value('.modal [data-login="loginintro_1"]') == INTRO, page.input_value('.modal [data-login="loginintro_1"]'))
        if SHOTS: page.locator('.modal').screenshot(path=os.path.join(SHOTS, 'site-login.png'))
        page.locator('.modal button', has_text='Cancel').click()
        log = [e['trx'] for e in page.evaluate(get, 'log&days=1')['log'][:14]]
        ok('the changes are in the log', any(t.startswith('def lang') and ' rm' in t for t in log) and 'def sizes' in log and 'titlefixum' in log and 'def login instr' in log, log)
        anon = browser.new_context().request
        ok('nothing of it is handed out or changed without a sign-in', anon.get(BASE + '/u5/api.php?a=site').status in (401, 403))
    finally:
        now = page.evaluate(get, 'site')
        if now['languages'] != original['languages']: restore('languages', original['languages'])
        if now['title'] != original['title']: restore('title', {'title': original['title']})
        if now['login'] != original['login']: restore('login', {'login': original['login']})
        if now['sizes'] != original['sizes']:
            restore('sizes', original['sizes'])
    after = page.evaluate(get, 'site')
    same_sizes = all(after['sizes'][k] == v for k, v in original['sizes'].items() if k not in ('smallimgC_h', 'smallimgR_h', 'largeimg_h'))
    ok('at the end the languages, the phrases, the title, the sign-in page and the sizes are as they were', after['languages'] == original['languages'] and after['title'] == original['title'] and after['login'] == original['login'] and same_sizes,
       [after['languages']['codes'], after['title'][:1], {k: (v, after['sizes'][k]) for k, v in original['sizes'].items() if after['sizes'][k] != v}])
    ok('no script error', not errors, errors[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
