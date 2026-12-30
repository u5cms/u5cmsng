#!/usr/bin/env python3
"""Rename and Copy in the NG backend, on a site written in the NG notation.

    python3 tests/ng-backend-rename-copy.py NG_URL [SHOTS_DIR]

A page, a page that links to it and includes it, and a document with its file are made in the
backend. The page is renamed through More › Rename: the references follow, the text of the
renamed page is the text that was typed, the old name is gone and the search leads to the new
one. Then names that are not allowed, a rename without changing references, a copy, and the
document renamed with its file. Needs Playwright (Chromium).
"""
import re, sys, time
from playwright.sync_api import sync_playwright

if len(sys.argv) < 2: sys.exit(__doc__)
BASE = sys.argv[1].rstrip('/'); SHOTS = sys.argv[2] if len(sys.argv) > 2 else None
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))

tag = str(int(time.time()))[-5:]
letters = ''.join(chr(97 + int(d)) for d in tag)
OLD, NEW, REF, COPY, KEPT, DOC, DOC2 = 'zztold' + tag, 'zztnew' + tag, 'zztref' + tag, 'zztcopy' + tag, 'zztkept' + tag, 'zztdoc' + tag, 'zztpaper' + tag
WORD = 'Umzugskarton' + letters
target = f'# Zielseite\n\nHier steht das Wort {WORD}.\n\n:::comment\nNotiz der Redaktion: bleibt beim Umbenennen.\n:::\n\n- erstens\n- zweitens\n'
ref = f'# Verweise\n\n[[{OLD}|Zur Zielseite]] und der Flyer: [[{DOC}|Flyer laden]]\n\n:comment[der Verweis oben wird nachgeführt]\n'
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
obj = "n=>fetch('api.php?a=object&name='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json())"

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB')
    page = ctx.new_page(); errors = []; popups = []
    page.on('pageerror', lambda e: errors.append(str(e))); page.on('popup', lambda w: popups.append(w.url))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    anon = browser.new_context(locale='de-CH'); ap = anon.new_page()

    def save(): page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
    def open_obj(name): page.goto(BASE + '/u5/?edit=' + name); page.wait_for_selector('.ed-bar h1', timeout=15000)
    def write(name, text):
        page.evaluate(post, ['create', {'name': name, 'typ': 'p'}]); open_obj(name); page.wait_for_selector('#code', timeout=15000); page.fill('#code', text); save()
    def more(label): page.locator('.menu > button').click(); page.locator('.menu-list button', has_text=label).first.click(); page.wait_for_selector('.modal #newname', timeout=10000)
    def source(name):
        o = page.evaluate(obj, name)
        return ((o.get('object') or {}).get('fields') or {}).get('content_1') if o.get('ok') else None
    def editor_text(name): open_obj(name); page.wait_for_selector('#code', timeout=15000); return page.input_value('#code')
    def done(name): page.wait_for_function("n => !document.querySelector('.modal') && document.querySelector('.ed-bar h1') && document.querySelector('.ed-bar h1').textContent.indexOf(n) === 0", arg=name, timeout=30000)

    try:
        write(OLD, target); write(REF, ref)
        page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on', timeout=15000)
        page.locator('button', has_text='New').first.click(); page.wait_for_selector('.modal input[type=text]')
        page.fill('.modal input[type=text]', DOC); page.select_option('.modal select', 'd'); page.locator('.modal button', has_text='Create').click()
        page.wait_for_selector('#dropzone', timeout=15000)
        page.set_input_files('#uploadfile', {'name': 'flyer.pdf', 'mimeType': 'application/pdf', 'buffer': b'%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n'})
        page.wait_for_function("document.querySelectorAll('.files li a').length >= 1", timeout=20000)
        page.locator('.form label', has_text='Link text').locator('input').fill('Flyer'); save()

        # ---- rename a page
        open_obj(OLD); more('Rename')
        ok('More › Rename opens a dialog in the backend, with the name to change', page.input_value('#newname') == OLD and page.locator('#renamelinks').is_checked() and not popups, popups)
        if SHOTS: page.screenshot(path=SHOTS + '/rename-dialog.png')
        page.fill('#newname', 'Zzt Neu!'); typed = page.input_value('#newname')
        ok('the field takes small letters and digits only', typed == 'zztneu!', typed)
        page.fill('#newname', REF); page.locator('.modal button.primary').click(); page.wait_for_selector('#renamenote.bad', timeout=15000)
        ok('a name that is in use is refused, and nothing happens', REF in page.inner_text('#renamenote') and source(OLD) is not None, page.inner_text('#renamenote'))
        page.fill('#newname', NEW); page.locator('.modal button.primary').click(); done(NEW)
        ok('the page is renamed and stays open under its new name', source(NEW) is not None and source(OLD) is None)
        ok('its text is the text that was typed, note for editors included', editor_text(NEW) == target, editor_text(NEW))
        got = editor_text(REF)
        ok('the page that links to it names the new page, the rest of its text as typed', got == ref.replace(OLD, NEW), got)
        ap.goto(BASE + '/index.php?c=' + REF + '&l=de'); ap.wait_for_selector('#content', timeout=15000)
        link = ap.locator('#content a', has_text='Zur Zielseite'); href = link.get_attribute('href') or ''
        link.click(); ap.wait_for_selector('#content', timeout=15000)
        ok('for visitors the link leads to the renamed page', 'c=' + NEW in href and WORD in ap.locator('#content').inner_text(), href)
        got = ap.request.get(BASE + '/index.php?c=' + OLD + '&l=de', max_redirects=0)
        ok('the old name leads to the renamed page in one redirect', got.status == 301 and ('c=' + NEW + '&l=de') in got.headers.get('location', ''), [got.status, got.headers.get('location')])
        ap.goto(BASE + '/index.php?c=_search&l=de&q=' + WORD); ap.wait_for_selector('#content', timeout=15000)
        hits = [a.get_attribute('href') for a in ap.locator('#content h5 a').all()]
        ok('the search finds the page under its new name only', any('c=' + NEW + '&' in h for h in hits) and not any('c=' + OLD + '&' in h for h in hits), hits)

        # ---- rename without touching the references
        open_obj(NEW); more('Rename'); page.fill('#newname', KEPT); page.locator('#renamelinks').uncheck(); page.locator('.modal button.primary').click(); done(KEPT)
        ap.goto(BASE + '/index.php?c=' + REF + '&l=de'); ap.wait_for_selector('#content', timeout=15000); inner = ap.locator('#content').inner_html()
        ok('without "Also change the name wherever the object is used" the text of the referring page stays as it is, and its link reaches the page by the old address, straight under the new name',
           NEW in editor_text(REF) and KEPT not in editor_text(REF) and ('c=' + KEPT + '&') in inner and ('c=' + NEW + '&') not in inner and '[' + NEW not in inner, [inner[:300], editor_text(REF)])
        open_obj(KEPT); more('Rename'); page.fill('#newname', NEW); page.locator('.modal button.primary').click(); done(NEW)
        ok('and renaming back makes them right again', source(NEW) is not None and editor_text(NEW) == target)

        # ---- unsaved changes
        open_obj(NEW); page.wait_for_selector('#code', timeout=15000); page.fill('#code', target + '\nungespeichert'); page.locator('.menu > button').click(); page.locator('.menu-list button', has_text='Rename').first.click()
        page.wait_for_timeout(600)
        ok('with unsaved changes Rename asks to save first', page.locator('.modal #newname').count() == 0 and page.locator('.toast').count() > 0)
        page.fill('#code', target); save()

        # ---- copy
        more('Copy'); page.fill('#newname', COPY); page.locator('.modal button.primary').click(); done(COPY)
        ok('More › Copy makes a second page with the same text and opens it', editor_text(COPY) == target and source(NEW) is not None, editor_text(COPY))
        ap.goto(BASE + '/index.php?c=' + COPY + '&l=de'); ap.wait_for_selector('#content', timeout=15000)
        ok('visitors see the copy', WORD in ap.locator('#content').inner_text())
        ok('the references still name the original', editor_text(REF) == ref.replace(OLD, NEW))

        # ---- a document goes with its file
        open_obj(DOC); more('Rename'); page.fill('#newname', DOC2); page.locator('.modal button.primary').click(); done(DOC2)
        ok('a document is renamed and the page that offers it names the new one', DOC2 in editor_text(REF) and DOC not in editor_text(REF).replace(DOC2, ''), editor_text(REF))
        ap.goto(BASE + '/index.php?c=' + REF + '&l=de'); ap.wait_for_selector('#content', timeout=15000)
        link = ap.locator('#content a', has_text='Flyer laden'); href = link.get_attribute('href') if link.count() else ''
        got = ap.request.get(BASE + '/' + href) if href else None
        ok('and the link still delivers the file', got is not None and got.status == 200 and got.body()[:4] == b'%PDF' and DOC2 in href, href)
        # ---- the stylesheets and scripts of the site, which a rename writes out again
        broken = []; marked = 0
        for c in [o['name'] for o in page.evaluate("fetch('api.php?a=list',{credentials:'same-origin'}).then(r=>r.json())").get('objects', []) if o['typ'] == 'c']:
            got = ap.request.get(BASE + '/r/' + c + '.css?' + tag)
            if got.status != 200: continue
            raw = got.body()
            if any(b > 127 for b in raw):
                marked += raw[:3] == b'\xef\xbb\xbf'
                try: raw.decode('utf-8')
                except UnicodeDecodeError: broken.append(c)
        ok('after the renames the stylesheets and scripts visitors load are still UTF-8: a letter beyond ASCII in one of them is read as written', not broken, [broken, marked])
        ok('no script error and no extra window in the backend', not errors and not popups, [errors[:2], popups])
    finally:
        for name in (OLD, NEW, REF, COPY, KEPT, DOC, DOC2): page.evaluate(post, ['delete', {'name': name}])
        for name in (OLD, NEW, REF, COPY, KEPT, DOC, DOC2):   # the old addresses of the test objects go with them
            try: page.evaluate(post, ['redirectremove', {'old': name}])
            except Exception: pass
        if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
        browser.close()

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
