#!/usr/bin/env python3
"""The settings of the search: pages that ask for a login, and the kinds of object listed.

    python3 tests/ng-search-settings.py NG_URL DOCROOT

A page with a login of its own, an intranet page, a document and a picture are made in the NG
backend. A visitor
then searches with each of the three settings of config.php changed in turn
($doesfindpasswordprotectedcontent, $doesshowpreviewofsuchcontent,
$doeshideintranetcontenttopublic) and with the kinds of object the results list
($excludedobjecttypesinsearchresults), and a member of the intranet searches from an intranet page.
Needs Playwright (Chromium), a site with at least one intranet member whose login is stored
with the intranet pages, and the right to write DOCROOT/config.php, which is restored.
Only for a test site.
"""
import re, sys, time
from playwright.sync_api import sync_playwright

if len(sys.argv) < 3: sys.exit(__doc__)
BASE, ROOT = sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/')
CONFIG = ROOT + '/config.php'
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))

tag = str(int(time.time()))[-5:]
letters = ''.join(chr(97 + int(d)) for d in tag)
LOCKED, INTRA, DOC, PIC, OPEN = 'zztlocked' + tag, '!zztintra' + tag, 'zztdoc' + tag, 'zztpic' + tag, 'zztopen' + tag
LINK, VIDEO, ALBUM = 'zztlink' + tag, 'zztvideo' + tag, 'zztalbum' + tag
LINKWORD, LINKTEXT, VIDEOWORD, ALBUMWORD = 'Regenradar' + letters, 'Wetterdienst' + letters, 'Hauptversammlung' + letters, 'Betriebsausflug' + letters
ADDRESS = 'https://www.example.org/wetter' + tag
OPENWORD = 'Gartenfest' + letters
DOCWORD, PICWORD = 'Hausordnung' + letters, 'Dachterrasse' + letters
LOCKWORD, LOCKNEXT, LOCKTITLE = 'Tresorschluessel' + letters, 'Nebenkammer' + letters, 'Kundenportal' + letters
INTRAWORD, INTRANEXT = 'Hauszeitung' + letters, 'Kaffeekasse' + letters
filler = 'Dies ist der Anfang einer Seite mit einigen Worten vorweg.'
locked_text = f'# {LOCKTITLE}\n{filler}\n\nIn der {LOCKNEXT} liegt der {LOCKWORD}.'
intra_text = f'# Intern\n{filler}\n\nNeben der {INTRANEXT} liegt die {INTRAWORD}: grüner Reiher wartet.'
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
original = open(CONFIG, encoding='latin-1').read()

