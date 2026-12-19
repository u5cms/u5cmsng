#!/usr/bin/env python3
"""The settings in force, shown in the System view of the NG backend.

    python3 tests/ng-backend-settings.py NG_URL DOCROOT [SHOTS]

DOCROOT/config.php is given three settings at its end for the time of the test: one that
differs from the settings as supplied, one that config.php.sample does not know, and a
secret. System must list the first two as differing, with the value in force and the value as
supplied, must never show the secret or the password of the database, and must narrow the
list by words. config.php is restored. Needs Playwright (Chromium).
"""
import os, re, sys, time
from playwright.sync_api import sync_playwright

if len(sys.argv) < 3: sys.exit(__doc__)
BASE, ROOT = sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/')
SHOTS = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] else None
CONFIG = ROOT + '/config.php'
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:700]))

original = open(CONFIG, encoding='latin-1').read()
database = re.search(r"\$password\s*=\s*'([^']*)'", original)
SECRET = 'zztSecret' + str(int(time.time()))[-5:]
get = "q=>fetch('api.php?a='+q,{credentials:'same-origin'}).then(r=>r.text())"

def rows(page): return {r.get_attribute('data-setting'): [c.strip() for c in r.locator('td').all_inner_texts()] for r in page.locator('#setrows tr[data-setting]').all()}

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 900}, locale='en-GB'); page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li', timeout=15000)
    try:
        with open(CONFIG, 'w', encoding='latin-1') as f:
            f.write(original.rstrip() + "\n$doeshideintranetcontenttopublic='no'; // for the test\n$alsorenamelinksinformdatadatacsv='yes';\n$u5turnstilesecret='%s';\n$zzttokenoftest='%s';\n" % (SECRET, SECRET))
        time.sleep(3)       # a PHP that caches its scripts looks at a file again after two seconds
        page.goto(BASE + '/u5/?view=system'); page.wait_for_selector('#settings #setrows tr', timeout=20000)
        shown = rows(page)
        ok('System lists first only what differs from the settings as supplied', page.is_checked('#setonly') and 'doeshideintranetcontenttopublic' in shown and 'usesmtp' not in shown, list(shown)[:8])
        r = shown.get('doeshideintranetcontenttopublic', [])
        ok('a changed setting shows the value in force beside the value as supplied, and what the sample says about it', r[1:3] == ['no', 'yes'] and len(r[3]) > 5, r)
        r = shown.get('alsorenamelinksinformdatadatacsv', [])
        ok('a setting the sample does not know is listed as such', r[1:3] == ['yes', 'not in the sample'], r)
        raw = page.evaluate(get, 'settings')
        ok('a secret, a token and the password of the database are never handed out', SECRET not in raw and 'u5turnstilesecret' not in raw and 'zzttokenoftest' not in raw and '"password"' not in raw
           and (not database or len(database.group(1)) < 4 or database.group(1) not in raw) and SECRET not in page.content())
        if SHOTS: page.locator('#settings').screenshot(path=os.path.join(SHOTS, 'settings.png'))
        page.uncheck('#setonly'); page.wait_for_function("document.querySelectorAll('#setrows tr').length > 30", timeout=10000)
        all_rows = rows(page)
        ok('without the tick every setting is listed; one that is as supplied says so', len(all_rows) > 30 and all_rows.get('usesmtp', ['', '', ''])[2] == '=', [len(all_rows), all_rows.get('usesmtp')])
        ok('the rights settings are among them', sum(1 for n in all_rows if n.endswith('RqHIADRI')) >= 10, [n for n in all_rows if n.endswith('RqHIADRI')][:4])
        page.fill('#setq', 'intranet hide'); page.wait_for_function("document.querySelectorAll('#setrows tr').length < 6", timeout=10000)
        ok('words narrow the list, by name and by what the sample says', 'doeshideintranetcontenttopublic' in rows(page) and len(rows(page)) < 6, list(rows(page)))
        page.fill('#setq', 'zzt-no-such-setting'); page.wait_for_selector('#setnone', timeout=10000)
        ok('a filter that matches nothing says so', page.locator('#setrows tr[data-setting]').count() == 0)
    finally:
        with open(CONFIG, 'w', encoding='latin-1') as f: f.write(original)
        time.sleep(3)
    page.goto(BASE + '/u5/?view=system'); page.wait_for_selector('#settings #setrows tr', timeout=20000)
    ok('with config.php restored the two settings are no longer listed as differing', 'doeshideintranetcontenttopublic' not in rows(page) and 'alsorenamelinksinformdatadatacsv' not in rows(page) or not page.is_checked('#setonly'), list(rows(page))[:6])
    anon = browser.new_context().request
    ok('the settings are not handed out without a sign-in', anon.get(BASE + '/u5/api.php?a=settings').status in (401, 403))
    ok('config.php is as it was', open(CONFIG, encoding='latin-1').read() == original)
    ok('no script error', not errors, errors[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
