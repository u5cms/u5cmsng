#!/usr/bin/env python3
"""The search index, rebuilt from nothing.

    python3 tests/ng-index-rebuild.py NG_URL DOCROOT DATABASE

Empties the search index of a test site, lets the index worker rebuild it the way a browser
drives it, and checks that every page has its text again. Then does the same with NG switched
off and compares: for pages both renderers understand, the index holds the same text.
A page whose records are sorted by an answer (a form only NG's renderer knows) must be in the
index made with NG. Uses the test database account (U5CMS_TEST_USER, U5CMS_TEST_PASSWORD).
Only for a test site: the index is emptied and the marker of a running rebuild is removed.
"""
import json, os, subprocess, sys, time, urllib.error, urllib.request

if len(sys.argv) < 4: sys.exit(__doc__)
BASE, ROOT, DB = sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/'), sys.argv[3]
USER, PASSWORD = os.environ.get('U5CMS_TEST_USER', 'root'), os.environ.get('U5CMS_TEST_PASSWORD', '')
FILES = ROOT + '/fileversions'
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))

def sql(statement):
    run = subprocess.run(['mysql', '-u' + USER, '--password=' + PASSWORD, '--default-character-set=utf8mb4', DB, '-N', '-e', statement], capture_output=True, text=True)
    if run.returncode: sys.exit('database: ' + run.stderr.strip())
    return run.stdout.rstrip('\n')

def rebuild(limit=300):
    """Empties the index and drives the worker until it says it is done. Returns the seconds, or
    'later' when the worker has put pages it could not read off for a later round, or None."""
    sql("UPDATE resources SET " + ",".join("search_%d=NULL,title_%d=NULL" % (i, i) for i in range(1, 6)) + " WHERE deleted=0")
    for marker in ('indexer-progress.php',):
        if os.path.exists(FILES + '/' + marker): os.remove(FILES + '/' + marker)
    open(FILES + '/lastsave.txt', 'w').write(str(int(time.time())))
    url, start = '?u5indexauto=1', time.time()
    while time.time() - start < limit:
        request = urllib.request.Request(BASE + '/indexer.php' + url, headers={'Accept': 'application/json', 'X-U5-Background-Work': '1'})
        try:
            with urllib.request.urlopen(request, timeout=60) as reply: body = reply.read().decode('latin-1')
        except urllib.error.HTTPError as fault:
            url = '?u5indexcontinue=1'; time.sleep(2); continue          # a page the renderer cannot read: the worker goes on
        try: state = json.loads(body)
        except ValueError: return None
        if state.get('state') == 'done': return time.time() - start
        if state.get('state') not in ('wait', 'busy'): return None
        if (state.get('delay') or 0) > 120000: return 'later'
        url = state.get('next') or '?u5indexcontinue=1'
        time.sleep(min(15, (state.get('delay') or 1000) / 1000))
    return None

def index():
    rows = sql("SELECT name, typ, IFNULL(title_1,'~'), IFNULL(search_1,'~'), IFNULL(search_2,'~'), IFNULL(search_3,'~') FROM resources WHERE deleted=0 ORDER BY name")
    return {line.split('\t')[0]: line.split('\t')[1:] for line in rows.split('\n') if line}

SORTED, WORD = 'zztindexsorted', 'Kirschkernwort'
found = sql("SELECT formname, headcsv FROM formdata WHERE status<>9 AND formname NOT LIKE 'zzt%' AND headcsv<>'' ORDER BY id DESC LIMIT 1").split('\t')
if len(found) < 2: sys.exit('the test site needs a form with at least one record')
form, field = found[0], found[1].split(';')[0].lstrip('\u00b7')
sql("DELETE FROM resources WHERE name='%s'" % SORTED)
sql("INSERT INTO resources (name, typ, content_1, deleted, lastmut, operator, hidden, logins, ishomepage) VALUES ('%s','p','[[[[Liste]]]]\\nDas %s steht hier.\\n[%s|%s|ALL||||||~%s ASC:dat]',0,%d,'test',0,'',0)"
    % (SORTED, WORD, field, form, field, int(time.time())))

try:
    off = FILES + '/u5ng-off.txt'
    if os.path.exists(off): sys.exit('NG is switched off on this site')

    seconds = rebuild()
    ok('the worker rebuilds the whole index and says when it is done', seconds is not None, seconds)
    with_ng = index()
    pages = {n: r for n, r in with_ng.items() if r[0] == 'p'}
    missing = [n for n, r in pages.items() if r[2] == '~']
    ok('every page has its text in the index again (%d pages)' % len(pages), pages and not missing, missing)
    ok('and every page with a text has its title', not [n for n, r in pages.items() if r[2] not in ('~', '') and r[1] in ('~', '')])
    ok('a page whose records are sorted by an answer is in the index', WORD in with_ng.get(SORTED, ['', '', '', ''])[2], with_ng.get(SORTED))
    with urllib.request.urlopen(BASE + '/index.php?c=_search&l=' + (sql("SELECT IFNULL((SELECT lan1na FROM languages LIMIT 1),'de')") or 'de') + '&q=' + WORD, timeout=30) as reply:
        found = reply.read().decode('latin-1')
    ok('and the search finds it', 'c=' + SORTED in found, found[-300:])

    sql("DELETE FROM resources WHERE name='%s'" % SORTED)
    open(off, 'w').write('')
    seconds = rebuild()
    classic = index()
    os.remove(off)
    unread = [n for n, r in classic.items() if r[0] == 'p' and r[2] == '~']
    ng_only = sql("SELECT name FROM resources WHERE deleted=0 AND CONCAT_WS(' ',content_1,content_2,content_3,content_4,content_5) REGEXP '[|]~[^]|]*:dat[]]'").split('\n')
    # A page the classic renderer cannot read costs its worker a rest of a quarter of an hour
    # before it goes on; the test does not wait for that.
    ok('with NG switched off the worker rebuilds the index as well' if not ng_only[0] else 'with NG switched off the worker puts a site with pages only NG can read off for later',
       seconds is not None and (ng_only[0] or (seconds != 'later' and not unread)), (seconds, unread))
    both = [n for n in classic if classic[n][2] != '~']
    different = [n for n in both if classic[n] != with_ng.get(n)]
    ok('pages both renderers understand have the same text in the index (%d objects)' % len(both), both and not different, different[:8])
finally:
    if os.path.exists(FILES + '/u5ng-off.txt'): os.remove(FILES + '/u5ng-off.txt')
    sql("DELETE FROM resources WHERE name='%s'" % SORTED)
    rebuild()

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
