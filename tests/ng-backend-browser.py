#!/usr/bin/env python3
"""Browser test of the NG backend (u5/) with Playwright.

    ng-backend-browser.py BASE_URL [SCREENSHOT_DIR] [CLASSIC_BASE_URL]

Signs in with the seed account, edits and saves a page (checking the stored
bytes through the API and the visitor page), exercises the live preview, the
visual editor round trip, versions, object creation/deletion, form data and
the system view. Requires an installation with the standard seed and the
compatibility corpus (tests/fixtures/corpus.sql).
"""
import json, os, sys, time
from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip('/')
SHOTS = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else None
CLASSIC = sys.argv[3].rstrip('/') if len(sys.argv) > 3 else None   # a classic installation on the same database
USER, PW = os.environ.get('U5_TEST_LOGIN', 'Temp'), os.environ.get('U5_TEST_PW', 'FirstPassword7')
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + (' — ' + str(detail) if detail and not cond else ''))

def shot(page, name):
    if SHOTS:
        os.makedirs(SHOTS, exist_ok=True)
        page.screenshot(path=os.path.join(SHOTS, name + '.png'))

with sync_playwright() as p:
    browser = p.chromium.launch(channel='chrome', headless=True)
    ctx = browser.new_context(viewport={'width': 1440, 'height': 900}, locale='de-CH')
    page = ctx.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    # Resource failures inside the previewed site (blocked external hosts in a sandbox) are not backend errors.
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    missing = []
    page.on('response', lambda r: missing.append(r.url) if r.status == 404 and BASE in r.url else None)

    page.goto(BASE + '/u5/')
    ok('login form shown', page.locator('input[name=u]').count() == 1)
    shot(page, '01-login')
    page.fill('input[name=u]', USER); page.fill('input[name=p]', 'wrong-password'); page.click('button[type=submit]')
    ok('wrong password rejected', page.locator('.login-error').count() == 1)
    page.fill('input[name=u]', USER); page.fill('input[name=p]', PW); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    # The checks up to the section on the NG notation type the classic notation; that section switches by itself. The setting is put back at the end.
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 == 'ng':
        page.evaluate("fetch('api.php?a=notation',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify({to:'classic'})}).then(r=>r.json())")
        page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    ok('signed in, homepage opened', page.locator('#code').count() == 1)
    page.wait_for_timeout(1500)
    frame = page.frame(name='u5preview')
    ok('live preview rendered', frame is not None and frame.locator('#content').count() == 1)
    # The preview is a real window of the chosen width: at phone width the page shows its small-screen layout.
    page.click('.pv-modes button:nth-child(2)'); page.wait_for_timeout(400)
    ok('preview at phone width shows the navigation bar of the responsive layout', frame.locator('#u5r-bar').is_visible() and not frame.locator('#navLeft, #navLeftSubTop').first.is_visible())
    shot(page, '02b-preview-phone')
    page.click('.pv-modes button:nth-child(1)'); page.wait_for_timeout(400)
    ok('preview at desktop width shows the wide layout', not frame.locator('#u5r-bar').is_visible())
    shot(page, '02-editor')

    # --- edit, preview, save, verify
    page.keyboard.press('Control+k'); page.keyboard.type('zzinclude'); page.keyboard.press('Enter')
    page.wait_for_function("document.querySelector('.ed-bar h1') && document.querySelector('.ed-bar h1').textContent.indexOf('zzinclude')===0")
    original = page.input_value('#code')
    marker = 'NG-Test ' + str(int(time.time())) + ' – Zürich café € “x” 😀'
    page.fill('#code', original + '\n' + marker)
    page.wait_for_timeout(1600)
    frame = page.frame(name='u5preview')
    ok('preview shows unsaved text', marker.split(' 😀')[0] in frame.content())
    ok('save button enabled', page.is_enabled('#savebtn'))
    page.keyboard.press('Control+s')
    page.wait_for_function("document.getElementById('savestate').textContent.match(/Gespeichert|Saved/)", timeout=10000)
    stored = page.evaluate("fetch('api.php?a=object&name=zzinclude&raw=1',{credentials:'same-origin'}).then(r=>r.json())")
    de = stored['object']['fields']['content_1']
    shown = page.evaluate("fetch('api.php?a=object&name=zzinclude',{credentials:'same-origin'}).then(r=>r.json())")['object']['fields']['content_1']
    ok('editor shows the characters again after reloading', marker in shown, shown[-60:])
    ok('stored with CRLF line ends', '\r\n' in de)
    ok('emoji stored as numeric reference (classic-safe)', '&#128512;' in de and '😀' not in de, de[-60:])
    ok('Windows-1252 characters stored as characters', 'Zürich café € “x”' in de)
    public = ctx.request.get(BASE + '/index.php?c=zzinclude&l=de').text()
    ok('visitor page shows the saved text', 'Z&uuml;rich caf&eacute; &euro; &ldquo;x&rdquo; &#128512;' in public or 'Zürich café € “x” 😀' in public, public[-400:])

    # --- versions and restore
    page.click('text=Versionen'); page.wait_for_selector('.vlist li.on')
    ok('versions listed with diff', page.locator('.vlist li').count() >= 1)
    shot(page, '03-versions')
    page.keyboard.press('Escape')
    page.fill('#code', original); page.keyboard.press('Control+s')
    page.wait_for_function("!document.getElementById('savebtn') || document.getElementById('savebtn').disabled", timeout=10000)

    # --- conflict detection
    page.fill('#code', original + '\nmine')
    page.evaluate("""fetch('api.php?a=save',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},
        body:JSON.stringify({name:'zzinclude',lastmut:9999999999,fields:{content_1:'theirs'}})}).then(r=>r.json())""")
    cfg = page.evaluate("fetch('api.php?a=object&name=zzinclude',{credentials:'same-origin'}).then(r=>r.json())")
    page.keyboard.press('Control+s')
    try:
        page.wait_for_selector('.modal', timeout=4000)
        conflict = True
    except Exception:
        conflict = False
    # The default policy of an installation may be "none"; then the save simply wins.
    ok('stale save handled (conflict dialog or policy none)', conflict or page.is_disabled('#savebtn'))
    if conflict:
        shot(page, '04-conflict')
        page.click('.modal button.danger')
        page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
    page.fill('#code', original); page.keyboard.press('Control+s'); page.wait_for_timeout(800)

    # --- visual editor round trip on every page of the site
    names = page.evaluate("fetch('api.php?a=list',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.objects.filter(o=>o.typ==='p').map(o=>o.name))")
    same = diff = 0; lossy = []
    for n in names:
        o = page.evaluate("n=>fetch('api.php?a=object&name='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json())", n)
        for k, v in o['object']['fields'].items():
            if not k.startswith('content_') or not v.strip(): continue
            r = page.evaluate("s=>{var a=U5Visual.roundTrip(s);var b=U5Visual.roundTrip(a.back);return {same:a.same,stable:b.same}}", v)
            if r['same']: same += 1
            else: diff += 1
            if not r['stable']: lossy.append(n + ':' + k)
    ok('visual editor: second round trip is always stable', not lossy, lossy)
    print(f'     visual round trip: {same} sources byte-identical, {diff} normalised (user is asked first)')
    ok('visual editor: most sources round-trip byte-identically', same > diff)

    page.keyboard.press('Control+k'); page.keyboard.type('zumbeispielformate'); page.keyboard.press('Enter')
    page.wait_for_function("document.querySelector('.ed-bar h1').textContent.indexOf('zumbeispielformate')===0")
    page.click('.seg button:nth-child(2)')
    if page.locator('.modal').count(): page.click('.modal button.primary')
    page.wait_for_selector('#visual')
    ok('visual mode shows headings and protected chips', page.locator('#visual h1, #visual h2, #visual h3').count() > 0 and page.locator('#visual .u5chip').count() > 0)
    shot(page, '05-visual')
    page.click('.seg button:nth-child(1)')
    ok('switching back without typing leaves the page clean', page.is_disabled('#savebtn'))

    # --- typing in the visual editor writes u5 source and keeps protected blocks
    vn = 'zzvi' + str(int(time.time()) % 100000)
    post0 = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
    page.evaluate(post0, ['create', {'name': vn, 'typ': 'p'}])
    o = page.evaluate("n=>fetch('api.php?a=object&name='+n,{credentials:'same-origin'}).then(r=>r.json())", vn)
    vsrc = '[[[Titel]]]\nEins [b]fett[/] zwei\n[::::gotthard]\n[h:]<p>roh <?php echo 1; ?></p>[:h]\nEnde'
    page.evaluate(post0, ['save', {'name': vn, 'lastmut': o['object']['lastmut'], 'fields': {'content_1': vsrc}}])
    page.goto(BASE + '/u5/?edit=' + vn)
    page.wait_for_function("n=>document.querySelector('.ed-bar h1') && document.querySelector('.ed-bar h1').textContent.indexOf(n)===0", arg=vn)
    page.click('.seg button:nth-child(2)'); page.wait_for_selector('#visual')
    ok('visual: heading, bold and two protected blocks', page.locator('#visual h2').count() == 1 and page.locator('#visual b').count() == 1 and page.locator('#visual .u5chip').count() == 2)
    page.click('#visual'); page.keyboard.press('Control+End'); page.keyboard.type(' neu'); page.keyboard.press('Enter'); page.keyboard.type('Zeile [x]')
    page.click('.seg button:nth-child(1)'); page.wait_for_selector('#code')
    typed = page.input_value('#code')
    # A browser keeps a placeholder line break after text typed at the very end; the renderer trims it.
    ok('visual typing becomes source; brackets are escaped; blocks untouched', typed.rstrip('\n') == vsrc + ' neu\nZeile (¨x¨)', repr(typed))
    page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
    pub = ctx.request.get(BASE + '/index.php?c=' + vn + '&l=de').text()
    ok('saved visual edit renders: escaped brackets as text, PHP block executed', 'Zeile &#91;x&#93;' in pub and '<p>roh 1</p>' in pub and '<h2>Titel</h2>' in pub, pub[pub.find('<h2>Titel'):][:300])
    page.evaluate(post0, ['delete', {'name': vn}])
    page.goto(BASE + '/u5/?edit=zzinclude'); page.wait_for_selector('#code')

    # --- create, edit metadata, delete
    name = 'zzng' + str(int(time.time()) % 100000)
    r = page.evaluate("n=>fetch('api.php?a=create',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify({name:n,typ:'p'})}).then(r=>r.json())", name)
    ok('object created', r.get('ok'), r)
    r = page.evaluate("n=>fetch('api.php?a=create',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify({name:n,typ:'p'})}).then(r=>r.json())", name)
    ok('duplicate name refused', not r.get('ok'))
    r = page.evaluate("fetch('api.php?a=create',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:'zznotoken',typ:'p'})}).then(r=>r.status)")
    ok('write without session token refused (403)', r == 403, r)
    r = page.evaluate("n=>fetch('api.php?a=delete',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify({name:n})}).then(r=>r.json())", name)
    ok('object deleted', r.get('ok'), r)

    # --- NG extensions of :dat (sorting and filtering by submitted fields), via a temporary page
    post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
    dn = 'zzdn' + str(int(time.time()) % 100000)
    page.evaluate(post, ['create', {'name': dn, 'typ': 'p'}])
    src = ('[h:]<p id="asc">[name|ngfields|ALL||1|| ||~name ASC:dat]</p><p id="num">[name,age|ngfields|ALL||1||;|=|~age DESC LIMIT 2:dat]</p>'
           '<p id="eq">[name|ngfields|ALL|~age=19|1:dat]</p><p id="has">[name|ngfields|ALL|~name~=RN|1:dat]</p><p id="bad">[name|ngfields|ALL||1||||nosuchcolumn ASC:dat]</p><p id="after">still here</p>[:h]')
    o = page.evaluate("n=>fetch('api.php?a=object&name='+n,{credentials:'same-origin'}).then(r=>r.json())", dn)
    r = page.evaluate(post, ['save', {'name': dn, 'lastmut': o['object']['lastmut'], 'fields': {'content_1': src}}])
    ok('temporary DAT page saved', r.get('ok'), r)
    html_ = ctx.request.get(BASE + '/index.php?c=' + dn + '&l=de').text()
    import re as _re
    def part(i):
        m = _re.search('<p id="' + i + '">(.*?)</p>', html_, _re.S); return m.group(1) if m else None
    ok('DAT ~field sort uses language-aware order (adam, Ärni, Zoë)', part('asc') is not None and _re.sub(r'&[a-z]+;', '?', part('asc')).replace(' ', '').startswith('adam'), part('asc'))
    ok('DAT ~field numeric sort with LIMIT (42, 19)', part('num') is not None and '=42;' in part('num') and part('num').index('=42') < part('num').index('=19') and '=7' not in part('num'), part('num'))
    ok('DAT ~field equality filter', part('eq') == 'adam', part('eq'))
    ok('DAT ~field contains filter is case-insensitive', part('has') is not None and 'rni' in part('has') and 'adam' not in part('has'), part('has'))
    ok('a failing DAT command no longer breaks the rest of the page', part('after') == 'still here' and part('bad') is not None, part('bad'))
    page.evaluate(post, ['delete', {'name': dn}])

    # --- a visitor submits a form on a UTF-8 page; the classic handler must store what it always stored
    fn = 'zzfm' + str(int(time.time()) % 100000)
    page.evaluate(post, ['create', {'name': fn, 'typ': 'p'}])
    o = page.evaluate("n=>fetch('api.php?a=object&name='+n,{credentials:'same-origin'}).then(r=>r.json())", fn)
    form_src = ('[fo:]\n[fi:]\n[h:]\n<input type="hidden" name="thanks" value="thanks">\n<input type="hidden" name="in2my" value="off">'
                '<input type="hidden" name="em2cu" value="off"><input type="hidden" name="em2me" value="off">\n'
                '<input name="message_mandatory" id="msg"><textarea name="more" id="more"></textarea><button type="submit" id="send">Send</button>\n[:h]\n[:fi]\n[:fo]')
    r = page.evaluate(post, ['save', {'name': fn, 'lastmut': o['object']['lastmut'], 'fields': {'content_1': form_src}}])
    ok('form page saved', r.get('ok'), r)
    text_in = 'Zürich café € “quoted” ; semi <b>tag</b> & Ω 😀'
    def submit(base):
        pg = ctx.new_page()
        pg.goto(base + '/index.php?c=' + fn + '&l=de')
        pg.fill('#msg', text_in); pg.fill('#more', 'line 1\nline 2 ü')
        with pg.expect_navigation(timeout=15000):
            pg.click('#send')
        url = pg.url; pg.close(); return url
    landed = submit(BASE)
    ok('form submitted, visitor lands on the thanks page', 'c=thanks' in landed, landed)
    recs = page.evaluate("f=>fetch('api.php?a=records&form='+f,{credentials:'same-origin'}).then(r=>r.json())", fn)
    ok('record stored once', recs.get('total') == 1, recs.get('total'))
    got = recs['records'][0]['fields'] if recs.get('records') else {}
    ok('stored text reads back exactly as typed', got.get('message_mandatory') == text_in and got.get('more', '').replace('\r\n', '\n') == 'line 1\nline 2 ü', got)
    if CLASSIC:
        submit(CLASSIC)
        recs = page.evaluate("f=>fetch('api.php?a=records&form='+f+'&raw=1',{credentials:'same-origin'}).then(r=>r.json())", fn)
        raws = [r['raw'] for r in recs['records']]
        ok('NG page and classic page store byte-identical records', len(raws) == 2 and raws[0] == raws[1], raws)
    page.evaluate(post, ['delete', {'name': fn}])

    # --- upload in place: picture (converted and named by the classic handler), document with a forbidden extension, album
    import io as _io
    from PIL import Image as _Image
    def png(colour):
        b = _io.BytesIO(); _Image.new('RGB', (320, 200), colour).save(b, 'PNG'); return b.getvalue()
    stamp = str(int(time.time()) % 100000)
    im, dn, an = 'zzim' + stamp, 'zzdo' + stamp, 'zzal' + stamp
    for n, ty in ((im, 'i'), (dn, 'd'), (an, 'a')): page.evaluate(post, ['create', {'name': n, 'typ': ty}])
    lang1 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(b=>b.languages.filter(l=>l.active)[0].code)")
    page.goto(BASE + '/u5/?edit=' + im); page.wait_for_selector('#dropzone')
    page.set_input_files('#uploadfile', {'name': 'Foto Sommer.png', 'mimeType': 'image/png', 'buffer': png((200, 60, 20))})
    page.wait_for_function("[...document.querySelectorAll('.files li a')].some(a => a.textContent === '%s_%s.jpg')" % (im, lang1), timeout=20000)
    got = ctx.request.get(BASE + '/r/%s/%s_%s.jpg' % (im, im, lang1))
    ok('a PNG chosen in the editor is stored as the object\'s JPG of the main language and served to visitors', got.status == 200 and got.body()[:3] == b'\xff\xd8\xff', got.status)
    ok('the classic backend lists the same file', ('%s_%s.jpg' % (im, lang1)) in ctx.request.get(BASE + '/u5admin/files.php?name=%s&typ=i' % im).text())
    page.select_option('#uploadlang', index=1); lang2 = page.locator('#uploadlang').input_value()
    data = page.evaluate_handle("() => { const d = new DataTransfer(); d.items.add(new File([Uint8Array.from(atob('%s'), c => c.charCodeAt(0))], 'second.png', {type: 'image/png'})); return d; }" % __import__('base64').b64encode(png((20, 90, 200))).decode())
    page.dispatch_event('#dropzone', 'drop', {'dataTransfer': data})
    page.wait_for_function("[...document.querySelectorAll('.files li a')].some(a => a.textContent === '%s_%s.jpg')" % (im, lang2), timeout=20000)
    ok('a file dropped on the zone becomes the version of the chosen language', ctx.request.get(BASE + '/r/%s/%s_%s.jpg' % (im, im, lang2)).status == 200, lang2)
    shot(page, '05b-upload')
    # delete one of the two files in place; the classic handler removes it
    page.click('.files li:has(a:text-is("%s_%s.jpg")) .filedel' % (im, lang2)); page.click('.modal button.danger')
    page.wait_for_function("document.querySelectorAll('.files li a').length === 1", timeout=20000)
    ok('a file deleted in the editor is gone for visitors and in the classic backend, the other one stays',
       ctx.request.get(BASE + '/r/%s/%s_%s.jpg' % (im, im, lang2)).status == 404 and ctx.request.get(BASE + '/r/%s/%s_%s.jpg' % (im, im, lang1)).status == 200
       and ('%s_%s.jpg' % (im, lang2)) not in ctx.request.get(BASE + '/u5admin/files.php?name=%s&typ=i' % im).text())
    # where is it used: a page that shows the picture is found, with the classic backend's own search
    up = 'zzus' + stamp
    page.evaluate(post, ['create', {'name': up, 'typ': 'p'}])
    made = page.evaluate("n=>fetch('api.php?a=object&name='+n,{credentials:'same-origin'}).then(r=>r.json())", up)['object']
    page.evaluate(post, ['save', {'name': up, 'lastmut': made['lastmut'], 'fields': {'content_1': 'Picture: [' + im + ']', 'title_1': 'Uses the picture'}}])
    page.goto(BASE + '/u5/?edit=' + im); page.wait_for_selector('#dropzone')
    page.click('text=/^(More|Mehr)/'); page.click('text=/Where is it used|Wo wird es verwendet/')
    page.wait_for_selector('#whereused', timeout=15000)
    used = page.locator('#whereused li b').all_inner_texts()
    ok('where is it used: lists the page that shows the picture, as a link into this editor', used == [up] and page.locator('#whereused a').get_attribute('href').endswith('?edit=' + up), used)
    shot(page, '05c-whereused')
    page.keyboard.press('Escape'); page.evaluate(post, ['delete', {'name': up}])
    page.click('text=/^(More|Mehr)/'); page.click('text=/Where is it used|Wo wird es verwendet/'); page.wait_for_selector('#whereused', timeout=15000)
    ok('and says so when nothing refers to the object', page.locator('#whereused li').count() == 0 and page.locator('#whereused p').count() == 1)
    page.keyboard.press('Escape')
    page.goto(BASE + '/u5/?edit=' + dn); page.wait_for_selector('#dropzone')
    page.set_input_files('#uploadfile', {'name': 'tool.php', 'mimeType': 'application/octet-stream', 'buffer': b'<?php echo 1;'})
    page.wait_for_function("[...document.querySelectorAll('.files li a')].some(a => a.textContent.endsWith('.php.txt'))", timeout=20000)
    listed = page.locator('.files li a').all_inner_texts()
    ok('a file with an extension that is not allowed is defused by the classic rule (.txt added) and the editor says so',
       listed == ['%s_%s.php.txt' % (dn, lang1)] and ctx.request.get(BASE + '/r/%s/%s_%s.php' % (dn, dn, lang1)).status == 404 and 'whitelisted' in page.locator('.toast, #toast').first.inner_text(), listed)
    page.goto(BASE + '/u5/?edit=' + an); page.wait_for_selector('#dropzone')
    page.set_input_files('#uploadfile', [{'name': 'a.png', 'mimeType': 'image/png', 'buffer': png((10, 120, 60))}, {'name': 'b.png', 'mimeType': 'image/png', 'buffer': png((120, 10, 60))}])
    page.wait_for_function("document.querySelectorAll('.files li a').length === 2", timeout=20000)
    ok('several pictures chosen at once fill an album', page.locator('#uploadlang').count() == 0 and all(x.endswith('.jpg') for x in page.locator('.files li a').all_inner_texts()), page.locator('.files li a').all_inner_texts())
    page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on'); page.wait_for_timeout(1200)   # leave the album before it is deleted
    for n in (im, dn, an): page.evaluate(post, ['delete', {'name': n}])

    # --- code object: save exports the stylesheet and declares its encoding when needed
    css = page.evaluate("fetch('api.php?a=object&name=cssstyle',{credentials:'same-origin'}).then(r=>r.json())")['object']
    r = page.evaluate(post, ['save', {'name': 'cssstyle', 'lastmut': css['lastmut'], 'fields': {'content_1': css['fields']['content_1'] + '\n/* Prüfung » */\n'}}])
    ok('stylesheet saved', r.get('ok'), r)
    exported = ctx.request.get(BASE + '/r/cssstyle.css').body()
    ok('non-ASCII stylesheet is exported as UTF-8 with byte order mark', exported.startswith(b'\xef\xbb\xbf') and 'Prüfung »'.encode('utf-8') in exported, exported[:60])
    r2 = page.evaluate(post, ['save', {'name': 'cssstyle', 'lastmut': r.get('lastmut'), 'fields': {'content_1': css['fields']['content_1']}}])
    ok('stylesheet restored', r2.get('ok'), r2)
    plain = ctx.request.get(BASE + '/r/csstable.css').body()
    ok('ASCII stylesheet export stays untouched', not plain.startswith(b'\xef\xbb\xbf') and not plain.startswith(b'@charset'), plain[:40])

    # --- form data
    page.click('.views button:nth-child(2)'); page.wait_for_selector('table.records tbody tr', timeout=10000)
    ok('form data table with decoded fields', page.locator('table.records th').count() > 5)
    shot(page, '06-formdata')
    # --- site check: one pass over every object, each finding leads to its place
    page.click('.views button:nth-child(3)'); page.wait_for_selector('#cktable, #ckclean', timeout=15000)
    ok('site check reports its scope', 'objects' in page.inner_text('#ckscope') or 'Objekte' in page.inner_text('#ckscope'), page.inner_text('#ckscope'))
    ok('site check lists findings by kind', page.locator('#ckkinds .chip').count() >= 2 and page.locator('#cktable tr[data-kind]').count() >= 1)
    kind = page.locator('#ckkinds .chip[data-kind]').first.get_attribute('data-kind')
    page.locator('#ckkinds .chip[data-kind]').first.click(); page.wait_for_timeout(200)
    ok('a kind filters the findings', page.locator('#cktable tr[data-kind]').count() == page.locator(f'#cktable tr[data-kind="{kind}"]').count() >= 1)
    shot(page, '06b-sitecheck')
    target = page.locator('#cktable .ck-go').first.get_attribute('data-object')
    page.locator('#cktable .ck-go').first.click(); page.wait_for_selector('.ed-bar h1', timeout=10000); page.wait_for_timeout(400)
    ok('a finding opens its object in the editor', page.locator('.ed-bar h1').inner_text().split()[0] == target, [target, page.locator('.ed-bar h1').inner_text()])
    palette = page.locator('#palettefold')
    if palette.count():
        tall = page.locator('.toolbar').bounding_box()['height']; palette.click(); page.wait_for_timeout(200)
        ok('the syntax helpers fold to one line and keep the focus', page.locator('.toolbar').bounding_box()['height'] < 40 <= tall and page.evaluate("document.activeElement.id") == 'palettefold', tall)
        page.locator('#palettefold').click(); page.wait_for_timeout(200)
    rows = page.evaluate("[...document.querySelectorAll('.objects li')].slice(0, 5).map(e => Math.round(e.getBoundingClientRect().height))")
    ok('objects take one line each in the list', rows and max(rows) <= 26, rows)
    # --- system
    page.click('.views button:nth-child(4)'); page.wait_for_selector('.card', timeout=10000)
    page.wait_for_timeout(500)
    ok('system view', page.locator('.card').count() >= 2)
    shot(page, '07-system')
    # --- small screens: state and switch
    ok('system shows the responsive layout as on', 'cssresponsive' in page.locator('#layoutstate').inner_text())
    home = lambda: ctx.request.get(BASE + '/index.php').text()
    page.click('#layoutswitch'); page.wait_for_selector('#layoutstate', timeout=10000); page.wait_for_timeout(600)
    off = home()
    ok('switch: visitor pages are sent with the classic mobile script again', 'jsmobilespecific' in off and 'u5r' not in off and 'jsmobilespecific' in page.locator('#layoutstate').inner_text())
    page.click('#layoutswitch'); page.wait_for_selector('#layoutstate', timeout=10000); page.wait_for_timeout(600)
    on = home()
    ok('switch back: responsive again', 'class="u5r' in on and 'src="r/jsmobilespecific' not in on)
    vers = page.evaluate("fetch('api.php?a=versions&name=cssresponsive',{credentials:'same-origin'}).then(r=>r.json())")
    ok('each switch is an ordinary saved version of cssresponsive', len(vers.get('versions', [])) >= 3, len(vers.get('versions', [])))

    # --- does every page fit a phone? One page with a box of fixed width does not.
    wn = 'zzfi' + str(int(time.time()) % 100000)
    page.evaluate(post, ['create', {'name': wn, 'typ': 'p'}])
    made = page.evaluate("n=>fetch('api.php?a=object&name='+n,{credentials:'same-origin'}).then(r=>r.json())", wn)['object']
    page.evaluate(post, ['save', {'name': wn, 'lastmut': made['lastmut'], 'fields': {'content_1': '[h:]<div id="fixedbox" style="width:900px;background:#eee">A box of fixed width</div>[:h]', 'title_1': 'Fit'}}])
    page.goto(BASE + '/u5/'); page.click('.views button:nth-child(4)'); page.wait_for_selector('#fitcheck', timeout=10000)
    page.click('#fitcheck'); page.wait_for_selector('#fitresult', timeout=180000)
    listed = page.locator('#fitlist li b').all_inner_texts()
    ok('the check of all pages at phone width names the page with the fixed box', wn in listed and 'fixedbox' in page.locator('#fitlist').inner_text(), listed)
    ok('pages whose wide content scrolls in its own frame or wraps are not named', 'zzwide' not in listed and 'start' not in listed and 'formular' not in listed, listed)
    shot(page, '07b-fitcheck')
    page.click('#fitchecktablet'); page.wait_for_function("(document.getElementById('fitresult') || {textContent: ''}).textContent.indexOf('820') >= 0", timeout=180000)
    ok('the same check at tablet width', wn in page.locator('#fitlist li b').all_inner_texts() and '820px' in page.locator('#fitlist').inner_text(), page.locator('#fitresult').inner_text())
    rep = page.locator('#scriptreport').inner_text()
    ok('system reads the site\'s mobile script live: stock script, threshold 1000', 'jsmobilespecific' in rep and '1000' in rep and page.locator('#scriptreport details').count() == 0, rep)
    stock_js = page.evaluate("fetch('api.php?a=object&name=jsmobilespecific',{credentials:'same-origin'}).then(r=>r.json())")['object']
    r = page.evaluate(post, ['save', {'name': 'jsmobilespecific', 'lastmut': stock_js['lastmut'], 'fields': {'content_1': stock_js['fields']['content_1'].replace("style.height = '90px'", "style.height = '77px'") + "\nfunction openTeaser(id) { return id; }\n"}}])
    page.click('.views button:nth-child(1)'); page.click('.views button:nth-child(4)'); page.wait_for_selector('#scriptreport details.script-unknown', timeout=10000)
    rep = page.locator('#scriptreport').inner_text(); page.click('#scriptreport details.script-unknown summary')
    ok('a changed script: 39 translatable settings, the own function named as not translatable', '39' in rep and 'openTeaser' in page.locator('#scriptreport details.script-unknown').inner_text() and page.locator('#scriptreport details.script-dropped').count() == 1, rep)
    shot(page, '07c-script-report')
    # translate again: the changed script becomes the rules, switched off because it holds a function
    page.once('dialog', lambda d: d.accept()); page.click('#retranslate'); page.wait_for_timeout(1500); page.wait_for_selector('#layoutstate', timeout=10000)
    now = page.evaluate("fetch('api.php?a=object&name=cssresponsive',{credentials:'same-origin'}).then(r=>r.json())")['object']['fields']['content_1']
    ok('translate again: the rules follow the changed script and are switched off, as the script holds a function', 'height: 77px !important' in now and 'u5ng-responsive: off' in now and 'openTeaser' in now and 'jsmobilespecific' in page.locator('#layoutstate').inner_text(), now[:120])
    r = page.evaluate(post, ['save', {'name': 'jsmobilespecific', 'lastmut': r.get('lastmut'), 'fields': {'content_1': stock_js['fields']['content_1']}}])
    ok('mobile script restored', r.get('ok'), r)
    page.click('.views button:nth-child(1)'); page.click('.views button:nth-child(4)'); page.wait_for_selector('#retranslate', timeout=10000)
    page.once('dialog', lambda d: d.accept()); page.click('#retranslate'); page.wait_for_timeout(1500); page.wait_for_selector('#layoutstate', timeout=10000)
    now = page.evaluate("fetch('api.php?a=object&name=cssresponsive',{credentials:'same-origin'}).then(r=>r.json())")['object']['fields']['content_1']
    ok('translate again with the stock script: the stock design, switched on', 'u5ng-responsive: on' in now and '1346px' in now and 'class="u5r' in home(), now[:120])
    page.goto(BASE + '/u5/?edit=' + wn); page.wait_for_selector('#code'); page.click('.pv-modes button:nth-child(2)')
    page.wait_for_selector('#pvfit.warn', timeout=10000)
    ok('the editor says so while the page is edited (preview at phone width)', 'fixedbox' in page.locator('#pvfit').inner_text(), page.locator('#pvfit').inner_text())
    page.fill('#code', '[h:]<div id="fixedbox" style="max-width:900px;background:#eee">A box that follows the window</div>[:h]'); page.wait_for_selector('#pvfit.ok', timeout=10000)
    ok('and withdraws the hint as soon as the source is corrected', True)
    page.click('.pv-modes button:nth-child(3)'); page.wait_for_function("document.getElementById('pvfit').textContent.indexOf('820') >= 0", timeout=10000)
    ok('tablet preview: 820 pixels', '820' in page.locator('#pvfit').inner_text(), page.locator('#pvfit').inner_text())
    # the same page in three windows side by side
    page.click('#pvall'); page.wait_for_selector('#allwidths iframe#u5aw1280')
    phone, desk = page.frame(name='u5aw0'), page.frame(name='u5aw2')
    phone.wait_for_selector('#u5r-bar', state='visible', timeout=20000); desk.wait_for_selector('#content', timeout=20000)
    page.wait_for_function("['aw-fit390','aw-fit820'].every(id => document.getElementById(id).className.indexOf('ok') > 0)", timeout=15000)
    ok('all widths: phone, tablet and desktop side by side, each a real window of its width',
       phone.locator('#u5r-bar').is_visible() and not desk.locator('#u5r-bar').is_visible() and phone.evaluate('innerWidth') == 390 and desk.evaluate('innerWidth') == 1280 and 'box that follows' in desk.content(),
       [phone.locator('#u5r-bar').is_visible(), desk.locator('#u5r-bar').is_visible(), phone.evaluate('innerWidth'), desk.evaluate('innerWidth'), 'box that follows' in desk.content()])
    shot(page, '02c-all-widths')
    page.keyboard.press('Escape')
    ok('Escape closes the three-window view', page.locator('#allwidths').count() == 0)
    page.click('.pv-modes button:nth-child(1)'); page.evaluate(post, ['delete', {'name': wn}])

    # --- the NG notation: texts are written in it and stored compiled
    getp = "n=>fetch('api.php?a=object&name='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json())"
    rawp = "n=>fetch('api.php?a=object&raw=1&name='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json())"
    nn = 'zzng' + str(int(time.time()))[-5:]
    page.evaluate(post, ['create', {'name': nn, 'typ': 'p'}])
    classic_src = "[[[[Notation]]]]\nA [b]bold[/] word, [Home:start] and Zürich.\n[u:]\n---one---\n---two---\n[:u]\n[h:]\n<p id=\"ngraw\">raw</p>\n[:h]"
    o = page.evaluate(getp, nn); page.evaluate(post, ['save', {'name': nn, 'lastmut': o['object']['lastmut'], 'fields': {'content_1': classic_src}}])
    stored_before = page.evaluate(rawp, nn)['object']['fields']['content_1']
    html_before = ctx.request.get(BASE + '/index.php?c=' + nn + '&l=de').text()
    home_before = ctx.request.get(BASE + '/index.php?c=start&l=de').text()
    page.goto(BASE + '/u5/?view=system'); page.wait_for_selector('#notationswitch', timeout=15000)
    ok('system view tells the notation and offers the switch', page.locator('#notationstate .badge.home').count() == 0)
    page.click('#notationswitch'); page.wait_for_selector('#notationstate .badge.home', timeout=20000)
    shot(page, '09-notation')
    ng_src = '# Notation\nA **bold** word, [[start|Home]] and Zürich.\n- one\n- two\n:::html\n<p id="ngraw">raw</p>\n:::'
    page.goto(BASE + '/u5/?edit=' + nn); page.wait_for_selector('#code', timeout=15000)
    ok('the editor shows the text in the NG notation', page.input_value('#code') == ng_src, page.input_value('#code'))
    ok('the stored text is untouched by the switch', page.evaluate(rawp, nn)['object']['fields']['content_1'] == stored_before)
    ok('visitor pages are identical after the switch', ctx.request.get(BASE + '/index.php?c=' + nn + '&l=de').text() == html_before and ctx.request.get(BASE + '/index.php?c=start&l=de').text() == home_before)
    helpers = page.evaluate("[...document.querySelectorAll('.toolbar .tool')].map(b => b.title)")
    ok('the syntax helpers insert the NG forms', any(h.startswith('**') for h in helpers) and not any(h.startswith('[b]') for h in helpers), helpers[:12])
    typed = ng_src + '\nType `[b]` for ==marked== text and [[' + nn + ']].'
    page.fill('#code', typed); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
    stored = page.evaluate(rawp, nn)['object']['fields']['content_1'].replace('\r\n', '\n')
    ok('saving compiles to the classic form', stored == classic_src + '\nType [m](¨b¨)[/] for [h]marked[/] text and [' + nn + '].', stored)
    ok('and the text comes back as it was typed', page.evaluate(getp, nn)['object']['fields']['content_1'] == typed, page.evaluate(getp, nn)['object']['fields']['content_1'])
    live = ctx.request.get(BASE + '/index.php?c=' + nn + '&l=de').text()
    ok('the page shows the new text rendered', 'class="stabiloboss">marked<' in live and '&#91;b&#93;' in live and 'id="ngraw"' in live, live[live.find('ngraw'):][:300])
    fr = page.frame(name='u5preview'); page.fill('#code', typed + '\n**previewonly**'); page.wait_for_timeout(1800)
    ok('the preview renders the NG notation', page.frame(name='u5preview').locator('.bold', has_text='previewonly').count() == 1)
    page.fill('#code', typed); page.wait_for_timeout(300)
    # visual editor: works on the classic form, the text returns to the NG notation
    page.click('.seg button:nth-child(2)')
    try:
        page.wait_for_selector('#visual, .modal', timeout=10000)
        if page.locator('.modal').count(): page.locator('.modal button.primary').click(); page.wait_for_selector('#visual', timeout=10000)
        ok('the visual editor opens on a text in the NG notation', page.locator('#visual h1').count() == 1 and 'Notation' in page.locator('#visual h1').inner_text())
        page.click('.seg button:nth-child(1)'); page.wait_for_selector('#code', timeout=10000)
        back = page.input_value('#code')
        ok('and back in the source the text is in the NG notation again', back.startswith('# Notation\nA **bold** word') and '[b]' not in back.replace('`[b]`', '').replace(':mono[\\[b\\]]', ''), back)
    except Exception as e:
        ok('the visual editor opens on a text in the NG notation', False, str(e)[:200])
    # versions are read in the notation of the editor
    vs = page.evaluate("n=>fetch('api.php?a=versions&name='+n,{credentials:'same-origin'}).then(r=>r.json())", nn)['versions']
    first = vs[-1]
    v = page.evaluate("([n,l,o])=>fetch('api.php?a=version&name='+n+'&lastmut='+l+'&operator='+encodeURIComponent(o),{credentials:'same-origin'}).then(r=>r.json())", [nn, first['lastmut'], first['operator']])
    ok('a text version reads in the NG notation', v.get('ok') and (v['fields']['content_1'] in ('', ng_src) or v['fields']['content_1'].startswith('# Notation')), v)
    # preview and source point at each other
    page.goto(BASE + '/u5/?edit=start'); page.wait_for_selector('#code', timeout=15000); page.wait_for_timeout(2500)
    pv = page.frame(name='u5preview'); pv.wait_for_selector('#content h2', timeout=15000)
    h2 = pv.locator('#content h2').first; word = h2.inner_text().split()[0]
    box = h2.bounding_box(); h2.click(position={'x': 12, 'y': box['height'] / 2})
    sel = page.evaluate("(() => { const t = document.getElementById('code'); return t.value.slice(t.selectionStart, t.selectionEnd); })()")
    line = page.evaluate("(() => { const t = document.getElementById('code'), a = t.value.lastIndexOf('\\n', t.selectionStart - 1) + 1, b = t.value.indexOf('\\n', t.selectionStart); return t.value.slice(a, b < 0 ? t.value.length : b); })()")
    ok('a click on a word in the preview selects it in the source', sel == word and line.startswith('## '), [sel, word, line[:60]])
    if pv.locator('#content img[src*="r/"]').count():
        pv.locator('#content img[src*="r/"]').first.click(force=True)
        sel = page.evaluate("(() => { const t = document.getElementById('code'); return t.value.slice(t.selectionStart, t.selectionEnd); })()")
        ok('a click on a picture in the preview selects its reference', sel.startswith('![[') and sel.endswith(']]'), sel)
    page.wait_for_timeout(800)
    far = page.evaluate("(() => { const t = document.getElementById('code'); const at = t.value.lastIndexOf('## '); t.focus(); t.setSelectionRange(at + 4, at + 4); t.dispatchEvent(new MouseEvent('click', {bubbles: true})); return t.value.slice(at + 3, t.value.indexOf('\\n', at) < 0 ? t.value.length : t.value.indexOf('\\n', at)); })()")
    page.wait_for_timeout(700)
    mark = pv.evaluate("(() => { const m = document.getElementById('u5ng-here'); if (!m) return null; const r = m.getBoundingClientRect(); return [Math.round(r.top), innerHeight, Math.round(scrollY)]; })()")
    near = pv.evaluate("t => { const hs = [...document.querySelectorAll('#content h2')].filter(h => h.textContent.trim() === t.trim()); if (!hs.length) return null; const r = hs[hs.length - 1].getBoundingClientRect(); return Math.round(r.top); }", far)
    ok('the place of the cursor in the source is marked in the preview and scrolled into view', mark is not None and near is not None and 0 <= mark[0] <= mark[1] and abs(mark[0] - near) < 40, [mark, near, far])
    # a picture dropped on the source becomes an image object and a reference
    before_objs = page.evaluate("fetch('api.php?a=list',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.objects.map(o=>o.name))")
    page.evaluate("""(async () => { const b64 = 'iVBORw0KGgoAAAANSUhEUgAAAEAAAAAwCAIAAAAuKetIAAAAZElEQVR4nO3PUQkAIBTAwJfEnEY0liH8OITBAtxm7fN1wwUNaEEDWtCAFjSgBQ1oQQNa0IAWNKAFDWhBA1rQgBY0oAUNaEEDWtCAFjSgBQ1oQQNa0IAWNKAFDWhBA1rQgBY8dgFRfWjxpbubcwAAAABJRU5ErkJggg==';
        const bytes = Uint8Array.from(atob(b64), c => c.charCodeAt(0)); const file = new File([bytes], 'Team Photo 2027.png', {type: 'image/png'});
        const dt = new DataTransfer(); dt.items.add(file); const t = document.getElementById('code'); t.focus(); t.setSelectionRange(0, 0);
        t.dispatchEvent(new DragEvent('drop', {bubbles: true, cancelable: true, dataTransfer: dt})); })()""")
    try:
        page.wait_for_function("document.getElementById('code').value.indexOf('![[teamphoto2027]]') === 0", timeout=20000); dropped = True
    except Exception: dropped = False
    made = page.evaluate("n=>fetch('api.php?a=object&name='+n,{credentials:'same-origin'}).then(r=>r.json())", 'teamphoto2027')
    ok('a picture dropped on the source is stored as an image object with its file and referred to in the text', dropped and made.get('ok') and made['object']['typ'] == 'i' and len(made['object']['files']) >= 1,
       [dropped, made.get('object', {}).get('files'), page.input_value('#code')[:40]])
    page.wait_for_timeout(1500)
    ok('and shows in the preview at once', page.frame(name='u5preview').locator('#content img[src*=teamphoto2027]').count() >= 1)
    shot(page, '10-picture-dropped')
    page.evaluate("window.onbeforeunload = null"); page.evaluate(post, ['delete', {'name': 'teamphoto2027'}])
    page.evaluate("(() => { const t = document.getElementById('code'); t.value = t.value.replace('![[teamphoto2027]]', ''); t.dispatchEvent(new Event('input', {bubbles: true})); })()")
    # back to the classic notation
    page.evaluate("S => 0", 0)
    page.goto(BASE + '/u5/?view=system'); page.wait_for_selector('#notationswitch', timeout=15000); page.click('#notationswitch')
    page.wait_for_function("document.querySelector('#notationstate .badge') && !document.querySelector('#notationstate .badge.home')", timeout=20000)
    page.goto(BASE + '/u5/?edit=' + nn); page.wait_for_selector('#code', timeout=15000)
    ok('set back, the editor shows the classic notation', page.input_value('#code').startswith('[[[[Notation]]]]\nA [b]bold[/] word'), page.input_value('#code')[:80])
    ok('and the page is the same', ctx.request.get(BASE + '/index.php?c=' + nn + '&l=de').text() == live)
    page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on', timeout=15000); page.evaluate(post, ['delete', {'name': nn}])
    if notation0 == 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)

    # --- narrow screen
    page.set_viewport_size({'width': 420, 'height': 800}); page.click('.views button:nth-child(1)'); page.wait_for_timeout(1200)
    shot(page, '08-mobile')
    ok('no JavaScript errors', not errors, errors[:3])
    # The test deletes objects through the API while the editor still shows them: a preview that was
    # already on its way is then answered with "unknown object". The preview itself is checked above.
    ok('no missing backend files', not [m for m in missing if '/u5/' in m and not m.endswith('/u5/preview.php')], missing[:5])
    if missing: print('     404 inside the previewed site:', sorted(set(missing))[:5])
    browser.close()

failed = [n for n, c in checks if not c]
print(f'--- {len(checks) - len(failed)} passed, {len(failed)} failed ---')
sys.exit(1 if failed else 0)
