#!/usr/bin/env python3
"""Rehearse a rename: the dialog says what the rename will do before anything is changed.

    python3 tests/ng-rename-rehearse.py NG_URL [SHOTS_DIR]

A page `walks` with a form and two answers, and a page that links to it. In the rename
dialog, typing a new name shows the rehearsal: which pages will be rewritten, how many
records move, where bookmarks will lead. The test reads it for several names (a free name,
links left as they are, a taken name, a name that is an old address of another page, the
page's own former name, a members' page losing its "!"), checks that a rehearsal has changed
nothing, and then renames for real and compares what happened with what was said.

A rehearsal can go stale: while the dialog is open, a second editor moves the only link from
one page to another and adds a form there that sends to the page, so that the number of
pages stays the same. Rename must then begin
nothing, name both pages, and leave the editor free to cancel.
Works only with its own zzt… pages, and removes them at the end. Needs Playwright (Chromium).
"""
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
WALKS, TRAILS, PATHS, LINKS, OTHER, MEMBERS, MAPS, SOON, THERE, AWAY, NAMES = 'zztrwalks' + tag, 'zztrtrails' + tag, 'zztrpaths' + tag, 'zztrlinks' + tag, 'zztrother' + tag, '!zztrclub' + tag, 'zztrmaps' + tag, 'zztrsoon' + tag, 'zztrthere' + tag, 'zztraway' + tag, 'zztrnames' + tag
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
    def dialog_for(name):
        page.goto(BASE + '/u5/?edit=' + name.replace('!', '%21')); page.wait_for_selector('.ed-bar h1', timeout=15000)
        page.locator('.menu > button').click(); page.locator('.menu-list button', has_text='Rename').first.click(); page.wait_for_selector('.modal #newname', timeout=10000)
    def rehearse(to, links=None):
        """Type the new name; the lines of the rehearsal by what they are about."""
        if links is not None and page.is_checked('#renamelinks') != links: page.click('#renamelinks')
        page.fill('#newname', to)
        page.wait_for_function("([to, l]) => { var r = document.getElementById('rehearsal'); return r && !r.hidden && r.getAttribute('data-for') === to && !!r.querySelector(l ? '[data-is=pages],[data-is=refused]' : '[data-is=named],[data-is=refused]'); }",
                               arg=[to, page.is_checked('#renamelinks')], timeout=15000)
        return dict(page.locator('#rehearsal li').evaluate_all("l => l.map(x => [x.getAttribute('data-is'), x.textContent])"))
    def rename_now(new):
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
        ok('no script error in the backend', not errors, errors)
    finally:
        for n in (WALKS, TRAILS, PATHS):
            try: page.evaluate(post, ['redirectremove', {'old': n}])
            except Exception: pass
        for n in (THERE, AWAY):
            try: page.evaluate(post, ['redirectremove', {'old': n}])
            except Exception: pass
        for n in (WALKS, TRAILS, PATHS, LINKS, OTHER, MEMBERS, MAPS, SOON, THERE, AWAY, NAMES, 'zztrclub' + tag):
            try: page.evaluate(post, ['delete', {'name': n}])
            except Exception: pass
        browser.close()

passed = sum(1 for _, c in checks if c)
print(f'--- {passed} passed, {len(checks) - passed} failed ---')
sys.exit(0 if passed == len(checks) else 1)
