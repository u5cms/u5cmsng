#!/usr/bin/env python3
"""The chart of form data in the NG backend: when the records came in, and each field's answers.

    python3 tests/ng-records-chart.py NG_URL [SITE_ROOT [SHOTS_DIR]]

A questionnaire in the NG notation (a scale of five steps with "I do not know", a choice of
two) and a form written in HTML get four answers each. Summary in Form data must then show a
row of columns for the days the records came in, the question a visitor read above each
field, the steps of a scale in colours that run from one pole to the other, and offer each
chart as an SVG picture that stands on its own. The pictures are read back as XML and
compared with the answers. Last, the chart for visitors (chart.php, the page inherited from
classic u5CMS): a visitor gets it only for the form that allows its publication.

With SITE_ROOT (the folder NG_URL is served from) the records are moved back in time with
tests/ng-records-timeline.php, so that the row has days with and without records.
Works only with its own zzt… pages and records, and removes the pages at the end.
Needs Playwright (Chromium).
"""
import os, subprocess, sys, time
import xml.etree.ElementTree as ET
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright

if len(sys.argv) < 2: sys.exit(__doc__)
BASE = sys.argv[1].rstrip('/')
SITE = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else None
SHOTS = sys.argv[3] if len(sys.argv) > 3 else None
HERE = os.path.dirname(os.path.abspath(__file__))
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:700]))

