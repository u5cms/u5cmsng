# Parity with classic u5CMS

[Handbook](../README.md) · [Roadmap](roadmap.md) · [Compatibility](compatibility.md) · [Architecture and tests](architecture.md)

## Summary

u5CMS NG must be able to do everything that classic u5CMS is documented to do, equally well or better. The measure is the documentation of classic u5CMS: its website documentation, its handbook and the documentation of its development lines. This page is the list by which that is checked. A row is closed only by evidence: a test in this repository, or a recorded exercise of the documented steps on an NG installation.

**State** 1.0.0-alpha.6. The list below is by area. Reading the sources page by page, and adding one row per documented capability, is under way; an area marked *to be itemised* has not been read in full yet.

## How a row is closed

| State | Meaning |
| --- | --- |
| Verified | A test or a recorded exercise shows the capability on NG. |
| Present | The component that provides it is part of NG and its own tests pass, but the documented steps have not been exercised on NG. |
| Better | NG does it in a way that removes a documented limitation; the difference is described. |
| Missing | NG cannot do it yet; it is on the [roadmap](roadmap.md). |

## Tutorials played through

The tutorials published for classic u5CMS are the practical test of parity: each one is carried out on NG from the first step to the last, on a fresh installation, and the result is recorded here. A tutorial is closed when every step works on NG and no step is harder than before; where NG offers a shorter way, the handbook describes that way. The conference seed (`u5conference.sql`) is exercised the same way: registration, submission, review and the organisers' views.

