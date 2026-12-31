#!/usr/bin/env python3
"""Rehearse a rename: the dialog says what the rename will do before anything is changed.

    python3 tests/ng-rename-rehearse.py NG_URL [SHOTS_DIR]

A page `walks` with a form and two answers, and a page that links to it. In the rename
dialog, typing a new name shows the rehearsal: which pages will be rewritten, how many
records move, where bookmarks will lead. The test reads it for several names (a free name,
links left as they are, a taken name, a name that is an old address of another page, the
page's own former name, a members' page losing its "!"), checks that a rehearsal has changed
nothing, and then renames for real and compares what happened with what was said.

Links that were there first: a page links to `walks` and to `trails` before any page is called
`trails`. After `walks` is renamed to `trails`, the two links look alike. The rehearsal of the
next rename, back or onward, must show the link that was there before, as it was written, and
say so when its wording has been changed since or when the two cannot be told apart. The notes
are kept language by language, because an editor reads one language at a time; a link written
since that reads like the older one is named too; and the same holds for an image.

A rehearsal can also go stale by a number (a visitor answers the form while the dialog is
open) or by a warning (the new name becomes an old address of another page meanwhile).

A rehearsal can go stale: while the dialog is open, a second editor moves the only link from
one page to another and adds a form there that sends to the page, so that the number of
pages stays the same. Rename must then begin
nothing, name both pages, and leave the editor free to cancel.
Works only with its own zzt… pages, and removes them at the end. Needs Playwright (Chromium).
"""
import hashlib, re
import sys, time
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright

if len(sys.argv) < 2: sys.exit(__doc__)
BASE = sys.argv[1].rstrip('/'); SHOTS = sys.argv[2] if len(sys.argv) > 2 else None
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))

