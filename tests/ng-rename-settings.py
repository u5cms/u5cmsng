#!/usr/bin/env python3
"""What Rename changes besides the references of the notation: typed addresses, and form records.

    python3 tests/ng-rename-settings.py NG_URL DOCROOT

A page is renamed in the NG backend twice, on a site in the NG notation. A second page refers
to it in three ways: by a link of the notation, by addresses typed in HTML (index.php?c=…,
?c=…, r/name/name_…), and by the bare word in a sentence. A form written as field lines leads
to it after sending, and a record of that form names it as well.

  as supplied ($ignoremanualfullpaths='no')        the link and the typed addresses follow;
                                                   the word and the record stay
  $ignoremanualfullpaths='yes' and
  $alsorenamelinksinformdatadatacsv='yes'          the link follows, the typed addresses stay;
                                                   in the record the reference in brackets follows

DOCROOT/config.php gets the settings at its end for the time of the test and is restored.
The test makes pages, a form and records of its own (zztr…) and removes them. Needs Playwright.
"""
import sys, time
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright

if len(sys.argv) < 3: sys.exit(__doc__)
BASE, ROOT = sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/')
CONFIG = ROOT + '/config.php'
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:700]))

tag = str(int(time.time()))[-5:]
original = open(CONFIG, encoding='latin-1').read()
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
get = "q=>fetch('api.php?a='+q,{credentials:'same-origin'}).then(r=>r.json())"
obj = "n=>fetch('api.php?a=object&name='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.object)"

def settings(extra):
    with open(CONFIG, 'w', encoding='latin-1') as f: f.write(original.rstrip() + "\n" + extra + "\n")
    time.sleep(3)       # a PHP that caches its scripts looks at a file again after two seconds

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB'); page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li', timeout=15000)
    notation0 = page.evaluate(get, 'boot')['notation']
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li', timeout=15000)
    made = []
    try:
        for n, (manual, records) in enumerate((('no', False), ('yes', True))):
            OLD, NEW, REF, FORM = 'zztro%d%s' % (n, tag), 'zztrn%d%s' % (n, tag), 'zztrr%d%s' % (n, tag), 'zztrf%d%s' % (n, tag)
            made += [OLD, NEW, REF, FORM]
            settings("$ignoremanualfullpaths='%s';%s" % (manual, "$alsorenamelinksinformdatadatacsv='yes';" if records else ''))
            page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li', timeout=15000)
            def ref(name, link):
                return (f"# Verweise\n\n[[{link}|Zur Zielseite]]\n\n:::html\n<p><a class=\"typed\" href=\"index.php?c={name}&l=de\">getippt</a> <a class=\"short\" href='?c={name}'>kurz</a> "
                        f"<img alt=\"\" src=\"r/{name}/{name}_1.png\"></p>\n:::\n\nDas Wort {OLD} im Satz bleibt.\n")
            for name, text in ((OLD, '# Ziel\nHier ist das Ziel ' + tag + '.'), (REF, ref(OLD, OLD)), (FORM, '# Form\n:::form\n:::fields\nthanks = ' + OLD + '\nmail: none\nName*: text\nSend: submit\n:::\n:::')):
                page.evaluate(post, ['create', {'name': name, 'typ': 'p'}])
                saved = page.evaluate(post, ['save', {'name': name, 'lastmut': page.evaluate(obj, name)['lastmut'], 'fields': {'content_1': text}}])
                if not saved.get('ok'): sys.exit('could not save %s: %s' % (name, saved))
            answer = lambda name, link: f'siehe index.php?c={name}&l=de und [Seite:{link}]'
            browser.new_context().request.post(BASE + '/formsave.php?n=' + FORM + '&l=en', data=urlencode({'thanks': OLD, 'in2my': 'off', 'em2cu': 'off', 'em2me': 'off', 'name_mandatory': answer(OLD, OLD)}),
                                               headers={'Referer': BASE + '/index.php?c=' + FORM + '&l=en', 'Content-Type': 'application/x-www-form-urlencoded'})
            record = lambda: page.evaluate(get, 'records&form=' + FORM)['records'][0]['fields']['name_mandatory']
            if record() != answer(OLD, OLD): sys.exit('the record was not stored as sent: ' + record())

            page.goto(BASE + '/u5/?edit=' + OLD); page.wait_for_selector('.ed-bar h1', timeout=15000)
            page.locator('.menu > button').click(); page.locator('.menu-list button', has_text='Rename').first.click(); page.wait_for_selector('.modal #newname', timeout=10000)
            page.fill('#newname', NEW); page.locator('.modal button.primary').click()
            page.wait_for_function("n => !document.querySelector('.modal') && document.querySelector('.ed-bar h1') && document.querySelector('.ed-bar h1').textContent.indexOf(n) === 0", arg=NEW, timeout=40000)
            text = page.evaluate(obj, REF)['fields']['content_1']
            form = page.evaluate(obj, FORM)['fields']['content_1']
            ok('a form written as field lines that leads to the renamed page names the new one and is still field lines (%s)' % ('as supplied' if manual == 'no' else 'with both settings'), 'thanks = ' + NEW + '\n' in form and OLD not in form and ':::fields' in form and '<input' not in form, form)
            visitor = browser.new_context(locale='de-CH').new_page()
            visitor.goto(BASE + '/index.php?c=' + REF + '&l=de'); visitor.wait_for_selector('#content a.typed', timeout=15000)
            visitor.click('#content a.typed'); visitor.wait_for_load_state('networkidle')
            arrives = 'Hier ist das Ziel ' + tag in visitor.locator('body').inner_text()
            if manual == 'no':
                ok('as supplied, the link of the notation and the addresses typed in HTML follow the new name; the bare word stays', text == ref(NEW, NEW), text)
                ok('the typed link leads a visitor to the renamed page', arrives, visitor.url)
                ok('and a form record that names the page is left as it was sent', record() == answer(OLD, OLD), record())
            else:
                ok('with $ignoremanualfullpaths="yes" the link of the notation follows, the typed addresses keep the old name', text == ref(OLD, NEW), text)
                ok('the typed link still leads a visitor to the renamed page, by the old address of the renamed page', arrives, visitor.url)
                ok('with $alsorenamelinksinformdatadatacsv="yes" the reference in brackets inside a record follows; a typed address there stays under the first setting', record() == answer(OLD, NEW), record())
            visitor.context.close()
    finally:
        with open(CONFIG, 'w', encoding='latin-1') as f: f.write(original)
        time.sleep(3)
        for name in made:
            for r in (page.evaluate(get, 'records&form=' + name).get('records') or []): page.evaluate(post, ['record', {'id': r['id'], 'status': 9}])
            page.evaluate(post, ['delete', {'name': name}])
            try: page.evaluate(post, ['redirectremove', {'old': name}])   # the old address of a test object goes with it
            except Exception: pass
        if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
    ok('config.php is as it was', open(CONFIG, encoding='latin-1').read() == original)
    ok('no script error', not errors, errors[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
