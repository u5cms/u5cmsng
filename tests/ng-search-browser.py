#!/usr/bin/env python3
"""
The search of the site as a visitor uses it: found whatever the capitals and
accents, a proposal for a misspelt word, phrases, and the place of the hit
shown on the page it leads to.

    python3 tests/ng-search-browser.py NG_URL [SHOTS_DIR]

NG_URL is a scratch installation with the standard seed (German as first
language) and the backend account Temp (the test switches the texts to the
NG notation and back). The page it creates starts with "zzt" and is deleted at the end.
"""
import os, re, sys, time
from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip('/')
SHOTS = sys.argv[2] if len(sys.argv) > 2 else None
checks = []
def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))

tag = str(int(time.time()))[-5:]
letters = ''.join(chr(97 + int(d)) for d in tag)
PAGE, PROTECTED, SORTED = 'zztsearch' + tag, '!zztsecret' + tag, 'zztsorted' + tag
LISTWORD, FARWORD = 'Mohnschnecke' + letters, 'Łódźka' + letters
SECRET = 'Geheimrezept' + letters
WORD, HIDDEN = 'Velounterstand' + letters, 'Murmeltier' + letters
PLAIN, TABWORD, PASS, ENGLISH = 'Resume' + letters, 'Zinnoberkrug' + letters, 'Sankt-Quarz' + letters + '-Pass', 'Quillfeather' + letters
source = "# Reisebericht\n" + "\n\n".join("Absatz %d: Wir wanderten weiter durch das Tal und sahen viele Dinge." % i for i in range(1, 40)) \
    + f"\n\nGanz unten gab es Crème brûlée in Zürich beim {WORD}, dazu Kaffee.\n\n:::details Was wir sahen\nEin {HIDDEN} pfiff.\n:::\n\nDer Lebenslauf heisst {PLAIN}. Am {PASS} liegt Schnee.\n\n:::tab Erstens\nHier steht nichts Besonderes.\n:::\n:::tab Zweitens\nHier steht {TABWORD}.\n:::\n"
