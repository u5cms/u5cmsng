#!/usr/bin/env python3
"""The System view tells whether the private folder and the files of protected pages can be read from the web.

    python3 tests/ng-private-folder.py NG_URL DOCROOT

NG_URL is a test site on PHP's built-in server, which hands out every file: there the System
view must warn, for fileversions/ and for the folders under r/ that have access rules. The test
then starts a second server on the same DOCROOT that refuses both as a configured web server
does: there the System view must say that they are closed. In both cases nothing of the probe
may be left behind. Needs Playwright (Chromium).
"""
import glob, os, socket, subprocess, sys, time
from playwright.sync_api import sync_playwright

if len(sys.argv) < 3: sys.exit(__doc__)
BASE, ROOT = sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/')
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))

with socket.socket() as probe: probe.bind(('127.0.0.1', 0)); port = probe.getsockname()[1]
router = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fixtures', 'private-folder-router.php')
server = subprocess.Popen(['php', '-S', '127.0.0.1:%d' % port, '-t', ROOT, router], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
CLOSED = 'http://127.0.0.1:%d' % port

def system(p, base):
    ctx = p.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB'); page = ctx.new_page()
    page.goto(base + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    page.locator('.views button', has_text='System').click()
    page.wait_for_function("document.getElementById('c_private') && document.getElementById('c_private').className !== 'skipped'", timeout=20000)
    page.wait_for_function("document.getElementById('c_files') && document.getElementById('c_files').firstChild.textContent !== '…'", timeout=20000)
    out = (page.get_attribute('#c_private', 'class'), page.inner_text('#c_private'), page.get_attribute('#c_files', 'class'), page.inner_text('#c_files'))
    page.wait_for_timeout(800); ctx.close()
    return out

def leftovers(): return glob.glob(ROOT + '/fileversions/u5ng-probe-*') + glob.glob(ROOT + '/r/u5ng-probe-*')
protected = len([f for f in glob.glob(ROOT + '/r/*/.htpasswd')])

try:
    time.sleep(1)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        cls, text, fcls, ftext = system(browser, BASE)
        ok('on a server that hands out every file the System view warns that the private folder is open', cls == 'error' and 'can be read from the web' in text, [cls, text])
        ok('and that the access rules in r/ are not applied: red, with the number of protected folders, where pages ask for a login',
           'does not apply the access rules' in ftext and (fcls == 'error' and '%d protected folders' % protected in ftext if protected else fcls == 'skipped'), [fcls, ftext, protected])
        ok('no probe file or folder is left behind', leftovers() == [], leftovers())
        cls, text, fcls, ftext = system(browser, CLOSED)
        ok('on a server that refuses the folder it says that the folder is closed', cls == 'ok' and 'cannot be read from the web' in text, [cls, text])
        ok('and on a server that asks for a user where the rules say so, that the protected files are closed', fcls == 'ok' and 'are closed' in ftext, [fcls, ftext])
        ok('again nothing is left behind', leftovers() == [], leftovers())
        anon = browser.new_context().request
        ok('the probe cannot be asked for without the backend: the call needs a signed-in user', anon.get(BASE + '/u5/api.php?a=report').status in (401, 403))
        browser.close()
finally:
    server.terminate()

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