def settings(find, preview, hide, kinds=None):
    lines = "\n$doesfindpasswordprotectedcontent='%s';$doesshowpreviewofsuchcontent='%s';$doeshideintranetcontenttopublic='%s';\n" % (find, preview, hide)
    if kinds is not None: lines += "$excludedobjecttypesinsearchresults='%s';\n" % kinds
    body = original.rstrip()
    open(CONFIG, 'w', encoding='latin-1').write(body[:-2] + lines + '?>' if body.endswith('?>') else body + lines)
    time.sleep(3)       # a PHP that caches its scripts looks at a file again after two seconds

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB')
    page = ctx.new_page()
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    try:
        obj = "n=>fetch('api.php?a=object&name='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.object)"
        page.evaluate(post, ['create', {'name': LOCKED, 'typ': 'p'}])
        saved = page.evaluate(post, ['save', {'name': LOCKED, 'lastmut': page.evaluate(obj, LOCKED)['lastmut'], 'fields': {'content_1': locked_text}, 'logins': '?zztreader%s:Leseprobe7;' % tag}])
        page.evaluate(post, ['create', {'name': OPEN, 'typ': 'p'}])      # a page whose access was never touched
        page.evaluate(post, ['save', {'name': OPEN, 'lastmut': page.evaluate(obj, OPEN)['lastmut'], 'fields': {'content_1': f'# Offen\nDas {OPENWORD} ist für alle.'}}])
        page.evaluate(post, ['create', {'name': INTRA, 'typ': 'p'}])
        saved2 = page.evaluate(post, ['save', {'name': INTRA, 'lastmut': page.evaluate(obj, INTRA)['lastmut'], 'fields': {'content_1': intra_text}}])
        if not (saved.get('ok') and saved2.get('ok')): sys.exit('the pages could not be saved: %s %s' % (saved, saved2))
        def upload(name, kind, file, label, text):
            page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on', timeout=15000)
            page.locator('button', has_text='New').first.click(); page.wait_for_selector('.modal input[type=text]')
            page.fill('.modal input[type=text]', name); page.select_option('.modal select', kind); page.locator('.modal button', has_text='Create').click()
            page.wait_for_selector('#dropzone', timeout=15000); page.set_input_files('#uploadfile', file)
            page.wait_for_function("document.querySelectorAll('.files li a').length >= 1", timeout=20000)
            page.locator('.form label', has_text=label).locator('textarea, input').first.fill(text)
            page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
        upload(DOC, 'd', {'name': 'rules.pdf', 'mimeType': 'application/pdf', 'buffer': b'%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n'}, 'Description', 'Die ' + DOCWORD + ' regelt Waschküche und Velokeller.')
        import base64
        upload(PIC, 'i', {'name': 'roof.png', 'mimeType': 'image/png', 'buffer': base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==')}, 'Long caption', 'Die ' + PICWORD + ' im Sommer')
        # a link to elsewhere, a video and an album: what the search finds of them is their text field and their title
        for name, typ, fields in ((LINK, 'e', {'title_1': LINKTEXT, 'desc_1': ADDRESS, 'content_1': 'Der ' + LINKWORD + ' zeigt Schauer.'}),
                                  (VIDEO, 'y', {'title_1': 'Vortrag', 'desc_1': 'aaaaaaaaaaa', 'content_1': 'Aufzeichnung der ' + VIDEOWORD + '.'}),
                                  (ALBUM, 'a', {'title_1': 'Ausflug', 'desc_1': 'Bilder', 'content_1': '[ca:] Der ' + ALBUMWORD + ' am See [:ca]'})):
            page.evaluate(post, ['create', {'name': name, 'typ': typ}])
            made = page.evaluate(post, ['save', {'name': name, 'lastmut': page.evaluate(obj, name)['lastmut'], 'fields': fields}])
            if not made.get('ok'): sys.exit('the object %s could not be saved: %s' % (name, made))
        for name in (LOCKED, INTRA, DOC, PIC, OPEN, LINK, VIDEO, ALBUM):
            page.evaluate("n=>fetch('../indexer.php?n='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.status)", name)
        logins = page.evaluate(obj, INTRA).get('logins') or ''
        member = re.search(r'\?([^:;\s]+@[^:;\s]+):([^;\s]+);', logins)
        ok('an intranet page has the logins of the members from the moment it is made', member is not None, logins[:120])

        anon = browser.new_context(viewport={'width': 1200, 'height': 700}, locale='de-CH'); ap = anon.new_page()
        def search(who, q, start='start', kind='_search'):
            who.goto(BASE + '/index.php?c=' + start.replace('!', '%21') + '&l=de'); who.wait_for_selector('form[name=fsearch] input[name=q]', timeout=15000)
            who.fill('form[name=fsearch] input[name=q]', q); who.locator('form[name=fsearch] input[name=q]').press('Enter')
            who.wait_for_url('**c=' + kind + '&**', timeout=15000); who.wait_for_selector('#content', timeout=15000); who.wait_for_timeout(500)
            text = re.sub(r'\s+', ' ', who.locator('#content').inner_text())
            return {'locked': who.locator('#content a[href*="c=%s&"]' % LOCKED).count() > 0, 'intra': who.locator('#content a[href*="c=%s&"]' % INTRA).count() > 0,
                    'none': 'Keine Treffer' in text or 'No hits' in text, 'text': text[-400:], 'url': who.url}

        def who_has(who, name): return who.locator('#content a[href*="c=%s&"]' % name).count() > 0

        # ---- as supplied: found, the excerpt veiled; the intranet not found
        settings('yes', 'no', 'yes')
        r = search(ap, LOCKWORD)
        ok('as supplied, a page with a login of its own is found by a visitor', r['locked'] and not r['none'], r)
        ok('with its excerpt veiled: the words around the hit are not shown', LOCKNEXT not in r['text'] and '* * *' in r['text'], r)
        r = search(ap, LOCKNEXT.replace('kammer', 'kamer'))
        ok('a word behind the veil is not proposed for a misspelt word', LOCKNEXT not in r['text'], r)
        r = search(ap, LOCKTITLE.replace('portal', 'porttal'))
        ok('a word of its title, which the results show, is proposed', LOCKTITLE in r['text'] and r['locked'], r)
        r = search(ap, OPENWORD.replace('fest', 'fesst'))
        ok('a word of a public page is proposed, also of a page whose access was never set', OPENWORD in r['text'] and who_has(ap, OPEN), r)
        r = search(ap, INTRAWORD)
        ok('and a page of the intranet is not found', not r['intra'] and INTRAWORD not in r['text'], r)

        # ---- protected pages not found at all
        settings('no', 'no', 'yes')
        r = search(ap, LOCKWORD)
        ok('with $doesfindpasswordprotectedcontent="no" the page is not found', not r['locked'] and r['none'], r)
        r = search(ap, LOCKWORD.replace('schluessel', 'schluesel'))
        ok('and none of its words is proposed for a misspelt word', LOCKWORD not in r['text'], r)
        r = search(ap, OPENWORD)
        ok('a public page is found all the same, also one whose access was never set', who_has(ap, OPEN) and not r['none'], r)
        r = search(ap, OPENWORD.replace('fest', 'fesst'))
        ok('and its words are proposed', OPENWORD in r['text'] and who_has(ap, OPEN), r)

        # ---- excerpts of protected pages shown
        settings('yes', 'yes', 'yes')
        r = search(ap, LOCKWORD)
        ok('with $doesshowpreviewofsuchcontent="yes" the excerpt is shown', r['locked'] and LOCKNEXT in r['text'], r)
        r = search(ap, LOCKNEXT.replace('kammer', 'kamer'))
        ok('and its words are proposed for a misspelt word', LOCKNEXT in r['text'] and r['locked'], r)

        # ---- the intranet open to the search of visitors
        settings('yes', 'no', 'no')
        r = search(ap, INTRAWORD)
        ok('with $doeshideintranetcontenttopublic="no" a visitor finds the intranet page, its excerpt veiled', r['intra'] and INTRANEXT not in r['text'], r)
        ap.locator('#content a[href*="c=%s&"]' % INTRA).first.click(); ap.wait_for_selector('input[type=password]', timeout=15000)
        ok('and the page itself still asks for the login', INTRANEXT not in ap.content())

        # ---- which kinds of object are listed
        settings('yes', 'no', 'yes')
        r = search(ap, DOCWORD); link = ap.locator('#content a[href*="f.php?f=r/%s/"]' % DOC)
        ok('as supplied, a document is found by its description', link.count() == 1 and not r['none'], r)
        got = ap.request.get(BASE + '/' + link.first.get_attribute('href')) if link.count() else None
        ok('and the hit delivers the file', got is not None and got.status == 200 and got.body()[:4] == b'%PDF', got.status if got else None)
        r = search(ap, PICWORD)
        ok('a picture is not listed, as supplied', ap.locator('#content a[href*="c=%s&"]' % PIC).count() == 0 and r['none'], r)
        settings('yes', 'no', 'yes', 'favye')
        r = search(ap, PICWORD)
        ok('without "i" in $excludedobjecttypesinsearchresults the picture is found by its long caption', ap.locator('#content a[href*="c=%s&"]' % PIC).count() == 1, r)
        settings('yes', 'no', 'yes', 'ifavyed')
        r = search(ap, DOCWORD)
        ok('with "d" in it the document is not listed', ap.locator('#content a[href*="%s"]' % DOC).count() == 0 and r['none'], r)

        # ---- links to elsewhere, videos, albums
        settings('yes', 'no', 'yes')
        found = [who_has(ap, n) for q, n in ((LINKWORD, LINK), (VIDEOWORD, VIDEO), (ALBUMWORD, ALBUM)) if search(ap, q)]
        ok('as supplied, links to elsewhere, videos and albums are not listed', found == [False, False, False], found)
        settings('yes', 'no', 'yes', '')
        r = search(ap, LINKWORD)
        ok('with nothing excluded, a link to elsewhere is found by its description, marked "www"', who_has(ap, LINK) and re.search(r'www\s+' + LINKTEXT, r['text']), r)
        r = search(ap, LINKTEXT.replace('dienst', 'dinst'))
        ok('its link text is proposed for a misspelt word', LINKTEXT in r['text'] and who_has(ap, LINK), r)
        ap.locator('#content a[href*="c=%s&"]' % LINK).first.click(); ap.wait_for_selector('#content', timeout=15000); ap.wait_for_timeout(600)
        ok('and the hit leads to a page with the link, which goes to its address', ap.locator('#content a[href="%s"]' % ADDRESS).count() >= 1 and LINKTEXT in ap.locator('#content').inner_text(), ap.locator('#content').inner_html()[:300])
        r = search(ap, VIDEOWORD)
        ok('a video is found by its caption, marked "youtube"', who_has(ap, VIDEO) and re.search(r'youtube\s+Vortrag', r['text']), r)
        r = search(ap, ALBUMWORD)
        ok('an album is found by the caption of one of its pictures', who_has(ap, ALBUM) and not r['none'], r)

        # ---- a member, from a page of the intranet
        settings('yes', 'no', 'yes')
        mp = browser.new_context(viewport={'width': 1200, 'height': 700}, locale='de-CH').new_page()
        mp.goto(BASE + '/index.php?c=' + INTRA.replace('!', '%21') + '&l=de'); mp.wait_for_selector('input[type=password]', timeout=15000)
        mp.fill('input[name=u]', member.group(1)); mp.fill('input[type=password]', member.group(2)); mp.locator('input[type=password]').press('Enter')
        mp.wait_for_function("location.href.indexOf('_login') < 0", timeout=15000); mp.wait_for_selector('#content', timeout=15000)
        ok('a member signs in and reads the page', INTRAWORD in mp.locator('#content').inner_text(), mp.url)
        r = search(mp, INTRAWORD, INTRA, '_searchsi')
        ok('the search field of an intranet page searches site and intranet: the page is found, with its excerpt', r['intra'] and INTRANEXT in r['text'], r)
        r = search(mp, LOCKWORD, INTRA, '_searchsi')
        ok('and the page with a login of its own, with its excerpt', r['locked'] and LOCKNEXT in r['text'], r)
        r = search(mp, '"gruner Reiher wartet"', INTRA, '_searchsi')
        ok('words in quotation marks are a phrase there as well', r['intra'] and not r['none'] and '%22' in r['url'], r)
        mp.locator('#content a[href*="c=%s&"]' % INTRA).first.click(); mp.wait_for_selector('#content', timeout=15000); mp.wait_for_timeout(1500)
        marked = mp.locator('#content .hitshilite').all_inner_texts()
        ok('the page marks the phrase as a whole', 'grüner Reiher wartet' in marked, [marked[:5], mp.url[mp.url.find('q='):]])
        r = search(mp, '"Reiher gruner wartet"', INTRA, '_searchsi')
        ok('the same words in another order are searched as words', r['intra'] and '%22' not in r['url'], r)
        r = search(mp, INTRAWORD.replace('zeitung', 'zeittung'), INTRA, '_searchsi')
        ok('a misspelt word gets its proposal from the intranet, too', INTRAWORD in r['text'], r)
        r = search(mp, INTRAWORD)
        ok('from a public page the member searches as a visitor does: the intranet is not found', not r['intra'], r)
    finally:
        open(CONFIG, 'w', encoding='latin-1').write(original)
        for name in (LOCKED, INTRA, DOC, PIC, OPEN, LINK, VIDEO, ALBUM): page.evaluate(post, ['delete', {'name': name}])
        if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
        browser.close()

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