tag = str(int(time.time()))[-5:]
WALKS, TRAILS, PATHS, LINKS, OTHER, MEMBERS, MAPS, SOON, THERE, AWAY, NAMES, FIRST, LATER, BOTH, SAME, THIRD, MOVED, STALE, FREE, ELSE, LA, LB, L1, L2, L3, IA, IB, IP, WA, WT, WC, WP = 'zztrwalks' + tag, 'zztrtrails' + tag, 'zztrpaths' + tag, 'zztrlinks' + tag, 'zztrother' + tag, '!zztrclub' + tag, 'zztrmaps' + tag, 'zztrsoon' + tag, 'zztrthere' + tag, 'zztraway' + tag, 'zztrnames' + tag, 'zztrfirst' + tag, 'zztrlater' + tag, 'zztrboth' + tag, 'zztrsame' + tag, 'zztrthird' + tag, 'zztrmoved' + tag, 'zztrstale' + tag, 'zztrfree' + tag, 'zztrelse' + tag, 'zztrla' + tag, 'zztrlb' + tag, 'zztrl1' + tag, 'zztrl2' + tag, 'zztrl3' + tag, 'zztria' + tag, 'zztrib' + tag, 'zztrip' + tag, 'zztrwa' + tag, 'zztrwt' + tag, 'zztrwc' + tag, 'zztrwp' + tag
form_src = """# Walking tour
:::form
:::fields
thanks = thanks
mail: none
Your name*: text as person
Send: submit
:::
:::"""
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
get = "([a,q])=>fetch('api.php?a='+a+'&'+q,{credentials:'same-origin'}).then(r=>r.json())"

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB').new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    if page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)") != 'ng':
        page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    records = lambda form: len(page.evaluate(get, ['records', 'form=' + form]).get('records', []))
    obj = lambda name: page.evaluate(get, ['object', 'name=' + name.replace('!', '%21')])
    source = lambda name: (obj(name).get('object') or {}).get('fields', {}).get('content_1', '')

    def save_as(name, text, pg=None):
        pg = pg or page
        pg.evaluate(post, ['create', {'name': name, 'typ': 'p'}]); pg.goto(BASE + '/u5/?edit=' + name.replace('!', '%21')); pg.wait_for_selector('#code', timeout=15000)
        pg.fill('#code', text); pg.keyboard.press('Control+s'); pg.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
    def state():   # everything a rename of WALKS would touch
        plans = page.evaluate(get, ['renames', 'x=1']).get('plans', [])
        return (source(LINKS), source(MAPS), records(WALKS), bool(obj(WALKS).get('ok')), bool(obj(TRAILS).get('ok')), (obj(WALKS).get('object') or {}).get('oldNames'), [x for x in plans if x.get('old') == WALKS])
    def dialog_for(name, page=page):
        page.goto(BASE + '/u5/?edit=' + name.replace('!', '%21')); page.wait_for_selector('.ed-bar h1', timeout=15000)
        page.locator('.menu > button').click(); page.locator('.menu-list button', has_text='Rename').first.click(); page.wait_for_selector('.modal #newname', timeout=10000)
    def rehearse(to, links=None, page=page):
        """Type the new name; the lines of the rehearsal by what they are about."""
        if links is not None and page.is_checked('#renamelinks') != links: page.click('#renamelinks')
        page.fill('#newname', to)
        page.wait_for_function("([to, l]) => { var r = document.getElementById('rehearsal'); return r && !r.hidden && r.getAttribute('data-for') === to && !!r.querySelector(l ? '[data-is=pages],[data-is=refused]' : '[data-is=named],[data-is=refused]'); }",
                               arg=[to, page.is_checked('#renamelinks')], timeout=15000)
        return dict(page.locator('#rehearsal li').evaluate_all("l => l.map(x => [x.getAttribute('data-is'), x.textContent])"))
    def rename_now(new, page=page):
        page.locator('.modal button.primary').click()
        page.wait_for_function("n => !document.querySelector('.modal') && document.querySelector('.ed-bar h1') && document.querySelector('.ed-bar h1').textContent.indexOf(n) === 0", arg=new, timeout=30000)

    try:
        save_as(WALKS, form_src); save_as(LINKS, f'# Where to go\n\nJoin the [[{WALKS}|walking tour]].\n'); save_as(OTHER, '# Another page\n'); save_as(MEMBERS, '# For members\n'); save_as(MAPS, '# Maps\n'); save_as(SOON, f'# Coming soon\n\nThe [[{TRAILS}|trails]] will open in spring.\n')
        visitor = browser.new_context(locale='en-GB').request
        for person in ('Ada', 'Ben'):
            visitor.post(BASE + '/formsave.php?n=' + WALKS + '&l=en', data=urlencode({'thanks': 'thanks', 'in2my': 'off', 'em2cu': 'off', 'em2me': 'off', 'person_mandatory': person}),
                         headers={'Referer': BASE + '/index.php?c=' + WALKS + '&l=en', 'Content-Type': 'application/x-www-form-urlencoded'})
        before = (source(LINKS), records(WALKS))
        ok('the page has two records and one page that links to it', before[1] == 2 and WALKS in before[0], before)

        # ---- rehearse: a free name
        dialog_for(WALKS)
        ok('the rehearsal waits for a name: nothing is shown while the name is the old one', page.locator('#rehearsal').is_hidden())
        said = rehearse(TRAILS)
        ok('it says first that nothing is changed yet', 'Nothing is changed yet' in page.inner_text('#rehearsal p'), page.inner_text('#rehearsal'))
        ok('it names the page that links to it and will be rewritten', said.get('pages', '').startswith('1 page names it and will be rewritten: ' + LINKS), said)
        ok('it counts the records that move with the form, and says that an open form still saves', said.get('records', '').startswith('2 records') and 'form' in said, said)
        ok('it names the page that already names the new name: its link, which leads nowhere today, will lead to this page', SOON in said.get('adopted', '') and said['adopted'].startswith('1 page already names'), said)
        ok('it says where a bookmark of the old name will lead', WALKS in said.get('address', '') and TRAILS in said.get('address', '') and 'one step' in said['address'], said)
        said = rehearse(TRAILS, links=False)
        ok('with links left as they are, it says that the linking page keeps the old name and arrives by the old address', LINKS in said.get('named', '') and 'old address' in said['named'] and 'pages' not in said, said)
        said = rehearse(OTHER, links=True)
        ok('a name that is taken: it says that the rename would be refused, in the words of the rename', said.get('refused', '').endswith('The target resource already exists.') and len(said) == 1, said)
        page.locator('.modal button', has_text='Cancel').click()
        plans = page.evaluate(get, ['renames', 'x=1']).get('plans', [])
        ok('rehearsing changed nothing: the page, its records, the linking page, no old address, no rename begun',
           (source(LINKS), records(WALKS)) == before and not obj(TRAILS).get('ok') and not (obj(WALKS).get('object') or {}).get('oldNames') and not [x for x in plans if x.get('old') == WALKS], [plans, obj(WALKS).get('object', {}).get('oldNames')])

        # ---- a rehearsal gone stale: a second editor moves the only link to another page while the dialog is open
        dialog_for(WALKS); said = rehearse(TRAILS, links=True)
        second = page.context.new_page(); second.goto(BASE + '/u5/'); second.wait_for_selector('.objects li.on', timeout=15000)   # the second editor
        save_as(LINKS, '# Where to go\n\nNothing here any more.\n', second)
        save_as(MAPS, f'# Maps\n\nThe [[{WALKS}|walking tour]] starts here.\n\n:::html\n<form name="u5form" method="post" action="formsave.php?n={WALKS}&l=en">\n<input type="hidden" name="thanks" value="thanks">\n<input type="text" name="person_mandatory">\n<input type="submit" value="Join from the map">\n</form>\n:::\n', second); second.close()
        moved = state()
        page.locator('.modal button.primary').click(); page.wait_for_selector('#rehstale', timeout=30000)
        told = dict(page.locator('#rehearsal ul.stale li').evaluate_all("l => l.map(x => [x.getAttribute('data-is'), x.textContent])"))
        fresh = dict(page.locator('#rehearsal ul:not(.stale) li').evaluate_all("l => l.map(x => [x.getAttribute('data-is'), x.textContent])"))
        ok('the first rehearsal named one page; the site changed, and the count is still one', said.get('pages', '').startswith('1 page') and fresh.get('pages', '').startswith('1 page names it and will be rewritten: ' + MAPS), [said, fresh])
        ok('Rename begins nothing and says so: the site has changed since the editor looked', page.locator('.modal').count() == 1 and 'Nothing was renamed' in page.inner_text('#rehstale'), page.inner_text('#rehearsal'))
        ok('it names both pages: the one that names it now, and the one that no longer does', MAPS in told.get('stale-new', '') and LINKS in told.get('stale-gone', '') and 'stale-other' not in told, told)
        ok('nothing was written: both pages, the records, the names, no old address, no rename begun', state() == moved, [state(), moved])
        if SHOTS: page.locator('.modal').screenshot(path=SHOTS + '/rename-rehearsal-stale.png')
        page.locator('.modal button', has_text='Cancel').click()
        ok('the editor can cancel, and the site stays as the second editor left it', page.locator('.modal').count() == 0 and state() == moved, state())

        # ---- a warning is never passed over: Rename pressed before the rehearsal is shown
        dialog_for(MEMBERS); page.fill('#newname', 'zztrclub' + tag); page.locator('.modal button.primary').click()
        page.wait_for_selector('#rehearsal li[data-is=opened]', timeout=15000)
        ok('pressed before the rehearsal was there, a rename with a warning waits: the warning is shown and the editor is asked to read it', page.locator('.modal').count() == 1 and 'red' in page.inner_text('.modal .bad') and obj(MEMBERS).get('ok'), page.inner_text('.modal'))
        page.locator('.modal button', has_text='Cancel').click()

        # ---- rename for real, and compare with what was said
        dialog_for(WALKS); said = rehearse(TRAILS, links=True); rename_now(TRAILS)
        got = visitor.get(BASE + '/index.php?c=' + WALKS + '&l=en', max_redirects=0)
        ok('rehearsed again and renamed: what was said is what happened. The linking page is rewritten, also the address its own form sends to; the two records moved, the bookmark leads there in one step',
           MAPS in said.get('pages', '') and TRAILS in source(MAPS) and ('formsave.php?n=' + TRAILS) in source(MAPS) and WALKS not in source(MAPS) and records(TRAILS) == 2 and records(WALKS) == 0 and got.status == 301 and ('c=' + TRAILS) in got.headers.get('location', ''), [said, source(MAPS), records(TRAILS), got.status])

        # ---- names with a history
        dialog_for(TRAILS)
        said = rehearse(PATHS)
        ok('renamed again: it says that the old address will lead to the newest name directly', WALKS in said.get('old', '') and PATHS in said['old'] and 'directly' in said['old'], said)
        said = rehearse(WALKS)
        ok('back to its former name: it says that the name becomes the page again and stops being an old address', 'back' in said and WALKS in said['back'] and 'leads' not in said and 'refused' not in said, said)
        page.locator('.modal button', has_text='Cancel').click()
        dialog_for(OTHER)
        said = rehearse(WALKS)
        ok('another page taking a name that still leads elsewhere: it warns that the old address will end there', TRAILS in said.get('leads', '') and WALKS in said['leads'] and page.locator('#rehearsal li[data-is=leads].bad').count() == 1, said)
        page.locator('.modal button', has_text='Cancel').click()
        dialog_for(MEMBERS)
        said = rehearse('zztrclub' + tag)
        ok('a members\' page losing its "!": it warns that the page will be open to everyone', 'open to everyone' in said.get('opened', '') and page.locator('#rehearsal li[data-is=opened].bad').count() == 1, said)
        closed = visitor.get(BASE + '/index.php?c=' + MEMBERS.replace('!', '%21') + '&l=en').text()
        rename_now('zztrclub' + tag)
        opened = visitor.get(BASE + '/index.php?c=zztrclub' + tag + '&l=en').text()
        ok('and that is what happens: before, a visitor is sent to the sign-in; after, the page is shown', '_login' in closed and 'For members' not in closed and 'For members' in opened, [closed[:120], opened[:120]])

        # ---- there and back: every page reads as before
        save_as(THERE, '# There\n')
        save_as(NAMES, f'# Names it\n\nSee [[{THERE}|the page]] and [[{THERE}]], the address index.php?c={THERE}&l=en and the word {THERE} alone.\n\n:::html\n<a href="index.php?c={THERE}">typed</a>\n<form name="u5form" method="post" action="formsave.php?n={THERE}&l=en"></form>\n:::\n')
        before = source(NAMES)
        dialog_for(THERE); said = rehearse(AWAY); rename_now(AWAY); between = source(NAMES)
        dialog_for(AWAY); back = rehearse(THERE); rename_now(THERE)
        ok('renamed and renamed back, a page that names it in a link, alone, in a typed address and in the address of a form reads exactly as before',
           'adopted' not in said and between != before and AWAY in between and source(NAMES) == before and 'back' in back, [before, between, source(NAMES)])

        # ---- links that were there first
        save_as(FIRST, '# First\n')
        save_as(BOTH, f'# Both\n\nTake the [[{FIRST}|walk]] today. The [[{LATER}|new trail]] opens in spring.\n')
        save_as(SAME, f'# Same\n\n[[{FIRST}]] and [[{LATER}]]\n')
        dialog_for(FIRST); said = rehearse(LATER)
        ok('before the rename, the rehearsal names the two pages that already link to the new name', BOTH in said.get('adopted', '') and SAME in said.get('adopted', '') and 'then' not in said, said)
        rename_now(LATER)
        ok('after the rename the two links on each page look alike', source(BOTH).count('[[' + LATER + '|') == 2 and source(SAME).count('[[' + LATER + ']]') == 2, [source(BOTH), source(SAME)])
        dialog_for(LATER); rehearse(FIRST)
        then = page.locator('#rehearsal li[data-is=then]').all_inner_texts()
        both = next((x for x in then if '“' + BOTH + '”' in x), ''); same = next((x for x in then if '“' + SAME + '”' in x), '')
        ok('before the rename back, the rehearsal shows the link that was there first, as it was written, and that the page has two links now',
           len(then) == 2 and ('[[' + LATER + '|new trail]]') in both and 'now: 2' in both and 'still there in those words' in both and 'no longer there' not in both and page.locator('#rehearsal li[data-is=then].bad').count() == 2, then)
        langs_first = [l for l in page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.languages)") if l.get('active')][0]['slot']
        answer = page.evaluate(get, ['renamerehearse', 'name=' + LATER + '&to=' + FIRST])
        ok('the answer of the rehearsal still says that links are rewritten, and counts the twins: none on the first page, two on the second',
           answer.get('links') is True and sorted((i['noted'], i['then'], i['now']) for x in answer.get('adoptedThen', []) for i in x['items']) == [(1, 1, 1), (1, 2, 2)] and all(x['lang'] == langs_first and len(x['items']) == 1 for x in answer.get('adoptedThen', [])), answer)
        head = page.locator('#rehearsal li[data-is=thenhead]').all_inner_texts()
        ok('one heading for these lines names the page and the day of the rename', len(head) == 1 and '“' + LATER + '”' in head[0] and re.search(r'\(\d\d\.\d\d\.\d{4}\)', head[0]) is not None, head)
        ok('every word of the rehearsal is filled in: no placeholder is left in it', '{' not in page.inner_text('#rehearsal') and 'References to it there now: 2' in both, page.inner_text('#rehearsal'))
        ok('where the two links became identical, it shows the one written then and says that two came to read alike and that nothing tells them apart',
           ('[[' + LATER + ']]') in same and 'References to it there now: 2' in same and 'came to read exactly like that, now 2' in same and 'nothing in the text' in same and 'still there' not in same, same)
        page.locator('.modal button', has_text='Cancel').click()
        second = page.context.new_page(); second.goto(BASE + '/u5/'); second.wait_for_selector('.objects li.on', timeout=15000)   # an editor changes just one label
        save_as(BOTH, f'# Both\n\nTake the [[{LATER}|walk]] today. The [[{LATER}|trail, from April]] opens in spring.\n', second)
        save_as(SAME, f'# Same\n\n[[{LATER}]] and [[{LATER}|the trail]]\n', second); second.close()
        dialog_for(LATER); rehearse(FIRST)
        both = next((x for x in page.locator('#rehearsal li[data-is=then]').all_inner_texts() if '“' + BOTH + '”' in x), '')
        if SHOTS: page.locator('.modal').screenshot(path=SHOTS + '/rename-rehearsal-first.png')
        ok('after an editor changed just that label: it still shows the link as it was written then, and says that it is no longer on the page in those words',
           ('[[' + LATER + '|new trail]]') in both and 'no longer there' in both and 'now: 2' in both, both)
        same = next((x for x in page.locator('#rehearsal li[data-is=then]').all_inner_texts() if '“' + SAME + '”' in x), '')
        ok('two links became identical and an editor changed the label of just one: it says that two read alike at the rename and one does now, and does not claim that the one left is the older',
           ('[[' + LATER + ']]') in same and 'came to read exactly like that, now 1' in same and 'nothing in the text' in same and 'still there' not in same and 'no longer there' not in same, same)
        rename_now(FIRST)
        dialog_for(FIRST); said = rehearse(LATER)
        ok('renamed back, all four links name the old name again, and the note is spent: a new rehearsal has nothing to show from then',
           source(BOTH).count('[[' + FIRST + '|') == 2 and source(SAME).count('[[' + FIRST + ']]') == 1 and source(SAME).count('[[' + FIRST + '|the trail]]') == 1 and 'then' not in said and 'adopted' not in said, [source(BOTH), source(SAME), said])
        page.locator('.modal button', has_text='Cancel').click()

        # ---- the page that holds the earlier link is renamed in between; then the object is renamed onward, to a third name
        save_as(BOTH, f'# Both\n\nTake the [[{FIRST}|walk]] today. The [[{LATER}|new trail]] opens in spring.\n')
        dialog_for(FIRST); rehearse(LATER); rename_now(LATER)
        dialog_for(BOTH); rehearse(MOVED); rename_now(MOVED)
        dialog_for(LATER); rehearse(THIRD)
        then = page.locator('#rehearsal li[data-is=then]').all_inner_texts()
        moved = next((x for x in then if '“' + MOVED + '”' in x), '')
        ok('the page that held the earlier link was renamed in between: the rehearsal names it by its present name',
           ('[[' + LATER + '|new trail]]') in moved and 'now: 2' in moved and not any('“' + BOTH + '”' in x for x in then), then)
        rename_now(THIRD)
        ok('renamed onward to a third name, every link of the page names the third name', source(MOVED).count('[[' + THIRD + '|') == 2, source(MOVED))
        dialog_for(THIRD); said = rehearse(FIRST)
        ok('and the note is spent: the next rehearsal has nothing to show from then', 'then' not in said and '{' not in page.inner_text('#rehearsal'), said)
        page.locator('.modal button', has_text='Cancel').click()

        # ---- the object is deleted and its name used again: the note ended with the object
        save_as(BOTH, f'# Both again\n\nThe [[{LATER}|new trail]] opens in spring.\n')
        dialog_for(THIRD); rehearse(LATER); rename_now(LATER)
        dialog_for(LATER); said = rehearse(FIRST); page.locator('.modal button', has_text='Cancel').click()
        noted = 'then' in said
        page.evaluate(post, ['delete', {'name': LATER}])
        save_as(LATER, '# A new page of that name\n')
        dialog_for(LATER); said = rehearse(FIRST)
        ok('a page is deleted and a new one made under its name: the rehearsal of the new page says nothing about links from before a rename that it never had', noted and 'then' not in said, said)
        page.locator('.modal button', has_text='Cancel').click()
        # the same, deleted in the classic backend
        save_as(BOTH, f'# Both again\n\nThe [[{FIRST}|first walk]] comes back.\n')
        dialog_for(LATER); rehearse(FIRST); rename_now(FIRST)
        dialog_for(FIRST); said = rehearse(THIRD); page.locator('.modal button', has_text='Cancel').click()
        noted = 'then' in said
        key = hashlib.md5(FIRST.encode()).hexdigest()
        form = page.request.get(BASE + '/u5admin/deleteanitem.php?name=' + key).text()
        token = re.search(r'name="u5scrtytknfrfrms"[^>]*value="([0-9a-f]+)"', form)
        gone = page.request.post(BASE + '/u5admin/delete2.php?name=' + key, form={'name': FIRST, 'dfiles': 'no', 'u5scrtytknfrfrms': token.group(1) if token else ''})
        deleted = not obj(FIRST).get('ok')
        save_as(FIRST, '# A new page of that name\n')
        dialog_for(FIRST); said = rehearse(THIRD)
        ok('deleted in the classic backend and made anew: the same', noted and deleted and gone.ok and 'then' not in said, [noted, deleted, gone.status, said])
        page.locator('.modal button', has_text='Cancel').click()

        # ---- links that were there first, language by language; and a link written since that reads like the older one
        langs = [l for l in page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.languages)") if l.get('active')]
        label = lambda l: l.get('name') or l.get('code')
        def save_langs(name, texts):   # texts: one per language of the site, in its order
            page.evaluate(post, ['create', {'name': name, 'typ': 'p'}]); page.goto(BASE + '/u5/?edit=' + name); page.wait_for_selector('#code', timeout=15000)
            for l, text in zip(langs, texts):
                page.locator('.ed-tabs button.lang').nth(langs.index(l)).click(); page.wait_for_selector('#code', timeout=15000); page.fill('#code', text)
            page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
        fields = lambda name: (obj(name).get('object') or {}).get('fields', {})
        lines = lambda name: [x for x in page.locator('#rehearsal li[data-is=then]').all_inner_texts() if '“' + name + '”' in x]
        many = len(langs) > 1
        save_as(LA, '# The page that is renamed\n')
        save_as(L3, f'# One language\n\n[[{LA}|Summer walks]]\n\n[[{LB}|Winter walks]]\n')
        if many:
            save_langs(L1, [f'# Two languages\n\n[[{LA}]]\n', f'# Two languages\n\n[[{LB}]]\n'])
            save_langs(L2, [f'# Twice the same\n\n[[{LB}|Winter walks]]\n', f'# Twice the same\n\n[[{LB}|Winter walks]]\n'])
            a, b = 'content_' + str(langs[0]['slot']), 'content_' + str(langs[1]['slot'])
            ok('the test pages hold their two languages', LA in fields(L1).get(a, '') and LB in fields(L1).get(b, '') and LB in fields(L2).get(a, '') and LB in fields(L2).get(b, ''), [fields(L1), fields(L2)])
        dialog_for(LA); rehearse(LB); rename_now(LB)
        dialog_for(LB); rehearse(LA)
        if many:
            one, two = lines(L1), lines(L2)
            ok('a link in one language and an older link in another came to read alike: they are not twins, because no editor sees them side by side. One line, for the language of the older link, and it is still there',
               len(one) == 1 and ', ' + label(langs[1]) + ' text:' in one[0] and 'References to it there now: 1' in one[0] and 'still there in those words' in one[0] and 'came to read exactly' not in one[0], one)
            ok('the same older link in two languages: a line for each language', len(two) == 2 and ', ' + label(langs[0]) + ' text:' in two[0] + two[1] and ', ' + label(langs[1]) + ' text:' in two[0] + two[1] and all('still there in those words' in x for x in two), two)
        page.locator('.modal button', has_text='Cancel').click()
        if many:
            save_langs(L2, [f'# Twice the same\n\n[[{LB}|Winter walks]]\n', f'# Twice the same\n\n[[{LB}|Winter paths]]\n'])   # only the label in the second language changes
        save_as(L3, f'# One language\n\n[[{LB}|Autumn walks]]\n\n[[{LB}|Summer walks]]\n\n[[{LB}|Winter walks]]\n')                       # a third link, above the other two
        dialog_for(LB); rehearse(LA)
        if many:
            two = lines(L2); first = next((x for x in two if ', ' + label(langs[0]) + ' text:' in x), ''); second = next((x for x in two if ', ' + label(langs[1]) + ' text:' in x), '')
            ok('only the label in the second language was changed: the line of the first language says that the link is still there, the line of the second that it is no longer there',
               len(two) == 2 and 'still there in those words' in first and 'no longer there' not in first and 'no longer there' in second and 'still there' not in second, two)
        three = lines(L3)
        ok('a third link was written above the other two: three links now, and the older one is still there in those words',
           len(three) == 1 and 'References to it there now: 3' in three[0] and '|Winter walks]]' in three[0] and 'still there in those words' in three[0], three)
        page.locator('.modal button', has_text='Cancel').click()
        save_as(L3, f'# One language\n\n[[{LB}|Winter walks]]\n\n[[{LB}|Summer walks]]\n\n[[{LB}|Winter walks]]\n')                       # the new link is given the words of the older one
        dialog_for(LB); rehearse(LA)
        three = lines(L3)
        ok('the new link is given the words of the older one: it says that another link has come to read the same since (now: 2), and does not claim that the older one is still there',
           len(three) == 1 and 'another has come to read exactly like that since, now 2' in three[0] and 'nothing in the text' in three[0] and 'still there' not in three[0], three)
        if SHOTS: page.locator('.modal').screenshot(path=SHOTS + '/rename-rehearsal-first-languages.png')
        ok('every word of these lines is filled in', '{' not in page.inner_text('#rehearsal'), page.inner_text('#rehearsal'))
        page.locator('.modal button', has_text='Cancel').click()

        # ---- the same for an object that is not a page: an image, included and linked before it had the name
        page.evaluate(post, ['create', {'name': IA, 'typ': 'i'}])
        save_as(IP, f'# Pictures\n\n![[{IA}]]\n\n![[{IB}]]\n\n[[{IB}|the picture]]\n')
        dialog_for(IA); said = rehearse(IB); rename_now(IB)
        dialog_for(IB); rehearse(IA)
        pictures = lines(IP)
        ok('an image is renamed onto a name that a page already included and linked: the rehearsal of the next rename shows both older references, and that the inclusion has a twin',
           IP in said.get('adopted', '') and len(pictures) == 1 and ('![[' + IB + ']]') in pictures[0] and ('[[' + IB + '|the picture]]') in pictures[0]
           and 'came to read exactly like that, now 2' in pictures[0] and 'References to it there now: 3' in pictures[0], [said, pictures])
        page.locator('.modal button', has_text='Cancel').click()
        save_as(IP, f'# Pictures\n\n[[{IB}|the picture]]\n\n![[{IB}]]\n\n[[{IB}|the picture]]\n')   # one of the two plain pictures is written like the third reference: three references as before
        dialog_for(IB); rehearse(IA)
        pictures = lines(IP)
        ok('one of the two plain pictures is given the words of the third reference, and the total stays at three: one line says both, a plain picture short (2 at the rename, 1 now) and one more that reads like the third (now 2)',
           len(pictures) == 1 and re.search(r' !\[\[' + IB + r'\]\]: at that rename 2 came to read exactly like that, now 1;', pictures[0]) is not None
           and re.search(r' !\[\[' + IB + r'\|the picture\]\]: another has come to read exactly like that since, now 2;', pictures[0]) is not None and 'References to it there now: 3' in pictures[0], pictures)
        if SHOTS: page.locator('.modal').screenshot(path=SHOTS + '/rename-rehearsal-first-pictures.png')
        page.locator('.modal button', has_text='Cancel').click()

        # ---- onto a name and away again without rewriting: what the visitor gets, language by language
        def part(code):   # what a visitor gets between the two marks of the page
            body = visitor.get(BASE + '/index.php?c=' + WP + '&l=' + code).text(); i = body.find('WAYSTART', body.find('<body'))
            return ' '.join(body[i:body.find('WAYEND', i)].split())
        two = langs[:2]; texts = [f'WAYSTART {l["code"]}\n\n[[{WT}|the picture]]\n\n![[{WT}]]\n\nWAYEND\n' for l in two]
        save_langs(WP, texts)
        first = [part(l['code']) for l in two]
        ok('nothing has the name yet: in each language the visitor reads both references in brackets, with their words',
           all('[the picture:' + WT + ']' in x and '[' + WT + ']' in x and '<img' not in x for x in first), first)
        page.evaluate(post, ['create', {'name': WA, 'typ': 'i'}])
        dialog_for(WA); rehearse(WT); rename_now(WT)
        onto = [part(l['code']) for l in two]
        ok('an image is renamed onto the name: in each language both references now show the picture', all(x.count('r/' + WT + '/') >= 2 and '[' not in x.replace('WAYSTART', '') for x in onto), onto)
        dialog_for(WT); said = rehearse(WC, links=False)
        ok('renamed away with the names left as they are: the rehearsal says that the page stays as it is and that a picture is still shown, found by the old address',
           WP in said.get('named', '') and 'found by the old address' in said['named'] and 'a picture or an included page is still shown' in said['named'], said)
        rename_now(WC)
        away = [part(l['code']) for l in two]
        stored = [fields(WP).get('content_' + str(l['slot']), '').strip() for l in two]
        ok('after that rename the text of the page is, in each language, what was typed at first', stored == [t.strip() for t in texts], stored)
        ok('and the visitor still sees the picture twice in each language, from the folder of its new name', all(x.count('r/' + WC + '/') >= 2 and 'r/' + WT + '/' not in x and '[' + WT not in x for x in away), away)
        page.evaluate(post, ['redirectremove', {'old': WT}])
        back = [part(l['code']) for l in two]
        ok('the old address is stopped: in each language the visitor reads again exactly what stood there before the image had the name, the words of the reference included', back == first, [back, first])

        # ---- a rehearsal gone stale by a number: a visitor answers the form while the dialog is open
        answer = lambda person: visitor.post(BASE + '/formsave.php?n=' + STALE + '&l=en', data=urlencode({'thanks': 'thanks', 'in2my': 'off', 'em2cu': 'off', 'em2me': 'off', 'person_mandatory': person}),
                                             headers={'Referer': BASE + '/index.php?c=' + STALE + '&l=en', 'Content-Type': 'application/x-www-form-urlencoded'})
        stale_lines = lambda: dict(page.locator('#rehearsal ul.stale li').evaluate_all("l => l.map(x => [x.getAttribute('data-is'), x.textContent])"))
        fresh_lines = lambda: dict(page.locator('#rehearsal ul:not(.stale) li').evaluate_all("l => l.map(x => [x.getAttribute('data-is'), x.textContent])"))
        save_as(STALE, form_src); answer('Cy')
        dialog_for(STALE); said = rehearse(FREE)
        answer('Di')
        page.locator('.modal button.primary').click(); page.wait_for_selector('#rehstale', timeout=30000)
        told, fresh = stale_lines(), fresh_lines()
        ok('a visitor answered the form while the dialog was open: Rename begins nothing and says that its records were 1 before and are 2 now',
           said.get('records', '').startswith('1 ') and '1 before, 2 now' in told.get('stale-records', '') and 'stale-other' not in told and fresh.get('records', '').startswith('2 ')
           and bool(obj(STALE).get('ok')) and not obj(FREE).get('ok') and records(STALE) == 2, [said, told, fresh])
        page.locator('.modal button', has_text='Cancel').click()

        # ---- a rehearsal gone stale by a warning: meanwhile the new name became an old address of another page
        dialog_for(STALE); said = rehearse(FREE)
        second = page.context.new_page(); second.goto(BASE + '/u5/'); second.wait_for_selector('.objects li.on', timeout=15000)
        save_as(FREE, '# A page that moves on\n', second); dialog_for(FREE, second); rehearse(ELSE, page=second); rename_now(ELSE, second); second.close()
        page.locator('.modal button.primary').click(); page.wait_for_selector('#rehstale', timeout=30000)
        told, fresh = stale_lines(), fresh_lines()
        ok('meanwhile the new name became an old address of another page: Rename begins nothing, says that the rehearsal has changed, and the rehearsal now carries the warning',
           'leads' not in said and list(told) == ['stale-other'] and 'too' not in told['stale-other'] and ELSE in fresh.get('leads', '') and page.locator('#rehearsal li[data-is=leads].bad').count() == 1
           and bool(obj(STALE).get('ok')) and not obj(FREE).get('ok'), [said, told, fresh])
        page.locator('.modal button', has_text='Cancel').click()
        ok('no script error in the backend', not errors, errors)
    finally:
        for n in (WALKS, TRAILS, PATHS):
            try: page.evaluate(post, ['redirectremove', {'old': n}])
            except Exception: pass
        for n in (THERE, AWAY, FIRST, LATER, THIRD, BOTH, MOVED, FREE, STALE, LA, LB, IA, IB, WA, WT, WC):
            try: page.evaluate(post, ['redirectremove', {'old': n}])
            except Exception: pass
        for n in (WALKS, TRAILS, PATHS, LINKS, OTHER, MEMBERS, MAPS, SOON, THERE, AWAY, NAMES, FIRST, LATER, BOTH, SAME, THIRD, MOVED, STALE, FREE, ELSE, LA, LB, L1, L2, L3, IA, IB, IP, WA, WT, WC, WP, 'zztrclub' + tag):
            try: page.evaluate(post, ['delete', {'name': n}])
            except Exception: pass
        browser.close()

passed = sum(1 for _, c in checks if c)
print(f'--- {passed} passed, {len(checks) - passed} failed ---')
sys.exit(0 if passed == len(checks) else 1)
