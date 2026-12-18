#!/usr/bin/env python3
"""What a visitor types into a form stays text wherever it is shown.

    python3 tests/ng-stored-input.py NG_URL MAIL_DIR

A visitor sends a form whose answers contain HTML with a script, an event handler, PHP, the
classic notation for raw HTML and for records, a formula for a spreadsheet and a header line
for an e-mail. The test then looks at every place that shows the answers: a page that lists
the records (as text, as a list, as a table), the search, Form data in the NG backend (list,
summary, message to the senders, CSV file), the classic view of the records and the e-mails of
the form. Nowhere may the answer run or become markup. MAIL_DIR is the folder in which a test
installation keeps its e-mails as *.eml. Needs Playwright (Chromium).
"""
import email, email.header, glob, os, re, sys, time
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright

if len(sys.argv) < 3: sys.exit(__doc__)
BASE, MAILS = sys.argv[1].rstrip('/'), sys.argv[2]
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:700]))

def mails(since):
    out = []
    for f in sorted(glob.glob(os.path.join(MAILS, '*.eml'))):
        if os.path.getmtime(f) < since: continue
        raw = open(f, 'rb').read(); m = email.message_from_bytes(raw)
        parts = [p for p in m.walk() if not p.is_multipart()]
        out.append({'to': str(email.header.make_header(email.header.decode_header(m['To'] or ''))), 'bcc': m['Bcc'], 'headers': [k.lower() for k in m.keys()],
                    'bodies': [(p.get_content_type(), (p.get_payload(decode=True) or b'').decode(p.get_content_charset() or 'utf-8', 'replace')) for p in parts]})
    return out

tag = str(int(time.time()))[-5:]
FORM, LIST = 'zztin' + tag, 'zztinlist' + tag
VISITOR, OFFICE = f'visitor{tag}@example.org', f'office{tag}@example.org'
NAME = '<img src=x onerror="window.pwn=1">Mallory' + tag
COMMENT = ('"><script>window.pwn=2</script> <?php echo "PWN".(6*7); ?> [h:]<b id="zzraw">raw</b>[:h] '
           '[name*|%s|ALL:dat] {{dat fields="name*" form="%s"}} <!-- hidden --> Ende%s' % (FORM, FORM, tag))
