#!/usr/bin/env python3
"""Forms that visitors had open while their page was renamed, and while another form took the name.

    python3 tests/ng-rename-form-open.py NG_URL

1. A visitor opens the form on `walks` and fills it in. An editor renames the page to
   `trails`. The visitor presses Send: the form still posts to the old name. The answer must
   be stored with the renamed form, and the visitor must arrive at the thanks page.
2. The handover: a different form with the same field names is published under `walks`. A
   visitor of the new form and a visitor who still has the first form open both press Send.
   Each answer must be stored with the form its visitor filled in, never with the other, and
   each visitor must arrive at the thanks page of that form.
3. The second form is renamed too: tabs of both forms, opened under the same name at
   different times, still reach their own records.
4. A form on another page sends to the first form by an address written by hand, and the
   page is renamed with the links left as they are: drawn afresh, that form still reaches
   the renamed form. The site check reports the form: first as sending to an old name,
   then, once another page has taken the name, as sending to a replaced page.
5. The first form is deleted: a visitor who still has it open is told that the answer was
   not saved, and it is stored with no other form.

Works only with its own zzt… pages, and removes them at the end. Needs Playwright (Chromium).
"""
import sys, time
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright

if len(sys.argv) < 2: sys.exit(__doc__)
BASE = sys.argv[1].rstrip('/')
checks = []

def ok(name, cond, detail=''):
    checks.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' — ' + str(detail)[:600]))

