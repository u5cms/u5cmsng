#!/usr/bin/env python3
"""Rehearse a rename: the dialog says what the rename will do before anything is changed.

    python3 tests/ng-rename-rehearse.py NG_URL

A page `walks` with a form and two answers, and a page that links to it. In the rename
dialog, typing a new name shows the rehearsal: which pages will be rewritten, how many
records move, where bookmarks will lead. The test reads it for several names (a free name,
links left as they are, a taken name, a name that is an old address of another page, the
page's own former name, a members' page losing its "!"), checks that a rehearsal has changed
nothing, and then renames for real and compares what happened with what was said.
Works only with its own zzt… pages, and removes them at the end. Needs Playwright (Chromium).
"""
import sys, time
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright

if len(sys.argv) < 2: sys.exit(__doc__)
BASE = sys.argv[1].rstrip('/')
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))

tag = str(int(time.time()))[-5:]
WALKS, TRAILS, PATHS, LINKS, OTHER, MEMBERS = 'zztrwalks' + tag, 'zztrtrails' + tag, 'zztrpaths' + tag, 'zztrlinks' + tag, 'zztrother' + tag, '!zztrclub' + tag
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

    def save_as(name, text):
        page.evaluate(post, ['create', {'name': name, 'typ': 'p'}]); page.goto(BASE + '/u5/?edit=' + name.replace('!', '%21')); page.wait_for_selector('#code', timeout=15000)
        page.fill('#code', text); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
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
        save_as(WALKS, form_src); save_as(LINKS, f'# Where to go\n\nJoin the [[{WALKS}|walking tour]].\n'); save_as(OTHER, '# Another page\n'); save_as(MEMBERS, '# For members\n')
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
        ok('it says where a bookmark of the old name will lead', WALKS in said.get('address', '') and TRAILS in said.get('address', '') and 'one step' in said['address'], said)
        said = rehearse(TRAILS, links=False)
        ok('with links left as they are, it says that the linking page keeps the old name and arrives by the old address', LINKS in said.get('named', '') and 'old address' in said['named'] and 'pages' not in said, said)
        said = rehearse(OTHER, links=True)
        ok('a name that is taken: it says that the rename would be refused, in the words of the rename', said.get('refused', '').endswith('The target resource already exists.') and len(said) == 1, said)
        page.locator('.modal button', has_text='Cancel').click()
        plans = page.evaluate(get, ['renames', 'x=1']).get('plans', [])
        ok('rehearsing changed nothing: the page, its records, the linking page, no old address, no rename begun',
           (source(LINKS), records(WALKS)) == before and not obj(TRAILS).get('ok') and not (obj(WALKS).get('object') or {}).get('oldNames') and not [x for x in plans if x.get('old') == WALKS], [plans, obj(WALKS).get('object', {}).get('oldNames')])

        # ---- rename for real, and compare with what was said
        dialog_for(WALKS); rehearse(TRAILS, links=True); rename_now(TRAILS)
        got = visitor.get(BASE + '/index.php?c=' + WALKS + '&l=en', max_redirects=0)
        ok('what was said is what happened: the linking page is rewritten, the two records moved, the bookmark leads there in one step',
           TRAILS in source(LINKS) and WALKS not in source(LINKS) and records(TRAILS) == 2 and records(WALKS) == 0 and got.status == 301 and ('c=' + TRAILS) in got.headers.get('location', ''), [source(LINKS), records(TRAILS), got.status])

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
        ok('no script error in the backend', not errors, errors)
    finally:
        for n in (WALKS, TRAILS, PATHS):
            try: page.evaluate(post, ['redirectremove', {'old': n}])
            except Exception: pass
        for n in (WALKS, TRAILS, PATHS, LINKS, OTHER, MEMBERS, 'zztrclub' + tag):
            try: page.evaluate(post, ['delete', {'name': n}])
            except Exception: pass
        browser.close()

passed = sum(1 for _, c in checks if c)
print(f'--- {passed} passed, {len(checks) - passed} failed ---')
sys.exit(0 if passed == len(checks) else 1)
