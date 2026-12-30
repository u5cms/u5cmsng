#!/usr/bin/env python3
"""The chart on a page: {{chart form="…"}} shows visitors how often each choice of a form was given.

    python3 tests/ng-chart-page.py NG_URL [SHOTS_DIR]

A questionnaire in the NG notation (a free text, a scale of five steps with "I do not know",
a choice of two) says "chart: public" and gets five answers. Pages then carry the chart
command in several ways, and a visitor without a session reads them:

- every list of the form, with the question, the choices in the order and words of the form,
  the count and the share of each, as plain HTML tables without a script or a frame;
- never the free text;
- only the fields asked for, only the records of one status, only from a number of answers on;
- nothing for a form that does not allow it or does not exist, while the editor's preview
  says why;
- after the form is renamed, the chart follows it;
- for a form written in HTML with radio buttons and a list, in two languages: the questions
  and choices in the words of the visitor's language, with the same counts;
- the same for a form written with fields, whose choices carry a value ("Morning => am"):
  answered in both languages through the form itself, counted as one.

Last, the same page on a narrow screen, and a rule of the site's own stylesheet against the
chart's built-in look.
Works only with its own zzt… pages and records, and removes the pages at the end.
Needs Playwright (Chromium).
"""
import re, sys, time
from html.parser import HTMLParser
from playwright.sync_api import sync_playwright

if len(sys.argv) < 2: sys.exit(__doc__)
BASE = sys.argv[1].rstrip('/')
SHOTS = sys.argv[2] if len(sys.argv) > 2 else None
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:900]))

class Charts(HTMLParser):
    """The charts of a page: per chart its attributes and, per question, caption and rows [label, count, share, width of the bar]."""
    def __init__(self):
        super().__init__(); self.charts = []; self.cell = None; self.depth = 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'div' and 'u5chart' in (a.get('class') or '').split(): self.charts.append({'form': a.get('data-form'), 'records': a.get('data-records'), 'questions': [], 'tags': []}); self.depth = 1; return
        if not self.depth: return
        if tag == 'div': self.depth += 1
        chart = self.charts[-1]; chart['tags'].append(tag)
        if tag == 'table': chart['questions'].append({'field': a.get('data-field'), 'caption': '', 'rows': []})
        elif tag == 'caption': self.cell = 'caption'
        elif tag == 'tr': chart['questions'][-1]['rows'].append([])
        elif tag in ('th', 'td'): self.cell = 'cell'; chart['questions'][-1]['rows'][-1].append('')
        elif tag == 'span' and self.cell == 'cell':
            m = re.search(r'--u5chart:\s*(\d+)%', a.get('style') or ''); chart['questions'][-1]['rows'][-1][-1] = m.group(1) if m else '?'
    def handle_endtag(self, tag):
        if not self.depth: return
        if tag == 'div': self.depth -= 1
        if tag in ('caption', 'th', 'td'): self.cell = None
    def handle_data(self, data):
        if not self.depth or not self.cell: return
        q = self.charts[-1]['questions'][-1]
        if self.cell == 'caption': q['caption'] += data
        else: q['rows'][-1][-1] += data

def charts_of(html):
    p = Charts(); p.feed(html); return p.charts

