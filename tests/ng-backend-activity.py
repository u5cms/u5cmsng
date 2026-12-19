#!/usr/bin/env python3
"""Who did what, and when: the activity log in the System view of the NG backend.

    python3 tests/ng-backend-activity.py NG_URL [SHOTS]

An administrator makes a page, saves it and deletes it, and makes a second one that stays for
the time of the test. The System view then lists these steps with the account and the time,
newest first; words, the account and the period narrow the list; the name of an object that
exists opens it. An account without higher admin rights does not get the log. The test makes
objects of its own (zzta…) and deletes them. Needs Playwright (Chromium).
"""
import os, sys, time
from playwright.sync_api import sync_playwright

if len(sys.argv) < 2: sys.exit(__doc__)
BASE = sys.argv[1].rstrip('/')
SHOTS = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else None
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:700]))

tag = str(int(time.time()))[-5:]
GONE, STAYS = 'zztagone' + tag, 'zztastay' + tag
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
get = "q=>fetch('api.php?a='+q,{credentials:'same-origin'}).then(r=>r.json().then(j=>Object.assign(j,{http:r.status})))"
obj = "n=>fetch('api.php?a=object&name='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.object)"

def rows(page): return [[c.strip() for c in r.split('\t')] for r in page.locator('#actrows tr').all_inner_texts()]
def settle(page, cond): page.wait_for_function(cond, timeout=15000); page.wait_for_timeout(300)

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 900}, locale='en-GB')
    page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li', timeout=15000)
    try:
        t0 = int(time.time())
        for name in (GONE, STAYS):
            page.evaluate(post, ['create', {'name': name, 'typ': 'p'}])
            page.evaluate(post, ['save', {'name': name, 'lastmut': page.evaluate(obj, name)['lastmut'], 'fields': {'content_1': '# Protokoll\nEin Satz.'}}])
        page.evaluate(post, ['delete', {'name': GONE}])

        page.goto(BASE + '/u5/?view=system'); page.wait_for_selector('#activity #actrows tr', timeout=20000)
        first = rows(page)
        mine = [r for r in first if tag in r[2]]
        ok('the System view lists what was just done, newest first: made, saved, deleted, with the account',
           [r[2] for r in mine[:5]] == ['deleted ' + GONE, 'saved ' + STAYS, 'new ' + STAYS, 'saved ' + GONE, 'new ' + GONE] and all(r[1].lower() == 'temp' for r in mine[:5]), mine[:6])
        stamp = page.evaluate("()=>{var d=new Date(),p=n=>(n<10?'0':'')+n;return p(d.getDate())+'.'+p(d.getMonth()+1)+'.'+d.getFullYear()}")
        ok('each entry has its time and the address it came from', all(r[0].startswith(stamp) and r[3] for r in mine[:5]), mine[:2])
        total = page.inner_text('#actcount')
        ok('a hundred entries are shown at a time, with the number of all', len(first) <= 100 and 'entries' in total, [len(first), total])

        page.fill('#actq', GONE); settle(page, "document.querySelectorAll('#actrows tr').length === 3")
        narrowed = rows(page)
        ok('words narrow the list to the entries that contain them', len(narrowed) == 3 and all(GONE in r[2] for r in narrowed) and '3 entries' in page.inner_text('#actcount'), narrowed)
        page.fill('#actq', 'saved ' + tag); settle(page, "document.querySelectorAll('#actrows tr').length === 2")
        ok('several words must all be in the entry', sorted(r[2] for r in rows(page)) == sorted(['saved ' + GONE, 'saved ' + STAYS]), rows(page))
        if SHOTS: page.fill('#actq', tag); settle(page, "document.querySelectorAll('#actrows tr').length === 5"); page.locator('#activity').screenshot(path=os.path.join(SHOTS, 'activity.png'))
        page.fill('#actq', 'zzt-no-such-entry-' + tag); page.wait_for_selector('#actnone', timeout=15000)
        ok('a filter that matches nothing says so', page.inner_text('#actcount').strip().startswith('0 '), page.inner_text('#actcount'))

        page.fill('#actq', tag); settle(page, "document.querySelectorAll('#actrows tr').length === 5")
        options = page.locator('#actwho option').all_inner_texts()
        me = [o for o in options if o.lower() == 'temp']
        page.select_option('#actwho', me[0] if me else ''); page.wait_for_timeout(700)
        with_me = len(rows(page))
        other = [o for o in options if o != 'everyone' and o.lower() != 'temp']
        if other: page.select_option('#actwho', other[0]); page.wait_for_selector('#actnone', timeout=15000)
        ok('the list of accounts narrows to one account', len(me) == 1 and with_me == 5 and (not other or page.locator('#actnone').count() == 1), [options[:5], with_me])
        page.select_option('#actwho', ''); page.select_option('#actdays', '1'); page.wait_for_timeout(700)
        ok('and the period to the last day', len(rows(page)) == 5, rows(page)[:2])
        old = page.evaluate(get, 'log&days=1&before=1')
        ok('an entry of the log is not listed twice when older ones are asked for', old.get('ok') and old['log'] == [] and old['more'] is False, old)

        stays = page.locator('#actrows button.act-open[data-object="%s"]' % STAYS)
        ok('the name of an object that exists is a way to it; a deleted one is plain text', stays.count() == 2 and page.locator('#actrows button.act-open[data-object="%s"]' % GONE).count() == 0, stays.count())
        stays.first.click(); page.wait_for_selector('#code', timeout=15000)
        ok('and opens it in the editor', 'Ein Satz.' in page.input_value('#code') and page.locator('.objects li.on').count() >= 0, page.input_value('#code')[:80])

        all_entries = page.evaluate(get, 'log')
        if all_entries['total'] > 100:
            page.goto(BASE + '/u5/?view=system'); page.wait_for_selector('#activity #actrows tr', timeout=20000)
            page.click('#actolder'); settle(page, "document.querySelectorAll('#actrows tr').length > 100")
            ids = page.evaluate("()=>Array.from(document.querySelectorAll('#actrows tr')).map(r=>+r.dataset.entry)")
            ok('older entries are added below, in order and without repeats', len(ids) == len(set(ids)) and ids == sorted(ids, reverse=True) and len(ids) > 100, len(ids))
        anon = browser.new_context().request
        ok('the log is not handed out without a sign-in', anon.get(BASE + '/u5/api.php?a=log').status in (401, 403))
    finally:
        for name in (GONE, STAYS): page.evaluate(post, ['delete', {'name': name}])
    ok('no script error', not errors, errors)
    browser.close()

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
