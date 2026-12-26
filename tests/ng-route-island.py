#!/usr/bin/env python3
"""The island test: routes from the homepage and the menu, a warning before a save cuts them,
and pages meant for direct links.

    python3 tests/ng-route-island.py NG_URL [SHOTS]

The exercise proposed in the public notebook of the two projects: three public pages, `home`,
`walks` and `maps`. `home` links to `walks`; `walks` and `maps` link to one another.

  1. All three are reachable; the route to `maps` is home → walks → maps.
  2. The editor removes the link from `home` to `walks`. Before the save, NG names `walks` and
     `maps` and the route they had. "Keep the link" saves nothing; "Save anyway" saves, and the
     site check reports both, although each still has an incoming link.
  3. `maps` is added to the menu: the warnings go, and the route to `walks` is menu → maps → walks.

Then: a change that cuts nothing asks nothing; unpublishing a page names only the pages behind
it; "Mark as direct link only" turns the island into "reachable only by direct link", and
taking the mark away brings the warning back; an included part passes on its links.

`home` is the homepage of the site and `menu` its navigation. The exercise has one language; the test works in the first
language of the site, where the homepage has its own text, and the other languages keep theirs.
ONLY ON A THROWAWAY COPY OF A SITE: the test adds a link to the homepage and an entry to the navigation, and restores both.
Needs the backend account Temp and Playwright (Chromium).
"""
import os, re, sys, time
from playwright.sync_api import sync_playwright

if len(sys.argv) < 2: sys.exit(__doc__)
BASE = sys.argv[1].rstrip('/')
SHOTS = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else None
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:700]))

