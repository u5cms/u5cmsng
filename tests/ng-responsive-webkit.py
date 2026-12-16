#!/usr/bin/python3.12
"""
Responsive layout of u5CMS NG in WebKit (WebKitGTK), the engine family of Safari.

  xvfb-run -a -s "-screen 0 1920x1400x24" python3.12 tests/ng-responsive-webkit.py NG_URL CLASSIC_URL --db DATABASE [--dbuser USER] [--shots DIR]

Needs the system packages gir1.2-webkit2-4.1, python3-gi, python3-gi-cairo and
xvfb. tests/ng-responsive-browser.py runs the same questions in Chromium with
real touch and keyboard input; here a second engine answers the ones that
depend on how an engine implements CSS: does anything stick out, does the bar
stick, do the switches work without page scripts, is the wide page unchanged.
"""
import json, subprocess, sys
import gi
gi.require_version('Gtk', '3.0'); gi.require_version('WebKit2', '4.1')
from gi.repository import Gtk, GLib, WebKit2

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
L = [l for l in sql('SELECT lan1na,lan2na,lan3na,lan4na,lan5na FROM languages').split() if l and l != 'NULL'][0]
rules = sql("SELECT content_1 FROM resources WHERE name='cssresponsive' AND deleted=0")
STOCK = '1346px' in rules
BP = int(rules.split('breakpoint:')[1].split('px')[0])

# Requests to other hosts (web fonts) end at once: the result must not depend on the network.
context = WebKit2.WebContext.get_default()
context.get_website_data_manager().set_network_proxy_settings(WebKit2.NetworkProxyMode.CUSTOM, WebKit2.NetworkProxySettings.new('http://127.0.0.1:9', ['127.0.0.1']))


class Window:
    """A WebKit window of a given width; page scripts can be switched off."""
    def __init__(self, width, height=800, scripts=True):
        self.view = WebKit2.WebView()
        self.view.get_settings().set_enable_javascript_markup(scripts)
        self.win = Gtk.OffscreenWindow(); self.win.set_default_size(width, height); self.win.add(self.view); self.win.show_all()

    def _wait(self, start, done, seconds=30):
        loop = GLib.MainLoop(); box = {}
        def finish(*a):
            box['r'] = done(*a)
            loop.quit()
        timer = GLib.timeout_add_seconds(seconds, lambda: (box.setdefault('timeout', True), loop.quit(), False)[2])
        start(finish); loop.run()
        if 'timeout' in box: raise RuntimeError('WebKit did not answer in time')
        GLib.source_remove(timer)
        return box.get('r')

    def pause(self, ms):
        loop = GLib.MainLoop(); GLib.timeout_add(ms, lambda: (loop.quit(), False)[1]); loop.run()

    def load(self, url):
        def start(finish):
            self._h = self.view.connect('load-changed', lambda v, e: finish() if e == WebKit2.LoadEvent.FINISHED else None)
            self.view.load_uri(url)
        self._wait(start, lambda *a: None)
        self.view.disconnect(self._h); self.pause(120)

    def js(self, body):
        code = 'JSON.stringify((function(){' + body + '})())'
        value = self._wait(lambda finish: self.view.evaluate_javascript(code, -1, None, None, None, lambda v, res, *_: finish(res)),
                           lambda res: self.view.evaluate_javascript_finish(res))
        return json.loads(value.to_string())

    def picture(self):
        s = self._wait(lambda finish: self.view.get_snapshot(WebKit2.SnapshotRegion.FULL_DOCUMENT, WebKit2.SnapshotOptions.NONE, None, lambda v, res, *_: finish(res)),
                       lambda res: self.view.get_snapshot_finish(res))
        return s, (s.get_width(), s.get_height(), bytes(s.get_data()))

    def close(self):
        self.win.destroy()