tag = str(int(time.time()))[-5:]
FORM, BYHAND = 'zztchart' + tag, 'zztcharthtml' + tag
form_src = """# Workshop evaluation
:::form
:::fields
thanks = thanks
mail: none
Practice reference*: text as reference
The workshop was useful*: scale Strongly disagree | Disagree | Neither agree nor disagree | Agree | Strongly agree | (I do not know) as useful
Workshop session*: select Morning | Afternoon as session
Save evaluation: submit
:::
:::"""
byhand_src = """# Evaluation, written in HTML
:::form
:::html
<input type="hidden" name="thanks" value="thanks">
<input type="hidden" name="in2my" value="off">
<input type="hidden" name="em2cu" value="off">
<input type="hidden" name="em2me" value="off">
<!-- ALLOW_CHART_PUBLICATION -->
<label>Was the room <b>easy</b> to find?
<select name="room">
<option value="">Please choose</option>
<option value="yes">Yes</option>
<option value="no">No</option>
</select>
</label>
<button type="submit">Save</button>
:::
:::"""
ANSWERS = [('compass', 'Strongly disagree', 'Morning'), ('lantern', 'Neither agree nor disagree', 'Morning'), ('atlas', 'Strongly agree', 'Afternoon'), ('harbour', 'I do not know', 'Afternoon')]
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
SVG = '{http://www.w3.org/2000/svg}'

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 760}, locale='en-GB', accept_downloads=True)
    page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    if page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)") != 'ng':
        page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    try:
        for name, src in ((FORM, form_src), (BYHAND, byhand_src)):
            page.evaluate(post, ['create', {'name': name, 'typ': 'p'}])
            page.goto(BASE + '/u5/?edit=' + name); page.wait_for_selector('#code', timeout=15000)
            page.fill('#code', src); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
        anon = browser.new_context(locale='en-GB'); ap = anon.new_page()
        for ref, useful, session in ANSWERS:
            ap.goto(BASE + '/index.php?c=' + FORM + '&l=en'); ap.wait_for_selector('form[name=u5form]', timeout=15000)
            ap.fill('[name=reference_mandatory]', ref); ap.select_option('[name=useful_mandatory]', label=useful); ap.select_option('[name=session_mandatory]', label=session)
            ap.click('form[name=u5form] input[type=submit]'); ap.wait_for_url('**c=thanks**', timeout=20000)
        for room in ('yes', 'yes', 'no', 'yes'):
            anon.request.post(BASE + '/formsave.php?n=' + BYHAND + '&l=en', data=urlencode({'thanks': 'thanks', 'in2my': 'off', 'em2cu': 'off', 'em2me': 'off', 'room': room}),
                              headers={'Referer': BASE + '/index.php?c=' + BYHAND + '&l=en', 'Content-Type': 'application/x-www-form-urlencoded'})
        anon.close()
        if SITE:   # compass 9 days ago, lantern and atlas 2 days ago, harbour today
            done = subprocess.run(['php', os.path.join(HERE, 'ng-records-timeline.php'), SITE, 'backdate', FORM, '9,2,2,0'], capture_output=True, text=True)
            ok('the records were moved back in time for this test', done.returncode == 0, done.stdout + done.stderr)

        def open_summary(form):
            page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on'); page.click('.views button:nth-child(2)')
            page.wait_for_selector('[id="form-' + form + '"]', timeout=15000); page.locator('[id="form-' + form + '"]').click()
            page.wait_for_function("n => document.querySelector('.ed-bar h1') && document.querySelector('.ed-bar h1').textContent.indexOf(n) === 0 && document.querySelectorAll('table.records tbody tr').length === 4", arg=form, timeout=15000)
            page.click('#recsummary'); page.wait_for_selector('.summary .sum', timeout=15000)
        card = lambda field: page.locator('.summary .sum[data-field="' + field + '"]')
        def picture(button):
            with page.expect_download() as dl: button.click()
            raw = open(dl.value.path(), 'rb').read()
            return dl.value.suggested_filename, raw, ET.fromstring(raw)

        # ---- when the records came in
        open_summary(FORM)
        cols = page.locator('#rectime g.col').evaluate_all("g => g.map(x => +x.getAttribute('data-n'))")
        head = page.inner_text('#rectime h2')
        if SITE:
            ok('the row has a column for each of the ten days from the first record to the last, also for days without one', cols == [1, 0, 0, 0, 0, 0, 0, 2, 0, 1] and page.locator('#rectime .timeplot').get_attribute('data-unit') == 'day', cols)
            ok('the heading says how many records, from when to when, and by which period', head.startswith('When the records came in') and '4 records' in head and ' to ' in head and 'per day' in head, head)
            ok('the highest column carries its count; a day without a record has no column', page.locator('#rectime svg > text').first.text_content() == '2' and page.locator('#rectime g.col path').count() == 3, page.inner_html('#rectime .timeplot')[:300])
            page.locator('#rectime g.col').nth(7).hover()
            read = page.inner_text('#rectime .readout')
            ok('pointing at a column says its day and its count', read.endswith(': 2') and len(read.split('.')) == 3, read)
        else:
            ok('all four records came today: the card says so in words and draws no row for a single day', cols == [] and '4 records' in head and page.locator('#rectime .svgbtn').count() == 0, [cols, head])
        if SHOTS: os.makedirs(SHOTS, exist_ok=True); page.screenshot(path=os.path.join(SHOTS, 'records-chart.png'))
        if SITE:
            name, raw, svg = picture(page.locator('#rectime .svgbtn'))
            gcols = [int(g.get('data-n')) for g in svg.iter(SVG + 'g') if g.get('class') == 'col']
            texts = [x.text for x in svg.iter(SVG + 'text')]
            ok('the row of columns is saved as an SVG picture that stands on its own: valid XML, a white ground, its title, the form and the same counts',
               name == FORM + '-records.svg' and raw.startswith(b'<?xml') and gcols == cols and svg.find(SVG + 'rect').get('fill') == '#ffffff' and any(FORM in (x or '') for x in texts) and 'var(' not in raw.decode(), [name, gcols, texts])
            if SHOTS: open(os.path.join(SHOTS, 'records-chart-timeline.svg'), 'wb').write(raw)

        # ---- the question, and a scale in colours from one pole to the other
        useful = card('useful_mandatory')
        ok('the card of a field shows the question a visitor read, under the name of the field', useful.locator('.question').inner_text() == 'The workshop was useful' and useful.locator('h2').inner_text().startswith('useful*'), useful.inner_text())
        colours = useful.locator('.bars li .bar i').evaluate_all("i => i.map(x => getComputedStyle(x).backgroundColor)")
        ok('the steps of the scale run from red over grey to blue, and "I do not know" stays apart in the muted colour',
           colours[:5] == ['rgb(179, 64, 60)', 'rgb(217, 138, 132)', 'rgb(154, 160, 166)', 'rgb(134, 174, 216)', 'rgb(47, 111, 179)'] and colours[5] not in colours[:5], colours)
        session = card('session_mandatory')
        plain = session.locator('.bars li .bar i').evaluate_all("i => i.map(x => getComputedStyle(x).backgroundColor)")
        ok('a choice that is not a scale keeps one colour for all its answers', len(set(plain)) == 1 and plain[0] not in colours[:5], plain)
        ok('a free text of four different answers offers no picture', card('reference_mandatory').locator('.svgbtn').count() == 0 and card('reference_mandatory').locator('.bars').count() == 0, card('reference_mandatory').inner_text())

        name, raw, svg = picture(useful.locator('.svgbtn'))
        vals = [(g.get('data-value'), int(g.get('data-n'))) for g in svg.iter(SVG + 'g') if g.get('class') == 'val']
        texts = [x.text for x in svg.iter(SVG + 'text')]
        fills = [g.findall(SVG + 'rect')[1].get('fill') for g in svg.iter(SVG + 'g') if g.get('class') == 'val' and int(g.get('data-n'))]
        ok('the picture of the scale holds every step with its count, also the steps nobody chose', name == FORM + '-useful.svg' and vals == [('+1', 1), ('+2', 0), ('+3', 1), ('+4', 0), ('+5', 1), ('+9', 1)], [name, vals])
        ok('it is headed by the question and says the form, how many answered and the figures of the scale',
           texts[0] == 'The workshop was useful' and FORM in texts[1] and '4 of 4 answered' in texts[1] and 'mean 3 · median 3 · deviation 2' in texts[1], texts[:2])
        ok('each answer is written out with its count and share, so the picture reads without its colours', 'Strongly disagree (+1)' in texts and texts.count('1 · 25 %') == 4 and texts.count('0 · 0 %') == 2, texts)
        ok('its bars have the colours of the summary and none that depends on the backend', fills == ['#b3403c', '#9aa0a6', '#2f6fb3', '#667079'] and 'var(' not in raw.decode(), fills)
        if SHOTS: open(os.path.join(SHOTS, 'records-chart-useful.svg'), 'wb').write(raw)

        # ---- the picture follows the selection
        page.fill('#recsearch', 'compass'); page.wait_for_function("document.getElementById('reccount').dataset.find === 'compass'", timeout=15000)
        page.wait_for_function("document.querySelector('#rectime h2 small') && document.querySelector('#rectime h2 small').textContent.indexOf('1 record ') === 0", timeout=15000)
        _, _, svg = picture(card('useful_mandatory').locator('.svgbtn'))
        texts = [x.text for x in svg.iter(SVG + 'text')]
        ok('with a search, the row of columns and the saved picture describe the records found: one record, no row for a single day, 100 %', '1 record ·' in page.inner_text('#rectime h2') and page.locator('#rectime svg').count() == 0 and '1 of 1 answered' in texts[1] and '1 · 100 %' in texts, [page.inner_text('#rectime h2'), texts[:3]])

        # ---- a form written in HTML
        open_summary(BYHAND)
        room = card('room')
        ok('the question of a form written in HTML is read from the label around its field, without its tags', room.locator('.question').inner_text() == 'Was the room easy to find?', room.inner_text())
        _, _, svg = picture(room.locator('.svgbtn'))
        ok('and heads its picture', next(svg.iter(SVG + 'text')).text == 'Was the room easy to find?' and [(g.get('data-value'), g.get('data-n')) for g in svg.iter(SVG + 'g') if g.get('class') == 'val'] == [('yes', '3'), ('no', '1')])

        # ---- the chart for visitors: only where the form allows it
        import re
        visitor = browser.new_context(locale='en-GB').request
        closed = visitor.get(BASE + '/chart.php?n=' + FORM).text()
        ok('a visitor who asks for the chart of a form that does not publish it gets the sign-in, no counts', 'type="password"' in closed and 'chart2.php' not in closed, closed[:300])
        opened = visitor.get(BASE + '/chart.php?n=' + BYHAND).text()
        frame = re.search(r'action="(chart2\.php\?n=' + BYHAND + r'&y=1)"[^>]*>\s*<input type="hidden" name="x1" value="([^"]+)"', opened)
        counts = visitor.post(BASE + '/' + frame.group(1), form={'x1': frame.group(2)}).text() if frame else ''
        counts = re.sub(r'\s+', ' ', re.sub(r'<script.*?</script>|<[^>]+>', ' ', counts, flags=re.S)).replace('&nbsp;', ' ')
        ok('a form written in the NG notation that carries ALLOW_CHART_PUBLICATION shows visitors its chart: Yes 3 (75%), No 1 (25%)', 'n=4' in opened and re.search(r'Yes\s+3 \(75%\)\s+No\s+1 \(25%\)', counts), [opened[:200], counts[:300]])
        ok('no script error in the backend', not errors, errors)
    finally:
        for n in (FORM, BYHAND):
            try: page.evaluate(post, ['delete', {'name': n}])
            except Exception: pass
        browser.close()

passed = sum(1 for _, c in checks if c)
print(f'--- {passed} passed, {len(checks) - passed} failed ---')
sys.exit(0 if passed == len(checks) else 1)
