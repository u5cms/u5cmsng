#!/usr/bin/env python3
"""Under the title of a page, the editor reads which links take their text from it.

    python3 tests/ng-link-words.py NG_URL [SHOTS_DIR]

A link without words of its own reads as the title of the page it leads to. A page is linked
from two other pages: bare, bare inside an HTML section, bare twice, bare in a second language,
with hand-written words, and by a button with words. Every statement the backend makes is compared with what a visitor without a session reads.

- No title is typed yet: the links read the first words of the page's text. The note under the
  title says so, and the line under the text says that its first words are the text of links.
  The first words are changed and saved: the visitor reads the new ones in the bare links.
- A title is typed: before saving, the note says which links will read it. Saved: they do, and
  the hand-written link happens to read the same.
- The title is changed in the form: before saving, the note says which links will read the new
  title, and that the hand-written one keeps its words. The visitor's pages are as before.
  After saving, the visitor reads the new title in the bare links and the old words in the
  hand-written link; the note says so again.
- The second language has a title of its own, made or typed, and its own link.
- A typed title is emptied: the note says the links will read the first words again; they do.

Works only with its own zzt… pages and removes them at the end. Needs Playwright (Chromium).
"""
import re, sys, time
from playwright.sync_api import sync_playwright

if len(sys.argv) < 2: sys.exit(__doc__)
BASE = sys.argv[1].rstrip('/')
SHOTS = sys.argv[2] if len(sys.argv) > 2 else None
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:900]))