tag = str(int(time.time()))[-5:]
WALKS, TRAILS, HIKES, NEVER, MAPS, ROUTES = 'zztfwalks' + tag, 'zztftrails' + tag, 'zztfhikes' + tag, 'zztfnever' + tag, 'zztfmaps' + tag, 'zztfroutes' + tag
THANKS_TOUR, THANKS_BOOKING = 'zztftour' + tag, 'zztfbooked' + tag
form = lambda title, thanks: f"""# {title}
:::form
:::fields
thanks = {thanks}
mail: none
Your name*: text as person
Send: submit
:::
:::"""
post = """([a,b])=>fetch('api.php?a='+a,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-U5-Token':window.U5BOOT.token},body:JSON.stringify(b)}).then(r=>r.json())"""
recs = "n=>fetch('api.php?a=records&form='+encodeURIComponent(n),{credentials:'same-origin'}).then(r=>r.json())"

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_context(viewport={'width': 1360, 'height': 800}, locale='en-GB').new_page()
    page.goto(BASE + '/u5/'); page.fill('input[name=u]', 'Temp'); page.fill('input[name=p]', 'FirstPassword7'); page.click('button[type=submit]')
    page.wait_for_selector('.objects li.on', timeout=15000)
    if page.evaluate("fetch('api.php?a=boot',{credentials:'same-origin'}).then(r=>r.json()).then(j=>j.notation)") != 'ng':
        page.evaluate(post, ['notation', {'to': 'ng'}]); page.reload(); page.wait_for_selector('.objects li.on', timeout=15000)
    names = lambda form: sorted(r['fields'].get('person_mandatory') for r in page.evaluate(recs, form).get('records', []))

    def save_as(name, text, public=False):
        page.evaluate(post, ['create', {'name': name, 'typ': 'p'}]); page.goto(BASE + '/u5/?edit=' + name); page.wait_for_selector('#code', timeout=15000)
        page.fill('#code', text)
        if public: page.locator('button', has_text='Access').first.click(); page.select_option('.form select', '0')
        page.keyboard.press('Control+s'); page.wait_for_function("document.getElementById('savebtn').disabled", timeout=10000)
    def rename(old, new, links=True):
        page.goto(BASE + '/u5/?edit=' + old); page.wait_for_selector('.ed-bar h1', timeout=15000)
        page.locator('.menu > button').click(); page.locator('.menu-list button', has_text='Rename').first.click()
        page.wait_for_selector('.modal #newname', timeout=10000); page.fill('#newname', new)
        if not links: page.uncheck('#renamelinks')
        page.locator('.modal button.primary').click()
        page.wait_for_function("n => !document.querySelector('.modal') && document.querySelector('.ed-bar h1') && document.querySelector('.ed-bar h1').textContent.indexOf(n) === 0", arg=new, timeout=30000)

    class Tab:
        """A visitor's window with the form of a page open and filled in."""
        def __init__(self, name, person):
            self.said = []; self.page = browser.new_context(locale='en-GB').new_page()
            self.page.on('dialog', lambda d: (self.said.append(d.message), d.accept()))
            self.page.goto(BASE + '/index.php?c=' + name + '&l=en'); self.page.wait_for_selector('form[name=u5form]', timeout=15000)
            self.page.fill('[name=person_mandatory]', person)
        def action(self): return self.page.get_attribute('form[name=u5form]', 'action')
        def heading(self): return self.page.locator('h1').first.inner_text()
        def send(self):
            """Press Send; the page arrived at, or what went wrong."""
            self.page.click('form[name=u5form] input[type=submit]')
            try: self.page.wait_for_url('**index.php?c=zztf*' + tag + '*f=*', timeout=15000)
            except Exception as e: return 'no thanks page: ' + ' / '.join(self.said)
            return self.page.url.split('c=')[1].split('&')[0]

    try:
        save_as(THANKS_TOUR, '# See you on the walk\n'); save_as(THANKS_BOOKING, '# Your booking is in\n')
        save_as(WALKS, form('Walking tour', THANKS_TOUR))
        first = Tab(WALKS, 'Before')
        ok('before the rename, an answer is stored with the form and the visitor reaches its thanks page', first.send() == THANKS_TOUR and names(WALKS) == ['Before'], names(WALKS))

        # ---- 1. the page is renamed while visitors have its form open
        during, old_tab, older_tab, last_tab = Tab(WALKS, 'During'), Tab(WALKS, 'Old tab'), Tab(WALKS, 'Older tab'), Tab(WALKS, 'Last tab')
        ok('a form says in its address when it was drawn', '&g=' in during.action() and WALKS in during.action(), during.action())
        rename(WALKS, TRAILS)
        ok('the form in the visitor\'s window still posts to the old name', WALKS in during.action(), during.action())
        ok('sent after the rename, the visitor arrives at the thanks page and sees no error', during.send() == THANKS_TOUR and not during.said, during.said)
        ok('the answer is stored with the renamed form, beside the earlier one, where the editor looks for it', names(TRAILS) == ['Before', 'During'], names(TRAILS))
        ok('and nothing is stored under the old name', names(WALKS) == [], names(WALKS))
        r = during.page.request.post(BASE + '/formsave.php?n=' + NEVER + '&l=en', data=urlencode({'thanks': 'thanks', 'person_mandatory': 'Nobody'}),
                                     headers={'Referer': BASE + '/index.php?c=' + NEVER + '&l=en', 'Content-Type': 'application/x-www-form-urlencoded'})
        ok('a name that never was a form is refused as before', 'Source form does not exist' in r.text() and names(NEVER) == [], r.text()[-200:])

        # ---- 2. the handover: a different form with the same fields is published under the old name
        save_as(WALKS, form('Boat booking', THANKS_BOOKING), public=True)
        booking = Tab(WALKS, 'New visitor')
        ok('a visitor who opens the old name now gets the new form', booking.heading() == 'Boat booking' and old_tab.heading() == 'Walking tour', [booking.heading(), old_tab.heading()])
        arrived_new, arrived_old = booking.send(), old_tab.send()
        ok('the visitor of the new form reaches its thanks page, and the answer is among its records', arrived_new == THANKS_BOOKING and 'New visitor' in names(WALKS), [arrived_new, names(WALKS)])
        ok('the visitor who still had the first form open reaches the thanks page of the first form, without an error', arrived_old == THANKS_TOUR and not old_tab.said, [arrived_old, old_tab.said])
        ok('that answer is stored with the first form, under its new name', names(TRAILS) == ['Before', 'During', 'Old tab'], names(TRAILS))
        ok('and never appears among the records of the form that took the name', names(WALKS) == ['New visitor'], names(WALKS))

        # ---- 3. the second form is renamed as well: two forms were drawn under the same name at different times
        booking_tab = Tab(WALKS, 'Booking tab')
        rename(WALKS, HIKES)
        arrived_booking, arrived_older = booking_tab.send(), older_tab.send()
        ok('a tab of the second form follows the second form', arrived_booking == THANKS_BOOKING and names(HIKES) == ['Booking tab', 'New visitor'], [arrived_booking, names(HIKES)])
        ok('a tab of the first form, opened under the same name before both renames, still follows the first form', arrived_older == THANKS_TOUR and names(TRAILS) == ['Before', 'During', 'Old tab', 'Older tab'], [arrived_older, names(TRAILS)])
        ok('an address without the mark of a form, sent to the old name by hand, goes where the old name leads visitors now',
           during.page.request.post(BASE + '/formsave.php?n=' + WALKS + '&l=en', data=urlencode({'thanks': 'thanks', 'in2my': 'off', 'em2cu': 'off', 'em2me': 'off', 'person_mandatory': 'By hand'}),
                                    headers={'Referer': BASE + '/index.php?c=' + WALKS + '&l=en', 'Content-Type': 'application/x-www-form-urlencoded'}).ok and 'By hand' in names(HIKES), names(HIKES))

        # ---- 4. a form on another page sends to the first form by a hand-written address; a rename leaves the links as they are
        save_as(MAPS, f'# Maps\n\n:::html\n<form name="u5form" method="post" action="formsave.php?n={TRAILS}&l=en" target="fvifr">\n<input type="hidden" name="thanks" value="{THANKS_TOUR}">\n<input type="hidden" name="in2my" value="off">\n<input type="hidden" name="em2cu" value="off">\n<input type="hidden" name="em2me" value="off">\n<input type="text" name="person_mandatory">\n<input type="submit" value="Join from the map">\n</form>\n<iframe name="fvifr" style="display:none"></iframe>\n:::\n', public=True)
        rename(TRAILS, ROUTES, links=False)
        map_tab = Tab(MAPS, 'From the map')
        ok('with the links left as they are, the form on the other page still names the old name, drawn afresh', TRAILS in map_tab.action() and '&g=' in map_tab.action(), map_tab.action())
        arrived_map = map_tab.send()
        ok('its answer reaches the renamed form, by the old address, and the visitor reaches the thanks page', arrived_map == THANKS_TOUR and names(ROUTES) == ['Before', 'During', 'From the map', 'Old tab', 'Older tab'], [arrived_map, map_tab.said, names(ROUTES)])
        forms = lambda: sorted((f['kind'], f['target']) for f in page.evaluate("fetch('api.php?a=check',{credentials:'same-origin'}).then(r=>r.json())").get('findings', []) if f['object'] == MAPS and f['kind'].startswith('form'))
        ok('the site check tells the editor that this form sends to an old name, and which page has it now', forms() == [('formold', ROUTES)], forms())
        save_as(TRAILS, '# Something else\n', public=True)
        ok('once another page has taken that name, the site check says so and names the page that had it', forms() == [('formtaken', ROUTES)], forms())
        page.evaluate(post, ['delete', {'name': TRAILS}])
        TRAILS = ROUTES   # the first form is called this from here on

        # ---- 5. the first form is deleted while a visitor still has it open
        page.evaluate(post, ['delete', {'name': TRAILS}])
        before = (names(HIKES), names(WALKS))
        arrived_last = last_tab.send()
        ok('when the form a visitor filled in no longer exists, the visitor is told that the answer was not saved', arrived_last.startswith('no thanks page') and any('not saved' in x for x in last_tab.said), [arrived_last, last_tab.said])
        ok('and the answer is stored with no other form', (names(HIKES), names(WALKS)) == before and 'Last tab' not in names(TRAILS), [names(HIKES), names(WALKS), names(TRAILS)])
    finally:
        for n in (WALKS, 'zztftrails' + tag, HIKES, ROUTES):
            try: page.evaluate(post, ['redirectremove', {'old': n}])
            except Exception: pass
        for n in (WALKS, 'zztftrails' + tag, HIKES, ROUTES, MAPS, THANKS_TOUR, THANKS_BOOKING):
            try: page.evaluate(post, ['delete', {'name': n}])
            except Exception: pass
        browser.close()

passed = sum(1 for _, c in checks if c)
print(f'--- {passed} passed, {len(checks) - passed} failed ---')
sys.exit(0 if passed == len(checks) else 1)
