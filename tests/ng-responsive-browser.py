#!/usr/bin/env python3
"""
Responsive layout of u5CMS NG in a real browser.

  tests/ng-responsive-browser.py NG_URL CLASSIC_URL --db DATABASE [--dbuser USER] [--shots DIR]

NG_URL and CLASSIC_URL serve the same database (classic 12.10.48 and NG), the
object cssresponsive says "on" and the comparison corpus is loaded.

Checked:
  * every page at ten widths from 320 to 1347 pixels: nothing sticks out of
    the window, neither the page nor any element in it;
  * at 1440 and 1347 pixels the NG page is pixel-identical to the classic page;
  * the navigation bar without JavaScript: opens, lists every link of the
    wide navigation, links are large enough to tap, a link leads to its page;
  * keyboard: Space and Enter open, Escape closes, the state is announced;
  * the bar stays at the top while scrolling, the open navigation fills the
    window and the page behind it does not scroll;
  * no request leaves for the helper script of the classic mobile view;
  * wide content (table, preformatted text, long words, wide fields);
  * the visitor's choice "desktop view" and the way back;
  * a page with id="nevermobile" stays as it was;
  * "off" in cssresponsive brings the classic mobile script back;
  * print: no navigation bar.
"""
import asyncio, io, subprocess, sys
from playwright.async_api import async_playwright
from PIL import Image, ImageChops

args = sys.argv[1:]
NG, CLASSIC = args[0].rstrip('/'), args[1].rstrip('/')
opt = {args[i]: args[i + 1] for i in range(2, len(args) - 1, 2)}
DB, DBUSER, SHOTS = opt['--db'], opt.get('--dbuser', ''), opt.get('--shots')

passed = failed = 0
def check(ok, what, detail=''):
    global passed, failed
    if ok: passed += 1; print('PASS', what)
    else: failed += 1; print('FAIL', what, detail)

def sql(q):
    cmd = ['mariadb', '-N'] + (['-u' + DBUSER, '-h127.0.0.1'] if DBUSER else []) + [DB, '-e', q]
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout

names = sql("SELECT name FROM resources WHERE deleted=0 AND typ='p' AND name NOT LIKE '!%' AND name NOT IN "
            "('navigation','right','footer','slogan','skiplinks','search','languages','meta','zznevermobile') ORDER BY name").split()
pages = [f'c={n}' for n in names] + ['c=_search&q=Schuh', 'c=_sitemap', 'c=_login']
langs = [l for l in sql('SELECT lan1na,lan2na,lan3na,lan4na,lan5na FROM languages').split() if l and l != 'NULL']
L = langs[0]
# The stock design is fluid at every width. A site whose own mobile styles were translated has its
# small-screen layout below the breakpoint and its unchanged wide layout above; what such a site
# pushed out of the column with negative margins is cut off at the edge, as it was before.
rules = sql("SELECT content_1 FROM resources WHERE name='cssresponsive' AND deleted=0")
STOCK = '1346px' in rules
BP = int(rules.split('breakpoint:')[1].split('px')[0])

