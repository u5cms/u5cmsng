#!/usr/bin/env python3
"""The handbook page "Dates: collect them with a form, list what is to come", played through.

    python3 tests/ng-handbook-dates.py NG_URL [SHOTS]

A form with a date field (the browser's own calendar) collects workshop dates. Three are sent,
not in the order of their dates: one that is past, one in five days, one in forty. A page then
lists what is still to come in the order of the dates, the next one alone, what falls into the
next thirty days, and what is past, newest first. Conditions with "today", and the comparisons
from, until, before, after and not. The test makes pages and records of its own (zzte…) and
removes them. Needs the backend account Temp and Playwright (Chromium).
"""
import datetime, os, re, sys, time
from playwright.sync_api import sync_playwright

if len(sys.argv) < 2: sys.exit(__doc__)
BASE = sys.argv[1].rstrip('/')
SHOTS = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else None
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:700]))

tag = str(int(time.time()))[-5:]
ENTRY, SAVED, LIST = 'zzteentry' + tag, 'zztesaved' + tag, 'zztelist' + tag
day = lambda n: (datetime.date.today() + datetime.timedelta(days=n)).isoformat()
EVENTS = [('Bookbinding', day(40), 'Studio'), ('Letterpress', day(-10), 'Print room'), ('Map reading', day(5), 'Library')]
entry = f"""# Add a workshop date
:::form
:::fields
thanks = {SAVED}
mail: none
Workshop*: text as eventtitle
Date*: date as eventdate
Venue*: text
Save: submit
:::
:::"""
saved = f"# Saved\n[[{LIST}|See the dates]] · [[{ENTRY}|Add another]]"
dat = lambda extra, table='table="Date,Workshop,Venue"': '{{dat fields="eventdate*,eventtitle*,venue*" form="%s" id="ALL" status="1" %s %s}}' % (ENTRY, extra, table)
listing = f"""# Workshop dates

## To come
<div id="coming">
{dat('where="~eventdate*>=today" sort="~eventdate* ASC"')}
</div>

## Next
<div id="next">
{dat('where="~eventdate*>=today" sort="~eventdate* ASC LIMIT 1"', 'between=", "')}
</div>

## In the next thirty days
<div id="month">
{dat('where="~eventdate*>=today && ~eventdate*<=today+30" sort="~eventdate* ASC"')}
</div>

## Past
<div id="past">
{dat('where="~eventdate*<today" sort="~eventdate* DESC"')}
</div>

## Shown as people read dates
<div id="shown">
{dat('where="~eventdate*>=today" sort="~eventdate* ASC LIMIT 1" dates="long"', 'between=", "')}
</div>
<div id="numeric">
{dat('where="~eventdate*>=today" sort="~eventdate* ASC LIMIT 1" dates="numeric"', 'between=", "')}
</div>
<div id="full">
{dat('where="~eventdate*>=today" sort="~eventdate* ASC LIMIT 1" dates="full"', 'between=", "')}
</div>
<div id="pattern">
{dat('where="~eventdate*>=today" sort="~eventdate* ASC LIMIT 1" dates="EEE d MMM"', 'between=", "')}
</div>

## Not in the library, after tomorrow
<div id="other">
{dat('where="~venue*!=Library && ~eventdate*>today+1" sort="~eventdate* ASC"')}
</div>
"""
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
get = "q=>fetch('api.php?a='+q,{credentials:'same-origin'}).then(r=>r.json())"
obj = "n=>fetch('api.php?a=object&name='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.object)"

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 900}, locale='en-GB'); page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li', timeout=15000)
    notation0 = page.evaluate(get, 'boot')['notation']
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li', timeout=15000)
    lang = page.evaluate(get, 'boot')['languages'][0]['code']
    try:
        for name, src in ((ENTRY, entry), (SAVED, saved), (LIST, listing)):
            page.evaluate(post, ['create', {'name': name, 'typ': 'p'}])
            r = page.evaluate(post, ['save', {'name': name, 'lastmut': page.evaluate(obj, name)['lastmut'], 'fields': {'content_1': src}}])
            if not r.get('ok'): sys.exit('could not save %s: %s' % (name, r))
        ok('the page with the lists reads in the editor as it was typed, comparisons and all', page.evaluate(obj, LIST)['fields']['content_1'].strip() == listing.strip(), page.evaluate(obj, LIST)['fields']['content_1'][:300])

        v = browser.new_context(viewport={'width': 1100, 'height': 800}, locale='en-GB').new_page(); verrors = []
        v.on('pageerror', lambda e: verrors.append(str(e)))
        v.goto(BASE + '/index.php?c=' + ENTRY + '&l=' + lang); v.wait_for_selector('input[name=eventdate_mandatory]', timeout=15000)
        ok('the date is asked for with the browser\'s own calendar field', v.get_attribute('input[name=eventdate_mandatory]', 'type') == 'date')
        if SHOTS: v.screenshot(path=os.path.join(SHOTS, 'dates-form.png'))
        for title, date, venue in EVENTS:
            v.goto(BASE + '/index.php?c=' + ENTRY + '&l=' + lang); v.wait_for_selector('input[name=eventdate_mandatory]', timeout=15000)
            v.fill('input[name=eventtitle_mandatory]', title); v.fill('input[name=eventdate_mandatory]', date); v.fill('input[name=venue_mandatory]', venue)
            v.locator('#content form input[type=submit]').first.click()
            try: v.wait_for_url('**c=' + SAVED + '**', timeout=20000)
            except Exception: print('NOT SENT', v.url, re.sub(r'\s+', ' ', v.locator('#content').inner_text())[:300]); raise
        stored = sorted(r['fields'].get('eventdate_mandatory') for r in page.evaluate(get, 'records&form=' + ENTRY)['records'])
        ok('three dates are stored as year-month-day', stored == sorted(e[1] for e in EVENTS), stored)

        v.goto(BASE + '/index.php?c=' + LIST + '&l=' + lang); v.wait_for_selector('#coming', timeout=15000)
        rows = lambda sel: [re.sub(r'\s+', ' ', t).strip() for t in v.locator(sel + ' tbody tr, ' + sel + ' tr:has(td)').all_inner_texts()]
        cells = lambda sel: [[c.strip() for c in r.locator('td').all_inner_texts()] for r in v.locator(sel + ' tr:has(td)').all()]
        coming = cells('#coming')
        ok('what is to come is listed in the order of the dates, not of entry; the past date is left out', coming == [[day(5), 'Map reading', 'Library'], [day(40), 'Bookbinding', 'Studio']], coming)
        ok('the next date alone', re.sub(r'\s+', ' ', v.locator('#next').inner_text()).strip() == f'{day(5)}, Map reading, Library', v.locator('#next').inner_text())
        ok('what falls into the next thirty days', cells('#month') == [[day(5), 'Map reading', 'Library']], cells('#month'))
        ok('what is past, a condition with "<" on a page', cells('#past') == [[day(-10), 'Letterpress', 'Print room']], cells('#past'))
        ok('"not" and "after" together', cells('#other') == [[day(40), 'Bookbinding', 'Studio']], cells('#other'))
        import locale as _l
        soon = datetime.date.today() + datetime.timedelta(days=5)
        months = {'de': 'Januar Februar März April Mai Juni Juli August September Oktober November Dezember', 'en': 'January February March April May June July August September October November December',
                  'fr': 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre', 'it': 'gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre'}
        month = months.get(lang, months['en']).split()[soon.month - 1]
        long_ = {'de': f'{soon.day}. {month} {soon.year}', 'en': f'{soon.day} {month} {soon.year}'}.get(lang, f'{soon.day} {month} {soon.year}')
        numeric = soon.strftime('%d/%m/%Y') if lang == 'en' else soon.strftime('%d.%m.%Y')
        text = lambda sel: re.sub(r'\s+', ' ', v.locator(sel).inner_text()).strip()
        ok('dates="long" shows the date as it is written in the language of the page', text('#shown') == f'{long_}, Map reading, Library', [text('#shown'), long_])
        ok('dates="numeric" shows day, month and the full year', text('#numeric') == f'{numeric}, Map reading, Library', text('#numeric'))
        ok('dates="full" adds the weekday; a pattern of letters is followed', text('#full').startswith(('Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche'))
           and re.match(r'^\S+ %d \S+, Map reading' % soon.day, text('#pattern')) is not None, [text('#full'), text('#pattern')])
        other = [l['code'] for l in page.evaluate(get, 'boot')['languages'] if l['active'] and l['code'] != lang]
        if other:
            v.goto(BASE + '/index.php?c=' + LIST + '&l=' + other[0]); v.wait_for_selector('#shown', timeout=15000)
            ok('in another language of the site the same answer reads in that language', month not in text('#shown') and str(soon.year) in text('#shown'), [other[0], text('#shown')])
        ok('the lists without dates="…" still show the date as stored', cells('#coming')[0][0] == day(5), cells('#coming'))
        if SHOTS: v.screenshot(path=os.path.join(SHOTS, 'dates-list.png'), full_page=True)
        ok('no script error on the pages of the visitor', not verrors, verrors[:3])
    finally:
        for r in (page.evaluate(get, 'records&form=' + ENTRY).get('records') or []): page.evaluate(post, ['record', {'id': r['id'], 'status': 9}])
        for name in (ENTRY, SAVED, LIST): page.evaluate(post, ['delete', {'name': name}])
        if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
    ok('no script error in the backend', not errors, errors[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print('--- %d passed, %d failed ---' % (len(checks) - len(failed), len(failed)))
sys.exit(1 if failed else 0)