english = f"# Travel report\nOnly the English text has the word {ENGLISH}."
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB')
    page = ctx.new_page()
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    page.evaluate(post, ['create', {'name': PAGE, 'typ': 'p'}])
    page.goto(BASE + '/u5/?edit=' + PAGE); page.wait_for_selector('#code', timeout=15000)
    page.fill('#code', source)
    page.locator('button.lang', has_text='EN').first.click(); page.wait_for_timeout(500); page.fill('#code', english); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)

    page.evaluate(post, ['create', {'name': PROTECTED, 'typ': 'p'}])
    page.goto(BASE + '/u5/?edit=' + PROTECTED.replace('!', '%21')); page.wait_for_selector('#code', timeout=15000)
    page.fill('#code', f'# Intern\nDas {SECRET} steht nur hier.'); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)

    # a page with a record command in a form only NG's renderer knows: sorted by an answer
    page.evaluate(post, ['create', {'name': SORTED, 'typ': 'p'}])
    page.goto(BASE + '/u5/?edit=' + SORTED); page.wait_for_selector('#code', timeout=15000)
    page.fill('#code', f'# Liste\nDas Wort {LISTWORD} steht hier, und {FARWORD}.\n{{{{dat fields="name*" form="{PAGE}" id="ALL" sort="~name* ASC" list=""}}}}')
    with page.expect_response(lambda r: 'indexer.php?n=' + SORTED in r.url, timeout=20000) as indexed:
        page.keyboard.press('Control+s')
    page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
    ok('saving a page tells the index, and the index takes the page as NG shows it', indexed.value.status == 200, indexed.value.status)

    anon = browser.new_context(viewport={'width': 1200, 'height': 700}, locale='de-CH'); ap = anon.new_page(); errors = []
    ap.on('pageerror', lambda e: errors.append(str(e)))
    def search(q, lang='de'):       # through the search field of the site, as a visitor types it
        ap.goto(BASE + '/index.php?c=start&l=' + lang); ap.wait_for_selector('#content', timeout=15000)
        ap.fill('form[name=fsearch] input[name=q]', q); ap.locator('form[name=fsearch] input[name=q]').press('Enter')
        ap.wait_for_url('**c=_search**', timeout=15000); ap.wait_for_selector('#content', timeout=15000)
        text = re.sub(r'\s+', ' ', ap.locator('#content').inner_text())
        return {'hit': ap.locator('#content a[href*="c=%s"]' % PAGE).count() > 0, 'none': 'Keine Treffer' in text or 'No hits' in text, 'proposal': 'Vorschlag' in text or 'Suggestion' in text, 'text': text[-320:], 'url': ap.url}

    r = search(WORD)
    ok('a word of a page saved a moment ago is found, with the sentence it stands in', r['hit'] and not r['none'] and 'beim ' + WORD in r['text'], r)
    r = search(WORD.lower())
    ok('capitals and small letters count as the same', r['hit'] and not r['none'], r)
    r = search('creme brulee ' + WORD)
    ok('typed without accents, words with accents are found', r['hit'] and not r['none'], r)
    r = search('zurich ' + WORD)
    ok('typed without the umlaut, the word with the umlaut is found', r['hit'] and not r['none'], r)
    r = search(WORD + ' Giraffe' + letters)
    ok('of two words both must be on the page for a full hit', r['none'] or 'teilweise' in r['text'] or not r['hit'], r)
    r = search('"Crème brûlée in Zürich"')
    ok('words in quotation marks are a phrase: found where they stand in this order', r['hit'] and not r['none'] and '%22' in r['url'], r)
    ap.locator('#content a[href*="c=%s"]' % PAGE).first.click(); ap.wait_for_selector('#content', timeout=15000); ap.wait_for_timeout(1800)
    marked = ap.locator('span.hitshilite').all_inner_texts()
    ok('the page marks the phrase as a whole', 'Crème brûlée in Zürich' in marked, [marked[:5], ap.url[ap.url.find('q='):], ap.input_value('#search_Input')])
    r = search('"Zürich in brûlée Crème"')
    ok('the same words in another order are no phrase of the page: the search then looks for the words', r['hit'] and '%22' not in r['url'] and 'q=' in r['url'], r)
    r = search('"brûlée beim"')
    ok('nor are words that do not follow each other', '%22' not in r['url'], r)
    wrong = WORD.replace('unterstand', 'unterstant')
    r = search(wrong)
    ok('a misspelt word: no hit, and the proposal of the word that was meant, with its page', r['none'] and r['proposal'] and r['hit'] and WORD in r['text'], r)
    if SHOTS: os.makedirs(SHOTS, exist_ok=True); ap.screenshot(path=os.path.join(SHOTS, 'search-proposal.png'))

    # ---- from the hit to the place on the page
    search(WORD); ap.locator('#content a[href*="c=%s"]' % PAGE).first.click(); ap.wait_for_selector('#content', timeout=15000); ap.wait_for_timeout(1800)
    mark = ap.locator('span.hitshilite', has_text=WORD)
    ok('the page a hit leads to marks the word', mark.count() >= 1 and mark.first.evaluate("e => getComputedStyle(e).backgroundColor") != 'rgba(0, 0, 0, 0)', ap.url)
    box = mark.first.bounding_box() if mark.count() else None
    ok('and has moved to it: the marked word is in view though it stands at the end of a long page', ap.evaluate('scrollY') > 300 and box is not None and 0 <= box['y'] <= 700, [ap.evaluate('scrollY'), box])
    if SHOTS: ap.screenshot(path=os.path.join(SHOTS, 'search-place.png'))
    search('creme'); ap.locator('#content a[href*="c=%s"]' % PAGE).first.click(); ap.wait_for_selector('#content', timeout=15000); ap.wait_for_timeout(1800)
    marked = ap.locator('span.hitshilite').all_inner_texts()
    ok('searched without the accent, the word with the accent is marked on the page', any('Crème' in m for m in marked), marked[:5])
    search(HIDDEN); ap.locator('#content a[href*="c=%s"]' % PAGE).first.click(); ap.wait_for_selector('#content', timeout=15000); ap.wait_for_timeout(1800)
    inside = ap.locator('span.hitshilite', has_text=HIDDEN)
    ok('a hit inside an item that opens under its title: the item is open and the word in view', inside.count() >= 1 and inside.first.is_visible(), [inside.count(), ap.url])

    ap.goto(BASE + '/index.php?c=start&l=de'); ap.fill('form[name=fsearch] input[name=q]', LISTWORD); ap.locator('form[name=fsearch] input[name=q]').press('Enter')
    ap.wait_for_url('**c=_search**', timeout=15000); ap.wait_for_selector('#content', timeout=15000); ap.wait_for_timeout(600)
    ok('a page whose records are sorted by an answer is found like any other', ap.locator('#content a[href*="c=%s"]' % SORTED).count() > 0 and 'Keine Treffer' not in ap.locator('#content').inner_text(), ap.locator('#content').inner_text()[-200:])
    ap.goto(BASE + '/index.php?c=' + SORTED + '&l=de'); ap.wait_for_selector('#content', timeout=15000)
    ok('and has its title from its text', ap.title().startswith('Liste Das Wort'), ap.title())
    ap.goto(BASE + '/index.php?c=start&l=de'); ap.fill('form[name=fsearch] input[name=q]', FARWORD); ap.locator('form[name=fsearch] input[name=q]').press('Enter')
    ap.wait_for_url('**c=_search**', timeout=15000); ap.wait_for_selector('#content', timeout=15000); ap.wait_for_timeout(600)
    ok('a word in letters beyond the Western European ones is found as it is written', ap.locator('#content a[href*="c=%s"]' % SORTED).count() > 0 and FARWORD in ap.locator('#content').inner_text(), ap.locator('#content').inner_text()[-200:])

    # ---- accents typed, hyphens, a tab, another language
    accented = PLAIN.replace('Resume', 'Résumé')
    r = search(accented)
    ok('typed with accents, the word without them is found', r['hit'] and not r['none'], r)
    ap.locator('#content a[href*="c=%s"]' % PAGE).first.click(); ap.wait_for_selector('#content', timeout=15000); ap.wait_for_timeout(1800)
    ok('and marked on the page', PLAIN in ap.locator('span.hitshilite').all_inner_texts(), ap.locator('span.hitshilite').all_inner_texts()[:4])
    r = search(PASS)
    ok('a word with hyphens is searched as one: found, with quotation marks set around it', r['hit'] and not r['none'] and '%22' in r['url'], r)
    ap.locator('#content a[href*="c=%s"]' % PAGE).first.click(); ap.wait_for_selector('#content', timeout=15000); ap.wait_for_timeout(1800)
    ok('and marked as one on the page', PASS in ap.locator('span.hitshilite').all_inner_texts(), ap.locator('span.hitshilite').all_inner_texts()[:4])
    search(TABWORD); ap.locator('#content a[href*="c=%s"]' % PAGE).first.click(); ap.wait_for_selector('#content', timeout=15000); ap.wait_for_timeout(1800)
    behind = ap.locator('span.hitshilite', has_text=TABWORD)
    ok('a hit behind a tab that is not the first: the tab is open and the word in view', behind.count() >= 1 and behind.first.is_visible(), behind.count())
    en = search(ENGLISH, 'en'); de = search(ENGLISH, 'de'); other = search(TABWORD, 'en')
    ok('each language is searched in its own text: the English word is found in English only, the German word not in English',
       en['hit'] and not en['none'] and (de['none'] or not de['hit']) and (other['none'] or not other['hit']), [en, de, other])

    # ---- what the search must not find
    page.goto(BASE + '/u5/?edit=' + PAGE); page.wait_for_selector('.ed-bar h1', timeout=15000)
    page.locator('button.sec', has_text='Access').first.click(); page.wait_for_timeout(300); page.select_option('.form select', '1')
    page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
    r = search(WORD)
    ok('a page taken offline is no longer found', not r['hit'], r)

    ap.goto(BASE + '/index.php?c=start&l=de'); ap.fill('form[name=fsearch] input[name=q]', SECRET); ap.locator('form[name=fsearch] input[name=q]').press('Enter')
    ap.wait_for_url('**c=_search**', timeout=15000); ap.wait_for_selector('#content', timeout=15000); ap.wait_for_timeout(600)
    listed = ap.locator('#content a[href*="zztsecret"]').count()
    ok('a page that asks for a login is not found, and none of its text shows in the results', listed == 0 and 'steht nur hier' not in ap.locator('#content').inner_text(), [listed, ap.locator('#content').inner_text()[-200:]])
    wrong_secret = SECRET.replace('rezept', 'rezebt')
    ap.goto(BASE + '/index.php?c=start&l=de'); ap.fill('form[name=fsearch] input[name=q]', wrong_secret); ap.locator('form[name=fsearch] input[name=q]').press('Enter')
    ap.wait_for_url('**c=_search**', timeout=15000); ap.wait_for_selector('#content', timeout=15000); ap.wait_for_timeout(600)
    ok('nor is one of its words proposed for a misspelt word', SECRET not in ap.locator('#content').inner_text(), ap.locator('#content').inner_text()[-200:])

    anon.close()
    for name in (PAGE, PROTECTED, SORTED): page.evaluate(post, ['delete', {'name': name}])
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
    ok('no JavaScript errors on the visitor pages', not errors, errors[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print(f'--- {len(checks) - len(failed)} passed, {len(failed)} failed ---')
sys.exit(1 if failed else 0)