tag = str(int(time.time()))[-5:]
FORM, CLOSED, ALL, SOME, SHUT, NONE, MOVED, LUNCH, TWO, TOUR, TOURS = ('zztcp' + x + tag for x in ('form', 'closed', 'all', 'some', 'shut', 'none', 'moved', 'lunch', 'two', 'tour', 'tours'))
form_src = """# Workshop evaluation
:::form
:::fields
thanks = thanks
mail: none
chart: public
Practice reference*: text as reference
The workshop was useful*: scale Strongly disagree | Disagree | Neither agree nor disagree | Agree | Strongly agree | (I do not know) as useful
Workshop session*: select Morning | Afternoon as session
Save evaluation: submit
:::
:::"""
ANSWERS = [('compass', 'Strongly disagree', 'Morning'), ('lantern', 'Neither agree nor disagree', 'Morning'), ('atlas', 'Strongly agree', 'Afternoon'), ('harbour', 'I do not know', 'Afternoon'), ('pier', 'Strongly agree', 'Morning')]
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
get = "(q)=>fetch('api.php?a='+q,{credentials:'same-origin'}).then(r=>r.json())"

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB').new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    def save_as(name, text):
        page.evaluate(post, ['create', {'name': name, 'typ': 'p'}]); page.goto(BASE + '/u5/?edit=' + name); page.wait_for_selector('#code', timeout=15000)
        page.fill('#code', text); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
    source = lambda name: (page.evaluate(get, 'object&name=' + name).get('object') or {}).get('fields', {}).get('content_1', '')
    anon = browser.new_context(viewport={'width': 1100, 'height': 800}, locale='en-GB'); ap = anon.new_page()
    visit = lambda name: anon.request.get(BASE + '/index.php?c=' + name + '&l=en').text()
    try:
        save_as(FORM, form_src); save_as(CLOSED, form_src.replace('chart: public\n', ''))
        save_as(ALL, f'# What you told us\n\n{{{{chart form="{FORM}"}}}}\n\nThank you.\n')
        save_as(SOME, f'# Reviewed answers\n\n{{{{chart form="{FORM}" fields="session" status="4" from="3"}}}}\n')
        save_as(SHUT, f'# Not for visitors\n\n{{{{chart form="{CLOSED}"}}}}\n')
        save_as(NONE, f'# No such form\n\n{{{{chart form="zztcpnothing{tag}"}}}}\n')
        ok('the command comes back from the store as it was typed', source(ALL).strip().split('\n')[2] == '{{chart form="' + FORM + '"}}' and 'fields="session" status="4" from="3"' in source(SOME), [source(ALL), source(SOME)])

        token = page.evaluate('window.U5BOOT.token')
        preview = lambda name: page.request.post(BASE + '/u5/preview.php', form={'name': name, 'l': 'en', 'token': token}).text()
        empty = visit(ALL)
        ok('before the first answer a visitor gets no chart, and the page around it stands', not charts_of(empty) and 'Thank you.' in empty and 'u5chartnote' not in empty, empty[-500:])
        ok('the editor reads in the preview that it appears with the first answer', 'it appears with the first answer; there is none yet.' in preview(ALL), preview(ALL)[-500:])

        for name in (FORM, CLOSED):
            for ref, useful, session in ANSWERS:
                ap.goto(BASE + '/index.php?c=' + name + '&l=en'); ap.wait_for_selector('form[name=u5form]', timeout=15000)
                ap.fill('[name=reference_mandatory]', ref); ap.select_option('[name=useful_mandatory]', label=useful); ap.select_option('[name=session_mandatory]', label=session)
                ap.click('form[name=u5form] input[type=submit]'); ap.wait_for_url('**c=thanks**', timeout=20000)
        records = page.evaluate(get, 'records&form=' + FORM).get('records', [])
        ok('the form has five records', len(records) == 5, len(records))

        # ---- every list of the form
        html = visit(ALL); found = charts_of(html)
        chart = found[0] if found else {'questions': [], 'tags': []}
        q = {x['field']: x for x in chart['questions']}
        ok('a visitor without a session gets one chart of the five records, with the two lists of the form in its order', len(found) == 1 and chart['form'] == FORM and chart['records'] == '5' and list(q) == ['useful_mandatory', 'session_mandatory'], found)
        ok('the choice of two: the question, n = 5, Morning 3 (60%), Afternoon 2 (40%), each bar as wide as its share',
           re.sub(r'\s+', ' ', q.get('session_mandatory', {}).get('caption', '')).replace('\xa0', ' ') == 'Workshop session n = 5' and q['session_mandatory']['rows'] == [['Morning', '3', '60%', '60'], ['Afternoon', '2', '40%', '40']], q.get('session_mandatory'))
        ok('the scale: every step in the order of the form, also those nobody chose, and "I do not know"',
           q.get('useful_mandatory', {}).get('rows') == [['Strongly disagree', '1', '20%', '20'], ['Disagree', '0', '0%', ''], ['Neither agree nor disagree', '1', '20%', '20'], ['Agree', '0', '0%', ''], ['Strongly agree', '2', '40%', '40'], ['I do not know', '1', '20%', '20']]
           and 'The workshop was useful' in q['useful_mandatory']['caption'], q.get('useful_mandatory'))
        ok('the free text is no part of it: no answer and no field name of it reaches the page', not any(ref in html for ref, _, _ in ANSWERS) and 'reference' not in html.split('class="u5chart"', 1)[-1].split('</div>', 1)[0], html[:200])
        inside = html.split('class="u5chart"', 1)[-1].split('</div>', 1)[0]
        ok('it is plain HTML: tables with row headings, one style sheet, no script and no frame', set(chart['tags']) <= {'style', 'table', 'caption', 'small', 'tbody', 'tr', 'th', 'td', 'span'} and '<script' not in inside and '<iframe' not in inside and inside.count('scope="row"') == 8 and html.count('<style>:where(.u5chart)') == 1, sorted(set(chart['tags'])))
        ok('the mark of the command reaches no visitor', 'u5ng-chart' not in html and '{{chart' not in html, html[:200])

        # ---- fields, status, from
        html = visit(SOME)
        ok('a chart of the records with status 4, from three answers on: no record has that status yet, so the visitor gets nothing', not charts_of(html) and 'u5chartnote' not in html and 'Morning' not in html, html[-600:])
        ok('and the preview says how many it waits for', 'it appears from 3 answers on with status 4; there is none yet.' in preview(SOME), preview(SOME)[-500:])
        for r in records[:3]: page.evaluate(post, ['record', {'id': r['id'], 'status': 4}])
        found = charts_of(visit(SOME)); done = {(x['fields']['session_mandatory']) for x in records[:3]}
        want = [['Morning', str(sum(1 for x in records[:3] if x['fields']['session_mandatory'] == 'Morning'))], ['Afternoon', str(sum(1 for x in records[:3] if x['fields']['session_mandatory'] == 'Afternoon'))]]
        ok('three records are set to status 4: the chart appears, with these three only and the one field asked for',
           len(found) == 1 and found[0]['records'] == '3' and [x['field'] for x in found[0]['questions']] == ['session_mandatory'] and [r[:2] for r in found[0]['questions'][0]['rows']] == want, [found, want])
        ok('the chart of all records still counts five', charts_of(visit(ALL))[0]['records'] == '5')

        # ---- a form that does not allow it; a form that does not exist
        shut, none = visit(SHUT), visit(NONE)
        ok('a form without "chart: public": the visitor gets no chart, no count and no word of its choices', not charts_of(shut) and 'Morning' not in shut and 'Strongly' not in shut and 'u5chartnote' not in shut, shut[-600:])
        ok('the editor reads in the preview why: the form does not allow it', 'u5chartnote' in preview(SHUT) and 'does not allow it' in preview(SHUT) and 'ALLOW_CHART_PUBLICATION' in preview(SHUT) and not charts_of(preview(SHUT)), preview(SHUT)[-600:])
        ok('a form that does not exist: nothing for the visitor, and the preview says so', not charts_of(none) and 'u5chartnote' not in none and 'there is no such form' in preview(NONE), none[-400:])
        ok('the preview of the page whose chart needs three reviewed answers shows the chart as visitors get it', len(charts_of(preview(SOME))) == 1)

        # ---- the form is renamed: the chart follows
        page.goto(BASE + '/u5/?edit=' + FORM); page.wait_for_selector('.ed-bar h1', timeout=15000)
        page.locator('.menu > button').click(); page.locator('.menu-list button', has_text='Rename').first.click(); page.wait_for_selector('.modal #newname', timeout=10000)
        page.fill('#newname', MOVED); page.locator('.modal button.primary').click()
        page.wait_for_function("n => !document.querySelector('.modal') && document.querySelector('.ed-bar h1') && document.querySelector('.ed-bar h1').textContent.indexOf(n) === 0", arg=MOVED, timeout=30000)
        found = charts_of(visit(ALL))
        ok('the form is renamed: the command on the page names the new name, and the visitor still gets the chart of the five records',
           '{{chart form="' + MOVED + '"}}' in source(ALL) and 'status="4"' in source(SOME) and MOVED in source(SOME) and len(found) == 1 and found[0]['form'] == MOVED and found[0]['records'] == '5', [source(ALL), found])

        # ---- a form written in HTML, with radio buttons and a list, in two languages
        langs = [l for l in page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.languages)") if l.get('active')]
        def save_langs(name, texts):   # one text per language of the site, in its order
            page.evaluate(post, ['create', {'name': name, 'typ': 'p'}]); page.goto(BASE + '/u5/?edit=' + name); page.wait_for_selector('#code', timeout=15000)
            for k, text in enumerate(texts[:len(langs)]):
                page.locator('.ed-tabs button.lang').nth(k).click(); page.wait_for_selector('#code', timeout=15000); page.fill('#code', text)
            page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
        lunch = lambda q1, veg, fish, q2, am, pm: (f'# Lunch\n:::form\n:::html\n<!-- ALLOW_CHART_PUBLICATION -->\n<label id="zzq1">{q1}</label><span aria-labelledby="zzq1"><input type="radio" name="lunch" value="veg"> {veg} '
            f'<input type="radio" name="lunch" value="fish"> {fish}</span>\n<label>{q2} <select name="slot"><option value="am">{am}</option><option value="pm">{pm}</option></select></label>\n<input type="hidden" name="thanks" value="thanks"><input type="hidden" name="in2my" value="off"><input type="hidden" name="em2cu" value="off"><input type="hidden" name="em2me" value="off">\n<input type="submit" value="OK">\n:::\n:::\n')
        words = [('Which lunch?', 'Vegetarian', 'Fish', 'When?', 'Morning', 'Afternoon'), ('Welches Mittagessen?', 'Vegetarisch', 'Fisch', 'Wann?', 'Vormittag', 'Nachmittag')]
        save_langs(LUNCH, [lunch(*w) for w in words])
        save_langs(TWO, [f'# Lunch, counted\n\n{{{{chart form="{LUNCH}"}}}}\n'] * 2)
        for meal, slot in (('veg', 'am'), ('veg', 'pm'), ('fish', 'am')):
            anon.request.post(BASE + '/formsave.php?n=' + LUNCH + '&l=' + langs[0]['code'], form={'thanks': 'thanks', 'in2my': 'off', 'em2cu': 'off', 'em2me': 'off', 'lunch': meal, 'slot': slot},
                              headers={'Referer': BASE + '/index.php?c=' + LUNCH + '&l=' + langs[0]['code']})
        seen = [charts_of(anon.request.get(BASE + '/index.php?c=' + TWO + '&l=' + l['code']).text()) for l in langs[:2]]
        rows = lambda w: [[w[0], [[w[1], '2', '67%', '67'], [w[2], '1', '33%', '33']]], [w[3], [[w[4], '2', '67%', '67'], [w[5], '1', '33%', '33']]]]
        got = lambda found: [[re.sub(r'\s*n\s*=\s*\d+$', '', re.sub(r'\s+', ' ', q['caption'].replace('\xa0', ' ')).strip()), q['rows']] for q in (found[0]['questions'] if found else [])]
        ok('a form written in HTML: a group of radio buttons and a list, each with its question, its choices in their words and the counts of three answers (2 and 1, 67% and 33%)',
           len(seen[0]) == 1 and seen[0][0]['records'] == '3' and got(seen[0]) == rows(words[0]), [got(seen[0]), rows(words[0]), re.findall(r'u5chartnote.{0,300}', preview(TWO))])
        if len(langs) > 1:
            ok('the same page in the second language of the site: the questions and choices in the words of that language, the same counts',
               len(seen[1]) == 1 and got(seen[1]) == rows(words[1]), [got(seen[1]), rows(words[1])])

        # ---- a form written with fields in two languages: each choice carries the value that is stored
        if len(langs) > 1:
            tour = lambda q1, hill, lake, q2, am, pm, send: (f'# Tour\n:::form\n:::fields\nthanks = thanks\nmail: none\nchart: public\n{q1}*: radio {hill} => hill | {lake} => lake as tour\n'
                f'{q2}*: select {am} => am | {pm} => pm as slot\n{send}: submit\n:::\n:::\n')
            tw = [('Which tour?', 'Hill', 'Lake', 'When?', 'Morning', 'Afternoon', 'Send'), ('Welche Tour?', 'Berg', 'See', 'Wann?', 'Vormittag', 'Nachmittag', 'Senden')]
            save_langs(TOUR, [tour(*w) for w in tw])
            save_langs(TOURS, [f'# Tours, counted\n\n{{{{chart form="{TOUR}"}}}}\n'] * 2)
            for k, (place, slot) in ((0, ('hill', 'am')), (0, ('hill', 'pm')), (1, ('hill', 'am')), (1, ('lake', 'am'))):     # two answers in each language, through the form itself
                ap.goto(BASE + '/index.php?c=' + TOUR + '&l=' + langs[k]['code']); ap.wait_for_selector('form[name=u5form]', timeout=15000)
                ap.check('input[name=tour_mandatory][value=' + place + ']'); ap.select_option('[name=slot_mandatory]', value=slot)
                ap.click('form[name=u5form] input[type=submit]'); ap.wait_for_url('**c=thanks**', timeout=20000)
            stored = sorted((r['fields'].get('tour_mandatory'), r['fields'].get('slot_mandatory')) for r in page.evaluate(get, 'records&form=' + TOUR).get('records', []))
            ok('a form written with fields in two languages, each choice with its value: four answers, two in each language, are stored by value', stored == [('hill', 'am'), ('hill', 'am'), ('hill', 'pm'), ('lake', 'am')], stored)
            seen = [charts_of(anon.request.get(BASE + '/index.php?c=' + TOURS + '&l=' + l['code']).text()) for l in langs[:2]]
            rows = lambda w: [[w[0], [[w[1], '3', '75%', '75'], [w[2], '1', '25%', '25']]], [w[3], [[w[4], '3', '75%', '75'], [w[5], '1', '25%', '25']]]]
            ok('its chart counts the four as one set and words them in the language of the visitor, in both languages',
               got(seen[0]) == rows(tw[0]) and got(seen[1]) == rows(tw[1]) and seen[0][0]['records'] == '4', [got(seen[0]), got(seen[1])])

        # ---- as a visitor sees it: wide, narrow, and against a rule of the site
        ap.goto(BASE + '/index.php?c=' + ALL + '&l=en'); ap.wait_for_selector('.u5chart table', timeout=15000)
        bars = ap.eval_on_selector_all('.u5chart table[data-field=session_mandatory] .u5chartb span', "l => l.map(x => { var c = getComputedStyle(x.parentElement); return Math.round(100 * x.getBoundingClientRect().width / (x.parentElement.clientWidth - parseFloat(c.paddingLeft) - parseFloat(c.paddingRight))); })")
        ok('in the browser the two bars are drawn 60 and 40 hundredths of their column wide', len(bars) == 2 and abs(bars[0] - 60) <= 1 and abs(bars[1] - 40) <= 1, bars)
        if SHOTS: ap.locator('.u5chart').screenshot(path=SHOTS + '/chart-page.png')
        weight = lambda: ap.eval_on_selector('.u5chart caption', "x => getComputedStyle(x).fontWeight")
        before = weight(); ap.add_style_tag(content='.u5chart caption{font-weight:300}')
        ok('a plain rule of the site for .u5chart wins over the built-in look', before in ('700', 'bold') and weight() == '300', [before, weight()])
        ap.set_viewport_size({'width': 340, 'height': 700}); ap.reload(); ap.wait_for_selector('.u5chart table', timeout=15000)
        narrow = ap.evaluate("() => ({bars: [...document.querySelectorAll('.u5chart .u5chartb')].filter(x => getComputedStyle(x).display !== 'none').length, wide: Math.max(...[...document.querySelectorAll('.u5chart table')].map(x => x.getBoundingClientRect().right)), view: document.documentElement.clientWidth, counts: [...document.querySelectorAll('.u5chart .u5chartn')].filter(x => x.getBoundingClientRect().width > 0).length})")
        ok('on a narrow screen the bars go and the numbers stay: every count is shown, and no table is wider than the screen', narrow['bars'] == 0 and narrow['counts'] == 8 and narrow['wide'] <= narrow['view'] + 1, narrow)
        if SHOTS: ap.locator('.u5chart').screenshot(path=SHOTS + '/chart-page-narrow.png')
        ok('no script error in the backend', not errors, errors)
    finally:
        for n in (FORM, CLOSED, MOVED, LUNCH, TOUR):
            try:
                for r in (page.evaluate(get, 'records&form=' + n).get('records') or []): page.evaluate(post, ['record', {'id': r['id'], 'status': 9}])
            except Exception: pass
        for n in (FORM, CLOSED, ALL, SOME, SHUT, NONE, MOVED, LUNCH, TWO, TOUR, TOURS):
            try: page.evaluate(post, ['delete', {'name': n}])
            except Exception: pass
        if notation0 != 'ng':
            try: page.evaluate(post, ['notation', {'to': notation0}])
            except Exception: pass
        browser.close()

passed = sum(1 for _, c in checks if c)
print(f'--- {passed} passed, {len(checks) - passed} failed ---')
sys.exit(0 if passed == len(checks) else 1)
