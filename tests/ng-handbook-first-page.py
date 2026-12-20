#!/usr/bin/env python3
"""
The handbook lesson "Your first page" (docs/ng/first-page.md), carried out in a browser.

    python3 tests/ng-handbook-first-page.py NG_URL [SHOTS_DIR]

NG_URL is a scratch installation with the standard seed and the backend
account Temp (the test switches the texts to the NG notation and back).
A page is created, written and opened; another page links to it; it gets a
browser title, a picture with alternative text and a document; it is put into
the menu, made the homepage, taken offline and put back; an earlier version is
recovered. The objects it creates start with "zzt" and are deleted at the end;
the navigation and the homepage are put back as they were.
"""
import io, os, sys, time
from playwright.sync_api import sync_playwright
from PIL import Image

BASE = sys.argv[1].rstrip('/')
SHOTS = sys.argv[2] if len(sys.argv) > 2 else None
checks = []
def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))
def shot(page, name):
    if SHOTS: os.makedirs(SHOTS, exist_ok=True); page.screenshot(path=os.path.join(SHOTS, name + '.png'))
def png(colour):
    b = io.BytesIO(); Image.new('RGB', (640, 400), colour).save(b, 'PNG'); return b.getvalue()

tag = str(int(time.time()))[-5:]
NOTES, FROM, MAP, GUIDE = 'zztnotes' + tag, 'zztfrom' + tag, 'zztmap' + tag, 'zztguide' + tag
first = """# Workshop notes
Meet at the **library** on Saturday.

- Bring a pen
- Bring a map"""
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
obj = """n=>fetch('api.php?a=object&name='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json())"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB')
    page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    boot = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json())")
    notation0 = boot['notation']
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    lang = [l for l in boot['languages'] if l['active']][0]['code']
    anon = browser.new_context(locale='en-GB'); ap = anon.new_page()
    def visitor(name='', extra=''):
        ap.goto(BASE + '/index.php' + ('?c=' + name + '&l=' + lang if name else '?l=' + lang) + extra); ap.wait_for_selector('#content', timeout=15000)
        return ap.locator('#content')
    def save():
        page.keyboard.press('Control+s')
        # putting the site back cuts the routes to the pages of the test: NG asks first, and the test saves anyway
        page.wait_for_function("document.getElementById('savebtn').disabled || document.getElementById('routedialog')", timeout=10000)
        if page.locator('#routedialog').count():
            page.locator('#routedialog button', has_text='Save anyway').click()
            page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
    def open_obj(name):
        page.goto(BASE + '/u5/?edit=' + name); page.wait_for_selector('.ed-bar h1', timeout=15000)
    def create(name, kind):      # as the handbook says: New, a name, a kind, Create
        page.locator('button', has_text='New').first.click(); page.wait_for_selector('.modal input[type=text]')
        page.fill('.modal input[type=text]', name); page.select_option('.modal select', kind)
        page.locator('.modal button', has_text='Create').click()
        page.wait_for_function("n => document.querySelector('.ed-bar h1') && document.querySelector('.ed-bar h1').textContent.indexOf(n) === 0", arg=name, timeout=15000)
    def tab(label): page.locator('.ed-bar button.sec, button.sec', has_text=label).first.click(); page.wait_for_timeout(300)
    def more(label):
        page.locator('.menu > button').click(); page.locator('.menu-list button', has_text=label).click()

    home0 = [o['name'] for o in page.evaluate("fetch('api.php?a=list&type=p',{credentials:'same-origin'}).then(r=>r.json())")['objects'] if o.get('home')]
    nav0 = page.evaluate(obj, 'navigation')['object']['fields']

    # ---- 1. create, write, look, save, open
    create(NOTES, 'p')
    ok('create: New, a name and Create open the new page in the editor', page.locator('#code').count() == 1 and page.input_value('#code') == '')
    page.fill('#code', first); page.wait_for_timeout(1500)
    pv = page.frame(name='u5preview')
    ok('write: the live preview shows title, bold text and the list before anything is saved', pv.locator('#content h1').inner_text() == 'Workshop notes' and pv.locator('#content .bold, #content b, #content strong').first.inner_text() == 'library'
       and pv.locator('#content li').count() == 2, pv.locator('#content').inner_html()[:300])
    ok('write: until it is saved, visitors do not see the text', 'library' not in visitor(NOTES).inner_text())
    shot(page, 'first-1-editor')
    save()
    c = visitor(NOTES)
    ok('save: now visitors see the page', c.locator('h1').inner_text() == 'Workshop notes' and 'Meet at the library on Saturday.' in c.inner_text() and c.locator('li').count() == 2, c.inner_html()[:300])
    href = page.locator('.ed-bar a.btn', has_text='View page').get_attribute('href')
    ok('View page leads to the address visitors use', ('c=' + NOTES) in href, href)

    # ---- 2. a link from another page
    create(FROM, 'p'); page.fill('#code', f'# Workshops\n[[{NOTES}|Read the workshop notes]]'); save()
    c = visitor(FROM); c.locator('a', has_text='Read the workshop notes').click(); ap.wait_for_url('**' + NOTES + '**', timeout=15000)
    ok('link: [[name|text]] on another page leads to the page', ap.locator('#content h1').inner_text() == 'Workshop notes')

    # ---- 3. browser title and description
    open_obj(NOTES); tab('Metadata')
    page.locator('.form label', has_text='Browser title').locator('input').fill('Workshop notes for Saturday')
    page.locator('.form label', has_text='Description').locator('textarea, input').first.fill('Where and when the workshop meets.')
    save(); visitor(NOTES)
    ok('metadata: the browser title and the description are those typed', ap.title().startswith('Workshop notes for Saturday') and 'Where and when the workshop meets.' in (ap.locator('meta[name=description]').get_attribute('content') or ''),
       [ap.title(), ap.locator('meta[name=description]').get_attribute('content')])

    # ---- 4. a picture and a document
    create(MAP, 'i'); page.wait_for_selector('#dropzone', timeout=15000)
    page.set_input_files('#uploadfile', {'name': 'Map of the town.png', 'mimeType': 'image/png', 'buffer': png((30, 110, 160))})
    page.wait_for_function("document.querySelectorAll('.files li a').length >= 1", timeout=20000)
    page.locator('.form label', has_text='Alt text').locator('input').fill('Map: the library is north of the station')
    page.locator('.form label', has_text='Short caption').locator('textarea, input').first.fill('How to find us')
    save()
    create(GUIDE, 'd'); page.wait_for_selector('#dropzone', timeout=15000)
    page.set_input_files('#uploadfile', {'name': 'guide.pdf', 'mimeType': 'application/pdf', 'buffer': b'%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n'})
    page.wait_for_function("document.querySelectorAll('.files li a').length >= 1", timeout=20000)
    page.locator('.form label', has_text='Link text').locator('input').fill('Workshop guide'); save()
    open_obj(NOTES); page.fill('#code', first + f'\n\n![[{MAP}|centre large]]\n\n[[{GUIDE}|Download the workshop guide (PDF)]]'); save()
    c = visitor(NOTES); img = c.locator('img').first
    ok('picture: ![[name]] shows the uploaded picture with its alternative text and caption', img.get_attribute('alt') == 'Map: the library is north of the station' and img.evaluate('i => i.complete && i.naturalWidth > 0') and 'How to find us' in c.inner_text(),
       c.inner_html()[-600:])
    link = c.locator('a', has_text='Download the workshop guide (PDF)')
    got = anon.request.get(BASE + '/' + link.get_attribute('href').lstrip('/')) if link.count() else None
    ok('document: [[name|text]] is a link that delivers the uploaded file', got is not None and got.status == 200 and got.body()[:4] == b'%PDF', link.get_attribute('href') if link.count() else c.inner_html()[-400:])
    shot(ap, 'first-2-page')

    # ---- 5. the menu
    open_obj('navigation'); nav_before = page.input_value('#code')
    page.fill('#code', nav_before.rstrip('\n') + f'\n#[[{FROM}|Workshops]]\n##[[{NOTES}|Workshop notes]]\n'); save()
    visitor(FROM)
    menu = ap.locator('nav, #navigation, #nav').first.inner_text()
    ok('menu: a line in the navigation adds an entry, a line with ## an entry below it', 'Workshops' in menu and ap.locator('a', has_text='Workshop notes').count() >= 1, menu[:300])

    # ---- 6. the homepage
    open_obj(NOTES); more('Make this the homepage'); page.locator('.modal button', has_text='Make this the homepage').click()
    page.wait_for_function("document.querySelector('.objects li.on .badge.home') !== null", timeout=15000)
    ok('homepage: the page is marked as homepage in the list', True)
    ok('homepage: the address of the site without a page name shows it', visitor().locator('h1').inner_text() == 'Workshop notes', ap.locator('#content').inner_text()[:200])
    page.locator('.menu > button').click()
    ok('homepage: the page that is the homepage is not offered the choice again', page.locator('.menu-list button', has_text='Make this the homepage').count() == 0)
    page.keyboard.press('Escape'); page.mouse.click(5, 5)

    # ---- 7. visibility
    open_obj(FROM); tab('Access'); page.select_option('.form select', '1'); save()
    ap.goto(BASE + '/index.php?c=' + FROM + '&l=' + lang); ap.wait_for_selector('#content', timeout=15000)
    ok('status offline: visitors no longer get the page', 'Read the workshop notes' not in ap.locator('#content').inner_text(), ap.locator('#content').inner_text()[:200])
    r = page.evaluate(post, ['homepage', {'name': FROM}])
    ok('status offline: such a page cannot become the homepage', not r.get('ok') and 'public' in r.get('error', ''), r)
    tab('Access'); page.select_option('.form select', '0'); save()
    ok('status public: visitors get the page again', 'Read the workshop notes' in visitor(FROM).inner_text())

    # ---- 8. an earlier version
    open_obj(NOTES); page.fill('#code', '# Workshop notes\nCancelled.'); save()
    ok('versions: the page now says something else', 'Cancelled.' in visitor(NOTES).inner_text())
    page.locator('.ed-bar button', has_text='Versions').click(); page.wait_for_selector('.versions li, .version, .modal li, #versions li', timeout=15000)
    shot(page, 'first-3-versions')
    vers = page.evaluate("n=>fetch('api.php?a=versions&name='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json())", NOTES)
    ok('versions: every save is kept', len(vers.get('versions', [])) >= 4, len(vers.get('versions', [])))

    # ---- put the site back
    anon.close()
    if home0: page.evaluate(post, ['homepage', {'name': home0[0]}])
    page.goto(BASE + '/u5/?edit=navigation'); page.wait_for_selector('#code', timeout=15000); page.fill('#code', nav_before); save()
    for n in (NOTES, FROM, MAP, GUIDE): page.evaluate(post, ['delete', {'name': n}])
    home1 = [o['name'] for o in page.evaluate("fetch('api.php?a=list&type=p',{credentials:'same-origin'}).then(r=>r.json())")['objects'] if o.get('home')]
    ok('the homepage and the navigation are as before', home1 == home0 and page.evaluate(obj, 'navigation')['object']['fields'] == nav0, [home0, home1])
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
    ok('no JavaScript errors', not errors, errors[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print(f'--- {len(checks) - len(failed)} passed, {len(failed)} failed ---')
sys.exit(1 if failed else 0)
