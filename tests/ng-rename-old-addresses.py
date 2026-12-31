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
over. An old address is stopped in the Access panel.

Last, references in the text of a page. A page links to another page and shows a picture; both
are renamed with "Also change the name wherever the object is used" switched off. The text of
the page is as it was, and the visitor still gets the link and the picture, found by their old
addresses; the site check reports nothing lost, and notes each such reference so that it can
be tidied. A new page under the old name starts offline: until it is public the visitor gets
what he got before, and the site check warns that the reference waits for the new page; made
public, the new page takes the reference. An old address stopped by hand leaves the name in
brackets, as for any name that nothing has.
Works only with its own zzt… pages, and removes them at the end. Needs Playwright (Chromium).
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
REF, HUT, HUT2, PIC, PIC2 = 'zztref' + tag, 'zzthut' + tag, 'zztcabin' + tag, 'zztpic' + tag, 'zztphoto' + tag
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

        # ---- 6. references in the text of a page, when the names are not rewritten
        def create(name, typ, text=None):
            page.evaluate(post, ['create', {'name': name, 'typ': typ}])
            if text is not None: open_obj(name); page.wait_for_selector('#code', timeout=15000); page.fill('#code', text); save()
        def rename_only(old, new):   # the option "Also change the name wherever the object is used" off
            open_obj(old); page.locator('.menu > button').click(); page.locator('.menu-list button', has_text='Rename').first.click()
            page.wait_for_selector('.modal #newname', timeout=10000)
            if page.is_checked('#renamelinks'): page.click('#renamelinks')
            page.fill('#newname', new); page.locator('.modal button.primary').click(); done(new)
        def part(name=None):   # what a visitor gets between the two marks of the page
            body = visitor.get(BASE + '/index.php?c=' + (name or REF) + '&l=de').text(); i = body.find('REFSTART', body.find('<body'))
            return ' '.join(body[i:body.find('REFEND', i)].split())
        findings = lambda who=None: [f for f in (page.evaluate("fetch('api.php?a=check',{credentials:'same-origin'}).then(r=>r.json())").get('findings') or []) if f.get('object') in (who or (REF,))]
        create(HUT, 'p', '# The hut\n\nOpen from May.\n'); create(PIC, 'i')
        text = f'REFSTART\n\nSee [[{HUT}]] and [[{HUT}|the hut on the hill]].\n\n![[{PIC}]]\n\nREFEND\n'
        create(REF, 'p', text)
        before = part()
        ok('before: the page links to the other page twice and shows the picture', before.count('index.php?c=' + HUT + '&') == 2 and 'the hut on the hill</a>' in before and 'r/' + PIC + '/' in before, before)
        rename_only(HUT, HUT2); rename_only(PIC, PIC2)
        after = part()
        ok('both are renamed without rewriting the names: the text of the page is as it was', (object_(REF).get('fields') or {}).get('content_1', '').strip() == text.strip(), object_(REF).get('fields'))
        ok('the visitor still gets both links, now straight to the new name, with the words of the page', after.count('index.php?c=' + HUT2 + '&') == 2 and 'index.php?c=' + HUT + '&' not in after and 'the hut on the hill</a>' in after and '[' + HUT not in after, after)
        ok('and still sees the picture, from the folder of its new name', 'r/' + PIC2 + '/' in after and '[' + PIC + ']' not in after, after)
        ok('the site check reports nothing lost on that page', not [f for f in findings() if f['kind'] in ('gone', 'missing')], findings())
        ok('and counts the two renamed objects as used: neither is "Not reachable" or "Not used"', not [f for f in findings((HUT2, PIC2)) if f['kind'] in ('orphan', 'unused')], findings((HUT2, PIC2)))
        notes = sorted((f['kind'], f.get('target')) for f in findings() if f['kind'].startswith('ref'))
        ok('it notes each of the three references as one by an old address, with the object that visitors get there', notes == [('refold', HUT2), ('refold', HUT2), ('refold', PIC2)], findings())
        create(HUT, 'p', '# A new hut\n\nBuilt this year.\n')
        waiting = part()
        ok('a new page is made under the old name and starts offline: the visitor of the referring page gets what he got before, both links straight to the renamed page',
           object_(HUT).get('hidden') == 1 and waiting == after, [object_(HUT).get('hidden'), waiting])
        mine = findings((REF, HUT2))
        ok('the site check warns that the two links wait for the new page and names what visitors get until then; it does not call the links offline, nor the renamed page unreachable',
           sorted((f['kind'], f.get('target')) for f in mine if f['kind'] in ('refwaits', 'offline') or (f['kind'] == 'orphan' and f['object'] == HUT2)) == [('refwaits', HUT2), ('refwaits', HUT2)], mine)
        page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on', timeout=15000); page.click('.views button:nth-child(3)'); page.wait_for_selector('#cktable', timeout=60000)
        told = [' '.join(x.split()) for x in page.locator('#cktable tr[data-kind=refwaits]').all_inner_texts() if REF in x]
        ok('in the backend each of the two findings reads as a sentence with the reference, and with the page that visitors get until the new one is public',
           len(told) == 2 and all('Reference waits for a new page' in x and 'names a new page that is still offline. Until it is public, visitors get «' + HUT2 + '» there' in x for x in told)
           and any('[[' + HUT + '|the hut on the hill]]' in x for x in told) and '{' not in ''.join(told), told)
        tidy = [' '.join(x.split()) for x in page.locator('#cktable tr[data-kind=refold]').all_inner_texts() if REF in x]
        ok('and the note for the picture says that its name was left and what visitors get there', len(tidy) == 1 and 'Reference by an old address' in tidy[0] and 'uses a name that its object has left. Visitors get «' + PIC2 + '» there.' in tidy[0] and '![[' + PIC + ']]' in tidy[0] and '{' not in tidy[0], tidy)
        if SHOTS: page.locator('#cktable').screenshot(path=SHOTS + '/sitecheck-old-addresses.png')
        open_obj(HUT); page.locator('button', has_text='Access').first.click(); page.wait_for_selector('#fwdnote', timeout=10000); page.select_option('.form select', '0'); save()
        taken = part()
        ok('the new page is made public: it takes the reference, and both links lead to it', taken.count('index.php?c=' + HUT + '&') == 2 and 'index.php?c=' + HUT2 + '&' not in taken, taken)
        ok('the site check has no more to say about those two links', not [f for f in findings() if f['kind'] in ('refwaits', 'offline', 'gone', 'missing') or (f['kind'] == 'refold' and f.get('target') == HUT2)], findings())
        page.evaluate(post, ['redirectremove', {'old': PIC}])
        stopped = part()
        ok('the old address of the picture is stopped by hand: the visitor reads the name in brackets, as for any name that nothing has', '[' + PIC + ']' in stopped and 'r/' + PIC2 + '/' not in stopped, stopped)
        ok('and the site check now reports that reference', [f for f in findings() if f['kind'] in ('gone', 'missing') and f.get('target') == PIC], findings())
        ok('no script error in the backend', not errors, errors)
    finally:
        for n in (WALKS, TRAILS, PATHS, REF, HUT, HUT2, PIC, PIC2):
            try: page.evaluate(post, ['redirectremove', {'old': n}])
            except Exception: pass
            try: page.evaluate(post, ['delete', {'name': n}])
            except Exception: pass
        browser.close()

passed = sum(1 for _, c in checks if c)
print(f'--- {passed} passed, {len(checks) - passed} failed ---')
sys.exit(0 if passed == len(checks) else 1)