FORMULA = "=HYPERLINK(\"https://example.org\",\"click\")"
SUBJECTLINE = 'Betreff\r\nBcc: thief%s@example.org' % tag
form_src = f"""# Feedback
:::form
:::fields
thanks = thanks
ouremail = {OFFICE}
E-mail*: email as youremail
Name*: text
Comment: textarea
Sum: text
Topic: text
Send: submit
:::
:::"""
list_src = f"""# Stimmen
Als Text: {{{{dat fields="name*,comment" form="{FORM}" id="ALL" between=" sagt "}}}}

{{{{dat fields="name*,comment" form="{FORM}" id="ALL" list=" / "}}}}

{{{{dat fields="name*,comment,sum" form="{FORM}" id="ALL" table="Name,Kommentar,Summe"}}}}
"""
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
PROBE = "() => ({pwn: window.pwn === undefined ? null : window.pwn, raw: document.querySelectorAll('#zzraw').length, img: document.querySelectorAll('img[onerror]').length, scripts: [...document.scripts].filter(s => s.textContent.indexOf('window.pwn') >= 0).length})"
CLEAN = {'pwn': None, 'raw': 0, 'img': 0, 'scripts': 0}

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB', accept_downloads=True)
    page = ctx.new_page(); dialogs = []
    page.on('dialog', lambda d: (dialogs.append(d.message), d.dismiss()))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    try:
        for name, src in ((FORM, form_src), (LIST, list_src)):
            page.evaluate(post, ['create', {'name': name, 'typ': 'p'}])
            page.goto(BASE + '/u5/?edit=' + name); page.wait_for_selector('#code', timeout=15000)
            page.fill('#code', src); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
        t0 = time.time()
        anon = browser.new_context(locale='de-CH')
        body = urlencode({'thanks': 'thanks', 'ouremail': OFFICE, 'youremail_mandatory': VISITOR, 'name_mandatory': NAME, 'comment': COMMENT, 'sum': FORMULA, 'topic': SUBJECTLINE}, encoding='cp1252')
        sent = anon.request.post(BASE + '/formsave.php?n=' + FORM + '&l=de', data=body, headers={'Referer': BASE + '/index.php?c=' + FORM + '&l=de', 'Content-Type': 'application/x-www-form-urlencoded'})
        recs = page.evaluate("n=>fetch('api.php?a=records&form='+n,{credentials:'same-origin'}).then(r=>r.json())", FORM)
        ok('the answers are stored as they were typed', recs.get('total') == 1 and recs['records'][0]['fields'].get('name_mandatory') == NAME and 'window.pwn=2' in recs['records'][0]['fields'].get('comment', ''), [sent.status, recs.get('records', [{}])[0].get('fields') if recs.get('records') else recs])

        # ---- the page that lists the records
        ap = anon.new_page(); ap.on('dialog', lambda d: (dialogs.append(d.message), d.dismiss()))
        ap.goto(BASE + '/index.php?c=' + LIST + '&l=de'); ap.wait_for_selector('#content', timeout=15000); ap.wait_for_timeout(500)
        text = ap.locator('#content').inner_text(); probe = ap.evaluate(PROBE)
        ok('on a page, an answer with a script, an event handler and raw HTML is shown as text and does nothing', probe == CLEAN and text.count('Mallory' + tag) == 3 and '<img src=x' in text and '<script>window.pwn=2</script>' in text, [probe, text[:300]])
        ok('PHP in an answer is not run', 'PWN42' not in ap.content() and 'PWN' in text, text[:400])
        ok('the notation for records in an answer shows no records', text.count('Mallory' + tag) == 3 and '{{dat' in text or text.count('Mallory' + tag) == 3, text.count('Mallory' + tag))
        cells = ap.locator('#content table td').all_inner_texts()
        ok('in the table every answer has its cell', len(cells) == 3 and cells[0] == NAME and cells[2] == FORMULA, cells)
        page.evaluate("n=>fetch('../indexer.php?n='+n).then(r=>r.status)", LIST)
        ap.goto(BASE + '/index.php?c=_search&l=de&q=Ende' + tag); ap.wait_for_selector('#content', timeout=15000); ap.wait_for_timeout(500)
        probe = ap.evaluate(PROBE)
        ok('the search finds the page by a word of the answer and shows the excerpt as text', probe == CLEAN and ap.locator('#content a[href*="c=%s&"]' % LIST).count() > 0, [probe, ap.locator('#content').inner_text()[-200:]])
        ap.locator('#content a[href*="c=%s&"]' % LIST).first.click(); ap.wait_for_selector('#content', timeout=15000); ap.wait_for_timeout(1200)
        ok('and the page with the hit marked still does nothing', ap.evaluate(PROBE) == CLEAN, ap.evaluate(PROBE))

        # ---- Form data in the NG backend
        page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on'); page.click('.views button:nth-child(2)')
        page.wait_for_selector('[id="form-' + FORM + '"]', timeout=15000); page.locator('[id="form-' + FORM + '"]').click(); page.wait_for_function("t => document.querySelector('table.records tbody tr') && document.querySelector('table.records tbody').textContent.indexOf(t) > 0", arg='Mallory' + tag, timeout=15000)
        row = page.locator('table.records tbody tr').first.inner_text()
        ok('Form data lists the answers as text', page.evaluate(PROBE) == CLEAN and '<img src=x onerror' in row and 'Mallory' + tag in row, [page.evaluate(PROBE), row[:200]])
        page.click('#recsummary'); page.wait_for_selector('.summary, #formmain .card, #formmain section', timeout=15000); page.wait_for_timeout(500)
        ok('so does the summary', page.evaluate(PROBE) == CLEAN and 'Mallory' + tag in page.inner_text('#formmain'), page.evaluate(PROBE))
        page.click('#recmail'); page.wait_for_selector('#mail-message', timeout=15000)
        page.fill('#mail-from', f'Office <{OFFICE}>'); page.fill('#mail-subject', 'Danke [name*]'); page.fill('#mail-message', 'Guten Tag [name*]\nSie schrieben: [comment]\nMit freundlichen Grüssen')
        page.wait_for_function("document.getElementById('mailpv-subject') && document.getElementById('mailpv-subject').textContent.indexOf('Mallory') > 0", timeout=15000)
        frame = page.frame_locator('#mailbody'); inner = frame.locator('body').inner_html()
        ok('the message to the senders shows the answers as text, in a frame that runs no script', page.evaluate(PROBE) == CLEAN and '<script' not in inner.lower() and '<img' not in inner.lower() and page.get_attribute('#mailbody', 'sandbox') == ''
           and '<script>window.pwn=2</script>' in frame.locator('body').inner_text(), inner[:300])
        # test and send the message: what leaves has the answers as text in its HTML and in its plain text
        t1 = time.time(); page.click('#mailtest'); page.wait_for_function("document.getElementById('mailsend') && !document.getElementById('mailsend').disabled", timeout=30000)
        page.click('#mailsend'); page.wait_for_selector('.modal', timeout=10000); page.locator('.modal button.danger').click(); page.wait_for_selector('#mailsentnote', timeout=40000)
        out = []
        for _ in range(40):
            out = [m for m in mails(t1) if VISITOR in m['to']]
            if out: break
            time.sleep(0.25)
        h = [b for m in out for kind, b in m['bodies'] if kind == 'text/html']; tx = [b for m in out for kind, b in m['bodies'] if kind == 'text/plain']
        ok('the e-mail that leaves has the answers as text in its HTML', len(h) == 1 and '<script' not in h[0].lower() and '<img' not in h[0].lower() and '&lt;script&gt;window.pwn=2&lt;/script&gt;' in h[0], h[0][:400] if h else out)
        ok('and readable in its plain text', len(tx) == 1 and '<script>window.pwn=2</script>' in tx[0] and '&lt;' not in tx[0], tx[0][:400] if tx else out)
        made = [j['id'] for j in page.evaluate("n=>fetch('api.php?a=mailing&form='+n,{credentials:'same-origin'}).then(r=>r.json())", FORM).get('jobs', [])][:1]
        for j in made: page.evaluate(post, ['maildelete', {'id': j}])
        page.click('#recmail'); page.wait_for_selector('#csvexport', timeout=15000)
        with page.expect_download() as dl: page.click('#csvexport')
        csv = open(dl.value.path(), encoding='utf-8-sig').read()
        ok('in the CSV file an answer that begins like a formula is text for the spreadsheet', "'=HYPERLINK" in csv and ';=HYPERLINK' not in csv and '"=HYPERLINK' not in csv, csv[-300:])

        # ---- the classic view of the records
        cp = ctx.new_page(); cp.on('dialog', lambda d: (dialogs.append(d.message), d.dismiss()))
        cp.goto(BASE + '/u5admin/formdata2.php?n=' + FORM); cp.wait_for_timeout(1500)
        probe = cp.evaluate(PROBE)
        ok('the classic view of the records shows them as text as well', probe == CLEAN and 'Mallory' + tag in cp.content(), probe)
        cp.close()

        # ---- the e-mails of the form
        got = []
        for _ in range(40):
            got = mails(t0)
            if len(got) >= 2: break
            time.sleep(0.25)
        html = [b for m in got for kind, b in m['bodies'] if kind == 'text/html']
        plain = [b for m in got for kind, b in m['bodies'] if kind == 'text/plain']
        ok('the form sends its e-mails; the answers are in them as text', len(got) >= 2 and [b for b in plain if 'Mallory' + tag in b] and not [b for b in html if '<script>window.pwn' in b or '<img src=x' in b or 'id="zzraw"' in b], [len(got), [k for m in got for k, b in m['bodies']]])
        ok('an answer with a line break cannot add a recipient or a header to an e-mail', not [m for m in got if m['bcc'] or 'thief' in m['to']], [(m['to'], m['bcc']) for m in got])
        ok('no dialog opened anywhere', dialogs == [], dialogs)
    finally:
        for r in page.evaluate("n=>fetch('api.php?a=records&form='+n,{credentials:'same-origin'}).then(r=>r.json())", FORM).get('records', []): page.evaluate(post, ['record', {'id': r['id'], 'status': 9}])
        for name in (FORM, LIST): page.evaluate(post, ['delete', {'name': name}])
        if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
        browser.close()

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
