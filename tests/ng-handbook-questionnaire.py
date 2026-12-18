#!/usr/bin/env python3
"""
The handbook lesson "A questionnaire and what its answers say"
(docs/ng/questionnaires.md), carried out in a browser with answers whose
result is known.

    python3 tests/ng-handbook-questionnaire.py NG_URL [SHOTS_DIR]

NG_URL is a scratch installation with the standard seed and the backend
account Temp (the test switches the texts to the NG notation and back).
A questionnaire with a scale of five steps and "I do not know", a choice of
two and a free text; four answers; the summary in Form data compared with the
figures worked out by hand. A second form with the scale written in HTML.
The pages and records it creates start with "zzt"; the pages are deleted at the end.
"""
import os, sys, time
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip('/')
SHOTS = sys.argv[2] if len(sys.argv) > 2 else None
checks = []
def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:700]))

tag = str(int(time.time()))[-5:]
FORM, BYHAND = 'zzteval' + tag, 'zztevalhtml' + tag
form_src = """# Workshop evaluation
Please evaluate the workshop you have just attended.
:::form
:::fieldset Your answers
:::fields
thanks = thanks
mail: none
Practice reference*: text as reference
The workshop was useful*: scale Strongly disagree | Disagree | Neither agree nor disagree | Agree | Strongly agree | (I do not know) as useful
Workshop session*: select Morning | Afternoon as session
What should we improve?: textarea as comments
Save evaluation: submit
:::
:::
:::"""
byhand_src = """# Evaluation, written in HTML
:::form
:::html
<input type="hidden" name="thanks" value="thanks">
<input type="hidden" name="in2my" value="off">
<input type="hidden" name="em2cu" value="off">
<input type="hidden" name="em2me" value="off">
<label>Clear?
<select name="clear">
<option value="">Please choose</option>
<option value="1">Not at all</option>
<option value="2">Hardly</option>
<option value="3">Mostly</option>
<option value="4">Fully</option>
<option value="9">No opinion</option>
</select>
</label>
<p>Pace?
<label><input type="radio" name="pace" value="1"> Too slow</label>
<label><input type="radio" name="pace" value="2"> Right</label>
<label><input type="radio" name="pace" value="3"> Too fast</label>
<label><input type="radio" name="pace" value="9"> Cannot say</label>
</p>
<button type="submit">Save</button>
:::
:::"""
ANSWERS = [('compass', 'Strongly disagree', 'Morning', 'More time for questions'), ('lantern', 'Neither agree nor disagree', 'Morning', ''),
           ('atlas', 'Strongly agree', 'Afternoon', ''), ('harbour', 'I do not know', 'Afternoon', 'I had to leave early')]
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
records = """n=>fetch('api.php?a=records&form='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json())"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1360, 'height': 720}, locale='en-GB', accept_downloads=True)
    page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    notation0 = page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)")
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    for name, src in ((FORM, form_src), (BYHAND, byhand_src)):
        page.evaluate(post, ['create', {'name': name, 'typ': 'p'}])
        page.goto(BASE + '/u5/?edit=' + name); page.wait_for_selector('#code', timeout=15000)
        page.fill('#code', src); page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)

    anon = browser.new_context(locale='en-GB'); ap = anon.new_page()
    ap.goto(BASE + '/index.php?c=' + FORM + '&l=en'); ap.wait_for_selector('form[name=u5form]', timeout=15000)
    offered = ap.locator('[name=useful_mandatory] option').evaluate_all("o => o.map(x => [x.value, x.textContent])")
    ok('the scale offers its steps in order, valued +1 to +5, and "I do not know" valued +9', offered == [['', ''], ['+1', 'Strongly disagree'], ['+2', 'Disagree'], ['+3', 'Neither agree nor disagree'], ['+4', 'Agree'], ['+5', 'Strongly agree'], ['+9', 'I do not know']], offered)
    if SHOTS: os.makedirs(SHOTS, exist_ok=True); ap.screenshot(path=os.path.join(SHOTS, 'q1-form.png'))
    for ref, useful, session, comment in ANSWERS:
        ap.goto(BASE + '/index.php?c=' + FORM + '&l=en'); ap.wait_for_selector('form[name=u5form]', timeout=15000)
        ap.fill('[name=reference_mandatory]', ref); ap.select_option('[name=useful_mandatory]', label=useful); ap.select_option('[name=session_mandatory]', label=session)
        ap.fill('[name=comments]', comment); ap.click('form[name=u5form] input[type=submit]'); ap.wait_for_url('**c=thanks**', timeout=20000)
    for clear, pace in (('1', '2'), ('4', '2'), ('4', '3'), ('9', '9')):
        anon.request.post(BASE + '/formsave.php?n=' + BYHAND + '&l=en', data=urlencode({'thanks': 'thanks', 'in2my': 'off', 'em2cu': 'off', 'em2me': 'off', 'clear': clear, 'pace': pace}),
                          headers={'Referer': BASE + '/index.php?c=' + BYHAND + '&l=en', 'Content-Type': 'application/x-www-form-urlencoded'})
    anon.close()
    stored = {r['fields']['reference_mandatory']: r['fields']['useful_mandatory'] for r in page.evaluate(records, FORM)['records']}
    ok('four answers are stored with the values of the scale', stored == {'compass': '+1', 'lantern': '+3', 'atlas': '+5', 'harbour': '+9'}, stored)

    # ---- the summary against the figures worked out by hand
    page.goto(BASE + '/u5/'); page.wait_for_selector('.objects li.on'); page.click('.views button:nth-child(2)')
    page.wait_for_selector('[id="form-' + FORM + '"]', timeout=15000); page.locator('[id="form-' + FORM + '"]').click()
    page.wait_for_function("n => document.querySelector('.ed-bar h1') && document.querySelector('.ed-bar h1').textContent.indexOf(n) === 0 && document.querySelectorAll('table.records tbody tr').length === 4", arg=FORM, timeout=15000)
    page.click('#recsummary'); page.wait_for_selector('.summary .sum', timeout=15000)
    card = lambda field: page.locator('.summary .sum', has=page.locator('h2', has_text=field))
    useful = card('useful')
    ok('scale: every step is listed with its words, in the order of the scale, also the steps nobody chose',
       useful.locator('.bars li .v').all_inner_texts() == ['Strongly disagree (+1)', 'Disagree (+2)', 'Neither agree nor disagree (+3)', 'Agree (+4)', 'Strongly agree (+5)', 'I do not know (+9)'], useful.inner_text())
    ok('scale: counts and shares are of all four answers', useful.locator('.bars li .n').all_inner_texts() == ['1 · 25 %', '0 · 0 %', '1 · 25 %', '0 · 0 %', '1 · 25 %', '1 · 25 %'] and '4 of 4 answered' in useful.inner_text(), useful.inner_text())
    ok('scale: "I do not know" is marked as not part of the scale', useful.locator('.bars li.outside .v').all_inner_texts() == ['I do not know (+9)'])
    ok('scale: the figures are those of the three answers on the scale: 1 to 5, mean (1+3+5)/3 = 3, median 3, deviation sqrt((4+0+4)/2) = 2',
       '3 on the scale · 1 to 5 · mean 3 · median 3 · deviation 2' in useful.inner_text(), useful.locator('.figures').inner_text())
    session = card('session')
    ok('a choice of words has counts and shares and no figures', session.locator('.bars li .v').all_inner_texts() == ['Morning', 'Afternoon'] and session.locator('.bars li .n').all_inner_texts() == ['2 · 50 %', '2 · 50 %'] and session.locator('.figures').count() == 0, session.inner_text())
    ok('a free text says how many answered; with so few answers it lists them', '2 of 4 answered' in card('comments').inner_text() and sorted(card('comments').locator('.bars li .v').all_inner_texts()) == ['I had to leave early', 'More time for questions'], card('comments').inner_text())
    if SHOTS: page.screenshot(path=os.path.join(SHOTS, 'q2-summary.png'))

    # ---- another selection gives another result
    page.fill('#recsearch', 'compass'); page.wait_for_function("document.getElementById('reccount').dataset.find === 'compass'", timeout=15000)
    ok('one record selected: one answer, 100 %, deviation 0', '1 of 1 answered' in card('useful').inner_text() and card('useful').locator('.bars li .n').first.inner_text() == '1 · 100 %' and 'mean 1 · median 1 · deviation 0' in card('useful').inner_text(), card('useful').inner_text())
    page.fill('#recsearch', ''); page.wait_for_function("document.getElementById('reccount').dataset.find === '' && document.getElementById('reccount').textContent.indexOf('4 ') === 0", timeout=15000)
    harbour = [r for r in page.evaluate(records, FORM)['records'] if r['fields']['reference_mandatory'] == 'harbour'][0]['id']
    page.evaluate(post, ['record', {'id': harbour, 'status': 4}])
    page.select_option('.ed-bar select:not(#recwith)', '1'); page.wait_for_function("document.getElementById('reccount').textContent.indexOf('3 ') === 0", timeout=15000)
    u = card('useful')
    ok('status new only: three answers, all on the scale, shares of three', '3 of 3 answered' in u.inner_text() and u.locator('.bars li .n').all_inner_texts() == ['1 · 33.3 %', '0 · 0 %', '1 · 33.3 %', '0 · 0 %', '1 · 33.3 %', '0 · 0 %'] and 'on the scale' not in u.inner_text(), u.inner_text())
    with page.expect_download() as dl: page.click('#csvexport')
    lines = open(dl.value.path(), 'rb').read()[3:].decode('utf-8').split('\r\n')
    ok('the CSV file holds the values, to be checked in a spreadsheet', lines[0].startswith('ID;Status;Notes;User;reference*;useful*;session*;comments') and sorted(l.split(';')[5] for l in lines[1:4]) == ['+1', '+3', '+5'], lines[:4])

    # ---- a scale written in HTML
    page.locator('[id="form-' + BYHAND + '"]').click()
    page.wait_for_function("n => document.querySelector('.ed-bar h1') && document.querySelector('.ed-bar h1').textContent.indexOf(n) === 0 && document.querySelector('.summary .sum') !== null", arg=BYHAND, timeout=15000)
    c = card('clear')
    ok('written in HTML: values 1 to 4 are the scale, 9 after the gap is not', c.locator('.bars li .v').all_inner_texts() == ['Not at all (1)', 'Hardly (2)', 'Mostly (3)', 'Fully (4)', 'No opinion (9)'] and c.locator('.bars li.outside').count() == 1
       and c.locator('.bars li .n').all_inner_texts() == ['1 · 25 %', '0 · 0 %', '0 · 0 %', '2 · 50 %', '1 · 25 %'], c.inner_text())
    ok('written in HTML: the figures are those of 1, 4 and 4: mean 3, median 4, deviation sqrt((4+1+1)/2) = 1.73', '3 on the scale · 1 to 4 · mean 3 · median 4 · deviation 1.73' in c.inner_text(), c.locator('.figures').inner_text())

    c = card('pace')
    ok('written in HTML as radio buttons: the same reading', c.locator('.bars li .v').all_inner_texts() == ['Too slow (1)', 'Right (2)', 'Too fast (3)', 'Cannot say (9)'] and c.locator('.bars li .n').all_inner_texts() == ['0 · 0 %', '2 · 50 %', '1 · 25 %', '1 · 25 %']
       and c.locator('.bars li.outside').count() == 1 and '3 on the scale · 2 to 3 · mean 2.33 · median 2 · deviation 0.58' in c.inner_text(), c.inner_text())

    for name in (FORM, BYHAND): page.evaluate(post, ['delete', {'name': name}])
    if notation0 != 'ng': page.evaluate(post, ['notation', {'to': notation0}])
    ok('no JavaScript errors', not errors, errors[:3])
    browser.close()

failed = [n for n, c in checks if not c]
print(f'--- {len(checks) - len(failed)} passed, {len(failed)} failed ---')
sys.exit(1 if failed else 0)
