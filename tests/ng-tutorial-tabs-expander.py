#!/usr/bin/env python3
"""
The tutorials "Tabs on a page" and "A list with expandable items and a button
for all", carried out on NG in the NG notation.

    python3 tests/ng-tutorial-tabs-expander.py NG_URL [SHOTS_DIR]

NG_URL is a scratch installation with the standard seed and the backend
account Temp (the test switches the texts to the NG notation and back).
The page it creates starts with "zzt" and is deleted at the end.
"""
import os, sys, time
from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip('/')
SHOTS = sys.argv[2] if len(sys.argv) > 2 else None
checks = []
def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:500]))
def shot(page, name):
    if SHOTS: os.makedirs(SHOTS, exist_ok=True); page.screenshot(path=os.path.join(SHOTS, name + '.png'))

PAGE = 'zzttabs' + str(int(time.time()))[-5:]
SOURCE = """# Composers
:::tab Beethoven
Born in **Bonn**.
:::
:::tab Mozart
Born in Salzburg.
:::

:::tab Haydn
Born in Rohrau.
:::

## Questions
:expandall[Open all|Close all]
:::details Where is the concert?
In the town hall.
:::
:::details When does it start?
At eight.
It ends at ten.
:::"""
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 860}, locale='en-GB')
    page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    page.evaluate(post, ['create', {'name': PAGE, 'typ': 'p'}])
    page.goto(BASE + '/u5/?edit=' + PAGE); page.wait_for_selector('#code', timeout=15000)
    page.fill('#code', SOURCE); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
    stored = page.evaluate("n=>fetch('api.php?a=object&raw=1&name='+n,{credentials:'same-origin'}).then(r=>r.json())", PAGE)['object']['fields']['content_1'].replace('\r\n', '\n')
    ok('the tabs are stored the way the tutorial writes them', '[?:]Beethoven???Born in [b]Bonn[/].[:?]\\¶\n[?:]Mozart???' in stored and '[:?]\\¶\n\\¶\n[?:]Haydn???' in stored, stored[:300])
    ok('the expandable items are stored the way the tutorial writes them', '¶[??:]Where is the concert? ???In the town hall.[:??]' in stored, stored[-400:])
    page.wait_for_timeout(1200); shot(page, 'x1-editor')

    v = browser.new_context(viewport={'width': 1100, 'height': 760}).new_page(); verr = []
    v.on('pageerror', lambda e: verr.append(str(e)))
    v.goto(BASE + '/index.php?c=' + PAGE + '&l=de'); v.wait_for_selector('#content', timeout=15000)
    tabs = v.locator('#content a.showblockinactivetab, #content a.showblockactivetab')
    tops = [round(tabs.nth(i).bounding_box()['y']) for i in range(tabs.count())]
    ok('tabs: three titles in one row', tabs.count() == 3 and max(tops) - min(tops) <= 2, tops)
    panel = lambda text: v.locator('#content .showblockdivinner', has_text=text)
    ok('tabs: closed at first', not panel('Bonn').is_visible() and not panel('Salzburg').is_visible())
    v.locator('#content a', has_text='Mozart').click(); v.wait_for_timeout(300)
    ok('tabs: a title opens its text', panel('Salzburg').is_visible() and not panel('Bonn').is_visible())
    v.locator('#content a', has_text='Beethoven').click(); v.wait_for_timeout(300)
    ok('tabs: another title replaces it, with its formatting', panel('Bonn').is_visible() and not panel('Salzburg').is_visible() and panel('Bonn').locator('.bold', has_text='Bonn').count() == 1)
    shot(v, 'x2-tabs')

    item = lambda text: v.locator('#content .showblock2divinner', has_text=text)
    titles = v.locator('#content a.showblock2inactivetab, #content a.showblock2activetab')
    ys = [round(titles.nth(i).bounding_box()['y']) for i in range(titles.count())]
    ok('expandable items: two titles, one below the other, closed', titles.count() == 2 and ys[1] > ys[0] + 5 and not item('town hall').is_visible() and not item('At eight').is_visible(), ys)
    v.locator('#content a', has_text='When does it start?').click(); v.wait_for_timeout(300)
    ok('expandable items: a title opens its own text only', item('At eight').is_visible() and not item('town hall').is_visible())
    button = v.locator('button.u5expandall')
    ok('the button for all shows its first label', button.count() == 1 and button.inner_text() == 'Open all' and button.get_attribute('aria-expanded') == 'false')
    button.click(); v.wait_for_timeout(300)
    ok('it opens all items and changes its label', item('town hall').is_visible() and item('At eight').is_visible() and button.inner_text() == 'Close all' and button.get_attribute('aria-expanded') == 'true')
    shot(v, 'x3-all-open')
    button.click(); v.wait_for_timeout(300)
    ok('and closes them all again', not item('town hall').is_visible() and not item('At eight').is_visible() and button.inner_text() == 'Open all')
    v.locator('button.u5expandall').focus(); v.keyboard.press('Enter'); v.wait_for_timeout(300)
    ok('the button works from the keyboard', item('town hall').is_visible())
    ok('no JavaScript errors on the page', not verr, verr[:3])

    page.goto(BASE + '/u5/?edit=' + PAGE); page.wait_for_selector('#code')
    ok('the text is still there as typed', page.input_value('#code') == SOURCE, page.input_value('#code')[:200])
    page.evaluate(post, ['delete', {'name': PAGE}])
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
    ok('no JavaScript errors in the backend', not errors, errors[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print(f'--- {len(checks) - len(failed)} passed, {len(failed)} failed ---')
sys.exit(1 if failed else 0)