OVERFLOW = """() => {
  const vw = document.documentElement.clientWidth, out = [];
  for (const el of document.querySelectorAll('SCOPE')) {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || cs.position === 'fixed') continue;
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    let p = el.parentElement, framed = false;                 // inside a frame that scrolls by itself (table, album)
    while (p && p !== document.body) { const o = getComputedStyle(p).overflowX; if (o === 'auto' || o === 'scroll' || o === 'hidden') { framed = true; break; } p = p.parentElement; }
    if (framed) continue;
    if (r.right > vw + 1 || r.left < -1) out.push(el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + ' ' + Math.round(r.left) + '..' + Math.round(r.right));
  }
  return {sw: document.documentElement.scrollWidth, vw, out: out.slice(0, 5)};
}"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()

        # ---- nothing sticks out, at any width ---------------------------------
        widths = [320, 360, 414, 600, 768, 999, 1000, 1140, 1141, 1346] if STOCK else [320, 360, 414, 600, 768, BP]
        audit = OVERFLOW.replace('SCOPE', 'body *' if STOCK else '#content *, #u5r-bar *, #u5r-nav *')
        views = bad = 0
        for w in widths:
            ctx = await b.new_context(viewport={'width': w, 'height': 800}); page = await ctx.new_page()
            for q in pages:
                for l in (langs if w == 360 else [L]):
                    await page.goto(f'{NG}/index.php?{q}&l={l}', wait_until='load'); views += 1
                    r = await page.evaluate(audit)
                    if r['sw'] > r['vw'] or r['out']:
                        bad += 1; print('     ', w, q, l, r)
            await ctx.close()
        check(bad == 0, f'{views} page views at widths {widths[0]}-{widths[-1]}: ' + ('nothing sticks out of the window' if STOCK else 'the window does not scroll sideways, content and navigation fit (translated site styles)'), f'{bad} with overflow')

        # ---- wide windows: pixel-identical to the classic page -----------------
        for w in (1440, 1347):
            ctx = await b.new_context(viewport={'width': w, 'height': 900}); page = await ctx.new_page()
            # Neither side may depend on the network (web fonts) or on the time of day.
            await ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith(('http://127.0.0.1', 'data:')) else route.abort())
            same = diff = 0
            # Search and sitemap show the state of each installation's search index; their markup is
            # compared by tests/compare-frontend.py.
            for q in [x for x in pages if 'sitemap' not in x and '_search' not in x]:
                shots = []
                # Both servers share the browser's cookies (same host): a first visit to each
                # puts form and session cookies in place before the pages are photographed.
                for base in (CLASSIC, NG): await page.goto(f'{base}/index.php?{q}&l={L}', wait_until='load')
                for base in (CLASSIC, NG):
                    await page.goto(f'{base}/index.php?{q}&l={L}', wait_until='networkidle')
                    await page.add_style_tag(content='#u5clkycrnr{display:none!important} *{caret-color:transparent!important} audio,video{visibility:hidden!important}')   # players draw their loading state
                    await page.evaluate('document.fonts.ready')
                    # a page is photographed once it has stopped changing
                    last = None
                    for _ in range(12):
                        await page.wait_for_timeout(150)
                        now = await page.screenshot(full_page=True)
                        if now == last: break
                        last = now
                    shots.append(Image.open(io.BytesIO(now)).convert('RGB'))
                a, c = shots
                if a.size == c.size and ImageChops.difference(a, c).getbbox() is None: same += 1
                else:
                    diff += 1; box = ImageChops.difference(a, c).getbbox() if a.size == c.size else None
                    print('     ', w, q, 'sizes', a.size, c.size, 'difference in', box)
                    if SHOTS: a.save(f'{SHOTS}/diff-{w}-{q.replace("=", "_").replace("&", "_")}-classic.png'); c.save(f'{SHOTS}/diff-{w}-{q.replace("=", "_").replace("&", "_")}-ng.png')
            check(diff == 0, f'{same} pages at {w}px are pixel-identical to the classic pages', f'{diff} differ')
            await ctx.close()

        # ---- the navigation bar without JavaScript ----------------------------
        ctx = await b.new_context(viewport={'width': 360, 'height': 740}, java_script_enabled=False, has_touch=True, is_mobile=True)
        page = await ctx.new_page()
        requests = []
        page.on('request', lambda r: requests.append(r.url))
        await page.goto(f'{NG}/index.php?c={names[0]}&l={L}', wait_until='load')
        html = await page.content()
        check('class="u5r' in html and 'jsmobilespecific' not in html, 'page carries the responsive class and no classic mobile script')
        check('<meta name="theme-color" content="#fafafa" media="(max-width: %dpx)">' % BP in html, 'the browser bars take the colour of the navigation bar (theme-color) on small screens')
        check(not any('jsmobilegeneral' in u or 'yuba.ch/r/' in u for u in requests), 'no request for the classic mobile helper', str([u for u in requests if 'yuba' in u]))
        check(await page.locator('#u5r-bar').is_visible() and not await page.locator('#u5r-nav').is_visible(), 'without JavaScript: bar visible, navigation closed')
        check(not await page.locator('#navLeft, #navLeftSubTop, #navTop').first.is_visible(), 'the wide navigation is hidden')
        await page.locator('#u5r-bar label').tap()
        check(await page.locator('#u5r-nav').is_visible(), 'without JavaScript: a tap on the bar opens the navigation')
        wide = await page.locator('#navLeft a, #navLeftSubTop a').count()
        inbar = await page.locator('#u5r-nav ul a').count()
        check(wide > 0 and wide == inbar, f'the navigation lists all {wide} links of the wide navigation', f'{inbar} of {wide}')
        heights = await page.locator('#u5r-nav a:visible, #u5r-nav label:visible').evaluate_all('els => els.map(e => e.getBoundingClientRect().height)')
        check(heights and min(heights) >= 44, f'{len(heights)} visible links and switches are at least 44px high', str(heights))
        # every level is within reach without loading a page: a closed branch opens in place
        closed = page.locator('#u5r-nav .u5r-sub:not(:checked) + label:visible')
        if await closed.count():
            before = await page.locator('#u5r-nav ul a:visible').count()
            for _ in range(12):
                if not await closed.count(): break
                await closed.first.tap()
            after = await page.locator('#u5r-nav ul a:visible').count()
            check(after > before and after == inbar, f'switches open the closed branches in place: all {inbar} links within reach', f'{before} -> {after} of {inbar}')
        head = await page.locator('#languages a').evaluate_all('els => els.filter(e => e.textContent.trim()).length')
        row = await page.locator('#u5r-langs a:visible').count()
        check(head == row and (row == 0 or min(await page.locator('#u5r-langs a').evaluate_all('els => els.map(e => e.getBoundingClientRect().height)')) >= 44), f'the navigation offers the {row} other languages as buttons', f'{row} of {head}')
        bar = await page.locator('#u5r-bar').bounding_box(); nav = await page.locator('#u5r-nav').bounding_box()
        check(abs(nav['y'] - (bar['y'] + bar['height'])) <= 1 and nav['width'] >= 359 and nav['y'] + nav['height'] >= 739, 'the open navigation fills the window below the bar', str(nav))
        if SHOTS: await page.screenshot(path=f'{SHOTS}/responsive-nav-open.png')
        target = await page.locator('#u5r-nav ul a:visible').nth(1).get_attribute('href')
        async with page.expect_navigation(): await page.locator('#u5r-nav ul a:visible').nth(1).tap()
        check(target.split('c=')[1].split('&')[0] in page.url and not await page.locator('#u5r-nav').is_visible(), 'a link leads to its page, where the navigation is closed again')
        await page.locator('#u5r-bar label').tap(); await page.locator('#u5r-bar label').tap()
        check(not await page.locator('#u5r-nav').is_visible(), 'a second tap closes the navigation')
        async with page.expect_navigation(): await page.locator('#u5r-search').tap()
        check('c=_search' in page.url and await page.locator('#content form, #content input').count() > 0, 'the magnifier leads to the search page')
        await ctx.close()

        # ---- with JavaScript: keyboard, state, scrolling -----------------------
        ctx = await b.new_context(viewport={'width': 390, 'height': 760}); page = await ctx.new_page()
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        await page.goto(f'{NG}/index.php?c={names[0]}&l={L}', wait_until='load')
        t = page.locator('#u5r-toggle')
        await t.focus()
        check(await t.get_attribute('aria-expanded') == 'false' and await t.get_attribute('role') == 'button', 'the bar announces a closed button')
        await page.keyboard.press('Space')
        check(await page.locator('#u5r-nav').is_visible() and await t.get_attribute('aria-expanded') == 'true', 'Space opens; the state is announced as expanded')
        check(await page.evaluate('getComputedStyle(document.documentElement).overflowY') == 'hidden', 'the page behind the open navigation does not scroll')
        behind = "[...document.body.children].filter(c => !['u5r-toggle','u5r-bar','u5r-nav'].includes(c.id) && c.tagName !== 'SCRIPT')"
        check(await page.evaluate(behind + ".every(c => c.inert)") and not await page.evaluate("document.getElementById('u5r-nav').inert"), 'the page behind the open navigation is out of reach for Tab and screen readers')
        await page.keyboard.press('Escape')
        check(not await page.locator('#u5r-nav').is_visible() and await t.get_attribute('aria-expanded') == 'false' and await page.evaluate('document.activeElement.id') == 'u5r-toggle', 'Escape closes and keeps the focus on the bar')
        check(await page.evaluate(behind + ".every(c => !c.inert)"), 'and the page is within reach again')
        await page.keyboard.press('Space'); await page.set_viewport_size({'width': 1440, 'height': 760}); await page.wait_for_timeout(200)
        check(not await t.is_checked() and await page.evaluate(behind + ".every(c => !c.inert)"), 'a window that grows wide while the navigation is open closes it and frees the page')
        await page.set_viewport_size({'width': 390, 'height': 760}); await t.focus()
        await page.keyboard.press('Enter')
        check(await page.locator('#u5r-nav').is_visible(), 'Enter opens')
        await page.keyboard.press('Tab')
        check(await page.evaluate('!!document.activeElement.closest("#u5r-bar, #u5r-nav")'), 'Tab moves on into the bar and the navigation')
        await page.keyboard.press('Escape')
        long_page = next((n for n in names if n in ('start', 'formatexamples')), names[0])
        await page.goto(f'{NG}/index.php?c={long_page}&l={L}', wait_until='load')
        await page.evaluate('window.scrollTo(0, 700)'); await page.wait_for_timeout(100)
        box = await page.locator('#u5r-bar').bounding_box()
        check(await page.evaluate('window.scrollY') > 300 and abs(box['y']) <= 1, 'the bar stays at the top while the page scrolls', str(box))
        await page.locator('#u5r-bar label').click()
        nav = await page.locator('#u5r-nav').bounding_box()
        check(abs(nav['y'] - box['height']) <= 1 and nav['y'] + nav['height'] >= 759, 'opened in mid-page, the navigation fills the window')
        if SHOTS: await page.screenshot(path=f'{SHOTS}/responsive-nav-midpage.png')
        check(not errors, 'no script errors', str(errors))

        # ---- wide content ------------------------------------------------------
        await page.goto(f'{NG}/index.php?c=zzwide&l={L}', wait_until='load')
        r = await page.evaluate("""() => { const vw = document.documentElement.clientWidth, q = id => document.getElementById(id), b = id => q(id).getBoundingClientRect();
            return {table: [q('widetable').scrollWidth, q('widetable').clientWidth, getComputedStyle(q('widetable')).overflowX, b('widetable').right <= vw],
                    pre: b('widepre').right <= vw && q('widepre').scrollWidth <= q('widepre').clientWidth + 1, word: b('longword').right <= vw && q('longword').scrollWidth <= q('longword').clientWidth + 1,
                    field: b('widefield').right <= vw, select: b('wideselect').right <= vw} }""")
        check(r['table'][0] > r['table'][1] and r['table'][2] == 'auto' and r['table'][3], 'a wide table scrolls in its own frame', str(r['table']))
        check(r['pre'] and r['word'], 'preformatted text and long words wrap inside the column', str(r))
        check(r['field'] and r['select'], 'wide fields and selects end at the column', str(r))
        if SHOTS: await page.screenshot(path=f'{SHOTS}/responsive-wide.png', full_page=True)

        # ---- print -------------------------------------------------------------
        await page.emulate_media(media='print')
        check(not await page.locator('#u5r-bar').is_visible(), 'print: no navigation bar')
        await page.emulate_media(media='screen')

        # ---- a page that must never be converted --------------------------------
        await page.goto(f'{NG}/index.php?c=zznevermobile&l={L}', wait_until='load')
        html = await page.content()
        check('u5r' not in html and await page.locator('#navLeft, #navLeftSubTop').first.is_visible(), 'a page with id="nevermobile" keeps the wide layout')

        # ---- the visitor chooses the desktop view --------------------------------
        await page.goto(f'{NG}/index.php?c={names[0]}&l={L}', wait_until='load')
        await page.locator('#u5r-bar label').click()
        async with page.expect_navigation(): await page.locator('#u5r-tools a').click()
        check('mobile=off' in page.url and await page.locator('#u5r-bar').count() == 0 and 'class="u5r' not in await page.content(), 'the link "desktop view" shows the wide layout')
        await page.goto(f'{NG}/index.php?c={names[1]}&l={L}', wait_until='load')
        check(await page.locator('#u5r-bar').count() == 0 and await page.locator('#u5r-mobile').is_visible(), 'the choice holds on the next page, with a way back')
        async with page.expect_navigation(): await page.locator('#u5r-mobile').click()
        check(await page.locator('#u5r-bar').is_visible(), 'the way back returns to the responsive layout')
        await page.goto(f'{NG}/index.php?c={names[0]}&l={L}', wait_until='load')
        check(await page.locator('#u5r-bar').is_visible(), 'and stays there')
        await ctx.close()

        # ---- "off" brings the classic mobile script back -------------------------
        ctx = await b.new_context(viewport={'width': 360, 'height': 740}); page = await ctx.new_page()
        await ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('http://127.0.0.1') else route.abort())
        sql("UPDATE resources SET content_1=REPLACE(content_1,'u5ng-responsive: on','u5ng-responsive: off') WHERE name='cssresponsive'")
        try:
            await page.goto(f'{NG}/index.php?c={names[0]}&l={L}', wait_until='domcontentloaded')
            html = await page.content()
            check('jsmobilespecific' in html and 'u5r' not in html, '"off" in cssresponsive: the page is sent as before, with the classic mobile script')
        finally:
            sql("UPDATE resources SET content_1=REPLACE(content_1,'u5ng-responsive: off','u5ng-responsive: on') WHERE name='cssresponsive'")
        await page.goto(f'{NG}/index.php?c={names[0]}&l={L}', wait_until='domcontentloaded')
        check('class="u5r' in await page.content(), '"on" again: responsive')
        await ctx.close()

        if SHOTS:
            for w, name in ((390, 'phone'), (820, 'tablet'), (1180, 'small-laptop')) if STOCK else ((390, 'phone-translated'),):
                ctx = await b.new_context(viewport={'width': w, 'height': 900}); page = await ctx.new_page()
                await page.goto(f'{NG}/index.php?c={long_page}&l={L}', wait_until='load'); await page.wait_for_timeout(200)
                await page.screenshot(path=f'{SHOTS}/responsive-{name}.png'); await ctx.close()
        await b.close()
    print(f'--- {passed} passed, {failed} failed ---')
    sys.exit(1 if failed else 0)

asyncio.run(main())