tag = str(int(time.time()))[-5:]
WALKS, MAPS, PART = 'zztwalks' + tag, 'zztmaps' + tag, 'zztpart' + tag
LINK = '\n\n[[%s|Walks]]' % WALKS
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
get = "q=>fetch('api.php?a='+q,{credentials:'same-origin'}).then(r=>r.json())"
obj = "n=>fetch('api.php?a=object&name='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.object)"

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 900}, locale='en-GB'); page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li', timeout=15000)
    boot = page.evaluate(get, 'boot')
    if boot['notation'] != 'ng': sys.exit('the test needs a site in the NG notation')
    HOME = boot['homepage']
    FIRST = [l for l in boot['languages'] if l['active']][0]['code']
    home0 = page.evaluate(obj, HOME); nav0 = page.evaluate(obj, 'navigation')
    filled = lambda o: [k for k, v in o['fields'].items() if k.startswith('content_') and v.strip()]

    def store(name, fields, **extra):
        r = page.evaluate(post, ['save', dict({'name': name, 'lastmut': page.evaluate(obj, name)['lastmut'], 'fields': fields}, **extra)])
        if not r.get('ok'): raise RuntimeError('could not save %s: %s' % (name, r))
    def check():
        r = page.evaluate(get, 'check')
        return {(f['kind'], f['object']): f for f in r['findings'] if f['kind'] in ('orphan', 'directonly') and (f['lang'] == '' or FIRST in f['lang'].split(', '))}
    # the exercise has one language: the first language of the site, the one the editor opens in
    def routes(name): return {x['lang']: x['route'] for x in page.evaluate(get, 'routes&name=' + name)['routes'] if x['counts'] and x['lang'] == FIRST}
    def access(name):
        page.goto(BASE + '/u5/?edit=' + name); page.wait_for_selector('button.sec', timeout=15000)
        page.locator('button.sec', has_text='Access').click()
    def edit(name, change):
        page.goto(BASE + '/u5/?edit=' + name); page.wait_for_selector('button.sec, #code', timeout=15000)
        if page.locator('button.sec', has_text='Content').count(): page.locator('button.sec', has_text='Content').click()
        page.wait_for_selector('#code', timeout=15000)
        page.fill('#code', change(page.input_value('#code').replace('\r\n', '\n'))); page.keyboard.press('Control+s')
    def saved(name, before): return page.evaluate(obj, name)['lastmut'] != before

    try:
        for name, text in ((WALKS, '# Walks\n\n[[%s|Maps]]' % MAPS), (MAPS, '# Maps\n\n[[%s|Walks]]' % WALKS)):
            page.evaluate(post, ['create', {'name': name, 'typ': 'p'}]); store(name, {'content_1': text})
        store(HOME, {'content_1': home0['fields']['content_1'] + LINK})
        base = check()

        # ---- 1: all three reachable
        r = routes(MAPS)
        ok('row 1: walks and maps are reachable; the route to maps is home → walks → maps', set(r.values()) == {'%s → %s → %s' % (HOME, WALKS, MAPS)} and ('orphan', WALKS) not in base and ('orphan', MAPS) not in base, r)
        access(MAPS); page.wait_for_selector('#routelist li', timeout=15000)
        ok('the editor of maps shows the route, per language', '%s → %s → %s' % (HOME, WALKS, MAPS) in page.inner_text('#routelist'), page.inner_text('#routes'))

        # ---- 2: the link from home to walks removed
        lm = page.evaluate(obj, HOME)['lastmut']
        edit(HOME, lambda t: t.replace(LINK, ''))
        page.wait_for_selector('#routedialog', timeout=15000)
        said = page.inner_text('#routedialog')
        ok('row 2: before the save, NG names walks and maps, with the route maps had', WALKS in said and MAPS in said and 'last route: %s → %s → %s' % (HOME, WALKS, MAPS) in said and 'can no longer be reached' in said, said)
        if SHOTS: page.locator('#routedialog').screenshot(path=os.path.join(SHOTS, 'route-warning.png'))
        page.locator('#routedialog button', has_text='Keep the link').click(); page.wait_for_timeout(800)
        ok('"Keep the link" saves nothing', not saved(HOME, lm))
        page.keyboard.press('Control+s'); page.wait_for_selector('#routedialog', timeout=15000)
        page.locator('#routedialog button', has_text='Save anyway').click(); page.wait_for_selector('.toast:has-text("Saved")', timeout=20000)
        now = check()
        ok('"Save anyway" saves, and the site check reports walks and maps, although each still has an incoming link', saved(HOME, lm) and ('orphan', WALKS) in now and ('orphan', MAPS) in now, [k for k in now if tag in k[1]])

        # ---- a change that cuts nothing asks nothing: older islands stay in the site check
        lm = page.evaluate(obj, HOME)['lastmut']
        edit(HOME, lambda t: t + '\n\nAn extra sentence %s.' % tag)
        page.wait_for_selector('.toast:has-text("Saved")', timeout=20000)
        ok('a later save that cuts nothing new asks nothing, although the island is still there', saved(HOME, lm) and page.locator('#routedialog').count() == 0)

        # ---- 3: maps in the menu
        store('navigation', {'content_1': nav0['fields']['content_1'] + '\n#[[%s|Maps]]' % MAPS})
        now = check(); r = routes(WALKS)
        ok('row 3: with maps in the menu both warnings go; the route to walks is menu → maps → walks', ('orphan', WALKS) not in now and ('orphan', MAPS) not in now and set(r.values()) == {'menu → %s → %s' % (MAPS, WALKS)}, [r, [k for k in now if tag in k[1]]])

        # ---- unpublishing a page names only the pages behind it
        lm = page.evaluate(obj, MAPS)['lastmut']
        res = page.evaluate(post, ['routecheck', {'name': MAPS, 'fields': {}, 'hidden': 1}])
        ok('unpublishing maps names walks, which only maps led to, and not maps itself', [l['name'] for l in res['lost']] == [WALKS], res)

        # ---- direct link only
        edit('navigation', lambda t: t.replace('\n#[[%s|Maps]]' % MAPS, ''))
        page.wait_for_selector('#routedialog', timeout=15000)
        page.fill('#rtnote', 'sent with the spring newsletter')
        page.locator('#routedialog button', has_text='Mark as direct link only').click(); page.wait_for_selector('.toast:has-text("Saved")', timeout=20000)
        now = check()
        d = now.get(('directonly', WALKS), {})
        ok('"Mark as direct link only" marks maps, whose menu entry went: maps is not reported, walks is "reachable only by direct link via maps"',
           ('orphan', MAPS) not in now and ('orphan', WALKS) not in now and d.get('ref') == 'direct link → %s → %s' % (MAPS, WALKS), [k for k in now if tag in k[1]])
        access(MAPS); page.wait_for_selector('#directonly', timeout=15000)
        ok('the editor of maps shows the mark with its note', page.is_checked('#directonly') and page.input_value('#directnote') == 'sent with the spring newsletter')
        page.uncheck('#directonly'); page.wait_for_selector('.toast:has-text("no longer")', timeout=15000)
        now = check()
        ok('taking the mark away brings both warnings back', ('orphan', WALKS) in now and ('orphan', MAPS) in now, [k for k in now if tag in k[1]])

        # ---- an included part passes on its links
        page.evaluate(post, ['create', {'name': PART, 'typ': 'p'}]); store(PART, {'content_1': 'See [[%s|the walks]].' % WALKS}, hidden=1)
        store(HOME, {'content_1': page.evaluate(obj, HOME)['fields']['content_1'] + '\n\n![[%s]]' % PART})
        r = routes(MAPS); now = check()
        ok('a part included in the homepage passes on its link: home → walks → maps again; the part itself is no route', set(r.values()) == {'%s → %s → %s' % (HOME, WALKS, MAPS)} and ('orphan', MAPS) not in now, r)
        log = [e['trx'] for e in page.evaluate(get, 'log&q=' + tag)['log']]
        ok('the marks are in the log', 'direct link only ' + MAPS in log and 'not direct link only ' + MAPS in log, log[:6])
    finally:
        for name, o in ((HOME, home0), ('navigation', nav0)):
            try: store(name, {k: v for k, v in o['fields'].items() if k.startswith('content_')})
            except Exception as e: print('RESTORE FAILED', name, e)
        page.evaluate(post, ['directlink', {'names': [WALKS, MAPS], 'on': False}])
        for name in (WALKS, MAPS, PART): page.evaluate(post, ['delete', {'name': name}])
    after = check()
    ok('at the end the homepage and the navigation read as before, and the site check reports what it did before', page.evaluate(obj, HOME)['fields'] == home0['fields'] and page.evaluate(obj, 'navigation')['fields'] == nav0['fields']
       and set(after) == {k for k in base if tag not in k[1]}, [set(after) ^ {k for k in base if tag not in k[1]}])
    ok('no script error', not errors, errors[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