OVERFLOW = """
  var vw = document.documentElement.clientWidth, out = [];
  [].forEach.call(document.querySelectorAll('SCOPE'), function (el) {
    var cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden' || cs.position === 'fixed') return;
    var r = el.getBoundingClientRect(); if (!r.width || !r.height) return;
    for (var p = el.parentElement; p && p !== document.body; p = p.parentElement) { var o = getComputedStyle(p).overflowX; if (o === 'auto' || o === 'scroll' || o === 'hidden') return; }
    if (r.right > vw + 1 || r.left < -1) out.push(el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + ' ' + Math.round(r.left) + '..' + Math.round(r.right));
  });
  return {sw: document.documentElement.scrollWidth, vw: vw, inner: window.innerWidth, out: out.slice(0, 5)};
""".replace('SCOPE', 'body *' if STOCK else '#content *, #u5r-bar *, #u5r-nav *')

version = '%d.%d.%d' % (WebKit2.get_major_version(), WebKit2.get_minor_version(), WebKit2.get_micro_version())
print('WebKitGTK', version)

# ---- nothing sticks out, at any width ---------------------------------------
widths = [320, 390, 768, 999, 1000, 1140, 1346] if STOCK else [320, 390, 768, BP]
views = bad = 0
for w in widths:
    win = Window(w)
    for q in pages:
        win.load(f'{NG}/index.php?{q}&l={L}'); views += 1
        r = win.js(OVERFLOW)
        if r['inner'] != w or r['sw'] > r['vw'] or r['out']:
            bad += 1; print('     ', w, q, r)
    win.close()
check(bad == 0, f'{views} page views at widths {widths[0]}-{widths[-1]}: ' + ('nothing sticks out of the window' if STOCK else 'the window does not scroll sideways, content and navigation fit'), f'{bad} with overflow')

# ---- wide window: pixel-identical to the classic page -------------------------
win = Window(1440, 900)
MASK = "var s = document.createElement('style'); s.textContent = '#u5clkycrnr{display:none!important} *{caret-color:transparent!important} audio,video,iframe{visibility:hidden!important}'; document.head.appendChild(s); return true;"
same = diff = 0
for q in [x for x in pages if 'sitemap' not in x and '_search' not in x]:
    shots = []
    for base in (CLASSIC, NG): win.load(f'{base}/index.php?{q}&l={L}')          # cookies of both servers in place
    for base in (CLASSIC, NG):
        win.load(f'{base}/index.php?{q}&l={L}'); win.js(MASK)
        last = None
        for _ in range(10):
            win.pause(200); surface, now = win.picture()
            if now == last: break
            last = now
        shots.append((surface, now))
    if shots[0][1] != shots[1][1]:                                              # a page caught in mid-change is photographed once more
        print('      photographed again:', q)
        shots = []
        for base in (CLASSIC, NG):
            win.load(f'{base}/index.php?{q}&l={L}'); win.js(MASK); win.pause(1500); shots.append(win.picture())
    if shots[0][1] == shots[1][1]: same += 1
    else:
        diff += 1; print('     ', q, 'sizes', shots[0][1][:2], shots[1][1][:2])
        if SHOTS:
            for (surface, _), side in zip(shots, ('classic', 'ng')): surface.write_to_png(f'{SHOTS}/webkit-{q.replace("=", "_").replace("&", "_")}-{side}.png')
check(diff == 0, f'{same} pages at 1440px are pixel-identical to the classic pages', f'{diff} differ')
win.close()

