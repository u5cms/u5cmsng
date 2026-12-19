#!/usr/bin/env python3
"""A rename that stops halfway, and its continuation from System.

    python3 tests/ng-rename-resume.py NG_URL DOCROOT [SHOTS]

A page is renamed in the NG backend while one of the code files the rename has to write out
cannot be written (the test puts a folder in its place). The rename has by then changed the
database and moved what belongs to the page. The dialog must say that the rename has stopped
and where it is continued; System must list it. With the obstacle removed, Continue finishes
the work: the record is gone, the code file is written, the pages that referred to the old
name read as they were typed, with the new name.

ONLY ON A THROWAWAY COPY OF A SITE: for a moment the test replaces DOCROOT/r/csshot.css by a
folder. Needs the backend account Temp and Playwright (Chromium).
"""
import glob, os, shutil, sys, time
from playwright.sync_api import sync_playwright

if len(sys.argv) < 3: sys.exit(__doc__)
BASE, ROOT = sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/')
SHOTS = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] else None
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:700]))

tag = str(int(time.time()))[-5:]
OLD, NEW, REF, FORM = 'zztho' + tag, 'zzthn' + tag, 'zzthr' + tag, 'zzthf' + tag
FILE, ASIDE = ROOT + '/r/csshot.css', ROOT + '/r/csshot.css.zztaside'
ref = lambda name: f'# Verweise\n\n[[{name}|Zur Zielseite]]\n\n:comment[Notiz der Redaktion]\n'
form = lambda name: f'# Form\n:::form\n:::fields\nthanks = {name}\nmail: none\nName*: text\nSend: submit\n:::\n:::'
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
get = "q=>fetch('api.php?a='+q,{credentials:'same-origin'}).then(r=>r.json())"
obj = "n=>fetch('api.php?a=object&name='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json())"
records = lambda: glob.glob(ROOT + '/fileversions/resource-rename-*.pending.php')

def block():
    os.rename(FILE, ASIDE); os.mkdir(FILE)
def unblock():
    if os.path.isdir(FILE): os.rmdir(FILE)
    if os.path.exists(ASIDE) and not os.path.exists(FILE): os.rename(ASIDE, FILE)
    elif os.path.exists(ASIDE): os.remove(ASIDE)

if not os.path.isfile(FILE): sys.exit('this site has no r/csshot.css to put an obstacle in the place of')
if records(): sys.exit('this site has an unfinished rename already')

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 900}, locale='en-GB'); page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li', timeout=15000)
    notation0 = page.evaluate(get, 'boot')['notation']
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li', timeout=15000)
    text = lambda name: ((page.evaluate(obj, name).get('object') or {}).get('fields') or {}).get('content_1')
    try:
        for name, src in ((OLD, '# Ziel\nHier ist das Ziel ' + tag + '.'), (REF, ref(OLD)), (FORM, form(OLD))):
            page.evaluate(post, ['create', {'name': name, 'typ': 'p'}])
            saved = page.evaluate(post, ['save', {'name': name, 'lastmut': page.evaluate(obj, name)['object']['lastmut'], 'fields': {'content_1': src}}])
            if not saved.get('ok'): sys.exit('could not save %s: %s' % (name, saved))
        page.goto(BASE + '/u5/?view=system'); page.wait_for_selector('#c_private', timeout=20000); page.wait_for_timeout(500)
        ok('with no rename unfinished, System shows no such card', page.locator('#renames').count() == 0)

        # ---- the rename stops
        block()
        page.goto(BASE + '/u5/?edit=' + OLD); page.wait_for_selector('.ed-bar h1', timeout=15000)
        page.locator('.menu > button').click(); page.locator('.menu-list button', has_text='Rename').first.click(); page.wait_for_selector('.modal #newname', timeout=10000)
        page.fill('#newname', NEW); page.locator('.modal button.primary').click()
        page.wait_for_selector('#renamenote.bad #renametosystem', timeout=40000)
        said = page.inner_text('#renamenote')
        ok('the dialog says what failed, that the rename has stopped with its record kept, and where it is continued', 'csshot.css' in said and 'has stopped' in said and 'Nothing is lost' in said, said)
        ok('a record of the rename is in the private folder', len(records()) == 1, records())
        halfway = {'old': text(OLD) is not None, 'new': text(NEW) is not None}
        page.click('#renametosystem'); page.wait_for_selector('#renames .rn-list li', timeout=20000)
        row = page.locator('#renames li[data-rename="%s %s"]' % (OLD, NEW))
        ok('System lists the unfinished rename with both names and its choice for the references', row.count() == 1 and 'with the references' in row.inner_text(), page.inner_text('#renames'))

        if SHOTS: page.locator('#renames').screenshot(path=os.path.join(SHOTS, 'rename-unfinished.png'))
        # ---- continued while the cause is still there: refused again, nothing lost
        row.locator('.rn-resume').click(); page.wait_for_selector('#renames .rn-note.bad', timeout=40000)
        ok('continued while the cause is still there, it stops again with the reason, and the record stays', 'csshot.css' in page.inner_text('#renames .rn-note.bad') and len(records()) == 1, page.inner_text('#renames'))

        # ---- the cause removed
        unblock()
        page.locator('#renames .rn-resume').click(); page.wait_for_selector('.toast:has-text("' + NEW + '")', timeout=40000)
        page.wait_for_function("!document.getElementById('renames')", timeout=20000)
        ok('with the cause removed, Continue finishes the rename and the card goes', len(records()) == 0 and text(NEW) is not None and text(OLD) is None, [records(), halfway])
        ok('the code file that could not be written is written', os.path.isfile(FILE) and os.path.getsize(FILE) > 0 and time.time() - os.path.getmtime(FILE) < 120)
        ok('the page that linked to the old name reads as it was typed, with the new name', text(REF) == ref(NEW), text(REF))
        ok('and the form that leads to it is still written as field lines', text(FORM) == form(NEW), text(FORM))
        visitor = browser.new_context(locale='de-CH').new_page()
        visitor.goto(BASE + '/index.php?c=' + REF + '&l=de'); visitor.wait_for_selector('#content a', timeout=15000)
        visitor.locator('#content a', has_text='Zur Zielseite').click(); visitor.wait_for_load_state('networkidle')
        ok('a visitor follows the link to the renamed page', 'Hier ist das Ziel ' + tag in visitor.locator('body').inner_text() and 'c=' + NEW in visitor.url, visitor.url)
        log = [e['trx'] for e in page.evaluate(get, 'log&q=' + NEW)['log']]
        ok('the log has the rename once, from when it finished', log.count('rename %s %s' % (OLD, NEW)) == 1, log[:4])
    finally:
        unblock()
        for name in (OLD, NEW, REF, FORM): page.evaluate(post, ['delete', {'name': name}])
        if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
    ok('nothing of the obstacle is left, and no record', os.path.isfile(FILE) and not os.path.exists(ASIDE) and not records(), [os.path.isfile(FILE), records()])
    ok('no script error', not errors, errors[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