tag = str(int(time.time()))[-5:]
CABIN, REF, SECOND = 'zztlwcabin' + tag, 'zztlwref' + tag, 'zztlwtwo' + tag
MAY, JUNE, OTHER = 'Cabin open in May', 'Cabin open in June', 'The cabin, in the second language'
SNOW, THAW, TWO = 'Snow lies until April on the path.', 'Thaw came early this year, they say.', 'Second language, its first words here.'
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB').new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e))); page.on('dialog', lambda d: d.accept())   # leaving unsaved input asks: yes
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    boot = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json())")
    notation0 = boot.get('notation'); langs = [l for l in boot['languages'] if l.get('active')]
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    two = len(langs) > 1
    label = lambda l: (l.get('name') or l.get('code')).upper()
    anon = browser.new_context(locale='en-GB')
    def links(name, lang):   # the links of a page as a visitor without a session gets them: [address, words]
        body = anon.request.get(BASE + '/index.php?c=' + name + '&l=' + lang['code']).text(); i = body.find('WSTART', body.find('<body'))
        return re.findall(r'<a href="index\.php\?c=([a-z0-9!]+)&amp;l=[a-z]+">(.*?)</a>', body[i:body.find('WEND', i)])
    def save():   # a save is followed by the indexer, which the backend calls; it makes the title of a language without a typed one
        with page.expect_response(lambda r: 'indexer.php' in r.url, timeout=20000): page.keyboard.press('Control+s')
        page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000); page.wait_for_timeout(300)
    def open_obj(name): page.goto(BASE + '/u5/?edit=' + name); page.wait_for_selector('.ed-bar h1', timeout=15000)
    def tab(k): page.locator('.ed-tabs button.sec').nth(k).click()     # 0 the text, 1 title and description
    def lang(k): page.locator('.ed-tabs button.lang').nth(k).click()
    def texts(name, per_lang):
        page.evaluate(post, ['create', {'name': name, 'typ': 'p'}]); open_obj(name); page.wait_for_selector('#code', timeout=15000)
        for k, text in enumerate(per_lang[:len(langs)]):
            lang(k); page.wait_for_selector('#code', timeout=15000); page.fill('#code', text)
        save()
    def title_form(name, k=0):
        with page.expect_response(lambda r: 'a=linkwords' in r.url, timeout=15000): open_obj(name)
        lang(k); tab(1); page.wait_for_selector('#linkwords', state='attached', timeout=10000); page.wait_for_timeout(300)
    def text_form(name, k=0):
        with page.expect_response(lambda r: 'a=linkwords' in r.url, timeout=15000): open_obj(name)
        lang(k); page.wait_for_selector('#code', timeout=15000); page.wait_for_timeout(300)
    under_text = lambda: page.locator('#statusline').text_content()
    made = lambda words, start: words.startswith(start[:14]) and words.endswith(' . . .')
    def ui(code): page.evaluate("c => c ? localStorage.setItem('u5ng.lang', c) : localStorage.removeItem('u5ng.lang')", code)
    note = lambda: dict(page.locator('#linkwords span').evaluate_all("l => l.map(x => [x.getAttribute('data-is'), x.textContent.trim()])"))
    title_input = lambda: page.locator('.form label input[type=text]').first
    try:
        texts(CABIN, [SNOW + ' The cabin opens later.\n', TWO + ' More follows.\n'])
        texts(REF, [f'WSTART\n\n[[{CABIN}]]\n\n[[{CABIN}|{MAY}]]\n\n[[{CABIN}|Book now|button]]\n\n:::html\n<p class="k">[{CABIN}]</p>\n:::\n\nWEND\n', f'WSTART\n\n[[{CABIN}]]\n\n[[{CABIN}|Hut]]\n\nWEND\n'])
        texts(SECOND, [f'WSTART\n\n[[{CABIN}]] and again [[{CABIN}]]\n\nWEND\n'])
        three = f'{REF} ×2, {SECOND} ×2'; own = f'2 links have words of their own and keep them: {REF} “{MAY}”, {REF} “Book now”.'
        def button(name, lang):   # the words of the button on a page, as a visitor without a session gets it
            return re.findall(r'<div class="buttonDiv"[^>]*c=' + CABIN + r'&amp;[^>]*>(.*?)</div>', anon.request.get(BASE + '/index.php?c=' + name + '&l=' + lang['code']).text())

        first = links(REF, langs[0])
        ok('no title is typed: a visitor reads the first words of the page in the bare link, and the hand-written words in the other',
           len(first) == 3 and first[0][0] == CABIN and made(first[0][1], SNOW) and first[1] == (CABIN, MAY) and first[2] == first[0] and button(REF, langs[0]) == ['Book now'], [first, button(REF, langs[0])])
        title_form(CABIN); said = note()
        ok('under the title the editor reads that the links read the first words of the text and change with them, and which link has words of its own',
           said == {'made': f'No title is typed here, so 4 links read the first words of this page’s text and change with them: {three}.', 'own': own}, said)
        text_form(CABIN)
        ok('under the text the editor reads that its first words are the text of links', under_text().endswith(' · the first words are the text of 4 links (see Title)'), under_text())
        ui('de'); title_form(CABIN); said = note()
        ok('in German: no title is typed, the links read the first words', said.get('made') == f'Hier ist kein Titel eingegeben, darum zeigen 4 Links die ersten Worte des Textes dieser Seite und ändern sich mit ihnen: {three}.', said)
        tab(0); page.wait_for_selector('#code', timeout=15000); page.wait_for_timeout(300)
        ok('in German: the line under the text', under_text().endswith(' · die ersten Worte sind der Text von 4 Links (siehe Titel)'), under_text())
        ui(None); text_form(CABIN)
        page.fill('#code', THAW + ' The cabin opens sooner.\n'); save()
        thawed = links(REF, langs[0]) + links(SECOND, langs[0])
        ok('the first words are changed and saved: the visitor reads the new ones in all four bare links, and the hand-written words as before',
           len(thawed) == 5 and all(made(thawed[k][1], THAW) for k in (0, 2, 3, 4)) and thawed[1] == (CABIN, MAY), thawed)

        title_form(CABIN); title_input().fill(MAY); page.wait_for_timeout(300); said = note()
        ok('a title is typed: before saving, the note says which links will read it', said == {'will': f'4 links will read “{MAY}”: {three}.', 'own': own}, said)
        save(); both = links(REF, langs[0])
        ok('saved: a visitor reads the title in the bare links, also in the one inside an HTML section, and the same words in the hand-written link', both == [(CABIN, MAY), (CABIN, MAY), (CABIN, MAY)], both)
        said = note()
        ok('the note now says which links take their text from the title: the page, and how often',
           said == {'shown': f'This title is the text of 4 links: {three}.', 'own': own}, said)
        text_form(CABIN)
        ok('with a typed title the line under the text says nothing about links', 'links' not in under_text(), under_text())

        title_form(CABIN); title_input().fill(''); page.wait_for_timeout(300); said = note()
        ok('the title is emptied in the form: the note says that the links will read the first words of the text', said == {'none': f'Without a typed title, 4 links will read the first words of this page’s text: {three}.', 'own': own}, said)
        title_input().fill(JUNE); page.wait_for_timeout(300); said = note()
        ok('the title is changed in the form: before saving, the note says which links will read the new title, and that the hand-written one keeps its words',
           said == {'will': f'4 links will read “{JUNE}”: {three}.', 'own': own} and page.locator('#linkwords span[data-is=will].lw-will').count() == 1, said)
        if SHOTS: page.locator('.form').screenshot(path=SHOTS + '/link-words.png')
        ok('nothing is saved yet: the visitor reads what he read before', links(REF, langs[0]) == both and links(SECOND, langs[0]) == [(CABIN, MAY), (CABIN, MAY)], links(REF, langs[0]))
        save(); said = note(); after = links(REF, langs[0])
        ok('saved: the signed-out visitor reads the new title in the bare links and the old words in the hand-written link, as the note foretold', after == [(CABIN, JUNE), (CABIN, MAY), (CABIN, JUNE)], after)
        ok('the button keeps its words', button(REF, langs[0]) == ['Book now'], button(REF, langs[0]))
        ok('the two bare links of the other page read the new title too', links(SECOND, langs[0]) == [(CABIN, JUNE), (CABIN, JUNE)], links(SECOND, langs[0]))
        ok('after saving the note says again that the title is the text of these links', said == {'shown': f'This title is the text of 4 links: {three}.', 'own': own}, said)

        if two:
            hut = f'1 link has words of its own and keeps them: {REF} “Hut”.'
            there = links(REF, langs[1])
            ok('the second language has no typed title: its visitor reads the first words of the text of that language', len(there) == 2 and made(there[0][1], TWO) and there[1] == (CABIN, 'Hut'), there)
            title_form(CABIN, 1); said = note()
            ok('and the form of that language says so, for the links in a text of that language', said == {'made': f'No title is typed here, so 1 link reads the first words of this page’s text and changes with them: {REF}.', 'own': hut}, said)
            tab(0); page.wait_for_selector('#code', timeout=15000); page.wait_for_timeout(300)
            ok('and so does the line under the text of that language', under_text().endswith(' · the first words are the text of 1 link (see Title)'), under_text())
            tab(1); page.wait_for_selector('#linkwords', state='attached', timeout=10000); title_input().fill(OTHER); page.wait_for_timeout(300); said = note()
            ok('a title is typed there: the note says that the link in that language will read it', said == {'will': f'1 link will read “{OTHER}”: {REF}.', 'own': hut}, said)
            save(); said = note()
            ok('saved: the visitor of the second language reads that title, the visitor of the first the other one', links(REF, langs[1]) == [(CABIN, OTHER), (CABIN, 'Hut')] and links(REF, langs[0]) == [(CABIN, JUNE), (CABIN, MAY), (CABIN, JUNE)], [links(REF, langs[1]), links(REF, langs[0])])
            ok('and the note says that the title is the text of that link', said == {'shown': f'This title is the text of 1 link: {REF}.', 'own': hut}, said)
            ui('de'); title_form(CABIN, 1); said = note()
            ok('in German: the title is the text of one link, and one link has its own words', said == {'shown': f'Dieser Titel ist der Text von 1 Link: {REF}.', 'own': f'1 Link hat eigene Worte und behält sie: {REF} “Hut”.'}, said)
            title_input().fill(MAY); page.wait_for_timeout(300); said = note()
            ok('in German: one link will read the title typed', said.get('will') == f'1 Link wird «{MAY}» lauten: {REF}.', said)
            title_input().fill(''); page.wait_for_timeout(300); said = note()
            ok('in German: without a typed title one link will read the first words', said.get('none') == f'Ohne eingegebenen Titel wird 1 Link die ersten Worte des Textes dieser Seite zeigen: {REF}.', said)
            ui(None); title_form(CABIN, 1); title_input().fill(''); page.wait_for_timeout(300); said = note()
            ok('the typed title is emptied in the form: the note says that the link will read the first words of the text', said == {'none': f'Without a typed title, 1 link will read the first words of this page’s text: {REF}.', 'own': hut}, said)
            save(); there = links(REF, langs[1])
            ok('saved: the visitor of the second language reads the first words again', len(there) == 2 and made(there[0][1], TWO) and there[1] == (CABIN, 'Hut'), there)
        # The same sentences in the German backend, each read where the editor reads it.
        ui('de'); title_form(CABIN); said = note()
        ok('in German: the title is the text of the links', said == {'shown': f'Dieser Titel ist der Text von 4 Links: {three}.', 'own': f'2 Links haben eigene Worte und behalten sie: {REF} “{MAY}”, {REF} “Book now”.'}, said)
        title_input().fill(MAY); page.wait_for_timeout(300); said = note()
        ok('in German: the links will read the title typed', said.get('will') == f'4 Links werden «{MAY}» lauten: {three}.', said)
        title_input().fill(''); page.wait_for_timeout(300); said = note()
        ok('in German: without a typed title the links will read the first words', said.get('none') == f'Ohne eingegebenen Titel werden 4 Links die ersten Worte des Textes dieser Seite zeigen: {three}.', said)
        if two:
            title_form(CABIN, 1); said = note()
            ok('in German: no title is typed, the link reads the first words', said.get('made') == f'Hier ist kein Titel eingegeben, darum zeigt 1 Link die ersten Worte des Textes dieser Seite und ändert sich mit ihnen: {REF}.', said)
            tab(0); page.wait_for_selector('#code', timeout=15000); page.wait_for_timeout(300)
            ok('in German: the line under the text, for one link', under_text().endswith(' · die ersten Worte sind der Text von 1 Link (siehe Titel)'), under_text())
        ui(None)
        denied = anon.request.get(BASE + '/u5/api.php?a=linkwords&name=' + CABIN)
        ok('without a session the list is not given', denied.status in (401, 403) or '"texts"' not in denied.text(), [denied.status, denied.text()[:120]])
        ok('no script error in the backend', not errors, errors)
    finally:
        try: ui(None)
        except Exception: pass
        for n in (CABIN, REF, SECOND):
            try: page.evaluate(post, ['delete', {'name': n}])
            except Exception: pass
        if notation0 != 'ng':
            try: page.evaluate(post, ['notation', {'to': notation0}])
            except Exception: pass
        browser.close()

passed = sum(1 for _, c in checks if c)
print(f'--- {passed} passed, {len(checks) - passed} failed ---')
sys.exit(0 if passed == len(checks) else 1)