# ---- the navigation without page scripts ---------------------------------------
STATE = """
  var d = function (id) { var e = document.getElementById(id); return e ? getComputedStyle(e).display : null; };
  var bar = document.getElementById('u5r-bar'), nav = document.getElementById('u5r-nav');
  return {bar: d('u5r-bar'), nav: d('u5r-nav'), wide: ['navLeft', 'navLeftSubTop', 'navTop'].map(d).filter(function (x) { return x && x !== 'none'; }).length,
          scripted: document.getElementById('u5r-toggle').getAttribute('role'), barTop: Math.round(bar.getBoundingClientRect().top), barBottom: Math.round(bar.getBoundingClientRect().bottom),
          navBox: [Math.round(nav.getBoundingClientRect().top), Math.round(nav.getBoundingClientRect().bottom), Math.round(nav.getBoundingClientRect().width)],
          links: nav.querySelectorAll('ul a').length, shown: [].filter.call(nav.querySelectorAll('ul a'), function (a) { return a.getBoundingClientRect().height > 0; }).length,
          low: [].filter.call(nav.querySelectorAll('a, label'), function (a) { var h = a.getBoundingClientRect().height; return h > 0 && h < 44; }).length,
          rootOverflow: getComputedStyle(document.documentElement).overflowY, bodyClip: getComputedStyle(document.body).overflowX, scrollY: Math.round(window.scrollY), vh: window.innerHeight, vw: window.innerWidth};
"""
long_page = next((n for n in names if n in ('start', 'formatexamples')), names[0])
win = Window(390, 760, scripts=False)
win.load(f'{NG}/index.php?c={long_page}&l={L}')
s = win.js(STATE)
check(s['scripted'] is None, 'page scripts are off in this window')
check(s['bar'] == 'flex' and s['nav'] == 'none' and s['wide'] == 0, 'without scripts: bar visible, navigation closed, wide navigation hidden', s)
win.js("document.querySelector('#u5r-bar label').click(); return true;"); win.pause(150)
o = win.js(STATE)
check(o['nav'] == 'block' and abs(o['navBox'][0] - o['barBottom']) <= 1 and o['navBox'][1] >= o['vh'] - 1 and o['navBox'][2] >= o['vw'] - 1, 'activating the label opens the navigation, which fills the window below the bar', o)
check(o['low'] == 0, 'links and switches are at least 44px high', o['low'])
check(o['rootOverflow'] == 'hidden', 'the page behind the open navigation does not scroll (:has)', o['rootOverflow'])
win.js("[].forEach.call(document.querySelectorAll('#u5r-nav .u5r-sub'), function (c) { if (!c.checked) document.querySelector('label[for=' + c.id + ']').click(); }); return true;"); win.pause(150)
a = win.js(STATE)
check(a['links'] > 0 and a['shown'] == a['links'], f"the switches open every branch in place: all {a['links']} links within reach", a)
win.js("document.querySelector('#u5r-bar label').click(); return true;"); win.pause(100)
win.js("window.scrollTo(0, 700); return true;"); win.pause(200)
c = win.js(STATE)
check(c['nav'] == 'none' and c['scrollY'] > 300 and abs(c['barTop']) <= 1, 'closed again; the bar stays at the top while the page scrolls', c)
check(c['bodyClip'] in ('clip', 'hidden'), 'the column cuts off what a site pushes out of it', c['bodyClip'])
if SHOTS:
    win.js("window.scrollTo(0, 0); document.querySelector('#u5r-bar label').click(); return true;"); win.pause(200)
    win.picture()[0].write_to_png(f'{SHOTS}/webkit-navigation.png')
win.close()

# ---- with page scripts ------------------------------------------------------------
win = Window(390, 760)
win.load(f'{NG}/index.php?c={long_page}&l={L}')
win.js("document.querySelector('#u5r-bar label').click(); return true;"); win.pause(150)
r = win.js("var t = document.getElementById('u5r-toggle'); return {role: t.getAttribute('role'), expanded: t.getAttribute('aria-expanded'), inert: [].filter.call(document.body.children, function (c) { return c.inert; }).length, navInert: document.getElementById('u5r-nav').inert};")
check(r['role'] == 'button' and r['expanded'] == 'true' and r['inert'] > 0 and not r['navInert'], 'with scripts: the switch announces its state and the page behind the navigation is inert', r)
win.close()

win = Window(390, 760)
win.load(f'{NG}/index.php?c=zzwide&l={L}')
r = win.js("var vw = document.documentElement.clientWidth, q = function (id) { return document.getElementById(id); }, b = function (id) { return q(id).getBoundingClientRect(); };"
           "return {table: [q('widetable').scrollWidth > q('widetable').clientWidth, getComputedStyle(q('widetable')).overflowX, b('widetable').right <= vw], pre: b('widepre').right <= vw, word: b('longword').right <= vw && q('longword').scrollWidth <= q('longword').clientWidth + 1, field: b('widefield').right <= vw, select: b('wideselect').right <= vw};")
check(r['table'] == [True, 'auto', True] and r['pre'] and r['word'] and r['field'] and r['select'], 'wide table scrolls in its own frame; preformatted text, long words, fields and selects stay in the column', r)
win.close()

print(f'--- {passed} passed, {failed} failed (WebKitGTK {version}) ---')
sys.exit(1 if failed else 0)
