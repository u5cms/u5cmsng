#!/usr/bin/env python3
"""How the site sends e-mail, shown and proven in the System view.

    python3 tests/ng-mail-route.py NG_URL DOCROOT MAIL_DIR [SHOTS]

The System view names the route (the mail program of the web server, or an SMTP server) and
the sender, and has a button that sends a test message to the administrator. The test presses
it with the sender still as supplied (nothing is sent), and then on each route: with the site's mail program (MAIL_DIR is where it leaves its messages),
through an SMTP server without sign-in, through one that asks for a sign-in, with a server
that refuses the recipient, and with no server listening. The SMTP server is a small one of
this test on 127.0.0.1; what it was told is what is checked.

DOCROOT/config.php is given other settings at its end for the time of the test and restored.
Nothing else of the site changes. Needs Playwright (Chromium).
"""
import base64, glob, os, re, socket, socketserver, sys, threading, time
from playwright.sync_api import sync_playwright

if len(sys.argv) < 4: sys.exit(__doc__)
BASE, ROOT, MAILS = sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/'), sys.argv[3]
SHOTS = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] else None
CONFIG = ROOT + '/config.php'
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:700]))

# ---- an SMTP server that notes what it is told
class Catcher(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
    def __init__(self, auth=False, refuse=False):
        self.auth, self.refuse, self.messages, self.logins = auth, refuse, [], []
        super().__init__(('127.0.0.1', 0), Session)
        threading.Thread(target=self.serve_forever, daemon=True).start()
    @property
    def port(self): return self.server_address[1]

class Session(socketserver.StreamRequestHandler):
    def say(self, line): self.wfile.write((line + '\r\n').encode()); self.wfile.flush()
    def handle(self):
        srv, msg, signed = self.server, {'from': None, 'to': [], 'data': ''}, False
        self.say('220 catcher.example.org ESMTP')
        while True:
            raw = self.rfile.readline()
            if not raw: return
            line = raw.decode('utf-8', 'replace').rstrip('\r\n'); verb = line.upper()
            if verb.startswith('EHLO') or verb.startswith('HELO'):
                self.wfile.write(b'250-catcher.example.org\r\n' + (b'250-AUTH LOGIN PLAIN\r\n' if srv.auth else b'') + b'250 8BITMIME\r\n'); self.wfile.flush()
            elif verb.startswith('AUTH LOGIN'):
                self.say('334 VXNlcm5hbWU6'); user = base64.b64decode(self.rfile.readline().strip()).decode()
                self.say('334 UGFzc3dvcmQ6'); pw = base64.b64decode(self.rfile.readline().strip()).decode()
                srv.logins.append((user, pw)); signed = (user, pw) == ('mailer', 'Catch-22!')
                self.say('235 2.7.0 Authentication successful' if signed else '535 5.7.8 Authentication credentials invalid')
            elif verb.startswith('AUTH PLAIN'):
                parts = base64.b64decode(line.split(' ', 2)[2]).decode().split('\0'); srv.logins.append((parts[1], parts[2])); signed = (parts[1], parts[2]) == ('mailer', 'Catch-22!')
                self.say('235 2.7.0 Authentication successful' if signed else '535 5.7.8 Authentication credentials invalid')
            elif verb.startswith('MAIL FROM'):
                if srv.auth and not signed: self.say('530 5.7.0 Authentication required'); continue
                msg['from'] = re.search(r'<([^>]*)>', line).group(1); self.say('250 OK')
            elif verb.startswith('RCPT TO'):
                if srv.refuse: self.say('550 5.1.1 This mailbox does not exist here'); continue
                msg['to'].append(re.search(r'<([^>]*)>', line).group(1)); self.say('250 OK')
            elif verb == 'DATA':
                self.say('354 End data with <CR><LF>.<CR><LF>'); body = []
                while True:
                    l = self.rfile.readline().decode('utf-8', 'replace')
                    if l in ('.\r\n', '.\n', ''): break
                    body.append(l)
                msg['data'] = ''.join(body); srv.messages.append(dict(msg)); msg = {'from': None, 'to': [], 'data': ''}; self.say('250 OK: queued')
            elif verb == 'RSET': self.say('250 OK')
            elif verb == 'NOOP': self.say('250 OK')
            elif verb == 'QUIT': self.say('221 Bye'); return
            else: self.say('502 Command not implemented')

original = open(CONFIG, encoding='latin-1').read()
SENDER = 'website@example.org'

def settings(extra):
    with open(CONFIG, 'w', encoding='latin-1') as f: f.write(original.rstrip() + "\n" + extra + "\n")
    time.sleep(3)       # a PHP that caches its scripts looks at a file again after two seconds

def smtp(port, sign_in=False, password='Catch-22!'):
    conf = "'connection_class' => 'login', 'connection_config' => ['username' => 'mailer', 'password' => '%s']" % password if sign_in else "'connection_class' => 'smtp'"
    return "$mymail='%s'; $usesmtp='yes'; $mysmtpoptions = new SmtpOptions(['name' => 'localhost', 'host' => '127.0.0.1', 'port' => %d, %s]);" % (SENDER, port, conf)

def system(page):
    page.goto(BASE + '/u5/?view=system'); page.wait_for_selector('#posttest, input[name=p]', timeout=20000)
    if page.locator('input[name=p]').count():       # the sign-in of the backend is bound to the site address ($mymail): changing it signs everybody out
        page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]'); page.wait_for_selector('.objects li', timeout=15000)
        page.goto(BASE + '/u5/?view=system')
    page.wait_for_selector('#post #posttest', timeout=20000)

def press(page):
    page.click('#posttest')
    page.wait_for_function("['good','bad'].indexOf(document.getElementById('poststate').className) >= 0", timeout=90000)
    return page.get_attribute('#poststate', 'class'), page.inner_text('#poststate')

