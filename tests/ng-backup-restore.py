#!/usr/bin/env python3
"""A backup made in the NG backend, and a site restored from it.

    python3 tests/ng-backup-restore.py NG_URL DOCROOT NG_TREE

Makes a backup in System, downloads its three files as a signed-in administrator, and builds a
second site from nothing but the code of NG_TREE and these files: a new database from the two
dumps, the files from the archive, the settings from the archive with the database filled in.
Every public page of the restored site must read like the page of the original, a picture must
be the same file, the records and the accounts must be there. Then the backup is removed from
the server. Needs Playwright (Chromium), php, the mariadb client and the test database account
(U5CMS_TEST_USER, U5CMS_TEST_PASSWORD) with the right to create a database.
"""
import gzip, hashlib, os, re, shutil, socket, subprocess, sys, tempfile, time, zipfile
from playwright.sync_api import sync_playwright

if len(sys.argv) < 4: sys.exit(__doc__)
BASE, ROOT, TREE = sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/'), sys.argv[3].rstrip('/')
USER, PASSWORD = os.environ.get('U5CMS_TEST_USER', 'root'), os.environ.get('U5CMS_TEST_PASSWORD', '')
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:700]))

def sql(statement, database=None, stdin=None):
    cmd = ['mysql', '-u' + USER, '--password=' + PASSWORD, '--default-character-set=utf8mb4', '-N'] + ([database] if database else []) + ([] if stdin is not None else ['-e', statement])
    run = subprocess.run(cmd, input=stdin, capture_output=True)
    if run.returncode: raise RuntimeError(run.stderr.decode('utf-8', 'replace')[:400])
    return run.stdout.decode('utf-8', 'replace').strip()

def plain(html):
    """A page as a visitor reads it, without what changes from one copy of a site to another: file times and tokens in addresses."""
    html = re.sub(r'<script\b.*?</script>|<style\b.*?</style>', ' ', html, flags=re.S | re.I)
    html = re.sub(r'([?&])(?:t|v|h|k)=[0-9a-f]{6,}', r'\1', html)
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html)).strip()

tag = str(int(time.time()))[-6:]
DB = 'u5restore' + tag
work = tempfile.mkdtemp(prefix='u5-restore-'); site = os.path.join(work, 'site'); server = None
get = "q=>fetch('api.php?a='+q,{credentials:'same-origin'}).then(r=>r.json())"
config = open(ROOT + '/config.php', encoding='latin-1').read()
origin_db = re.search(r"^\s*\$db\s*=\s*'([^']+)'", config, re.M).group(1)
db_user = re.search(r"^\s*\$username\s*=\s*'([^']+)'", config, re.M).group(1)
db_pass = re.search(r"^\s*\$password\s*=\s*'([^']*)'", config, re.M).group(1)

try:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={'width': 1360, 'height': 860}, locale='en-GB')
        page = ctx.new_page(); errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
        page.wait_for_selector('.objects li.on', timeout=15000)
        page.locator('.views button', has_text='System').click(); page.wait_for_selector('#bakmake', timeout=15000)
        page.evaluate("()=>fetch('api.php?a=backupsclear',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:'{}'}).then(r=>r.json())")
        page.click('#bakmake'); page.wait_for_function("document.getElementById('bakstate') && (document.getElementById('bakstate').className === 'bad' || document.getElementById('bakstate').textContent.indexOf('ready') > 0)", timeout=240000)
        files = page.evaluate(get, 'backups').get('files', [])
        kinds = sorted(f['kind'] for f in files)
        ok('Make a backup now leaves three files: structure and data of the database, and the files of the site', kinds == ['data', 'files', 'structure'] and 'ready' in page.inner_text('#bakstate'), [kinds, page.inner_text('#backups')[:200]])
        anon = browser.new_context().request
        open_ = [f['name'] for f in files if anon.get(BASE + '/u5/' + f['url']).body()[:2] in (b'PK', b'\x1f\x8b')]
        ok('without a sign-in the download pages hand out none of them', open_ == [], open_)
        got = {}
        for f in files:
            body = ctx.request.get(BASE + '/u5/' + f['url']).body(); got[f['kind']] = os.path.join(work, f['name']); open(got[f['kind']], 'wb').write(body)
        ok('the signed-in administrator downloads all three, complete', all(os.path.getsize(got[f['kind']]) == f['size'] for f in files), {f['name']: (os.path.getsize(got[f['kind']]), f['size']) for f in files})

        # ---- a second site from the code and the three files
        shutil.copytree(TREE, site, ignore=shutil.ignore_patterns('.git', 'tests', 'docs', 'config.php', 'fileversions', '.github'))
        for d in os.listdir(os.path.join(site, 'r')):                      # the content of r/ comes from the backup, not from the tree
            path = os.path.join(site, 'r', d)
            if d != 'runonce.php': shutil.rmtree(path) if os.path.isdir(path) else os.remove(path)
        os.remove(os.path.join(site, 'r', 'runonce.php')) if os.path.exists(os.path.join(site, 'r', 'runonce.php')) else None
        with zipfile.ZipFile(got['files']) as z: z.extractall(site); names = z.namelist()
        restored_config = open(os.path.join(site, 'fileversions', 'configBACKUPED.php'), encoding='latin-1').read()
        ok('the archive holds the files of the site and its settings without the password of the database', any(n.startswith('r/') for n in names) and any(n.startswith('fileversions/useruploads/') for n in names)
           and db_pass not in restored_config and re.search(r"\$password\s*=\s*'\?+'", restored_config) is not None, [len(names)])
        lint = subprocess.run(['php', '-l', os.path.join(site, 'fileversions', 'configBACKUPED.php')], capture_output=True, text=True)
        body = restored_config[restored_config.index('?>') + 2:] if restored_config.startswith('<?php\n//This is the backup') else restored_config
        veiled = re.sub(r"(?m)^([ \t]*\$password[ \t]*=[ \t]*)'[^']*'", r"\1'?????????????????'", config)
        veiled = re.sub(r"(['\"]password['\"][ \t]*=>[ \t]*)'[^']*'", r"\1'?????????????????'", veiled)
        ok('the settings in the archive are valid PHP and are the settings of the site but for the two passwords', lint.returncode == 0 and body == veiled, [lint.stdout[:200], len(body), len(veiled)])
        restored_config = re.sub(r"(\$password\s*=\s*)'\?+'", lambda m: m.group(1) + "'" + db_pass + "'", restored_config, count=1)
        restored_config = re.sub(r"(^\s*\$db\s*=\s*)'[^']+'", lambda m: m.group(1) + "'" + DB + "'", restored_config, count=1, flags=re.M)
        open(os.path.join(site, 'config.php'), 'w', encoding='latin-1').write(restored_config)
        sql('CREATE DATABASE %s CHARACTER SET utf8mb4' % DB); sql("GRANT ALL ON %s.* TO '%s'@'localhost'" % (DB, db_user))
        for kind in ('structure', 'data'): sql(None, DB, gzip.open(got[kind]).read() if got[kind].endswith('.gz') else open(got[kind], 'rb').read())
        counts = lambda d: sql("SELECT CONCAT_WS(',', (SELECT COUNT(*) FROM resources), (SELECT COUNT(*) FROM formdata), (SELECT COUNT(*) FROM accounts), (SELECT COUNT(*) FROM resources_log))", d)
        ok('the two dumps make a database with the same pages, records, accounts and versions', counts(DB) == counts(origin_db), [counts(DB), counts(origin_db)])
        with socket.socket() as s: s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]
        server = subprocess.Popen(['php', '-S', '127.0.0.1:%d' % port, '-t', site], stdout=subprocess.DEVNULL, stderr=open(os.path.join(work, 'server.log'), 'w')); time.sleep(1.5)
        COPY = 'http://127.0.0.1:%d' % port

        objects = page.evaluate(get, 'list')['objects']
        pages = [o['name'] for o in objects if o['typ'] == 'p' and not o['archived'] and o['hidden'] == 0 and not o['protected'] and not o['name'].startswith('!')]
        lang = [l for l in page.evaluate(get, 'boot')['languages'] if l['active']][0]['code']
        different = []
        for name in pages:
            a = anon.get(BASE + '/index.php?c=' + name + '&l=' + lang); b = anon.get(COPY + '/index.php?c=' + name + '&l=' + lang)
            if a.status != b.status or plain(a.text()) != plain(b.text()): different.append(name)
        ok('every public page of the restored site reads like the original (%d pages)' % len(pages), len(pages) > 5 and not different, different[:8])
        pictures = [o['name'] for o in objects if o['typ'] == 'i' and not o['archived']]
        same = 0
        for name in pictures[:5]:
            for f in sorted(os.listdir(os.path.join(ROOT, 'r', name))) if os.path.isdir(os.path.join(ROOT, 'r', name)) else []:
                x, y = os.path.join(ROOT, 'r', name, f), os.path.join(site, 'r', name, f)
                if os.path.isfile(x) and os.path.isfile(y) and hashlib.sha1(open(x, 'rb').read()).hexdigest() == hashlib.sha1(open(y, 'rb').read()).hexdigest(): same += 1; break
        ok('pictures are the same files', pictures and same == len(pictures[:5]), [same, pictures[:5]])
        rctx = browser.new_context(locale='en-GB'); rp = rctx.new_page()
        rp.goto(COPY + '/u5/'); rp.fill('input[name=u]', 'Temp'); rp.fill('input[name=p]', 'FirstPassword7'); rp.click('button[type=submit]')
        rp.wait_for_selector('.objects li.on', timeout=20000)
        forms_a = sorted((f['name'], f['total']) for f in page.evaluate(get, 'forms')['forms']); forms_b = sorted((f['name'], f['total']) for f in rp.evaluate(get, 'forms')['forms'])
        ok('the administrator signs in to the restored site and finds the same forms with the same number of records', forms_a == forms_b and len(forms_a) > 0, [forms_a[:3], forms_b[:3]])
        rctx.close()

        # ---- take the backup off the server
        page.click('#bakclear'); page.wait_for_selector('.modal', timeout=10000); page.locator('.modal button.danger').click()
        page.wait_for_function("!document.getElementById('bakfiles') && document.getElementById('bakstate')", timeout=15000)
        left = [f for f in os.listdir(os.path.join(ROOT, 'fileversions', '_dbbackup'))] + [f for f in os.listdir(os.path.join(ROOT, 'fileversions')) if f.endswith('_FilesExclCMSsys.zip')]
        ok('Remove the backup from the server removes the three files', left == [] and page.evaluate(get, 'backups').get('files') == [], left)
        ok('no script error', not errors, errors[:2])
        browser.close()
finally:
    if server: server.terminate()
    try: sql('DROP DATABASE IF EXISTS %s' % DB)
    except Exception: pass
    if os.environ.get('KEEP'): print('kept:', work)
    else: shutil.rmtree(work, ignore_errors=True)

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