| Tutorial | Page name there | On NG |
|---|---|---|
| HTML, JavaScript, jQuery, PHP | `u5ehtmlandphp` | Open |
| List with expandable items and an expand-all button | `u5eexpander` | Played through in the NG notation: items that open by themselves, one button for all. `tests/ng-tutorial-tabs-expander.py`, 15 checks with the tabs. Shorter on NG: `:expandall[]` in place of a page of one's own with style and script that is then included. Not played: items with a search hit open by themselves. [Handbook](tabs-expandable.md) |
| Tabs on a page | `u5etabs` | Played through in the NG notation: three tabs in a row, one text at a time. Same test. Shorter on NG: tabs written one after the other form a row; the marks that join them are written by the compiler. [Handbook](tabs-expandable.md) |
| Personalised serial mails with variables | `u5eserialmails` | Built into Form data of the NG backend and played through with captured e-mail: placeholders, conditions, preview per record, test, dispatch, the queue. `tests/ng-formdata-message.py`, 30 checks. The tutorial page itself was not read again. [A message to the people who sent a form](message-to-senders.md) |
| Forms: extended functions | `u5eforms` | Read: the page is the list of the form tutorials in the rows below and holds no exercise of its own. |
| Forms: pseudo captcha | `u5ecaptcha` | Played: a wrong answer is refused, 99 accepted. Same test. On NG a line: `Question: captcha`, with another expected number `captcha 98`. Not played: Turnstile. [Handbook](forms.md) |
| Forms: mail transport | `u5formmail` | Open |
| Forms: file uploads | `u5euploads` | Played in the NG notation: an optional and a mandatory file in one form, refused without the mandatory one, both in the record. `tests/ng-tutorial-form-fields.py`. On NG a line: `Portrait*: upload`. Not played: public uploads (the setting is off as delivered), the settings for file names. [Handbook](forms.md) |
| Forms: datepicker | `u5edatepicker` | Solved differently on NG: `Day: date 2027-03-01..2027-03-31` uses the browser's own calendar and stores year-month-day; the tutorial builds a page with three lists and a calendar script and stores day/month/year. Played in the same test. A site that has the tutorial's page keeps it; it works as before. [Handbook](forms.md) |
| Forms: Ctrl+S shortcut | `u5eformctrls` | Played through in the NG notation: the two script lines of the tutorial written into the text send the form by Ctrl+S. `tests/ng-tutorial-form-ctrl-s.py`, 8 checks. Shorter on NG: `save: submit ctrl+s`; it sends the form through the same checks as the button, wherever the cursor is. [Forms](forms.md#the-kinds-of-field) |
| Forms and database: render entered data on a page | `u5erenderformdata` | The parts of the command are read and named ([parts](syntax-design.md#the-parts-of-a-record-command)); the steps are those of the rendering tutorial below |
| Forms and database: users edit their data | `u5eformedit` | Played through in the NG notation: a form its user opens again filled in and sends again, with the earlier answer kept; a list with entries added, changed and deleted. `tests/ng-tutorial-edit-own-data.py`, 14 checks. Shorter on NG: the list with its links is one line (`table="…" actions="edit,delete"`). Not played: only-mine restrictions, saving without leaving the form, a confirmation value for deleting, the public version of the list. [Handbook](edit-own-data.md) |
| Dyna-Form | `u5edynaform` | Open |
| Disable the notification e-mail to the user | `u5eemailnotification` | Played through in the NG notation with captured e-mail: three messages without a switch; each of `in2my`, `em2cu`, `em2me` removes its own; all three none; the record is stored every time. `tests/ng-tutorial-email-notification.py`, 12 checks. Shorter on NG: one line says who gets a message, `mail: visitor` or `mail: none`. [Forms](forms.md#messages-a-sent-form-causes) |
| Forms: text areas with character counter | `u5etextarea` | Played: `Text*: textarea 40..200` shows a counter and is refused outside the range. Same test. On NG a line; the tutorial builds a page with a script that is tied to one field name. [Handbook](forms.md) |
| Forms: store form data in cookies | `u5ecookies` | Played through in the NG notation: answers stored when a field is left, filled in again in the same and in another form, signs and accents included. `tests/ng-tutorial-stock-remember.py`. Shorter on NG: the word `remember` at the end of a field line replaces the `id`, the `onchange` and the script per field. [Forms](forms.md#answers-the-browser-remembers) |
| Forms: modify the form-data table view | `u5emodifyfd2` | Solved differently on NG: the tutorial's second example, uploaded pictures shown as pictures, is what Form data in the NG backend does by itself (`tests/ng-tutorial-form-fields.py`); its first example hides a link the NG view does not have. A page `modify!formdata2!php` still adds its script to the classic view; that is not played. |
| Forms: count items so an order cannot exceed the stock | `u5elimitedoffers` | Played through in the NG notation: stock shown, used up, refused, freed by status 5; the limit for one user with two users. Same test, 22 checks. Shorter on NG: `Apples: stock 82`, `Pears: stock 6 each 2`. Corrected on the way: an article left empty stopped the order on PHP 8; the display counted no orders when the address had further parameters and stopped with an error for a limit per user; the limit per user counted everyone's orders. The script takes the name of the form from the form, no longer from the address (a form on the homepage is not tested). [Forms](forms.md#articles-with-a-limited-stock) |
| PayPal in forms | `u5epaypal` | Open |
| Intranet: automatic inscriptions | `u5eautointranet` | Played through in the NG notation on the conference starting site, with captured e-mail: step 1 as field lines, a wrong answer refused, the login received, an intranet page opened with it. `tests/ng-tutorial-auto-intranet.py`, 9 checks. Corrected on the way: the address was read from the first field of the record; it is now the field `youremail` wherever it stands. Not played: the waiting time between orders. [Let visitors order a login](intranet-logins.md) |
| Multipage surveys | `u5emultiquest` | Played through in the NG notation: two pages, each a form that leads to the next, the address filled in on the second page; three people start, two finish. `tests/ng-tutorial-multipage-survey.py`, 15 checks. Shorter on NG: the e-mail line with `remember` on every page replaces the shared page and its two helper frames. Better on NG: Form data shows the answers of the pages side by side, matched by the address, and exports them as one file; no matching in a spreadsheet. [A survey over several pages](multipage-surveys.md) |
| Video: timecode links in captions | `u5eytt` | Open |
| Video: fallback | `youtubefallbackvideo` | Open |
| Conference management: a congress site with review process | `u5econgress` | The page describes the installation of the seed; the workflows are in the row of the conference site below |
| Hide content and comments | `u5ehidecontent` | Played through in the NG notation: veiled text, HTML comment, extended comment and PHP comment, each looked for on the page, in its source, in the title and in the search. `tests/ng-tutorial-hide-content.py`, 14 checks. Better on NG: a note for editors, `:::comment` or `:comment[…]`, reaches no visitor in any of the four places and does not need PHP switched on. [Hide text and leave notes](hide-content.md) |
| Resize the backend editor | `u5eresizeeditor` | Open |
| Keep scroll positions | `u5escroll` | Open |
| Settings in config.php | `u5econfigphp` | Open |
| Trusted browsers | `u5etrustedbrowser` | Open |
| Restrict IP ranges | `u5econfigphpcheckips` | Open |
| Export static pages | `u5exportstaticpages` | Open |
| HTTPS | `u5tlsssl` | Open |
| Rendering tutorial (PDF) | `rendertutorial` | Played through in the NG notation: form with upload, three visitors, records and status in the backend, output by field, status, separator, picture, several fields and as a table. `tests/ng-tutorial-render-form-data.py`, 25 checks. Shorter on NG: the table is one part of the command (`table="Name,E-mail"`). The form is written one line per field (`:::fields`). Found and fixed on the way: the status column of the records was labelled as publicity status; the preview of a form raised a script error. Not played: the script that colours the cells; the e-mail to the visitor. [Handbook](form-records.md) |
| Conference site from the seed: registration, submission, review, organisers' views | `u5conference.sql` | Played through on a new installation: login by e-mail, abstract with file, registration, reviewer assigned in the backend, review list and score, acceptance, public list. `tests/ng-tutorial-conference.py`, 17 checks, with captured e-mail. Changed on the way: the records table of the backend shows status and staff notes first and keeps a long answer to three lines until it is opened (rows of 60 to 78 pixels where they were 169 to 442). Not played: payment, profiles, questionnaire. [Handbook](conference.md) |

## By area

| Area | State | Evidence or gap |
| --- | --- | --- |
| Page syntax: headings, lists, links, tables, raw HTML sections, PHP in pages, custom syntax definitions | Verified | Every page of both starting sites and of a corpus written for the purpose renders identically before and after the copy-over (`tests/compare-frontend.py`). |
| Objects in pages: pictures, free pictures, albums, documents, audio and video, embedded video, external links | Verified | The same comparison; players and pictures additionally keep their size as a preferred maximum on small screens. |
| Record lists in pages (`:dat`) | Better | The classic selections are ported and compared on the corpus; NG adds sorting, limits and filters by form field, and contains a faulty command instead of failing the page. [`:dat` in NG](form-records.md) |
| Navigation, languages, homepage, sitemap, search, login page | Verified | Compared as special requests, signed out and signed in. |
| Site search: capitals and accents do not matter, a proposal for a misspelt word, phrases in quotation marks, the hit marked on the page it leads to and moved into view, also inside an item that opens; offline pages not found | Better | The classic search runs in NG. `tests/ng-search-browser.py`, 28 checks in a browser as a visitor, with accents in both directions, hyphens, a tab, a second language, a page that asks for a login and a page whose records are sorted by an answer. Corrected in NG: words in quotation marks are a phrase again (the input filter had turned the quotation marks into an entity, so they were searched as single words). `tests/ng-search-settings.py`, 28 checks: the three settings for pages that ask for a login, the kinds of object listed, and the search of a member from the intranet. Corrected there: the phrase in the member search, proposals that gave away words of a hidden excerpt, public pages lost with `$doesfindpasswordprotectedcontent='no'`, and the description of a document, which the NG backend did not offer. [The search of the site](search.md) |
| Small screens | Better | By stylesheet at every width, without a script and without another server. [Small screens](responsive.md) |
| Forms: saving, required fields, uploads, thanks mail, CSV export, revisable entries, multipage forms, calendar, generated forms | Present | The form engine is the classic one; its tests pass on NG, and a form submitted on an NG page and on a classic page stores byte-identical records. The handbook's form exercises have not been repeated on NG: *to be itemised*. |
| Form data in the backend: erase records for good | New | Classic u5CMS keeps every record and every earlier version. NG removes deleted records, their versions and their uploaded files on request, in two steps and with a log line. `tests/ng-records-erase.py`, 13 checks. [Erase records for good](backend.md#erase-records-for-good) |
| Form data in the backend: lists, status, export, statistics | Better | NG backend shows records, searches them across all answers, filters by status, changes status and notes, summarises each field (counts, shares, mean, median, deviation) and exports what is shown as CSV (`tests/ng-records-browser.py`, `tests/ng-handbook-forms-records.py`). The chart and mailings to the senders open the classic backend. |
| Protected pages, intranet, page logins, accounts and rights | Present | Signed-in comparison of every page; the classic access tests pass. *To be itemised.* |
| Mailings and mail delivery | Better | A message to the senders is written, previewed, tested and sent in Form data of the NG backend; jobs, rendering, dispatch and queue are the classic ones, shared by both backends (`tests/ng-formdata-message.py`, 30 checks). The classic mail-queue tests pass. Mailings to records imported from a spreadsheet use the classic view. |
| Editing: source, versions, conflicts, preview | Better | NG backend: live preview at three widths, visual editor, version comparison, conflict handling; the classic backend remains. [The backend](backend.md) |
| Files: upload, replace, delete, per-language versions, where used | Verified | Backend browser test. Keeping an original file name and sorting an album open the classic dialog. |
| Rename, copy | Better | Dialogs of the NG backend that run the classic transactions: files, versions and references go with the object, the NG text of the page stays as typed. `tests/ng-backend-rename-copy.py`, 18 checks in a browser, with a page that links to the renamed one, the search, a document and its file. The classic Rename tests pass. Corrected: the classic Rename window stayed empty when opened from the NG backend. [Rename and copy an object](backend.md#rename-and-copy-an-object) |
| Search index, background work, provisioning of access rules | Better | Classic tests pass on NG. The index holds the text NG's renderer shows, so pages in a form only NG knows are found; for other pages it is word for word the classic text. `tests/ng-index-rebuild.py`: a complete rebuild with NG and without, the two indexes compared (61 objects on the standard site, 63 on the conference site). `tests/ng-index-visits.py`, 11 checks: the rebuild started and carried on by visits, the quiet period, the notice. [The search index](search-index.md) |
| Backup and restore | Present | Classic tests pass; the NG update writes its own backup before it converts data. |
| Sign-in: trusted browsers, SAML | Present | Classic tests pass; sign-in starts at `u5admin/`. |
| Sign-in: OpenID Connect | Missing | [Roadmap](roadmap.md) 1.1 |
| Typed code objects, design export and reset, private files, further picture formats | Missing or partial | [Roadmap](roadmap.md) 1.3 and 1.4 |
| Configuration settings | Present | NG reads the same `config.php`; each setting has not been exercised on NG: *to be itemised*. |
