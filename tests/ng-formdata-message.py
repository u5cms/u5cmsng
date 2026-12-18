#!/usr/bin/env python3
"""A message to the senders of a form, written and sent in the NG backend.

    python3 tests/ng-formdata-message.py NG_URL MAIL_DIR [SHOTS_DIR] [DOCROOT]

Five records are stored for a form: two people, one of them twice, one record with an address
that is none, and one deleted record. In Form data the message is written with placeholders,
looked at record by record, tested and sent; the test reads the e-mails the site hands to its
mail program. MAIL_DIR is the folder in which a test installation keeps them as *.eml
(sendmail_path set to a script that stores its input). With DOCROOT the test also sends through
the mail queue of the site: it sets $serialmailmethod in DOCROOT/config.php and restores the file.
Needs Playwright (Chromium).
"""
import email, email.header, glob, os, re, sys, time
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright

if len(sys.argv) < 3: sys.exit(__doc__)
BASE, MAILS = sys.argv[1].rstrip('/'), sys.argv[2]
SHOTS = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] else None
CONFIG = sys.argv[4].rstrip('/') + '/config.php' if len(sys.argv) > 4 else None
original = open(CONFIG, encoding='latin-1').read() if CONFIG else None
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:700]))

def mails(since):
    out = []
    for f in sorted(glob.glob(os.path.join(MAILS, '*.eml'))):
        if os.path.getmtime(f) < since: continue
        m = email.message_from_bytes(open(f, 'rb').read())
        part = m
        while part.is_multipart(): part = part.get_payload(0)
        body = (part.get_payload(decode=True) or b'').decode(part.get_content_charset() or 'utf-8', 'replace')
        head = lambda k: str(email.header.make_header(email.header.decode_header(m[k] or '')))
        out.append({'to': head('To'), 'from': head('From'), 'subject': head('Subject'), 'cc': head('Cc'), 'body': re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', body))})
    return out

tag = str(int(time.time()))[-5:]
FORM = 'zztmsg' + tag
ALEX, JO, OFFICE = f'alex+workshop{tag}@example.org', f'jo{tag}@example.org', f'office{tag}@example.org'
PEOPLE = [(ALEX, 'Alex', 'Online'), (JO, 'Zoë', 'In person'), (JO, 'Jo', 'In person'), ('not an address', 'Lee', 'Online'), (f'gone{tag}@example.org', 'Gone', 'Online')]
TEXT = 'Dear [firstname*],\n[attendance*|Online|We will send your joining link.][attendance*|In person|Please meet us at the library.]\nYour reference is [?ID]. Programme: https://example.org/programme\nThank you for registering with the workshop office.'
FORM_SRC = '# Workshop\n:::form\n:::fields\nthanks = thanks\nmail: none\nE-mail*: text as mailaddress\nFirst name*: text as firstname\nAttendance*: select Online | In person as attendance\nRegister: submit\n:::\n:::'
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
get = "q=>fetch('api.php?a='+q,{credentials:'same-origin'}).then(r=>r.json())"

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 860}, locale='en-GB')
    page = ctx.new_page(); errors = []; popups = []
    page.on('pageerror', lambda e: errors.append(str(e))); page.on('popup', lambda w: popups.append(w.url))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    page.evaluate(post, ['create', {'name': FORM, 'typ': 'p'}])
    page.goto(BASE + '/u5/?edit=' + FORM); page.wait_for_selector('#code', timeout=15000)
    page.fill('#code', FORM_SRC); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
    anon = browser.new_context(locale='en-GB')
    for address, first, attendance in PEOPLE:
        body = urlencode({'thanks': 'thanks', 'in2my': 'off', 'em2cu': 'off', 'em2me': 'off', 'mailaddress_mandatory': address, 'firstname_mandatory': first, 'attendance_mandatory': attendance}, encoding='cp1252')
        anon.request.post(BASE + '/formsave.php?n=' + FORM + '&l=en', data=body, headers={'Referer': BASE + '/index.php?c=' + FORM + '&l=en', 'Content-Type': 'application/x-www-form-urlencoded'})
    anon.close()
    stored = page.evaluate(get, 'records&form=' + FORM)
    ids = {r['fields']['firstname_mandatory']: r['id'] for r in stored['records']}
    page.evaluate(post, ['record', {'id': ids['Gone'], 'status': 5}])
    jobs0 = [j['id'] for j in page.evaluate(get, 'mailing&form=' + FORM)['jobs']]
    made = []

    try:
        page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on'); page.click('.views button:nth-child(2)')
        page.wait_for_selector('[id="form-' + FORM + '"]', timeout=15000); page.locator('[id="form-' + FORM + '"]').click()
        page.wait_for_selector('#recmail', timeout=15000); page.click('#recmail'); page.wait_for_selector('#mail-message', timeout=15000)
        facts = page.inner_text('#mailfacts')
        ok('Message opens beside the records: one message for each record that is not deleted', '4 records' in facts and not popups, facts)
        ok('it names the field with the addresses and says that an address occurs twice', 'mailaddress*' in facts and page.locator('#mailrepeated').count() == 1 and JO in (page.get_attribute('#mailrepeated', 'title') or ''), facts)
        ok('To is filled with the address field; the answers are offered as placeholders', page.input_value('#mail-to') == '[mailaddress*]' and
           [b for b in page.locator('#mailvars button').all_inner_texts()][:3] == ['[mailaddress*]', '[firstname*]', '[attendance*]'], page.locator('#mailvars button').all_inner_texts())

        page.fill('#mail-from', f'Workshop office <{OFFICE}>')
        page.click('#mail-subject'); page.keyboard.type('Workshop arrangements for '); page.locator('#mailvars button', has_text='[firstname*]').click()
        ok('a click on a placeholder puts it where the cursor is', page.input_value('#mail-subject') == 'Workshop arrangements for [firstname*]', page.input_value('#mail-subject'))
        page.fill('#mail-message', TEXT)
        page.wait_for_function("document.getElementById('mailpv-subject') && document.getElementById('mailpv-subject').textContent === 'Workshop arrangements for Alex'", timeout=15000)
        body = page.frame_locator('#mailbody').locator('body').inner_text()
        ok('the preview shows the first record as it goes out: address, name, the sentence for "Online", the record number',
           page.inner_text('#mailpv-to') == ALEX and 'Dear Alex,' in body and 'joining link' in body and 'library' not in body and 'reference is %d.' % ids['Alex'] in body, [page.inner_text('#mailpv-to'), body])
        ok('with the sender as name and address', OFFICE in page.inner_text('#mailpv-from') and 'Workshop office' in page.inner_text('#mailpv-from'), page.inner_text('#mailpv-from'))
        if SHOTS: os.makedirs(SHOTS, exist_ok=True); page.screenshot(path=os.path.join(SHOTS, 'message.png'))
        page.click('#mailnext'); page.wait_for_function("document.getElementById('mailpv-subject').textContent.indexOf('Zo') > 0", timeout=15000)
        body = page.frame_locator('#mailbody').locator('body').inner_text()
        ok('the next record has its own name, with its accent, and the sentence for "In person"', page.inner_text('#mailpv-subject') == 'Workshop arrangements for Zoë' and 'library' in body and 'joining' not in body and '2 of 4' in page.inner_text('#mailpos'), [page.inner_text('#mailpv-subject'), body])
        page.click('#mailnext'); page.click('#mailnext'); page.wait_for_selector('#mailproblems', timeout=15000)
        ok('a record whose address is none is marked in the preview', 'recipient' in page.inner_text('#mailproblems') and 'bad' in (page.get_attribute('#mailpv-to', 'class') or ''), page.inner_text('#mailproblems'))
        ok('Send is not offered before the test', page.is_disabled('#mailsend'))

        # ---- test: nothing goes out
        t0 = time.time(); page.click('#mailtest'); page.wait_for_selector('#mailverdict', timeout=30000)
        verdict = page.inner_text('#mailverdict'); errs = page.inner_text('#mailerrors') if page.locator('#mailerrors').count() else ''
        ok('Test saves the message and reports: three of four ready, the fourth with its fault', '3 of 4' in verdict and 'nothing sent' in verdict and 'Message 4' in errs and 'To' in errs, [verdict, errs])
        page.wait_for_timeout(1500)
        ok('and no e-mail has left', mails(t0) == [], mails(t0))
        made = [j['id'] for j in page.evaluate(get, 'mailing&form=' + FORM)['jobs'] if j['id'] not in jobs0]
        ok('the message is in the list of messages, as tested', len(made) == 1 and 'tested' in page.locator('#mailjobs option:checked').inner_text(), page.locator('#mailjobs option').all_inner_texts()[:3])
        ok('Send now names the number of messages', page.is_enabled('#mailsend') and '3' in page.inner_text('#mailsend'), page.inner_text('#mailsend'))

        # ---- a change needs a new test
        page.fill('#mail-cc', OFFICE) if page.locator('#mail-cc').is_visible() else (page.locator('.mail-copies summary').click(), page.fill('#mail-cc', OFFICE))
        ok('after a change Send waits for a new test', page.is_disabled('#mailsend'))
        page.click('#mailtest'); page.wait_for_selector('#mailverdict', timeout=30000)
        page.wait_for_function("!document.getElementById('mailsend').disabled", timeout=15000)

        # ---- narrow the choice with the search of Form data: the message stays
        page.fill('#recsearch', 'In person'); page.wait_for_function("document.getElementById('mailfacts') && document.getElementById('mailfacts').textContent.indexOf('2 records') >= 0", timeout=15000)
        ok('the search of Form data narrows the recipients and the text stays', page.input_value('#mail-message').replace('\r\n', '\n') == TEXT and page.input_value('#mail-subject').endswith('[firstname*]'), page.input_value('#mail-message')[:80])
        page.fill('#recsearch', ''); page.wait_for_function("document.getElementById('mailfacts') && document.getElementById('mailfacts').textContent.indexOf('4 records') >= 0", timeout=15000)
        page.click('#mailtest'); page.wait_for_selector('#mailverdict', timeout=30000); page.wait_for_function("!document.getElementById('mailsend').disabled", timeout=15000)

        # ---- send
        t0 = time.time(); page.click('#mailsend'); page.wait_for_selector('.modal', timeout=10000)
        asked = page.inner_text('.modal')
        ok('Send asks once more, with the number and the form', '3 messages' in asked and FORM in asked and 'cannot be taken back' in asked, asked)
        page.locator('.modal button.danger').click(); page.wait_for_selector('#mailsentnote', timeout=40000)
        got = []
        for _ in range(40):
            got = mails(t0)
            if len(got) >= 3: break
            time.sleep(0.25)
        to = sorted(m['to'] for m in got)
        ok('three e-mails leave, one per record with a valid address; the address used twice gets two', to == sorted([ALEX, JO, JO]), to)
        by = {m['subject']: m for m in got}
        a, z = by.get('Workshop arrangements for Alex'), by.get('Workshop arrangements for Zoë')
        ok('each with its own subject and text', a is not None and z is not None and 'Dear Alex,' in a['body'] and 'joining link' in a['body'] and 'library' not in a['body']
           and 'Dear Zoë,' in z['body'] and 'library' in z['body'] and 'reference is %d.' % ids['Alex'] in a['body'], [sorted(by), a and a['body'][:200]])
        ok('from the sender given, with the copy address', a is not None and OFFICE in a['from'] and 'Workshop office' in a['from'] and OFFICE in a['cc'], a and [a['from'], a['cc']])
        ok('nothing goes to the faulty address or to the deleted record', not [m for m in got if 'gone' in m['to'] or 'not an' in m['to']], to)
        note = page.inner_text('#mailsentnote')
        ok('the message is now a record of what went out and cannot be changed', '3 recipients' in note and page.locator('#mail-message').get_attribute('readonly') is not None and page.locator('#mailsend').count() == 0, note)
        saved = page.evaluate(post, ['mailsave', {'id': made[0], 'subject': 'changed afterwards', 'message': 'x'}])
        ok('also not by a request to the server', not saved.get('ok') and 'cannot be changed' in saved.get('error', ''), saved)
        again = page.evaluate(post, ['mailrun', {'id': made[0], 'form': FORM, 'send': 1}])
        ok('and it cannot be sent twice', not again.get('ok') and 'sent already' in again.get('error', ''), again)

        # ---- a new message from a sent one; sending needs the test
        page.click('#mailcopy'); page.wait_for_selector('#mailsave', timeout=10000)
        ok('"Use as a new message" starts a draft with the same text', page.input_value('#mail-message').replace('\r\n', '\n') == TEXT and page.is_disabled('#mailsend'))
        page.click('#mailsave'); page.wait_for_function("document.querySelector('#mailjobs option:checked').textContent.indexOf('draft') > 0", timeout=15000)
        made = [j['id'] for j in page.evaluate(get, 'mailing&form=' + FORM)['jobs'] if j['id'] not in jobs0]
        untested = page.evaluate(post, ['mailrun', {'id': max(made), 'form': FORM, 'send': 1}])
        ok('the server refuses to send a message that was not tested', not untested.get('ok') and 'Test' in untested.get('error', ''), untested)

        # ---- a site that sends step by step
        if CONFIG:
            body = original.rstrip(); lines = "\n$serialmailmethod=1;$minimumwaitingbetweenserialmailcroncallinseconds=0;\n"
            open(CONFIG, 'w', encoding='latin-1').write(body[:-2] + lines + '?>' if body.endswith('?>') else body + lines); time.sleep(3)
            page.fill('#recsearch', 'In person'); page.wait_for_function("document.getElementById('mailfacts') && document.getElementById('mailfacts').textContent.indexOf('2 records') >= 0 && document.getElementById('mailfacts').textContent.indexOf('queue') > 0", timeout=15000)
            ok('on a site that sends step by step the view says so', 'sends 1 per call' in page.inner_text('#mailfacts'), page.inner_text('#mailfacts'))
            page.click('#mailtest'); page.wait_for_function("document.getElementById('mailsend') && !document.getElementById('mailsend').disabled", timeout=30000)
            t0 = time.time(); page.click('#mailsend'); page.wait_for_selector('.modal', timeout=10000); page.locator('.modal button.danger').click()
            page.wait_for_function("document.getElementById('mailverdict') && document.getElementById('mailverdict').textContent.indexOf('queue') > 0", timeout=40000)
            time.sleep(1.5)
            ok('Send hands the messages for the records found by the search to the queue; nothing leaves yet', mails(t0) == [], mails(t0))
            cron = browser.new_context().request
            first = cron.get(BASE + '/mailingcron.php').text(); time.sleep(1); one = mails(t0)
            second = cron.get(BASE + '/mailingcron.php').text(); time.sleep(1); two = mails(t0)
            third = cron.get(BASE + '/mailingcron.php').text(); time.sleep(1)
            ok('each call of the queue sends one message, until both are out', len(one) == 1 and len(two) == 2 and sorted(m['to'] for m in two) == [JO, JO] and len(mails(t0)) == 2 and 'nothing to send' in third, [len(one), len(two), third[:80]])
            ok('with the names of the two records', sorted(m['subject'] for m in two) == ['Workshop arrangements for Jo', 'Workshop arrangements for Zoë'], [m['subject'] for m in two])
        ok('no script error and no extra window', not errors and not popups, [errors[:2], popups])
    finally:
        if CONFIG: open(CONFIG, 'w', encoding='latin-1').write(original)
        made = [j['id'] for j in page.evaluate(get, 'mailing&form=' + FORM)['jobs'] if j['id'] not in jobs0]
        for j in made: page.evaluate(post, ['maildelete', {'id': j}])
        for r in page.evaluate(get, 'records&form=' + FORM).get('records', []): page.evaluate(post, ['record', {'id': r['id'], 'status': 9}])
        page.evaluate(post, ['delete', {'name': FORM}])
        if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
        browser.close()

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