def parsed(data):       # the headers as a reader sees them
    import email, email.header
    m = email.message_from_string(data)
    head = lambda k: str(email.header.make_header(email.header.decode_header(m.get(k, ''))))
    return {'subject': head('Subject'), 'from': head('From'), 'to': head('To'), 'type': m.get_content_type(), 'charset': (m.get_content_charset() or '').lower()}

def unfold(data):       # a header or body as written, without the line folding and soft breaks of the transfer
    return re.sub(r'=\r?\n', '', data).replace('=3D', '=')

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 900}, locale='en-GB')
    page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li', timeout=15000)
    try:
        # ---- the settings as supplied: the sender is a placeholder, and the view says so
        settings("$mymail='YOURADMINEMAILINCMSFILECONFIGPHPONLINESEVEN@YOURPROVIDER.TLD'; $usesmtp='no';")
        system(page)
        ok('with the sender as supplied in config.php the view says that it must be set', page.locator('#postunset').count() == 1 and 'mail program of the web server' in page.inner_text('#post'), page.inner_text('#post'))
        t0 = time.time() - 1
        state, text = press(page); time.sleep(1)
        stray = [f for f in glob.glob(os.path.join(MAILS, '*')) if os.path.getmtime(f) >= t0 and 'Test message from' in open(f, encoding='utf-8', errors='replace').read()]
        ok('and no test message is sent to the placeholder: the view says what is missing', state == 'bad' and '$mymail' in text and not stray, [state, text, stray])

        # ---- the mail program of the web server
        settings("$mymail='%s'; $usesmtp='no';" % SENDER)
        system(page)
        ok('the view names the route and the sender', 'mail program of the web server' in page.inner_text('#post') and SENDER in page.inner_text('#post') and page.locator('#postunset').count() == 0, page.inner_text('#post'))
        t0 = time.time() - 1
        state, text = press(page); time.sleep(1.5)
        got = [open(f, encoding='utf-8', errors='replace').read() for f in glob.glob(os.path.join(MAILS, '*')) if os.path.getmtime(f) >= t0]
        got = [m for m in got if 'Test message from' in m]
        ok('the test message is handed to the mail program: subject, sender, the route in words', state == 'good' and 'Handed over' in text and len(got) == 1 and SENDER in got[0] and 'mail program of the web server' in unfold(got[0]) and BASE.split('//')[1] in got[0], [state, text, got[:1]])
        ok('it is addressed to the administrator; a sign-in name that is no address gets it at the site address', SENDER in text or '@' in text, text)
        if SHOTS: page.locator('#post').scroll_into_view_if_needed(); page.locator('#post').screenshot(path=os.path.join(SHOTS, 'mail-route.png'))

        # ---- an SMTP server without sign-in
        plain = Catcher()
        settings(smtp(plain.port))
        system(page)
        ok('with SMTP in config.php the view names the server and the port', 'SMTP server 127.0.0.1, port %d' % plain.port in page.inner_text('#post'), page.inner_text('#post'))
        state, text = press(page)
        m = plain.messages[0] if plain.messages else {'from': '', 'to': [], 'data': ''}
        ok('the test message goes through the SMTP server: envelope sender, one recipient, subject and text', state == 'good' and len(plain.messages) == 1 and m['from'] == SENDER and len(m['to']) == 1
           and parsed(m['data'])['subject'].startswith('Test message from ' + BASE) and 'the SMTP server 127.0.0.1' in unfold(m['data']), [state, text, m])
        head = parsed(m['data'])
        ok('the message says who sent it and to whom, and is plain text in UTF-8', '<' + SENDER + '>' in head['from'] and m['to'][0] in head['to'] and head['type'] == 'text/plain' and head['charset'] == 'utf-8', head)
        plain.shutdown(); plain.server_close()

        # ---- a server that asks for a sign-in
        guarded = Catcher(auth=True)
        settings(smtp(guarded.port, True))
        system(page); state, text = press(page)
        ok('a server that asks for a sign-in gets the name and password of config.php and takes the message', state == 'good' and guarded.logins == [('mailer', 'Catch-22!')] and len(guarded.messages) == 1, [state, text, guarded.logins])
        settings(smtp(guarded.port, True, 'wrong'))
        system(page); state, text = press(page)
        ok('with a wrong password nothing is sent, and the view gives the reason without showing the password', state == 'bad' and 'Not sent' in text and len(guarded.messages) == 1 and 'wrong' not in text and re.search(r'535|uthenticat', text), [state, text])
        guarded.shutdown(); guarded.server_close()

        # ---- a server that refuses the recipient
        strict = Catcher(refuse=True)
        settings(smtp(strict.port))
        system(page); state, text = press(page)
        ok('a refused recipient is reported with the words of the server', state == 'bad' and ('550' in text or 'does not exist' in text) and not strict.messages, [state, text])
        port = strict.port
        strict.shutdown(); strict.server_close()

        # ---- nobody listening
        system(page); t0 = time.time(); state, text = press(page)
        ok('with no server listening the view says so, soon', state == 'bad' and 'Not sent' in text and len(text) > 15 and time.time() - t0 < 60, [state, text, round(time.time() - t0)])

        # ---- as supplied: SMTP switched on, the server name never entered
        settings("$usesmtp='yes';")
        system(page)
        ok('SMTP switched on with the server name as supplied is pointed out', page.locator('#posthostunset').count() == 1 or 'type_your' not in original, page.inner_text('#post'))
    finally:
        with open(CONFIG, 'w', encoding='latin-1') as f: f.write(original)
        time.sleep(3)
    system(page)
    ok('config.php is as it was', open(CONFIG, encoding='latin-1').read() == original)
    ok('no script error', not errors, errors)
    browser.close()

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
