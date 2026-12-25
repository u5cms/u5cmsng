#!/usr/bin/env python3
"""Old addresses after a rename: bookmarks keep working, in one step, without chains or loops.

    python3 tests/ng-rename-old-addresses.py NG_URL [SHOTS_DIR]

A page `walks` is renamed to `trails`, then to `paths`, then back to `walks`. After each
rename every old address is requested without following redirects: it must answer with one
redirect straight to the current name, with its other parameters kept, and the current name
must answer with the page itself. A bookmark with repeated filters and a fragment
(`?c=walks&l=de&tag=red&tag=blue#hill`) is followed in a browser: the address arrives byte
for byte, the visitor stands at the heading, and sees the results of both filters. Then a new page is created under the old name `trails`:
while it is offline, the bookmark still leads to `walks`; saved public, it takes the address
over. Last, an old address is stopped in the Access panel. Works only with its own zzt…
pages, and removes them at the end. Needs Playwright (Chromium).
"""
import sys, time
from playwright.sync_api import sync_playwright

if len(sys.argv) < 2: sys.exit(__doc__)
BASE = sys.argv[1].rstrip('/'); SHOTS = sys.argv[2] if len(sys.argv) > 2 else None
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))

tag = str(int(time.time()))[-5:]
WALKS, TRAILS, PATHS = 'zztwalks' + tag, 'zzttrails' + tag, 'zztpaths' + tag
WORD = 'Wanderkarte' + ''.join(chr(97 + int(d)) for d in tag)
NEWWORD = 'Neubau' + ''.join(chr(97 + int(d)) for d in tag)
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
obj = "n=>fetch('api.php?a=object&name='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json())"

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB')
    page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    if page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)") != 'ng':
        page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    visitor = browser.new_context(locale='de-CH').request

    def save(): page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
    def open_obj(name, tab=None):
        page.goto(BASE + '/u5/?edit=' + name); page.wait_for_selector('.ed-bar h1', timeout=15000)
        if tab: page.locator('.tabs button, .ed-tabs button, button', has_text=tab).first.click()
    def done(name): page.wait_for_function("n => !document.querySelector('.modal') && document.querySelector('.ed-bar h1') && document.querySelector('.ed-bar h1').textContent.indexOf(n) === 0", arg=name, timeout=30000)
    def rename(old, new):
        open_obj(old); page.locator('.menu > button').click(); page.locator('.menu-list button', has_text='Rename').first.click()
        page.wait_for_selector('.modal #newname', timeout=10000); page.fill('#newname', new); page.locator('.modal button.primary').click(); done(new)
    def get(name, extra='&l=de&x=1'):
        r = visitor.get(BASE + '/index.php?c=' + name + extra, max_redirects=0)
        return r.status, r.headers.get('location', ''), r.headers.get('cache-control', ''), r.text() if r.status == 200 else ''
    def leads(name, to):
        st, loc, cc, _ = get(name)
        return st == 301 and loc.endswith('/index.php?c=' + to + '&l=de&x=1') and 'no-cache' in cc, [st, loc, cc]
    def shows(name, word):
        st, loc, _, body = get(name)
        return st == 200 and word in body, [st, loc]
    def toast(expect):
        page.wait_for_function("w => document.getElementById('toast').className.indexOf('show') >= 0 && document.getElementById('toast').textContent.indexOf(w) >= 0", arg=expect, timeout=15000)
        return page.inner_text('#toast')
    def object_(name): return (page.evaluate(obj, name) or {}).get('object') or {}

    try:
        page.evaluate(post, ['create', {'name': WALKS, 'typ': 'p'}]); open_obj(WALKS); page.wait_for_selector('#code', timeout=15000)
        # The page filters its list by the repeated parameter "tag" in the visitor's browser, says what
        # the server received, and has two headings far enough apart that only one fits the window.
        page.fill('#code', f'# Wege\n\nDie {WORD} liegt bei.\n\n' + ''':::html
<h2 id="lake">Lake</h2>
<div style="height:1800px"></div>
<h2 id="hill">Hill</h2>
<p id="srv"><?php echo htmlspecialchars(json_encode($_GET['tag'] ?? null)); ?></p>
<ul id="res"><li data-tag="red">Red walk</li><li data-tag="blue">Blue walk</li><li data-tag="green">Green walk</li></ul>
<script>(function(){var t=new URLSearchParams(location.search).getAll('tag');document.querySelectorAll('#res li').forEach(function(li){li.hidden=t.length>0&&t.indexOf(li.getAttribute('data-tag'))<0;});})();</script>
<div style="height:1800px"></div>
:::
'''); save()
        ok('the page answers under its own name', *shows(WALKS, WORD))

        # ---- 1. walks -> trails
        rename(WALKS, TRAILS)
        good, d = leads(WALKS, TRAILS)
        ok('after walks → trails, walks answers with one permanent redirect to trails, other parameters kept, and browsers are asked to check again', good, d)
        ok('trails shows the page', *shows(TRAILS, WORD))
        r = visitor.get(BASE + '/index.php?u5path=de/' + WALKS, max_redirects=0)
        ok('the short address /de/walks arrives at trails in one step as well', r.status == 301 and r.headers.get('location', '').endswith('/index.php?c=' + TRAILS + '&l=de'), [r.status, r.headers.get('location')])
        r = visitor.get(BASE + '/index.php?u5path=de/' + TRAILS, max_redirects=0)
        ok('a short address of a page that was not renamed still gets its one ordinary redirect', r.status == 302 and r.headers.get('location', '').endswith('/index.php?c=' + TRAILS + '&l=de'), [r.status, r.headers.get('location')])
        # ---- 1b. filters and fragment: what the visitor sent is what arrives
        rest = '&l=de&tag=red&tag=blue&q=a%20b+c&empty=&flag&f%5B%5D=x&f[]=y'
        st, loc, _, _ = get(WALKS, rest)
        ok('the redirect keeps the query byte for byte: repeated filters in their order, encodings, empty and valueless parameters', st == 301 and loc.endswith('/index.php?c=' + TRAILS + rest), [st, loc])
        r = visitor.get(BASE + '/index.php?u5path=de/' + WALKS + '&tag=red&tag=blue', max_redirects=0)
        ok('the short address keeps repeated filters as well', r.status == 301 and r.headers.get('location', '').endswith('/index.php?c=' + TRAILS + '&l=de&tag=red&tag=blue'), [r.status, r.headers.get('location')])
        vctx = browser.new_context(viewport={'width': 1280, 'height': 700}, locale='de-CH'); vp = vctx.new_page()
        hops = []
        vp.on('response', lambda resp: hops.append(resp.status) if 300 <= resp.status < 400 else None)
        def journey(query, fragment):
            vp.goto('about:blank'); hops.clear(); vp.goto(BASE + '/index.php?c=' + WALKS + query + fragment); vp.wait_for_selector('#res', state='attached', timeout=15000); vp.wait_for_timeout(300)
            seen = vp.evaluate("""() => { const inView = id => { const r = document.getElementById(id).getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight; };
                return { url: location.href, hill: inView('hill'), lake: inView('lake'), server: document.getElementById('srv').textContent,
                         results: [...document.querySelectorAll('#res li')].filter(li => !li.hidden).map(li => li.textContent) }; }""")
            seen['hops'] = hops[:]; return seen
        j = journey('&l=de&tag=red&tag=blue', '#hill')
        ok('followed in a browser, the bookmark takes one redirect and arrives with both filters and the fragment in the address', j['hops'] == [301] and j['url'] == BASE + '/index.php?c=' + TRAILS + '&l=de&tag=red&tag=blue#hill', j)
        ok('the visitor stands at the heading the bookmark named', j['hill'] and not j['lake'], j)
        ok('and sees the results of both filters, not of one', j['results'] == ['Red walk', 'Blue walk'], j['results'])
        j = journey('&l=de&tag=red&tag=blue', '#lake')
        ok('another fragment reaches its own heading, with the same results', j['lake'] and not j['hill'] and j['results'] == ['Red walk', 'Blue walk'], j)
        direct = visitor.get(BASE + '/index.php?c=' + TRAILS + '&l=de&tag[]=red&tag[]=blue').text()
        j = journey('&l=de&tag[]=red&tag[]=blue', '')
        ok('code on the page receives a list sent as tag[] through the old address exactly as at the new one', j['server'] == '["red","blue"]' and 'id="srv">[&quot;red&quot;,&quot;blue&quot;]' in direct, [j['server'], j['url']])
        vctx.close()

        r = visitor.post(BASE + '/index.php?c=' + WALKS + '&l=de', form={'a': '1'}, max_redirects=0)
        ok('a form sent to the old address is not redirected (a redirect would lose what was sent)', r.status == 200, r.status)
        open_obj(TRAILS); page.locator('button', has_text='Access').first.click(); page.wait_for_selector('#oldnames', timeout=10000)
        ok('the Access panel of trails lists walks as an old address that leads here', WALKS in page.inner_text('#oldnames'), page.inner_text('#oldnames'))
        if SHOTS: page.locator('#oldnames').screenshot(path=SHOTS + '/rename-old-addresses.png')

        # ---- 2. trails -> paths: no chain
        rename(TRAILS, PATHS)
        good1, d1 = leads(WALKS, PATHS); good2, d2 = leads(TRAILS, PATHS)
        ok('after trails → paths, walks leads straight to paths, not by way of trails', good1, d1)
        ok('and trails leads to paths', good2, d2)

        # ---- 3. paths -> walks: back to the first name, no loop
        rename(PATHS, WALKS)
        ok('renamed back, walks shows the page itself again: no redirect, no loop', *shows(WALKS, WORD))
        good1, d1 = leads(TRAILS, WALKS); good2, d2 = leads(PATHS, WALKS)
        ok('trails and paths each lead to walks in one step', good1 and good2, [d1, d2])
        names = sorted(x['name'] for x in object_(WALKS).get('oldNames', []))
        ok('walks has exactly the two old addresses trails and paths', names == sorted([TRAILS, PATHS]), names)

        # ---- 4. a new page under an old name: offline at first, then it takes the address over
        page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on', timeout=15000)
        page.locator('button', has_text='New').first.click(); page.wait_for_selector('.modal input[type=text]')
        page.fill('.modal input[type=text]', TRAILS); page.locator('.modal button', has_text='Create').click()
        msg = toast(WALKS)
        ok('creating a page under the old name trails says it starts offline and that the address still leads to walks', 'offline' in msg and WALKS in msg, msg)
        page.wait_for_selector('#code', timeout=15000)
        ok('the new trails is offline', object_(TRAILS).get('hidden') == 1, object_(TRAILS).get('hidden'))
        page.fill('#code', f'# Neue Wege\n\n{NEWWORD}\n'); save()
        good, d = leads(TRAILS, WALKS)
        ok('while the new trails is a draft, an old bookmark of trails still leads to walks', good, d)
        page.locator('button', has_text='Access').first.click(); page.wait_for_selector('#fwdnote', timeout=10000)
        ok('its Access panel says where its address leads until it is public', WALKS in page.inner_text('#fwdnote'), page.inner_text('#fwdnote'))
        if SHOTS: page.screenshot(path=SHOTS + '/rename-old-address-draft.png')
        page.select_option('.form select', '0'); save()
        msg = toast(TRAILS)
        ok('saved public, the editor is told that trails now has its address and no longer leads to walks', TRAILS in msg and WALKS in msg, msg)
        ok('trails now shows the new page', *shows(TRAILS, NEWWORD))
        names = sorted(x['name'] for x in object_(WALKS).get('oldNames', []))
        ok('walks keeps paths as its only old address', names == [PATHS], names)

        # ---- 5. stop an old address by hand
        open_obj(WALKS); page.locator('button', has_text='Access').first.click(); page.wait_for_selector('#oldnames', timeout=10000)
        page.locator('#oldnames li[data-old="' + PATHS + '"] button').click(); page.locator('.modal button.danger').click()
        msg = toast(PATHS)
        st, loc, _, body = get(PATHS)
        ok('an old address stopped in the Access panel no longer leads anywhere', PATHS in msg and st == 200 and WORD not in body and not loc, [msg, st, loc])
        ok('no script error in the backend', not errors, errors)
    finally:
        for n in (WALKS, TRAILS, PATHS):
            try: page.evaluate(post, ['redirectremove', {'old': n}])
            except Exception: pass
            try: page.evaluate(post, ['delete', {'name': n}])
            except Exception: pass
        browser.close()

passed = sum(1 for _, c in checks if c)
print(f'--- {passed} passed, {len(checks) - passed} failed ---')
sys.exit(0 if passed == len(checks) else 1)
