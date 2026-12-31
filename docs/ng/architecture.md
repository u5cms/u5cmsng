# Architecture and tests of u5CMS NG

[u5CMS NG](../ng.md) · [Compatibility](compatibility.md) · [Update an installation](upgrade.md)

## Summary

NG is added to the classic tree and takes over one responsibility at a time. Today it owns the visitor front controller with its renderer, the update steps and a new backend. Everything else is classic code that keeps running against the same database. One boundary separates the two: NG works in UTF-8, classic code in Windows-1252, and text is converted where control passes from one to the other. Each replacement is accepted only when the classic release tests and the comparison tests pass.

**For** maintainers and contributors. **Version** NG 1.0.0-alpha.8. **You need** PHP 8.2 or newer with `mysqli`, `pdo_mysql`, `mbstring` and `gd`; MariaDB or MySQL; Python 3 and, for browser tests, Playwright with Chrome.

## Map of the tree

| Path | Role |
| --- | --- |
| `index.php` | NG front controller. Loads the classic environment at the top level, then NG, then sends the page. |
| `index-classic.php` | The classic front controller, unchanged. Used for the classic backend's previews (`p=1`, `p=2`), for `&u5classic=1`, on PHP older than 8.2 and while `fileversions/u5ng-off.txt` exists. |
| `src/php-gate.php` | The PHP 8.2 requirement and the page an older PHP shows in place of the NG backend. |
| `bootstrap.php` | Autoloader for `src/`, loads `config.php` when the classic environment has not done so. |
| `src/Front.php`, `src/run-pieces.php` | Page assembly as a generator of pieces; execution of classic tasks at the top level. |
| `src/Render/` | `Markup` (source syntax), `Objects` (P, I, F, A, D, V, Y, E), `Navigation`, `Dat`, `Forms`, `Responsive` (mode, stylesheets and navigation bar for small screens), `Layout` (media sizes as preferred maximum sizes). |
| `css/u5ng-responsive.css` | General rules for small screens; the site's rules are the code object `cssresponsive`. [Small screens](responsive.md) |
| `src/Migrate/MobileScript.php`, `stock-cssresponsive.css` | Reader that turns the style settings of `jsmobilespecific` into CSS, and the stylesheet for the stock design. |
| `src/Legacy.php`, `src/classic-input.php` | The encoding boundary and the classic session and ownership helpers. |
| `src/Migrate/`, `r/runonce.php` | Update steps. |
| `src/Admin/`, `src/entry/`, `u5/` | Backend API and interface. The files in `u5/` are stubs in plain syntax that check the PHP version and include `src/entry/`. |
| `src/Search.php` | Optional phrase search (`$u5ng_search='phrase'`). |
| everything else | Classic 12.10.48. Changed classic files: `r/runonce.php`, `u5admin/stylesheet-query.inc.php`, `u5admin/putcss.inc.php`, `authuser.php`, `sendintranetlogin.php`. |

Two rules hold for every file under `src/` that is a script rather than a class, and for `r/runonce.php`: it answers a direct request with 404 and does nothing, and the update hooks run only as a part of `r/runonce.php`. Files that an older PHP still reads (`index.php`, `authuser.php`, `sendintranetlogin.php`, `r/runonce.php`, `src/php-gate.php`, `src/Migrate/runonce-columns.php`, `u5/*.php`) use PHP 7.0 syntax only. `tests/ng-gate-syntax.php` checks both rules.

## How a visitor page is built

```mermaid
flowchart TD
    A["index.php (global scope)"] --> B["classic environment: connect, language, login gate"]
    B --> C["Front::pieces() generator"]
    C -->|"HTML piece"| E["output buffer"]
    C -->|"task: page PHP or u5sys.slot.php"| D["executed at the top level, Windows-1252"]
    D -->|"converted to UTF-8"| E
    E --> F["Front::finish(): charset, form and script attributes"]
```

1. `index.php` includes `connect.inc.php`, `chglang.inc.php`, `aclan.inc.php`, `render.inc.php`, `login.inc.php` and `htaccessandindexer.inc.php` exactly as the classic file did. Language redirects, the access gate, cookie refresh, trusted browsers and background indexing therefore keep their code.
2. `Front::pieces()` walks the template. For each `{{{slot}}}` it yields HTML, or a task: `['eval', code]` for rendered output that contains page PHP, `['include', file]` for a classic `u5sys.<slot>.php`.
3. `src/run-pieces.php`, included by `index.php` at the top level, echoes HTML pieces and runs tasks with `eval` or `include` right there. Page code consequently runs in the real global scope: variables it creates are globals, `global $x` inside a page function finds them, and `exit` ends the request with everything sent so far.
4. Two output buffers do the conversions: an inner one turns the Windows-1252 output of a task into UTF-8, the outer one applies `Front::finish()` to the whole page, also when page code exits.

`$_GET['c']` and `$_GET['l']` remain the single source of truth for the current object and language (`Site::$page`, `Site::$lang`). Slots change them in the same order as the classic slot files did, for example when the content slot falls back to the homepage.

## The renderer

`Markup::render()` keeps the classic algorithm step by step, because stored pages depend on its exact string behaviour: raw `[h:]` sections; escaping, line breaks and the ordered `inserts` definitions for everything else; clean-up and automatic paragraphs; then every remaining `[…]` token that names an object. `Objects` replaces the repeated branches of the classic file with tables that map the number of leading colons to size and position. `Dat` is a native port of the `:dat` command with the [NG additions](form-records.md).

## Writing from the NG backend

`u5/api.php` loads the classic backend environment, so the classic user check stays authoritative. A save calls the same primitives as the classic editors, in the same order: activity lock and write markers (`resource-activity.inc.php`, `index-work.inc.php`), `u5SaveSnapshot()`, the conflict policy, the digest-guarded `u5SaveResource()` with access provisioning, the text version, the transaction log and, for code objects, the export. The browser then asks `indexer.php?n=<name>` to index the object. Text travels to these functions as Windows-1252 with `&#NNN;` for other characters.

## Run the tests

Set the database variables first. The user needs the right to create databases.

```text
export U5CMS_TEST_PORT=3306 U5CMS_TEST_DB=test U5CMS_TEST_USER=root U5CMS_TEST_PASSWORD=
```

| Command | What it proves |
| --- | --- |
| `tests/run-classic-suite.sh` | The non-browser release tests of the classic line pass on this tree (55 tests). Run it on a 12.10.48 tree for the baseline. |
| `tests/dropin-upgrade-test.sh CLASSIC_TREE NG_TREE` | A classic installation with seed and corpus, NG copied over, sign-in, update twice, then every visitor page (signed out and signed in) and a set of special requests compared with the untouched copy. It also requests the include files directly, simulates a server with an older PHP, switches back to the classic pages with `fileversions/u5ng-off.txt` and runs the `responsive-layout` scenarios. `U5_DROPIN_BROWSER=1` adds the responsive browser test against the untouched copy, `U5_DROPIN_WEBKIT=1` the WebKit test; `U5_DROPIN_KEEP=1` keeps servers and database after a failure. `U5_DROPIN_SEED=u5conference.sql` uses the conference seed. |
| `tests/compare-frontend.py CLASSIC_URL NG_URL` | Page-by-page comparison of two installations on one database. `--show N` prints differing lines; `--queries "c=_sitemap&l=de …"` adds requests. |
| `tests/ng-backend-browser.py NG_URL [SHOTS] [CLASSIC_URL]` | Sign-in, edit, preview, save, versions, conflict, visual round trip on every page, typing in the visual editor, object lifecycle, `:dat` additions, code export, a form submitted in a real browser on NG and classic pages, form data and system views. |

| `php tests/ng-sitecheck.php SITE_ROOT` | The site check with prepared faults: lost references, navigation, media without file or alternative text, offline targets, languages, reachability, forms that send to a name that is gone, old or taken by another page; what must not be reported. |
| `php tests/ng-syntax-roundtrip.php SITE_ROOT [DATABASE ...]` | The converter between the classic and the NG notation: named cases, every page text of the site, 20 000 generated texts; each must come back character for character. Prints the share converted without a classic block. |
| `python3 tests/ng-tutorial-render-form-data.py NG_URL [SHOTS]` | A tutorial carried out in a browser in the NG notation: build a form, send it as three visitors, release a record, show the records by field, status, picture and as a table. |
| `python3 tests/ng-tutorial-edit-own-data.py NG_URL [SHOTS]` | A tutorial carried out in a browser in the NG notation: an intranet form its user opens again and sends again; a list with entries added, changed and deleted. |
| `python3 tests/ng-tutorial-conference.py NG_URL MAIL_DIR [SHOTS]` | The conference site from a new installation, with three people in a browser and captured e-mail: login, abstract with file, registration, reviewer assigned, score, acceptance, public list. |
| `python3 tests/ng-tutorial-tabs-expander.py NG_URL [SHOTS]` | Two tutorials carried out in a browser in the NG notation: tabs in a row, expandable items, the button for all. |
| `python3 tests/ng-tutorial-multipage-survey.py NG_URL [SHOTS]` | A survey of two pages with three people; the answers of the pages side by side in the backend, in the summary and in one CSV file. |
| `python3 tests/ng-handbook-shared-answer.py NG_URL MAIL_DIR` | On the conference starting site, two signed-in users: one answer all share, read and changed by both; two saves at once; one answer per user. |
| `python3 tests/ng-tutorial-auto-intranet.py NG_URL MAIL_DIR` | On the conference starting site: a visitor orders a login through the two pages, receives it by captured e-mail and opens an intranet page. |
| `python3 tests/ng-tutorial-form-ctrl-s.py NG_URL` | A form sent by Ctrl+S: with the script of the tutorial written by hand, and with the option of the submit line. |
| `python3 tests/ng-tutorial-stock-remember.py NG_URL [SHOTS]` | Articles with a limited stock, in all and for one user; answers the browser remembers. |
| `python3 tests/ng-tutorial-hide-content.py NG_URL [SHOTS]` | Five ways to keep text from the visitor, each looked for on the page, in its source, in the title and in the search; the note for editors. |
| `python3 tests/ng-tutorial-email-notification.py NG_URL MAIL_DIR` | The messages a sent form causes, with captured e-mail: none switched off, each one, all, and the line `mail:`. |
| `python3 tests/ng-records-chart.py NG_URL [SITE_ROOT [SHOTS]]` | The chart of form data: the row of columns for the days the records came in (with SITE_ROOT the records are moved back in time first, so that the row has ten days), the question a visitor read on each card, the colours of a scale, each chart saved as an SVG picture and read back as XML against the answers, a form written in HTML, and the chart for visitors with and without `ALLOW_CHART_PUBLICATION`. Only its own `zzt…` pages and records. |
| `python3 tests/ng-chart-page.py NG_URL [SHOTS]` | The chart on a page, read as a visitor without a session: the counts, shares and bars of five answers, the free text nowhere, the options `fields`, `status` and `from`, a form that does not allow it, the preview's reasons, a renamed form, a form in HTML with radio buttons in two languages, a narrow screen. |
| `php tests/ng-sitecheck-charts.php SITE_ROOT` | The site check for charts on pages: a chart of a form that is missing, one of a form that does not allow it, one that is in order. |
| `php tests/ng-records-timeline.php SITE_ROOT` | The periods of that row, on made-up times: days without a record, a record before and after midnight, the day the clocks change, weeks from Monday, months, years. Writes nothing. |
| `python3 tests/ng-records-browser.py NG_URL [SHOTS]` | Form data in the backend: search across the answers, the summary per field with its counts, shares and figures, the CSV file of a search. |
| `python3 tests/ng-handbook-questionnaire.py NG_URL [SHOTS]` | A questionnaire with a scale, four answers with a known result, the summary compared with the figures worked out by hand; a scale written in HTML. |
| `python3 tests/ng-index-visits.py NG_URL DOCROOT` | The index kept up by visits: the quiet period after a save, the rebuild a visit starts and the open page carries to its end, the notice below the search, the automatic start switched off. Changes `config.php` of the test site and restores it. |
| `python3 tests/ng-index-rebuild.py NG_URL DOCROOT DATABASE` | The search index emptied and rebuilt by its worker, with NG and with NG switched off: every page has its text again, a page only NG can read is in the index, and the two indexes hold the same text for all other pages. Only on a test site. |
| `python3 tests/ng-stored-input.py NG_URL MAIL_DIR` | What a visitor types into a form stays text on pages, in the search, in Form data, in the classic view and in e-mails. |
| `python3 tests/ng-backup-restore.py NG_URL DOCROOT NG_TREE` | A backup made in System and a second site restored from its three files: settings, database, every public page, pictures, sign-in. |
| `python3 tests/ng-backend-members.py NG_URL MAIL_DIR [SHOTS]` | Intranet members: addresses pasted and added, the sign-in sent and used on an intranet page, a member removed and refused, the journal; on a site with the enrolment form, the card that leads to its records. Waits a minute where the site pauses sign-ins after wrong ones. |
| `python3 tests/ng-mail-route.py NG_URL DOCROOT MAIL_DIR [SHOTS]` | The e-mail route in System: a test message by the mail program, through SMTP with and without sign-in, a wrong password, a refused recipient, no server. Brings its own SMTP server; changes `config.php` for its duration. |
| `python3 tests/ng-backend-accounts.py NG_URL MAIL_DIR` | Backend users: invitation with the e-mail read back, what an editor may do and what is refused, rights granted and withdrawn, the account deleted. |
| `python3 tests/ng-private-folder.py NG_URL DOCROOT` | The System view tells whether `fileversions/` and the folders with access rules under `r/` can be read from the web, on a server that hands them out and on one that refuses them. |
| `python3 tests/ng-backend-origin.py NG_URL` | Backend actions that carry no token cannot be started by a typed address, a foreign link or a foreign form, and still work from the backend. |
| `python3 tests/ng-reflection-scan.py NG_URL DOCROOT` | No request parameter and no cookie comes back into a page where it could run as script: every page requested with a marker in each parameter and cookie it reads, signed out and signed in. Changes data: only on a throwaway copy of a site with a database of its own. |
| `python3 tests/ng-records-import.py NG_URL [SHOTS]` | Records from pasted spreadsheet cells and from a CSV file, read back as stored; a table without names; one status for the records a search finds. |
| `python3 tests/ng-records-erase.py NG_URL [DOCROOT]` | Deleted form records erased for good with their earlier versions and uploaded files; what is kept and what the server refuses. |
| `python3 tests/ng-formdata-message.py NG_URL MAIL_DIR [SHOTS] [DOCROOT]` | A message to the senders of a form: placeholders, preview, test, dispatch with the e-mails read back, and the dispatch through the mail queue. Needs a site that keeps its e-mails as files. |
| `python3 tests/ng-backend-rename-copy.py NG_URL [SHOTS]` | Rename and Copy in the NG backend on a site in the NG notation: references follow, texts stay as typed, the search and visitors get the new name, a document keeps its file. |
| `python3 tests/ng-rename-rehearse.py NG_URL` | The rehearsal in the rename dialog: what it says for a free name, links left as they are, a taken name, an old address of another page, the page's own former name and a members' page losing its `!`; that a rehearsal changes nothing; a rehearsal gone stale because a second editor moved the only link while the dialog was open (the rename begins nothing and names both pages); that the rename then does what was said; that a rename there and back leaves the pages that name the object exactly as they were; and that a link which was there before the object got its name is shown, as it was written, before the next rename. Only its own `zzt…` pages. |
| `python3 tests/ng-rename-form-open.py NG_URL` | Forms that visitors had open while their page was renamed and while another form with the same field took the name: every answer is stored with the form its visitor filled in and never with the other, each visitor reaches the thanks page of that form; a name that never was a form is refused as before; when the form was deleted, the visitor is told that the answer was not saved. Only its own `zzt…` pages. |
| `python3 tests/ng-rename-old-addresses.py NG_URL [SHOTS]` | Old addresses after a rename: every old name answers with one redirect straight to the current name, with the rest of the query passed on as it was sent (a parameter given twice, encodings, the fragment followed in a browser to its heading and to the results shown), also as a short address; renamed again and back without chains or loops; a form sent there is not redirected; a new page under an old name starts offline and takes the address over when saved public; an old address stopped in Access. Only its own `zzt…` pages. References in the text of a page still draw an object that was renamed without rewriting them. |
| `php tests/ng-sitecheck-addresses.php SITE_ROOT` | The site check for references and navigation entries that work by an old address: a note, or a warning while a new page under the name is offline. |
| `python3 tests/ng-handbook-stylesheet.py NG_URL` | The handbook page on styles played through: a rule added to a stylesheet reaches the file and the page, with letters beyond ASCII; taken back again. Only on a throwaway copy of a site: it changes a shared stylesheet. |
| `python3 tests/ng-rename-resume.py NG_URL DOCROOT [SHOTS]` | A rename that stops halfway (a code file cannot be written), the dialog and the card in System, and its continuation to the end. Only on a throwaway copy: it puts a folder in the place of an exported file. |
| `python3 tests/ng-rename-settings.py NG_URL DOCROOT` | What Rename changes besides the references of the notation: typed addresses, the page a form leads to, form records, with `$ignoremanualfullpaths` and `$alsorenamelinksinformdatadatacsv` as supplied and set. Changes `config.php` of the test site and restores it. |
| `python3 tests/ng-search-settings.py NG_URL DOCROOT` | The search and pages that ask for a login, with each of the three settings changed in turn; documents, pictures, links, videos and albums in the results; the search of a member from an intranet page. Changes `config.php` of the test site and restores it. |
| `python3 tests/ng-search-members.py NG_URL MAIL_DIR` | The search of a member, from the address added in System and the sign-in received by e-mail to the hit marked and in view; nothing of it for a visitor or for a removed member. |
| `python3 tests/ng-backend-site.py NG_URL [SHOTS]` | Languages with their phrases, the sign-in page, the words after every title and the sizes, changed in System and seen by a visitor; what is not valid refused. On a throwaway copy or a test site: the site has other languages for the time of the test. |
| `python3 tests/ng-backend-settings.py NG_URL DOCROOT [SHOTS]` | The settings in force in System: what differs from the settings as supplied, with both values; secrets never handed out; the filter. Changes `config.php` of the test site and restores it. |
| `python3 tests/ng-backend-activity.py NG_URL [SHOTS]` | The activity log in System: the steps just made with account and time, the filters, the way to an object, older entries. |
| `python3 tests/ng-search-browser.py NG_URL [SHOTS]` | The site search as a visitor uses it: capitals, accents, a misspelt word and its proposal, quotation marks, and the hit marked and in view on its page, also inside an item that opens. |
| `python3 tests/ng-handbook-dates.py NG_URL [SHOTS]` | A form with a date field and lists by date: what is to come, the next one, the next thirty days, the past; the comparisons and `today` in a condition. |
| `python3 tests/ng-handbook-first-page.py NG_URL [SHOTS]` | The first page from New to the homepage: written, saved, linked, titled, illustrated, put into the menu, made the homepage, taken offline, its versions kept; after each step what a visitor sees. |
| `python3 tests/ng-handbook-forms-records.py NG_URL [SHOTS]` | A course form, a list whose entries open a detail page, order and choice by an answer, own records, what the form handler refuses, the records in the backend and as a CSV file read back cell by cell. |
| `python3 tests/ng-tutorial-form-fields.py NG_URL [SHOTS]` | A form with every kind of field written one per line, in a browser: refused when filled in wrongly in five ways, accepted when right, the stored record read back. |
| `php tests/ng-syntax-store.php SITE_ROOT` | The store of NG texts and the update step `syntax`: nothing stored changes, a text comes back as typed, a text changed elsewhere is derived again, a site set back stays set back. |
| `php tests/ng-syntax-survey.php SITE_ROOT [DATABASE]` | Not a test: counts the constructs of the classic notation in a site's texts and the texts that are not well formed. |
| `php tests/ng-mobile-translate.php` | The reader for the classic mobile script: stock scripts since 12.7, changed styles, scripts with other code, broken input. |
| `php tests/ng-responsive-migration.php SITE_ROOT` | The update step `responsive-layout` in nine situations on an installed scratch site. |
| `tests/ng-responsive-browser.py NG_URL CLASSIC_URL --db DATABASE` | Every page at ten widths without anything sticking out, wide windows pixel-identical to the classic installation, navigation without JavaScript, keyboard, desktop view, `nevermobile`, switch, print. |
| `xvfb-run -a python3.12 tests/ng-responsive-webkit.py NG_URL CLASSIC_URL --db DATABASE` | The responsive layout in WebKit (WebKitGTK from the system packages `gir1.2-webkit2-4.1`, `python3-gi`, `python3-gi-cairo`, `xvfb`): overflow at seven widths, pixel comparison of wide pages, navigation without page scripts. |
| `php tests/ng-gate-syntax.php` | Files read by an older PHP contain no newer syntax; script files refuse direct requests. |
| `php tests/ng-text-roundtrip.php HOST USER PASSWORD DATABASE` | Every stored text of a database survives the editor's load and save conversion unchanged. |

Run the release suite on a clean checkout: its tests copy the tree, and index or lock files that a development server left in `fileversions/` make `indexer-http-regression` fail.

`tests/fixtures/corpus.sql` holds the comparison corpus: form records with semicolons, accents, markup and numeric references; a page with every `:dat` variant; pages with PHP that use `gfdf`, `def()`, `render()`, the database, shared variables, `global` and functions that depend on PHP's character-set defaults; and a page with every syntax definition and object variant. Load it into a practice database only.

## Rules for the next replacement

1. Replace one responsibility behind its existing address or function, and keep the classic file until the replacement has run on real sites.
2. Never rewrite stored business data in an update step. Add tables or columns; convert in place only when every stored byte survives.
3. Extend the corpus with the stored forms of the feature first, compare classic and NG output, then switch.
4. Keep text crossing into classic code in Windows-1252 and document every deliberate difference in [Compatibility](compatibility.md).

## Candidates

| Module | Why next |
| --- | --- |
| Uploads and media dialogs | Most frequent reason to leave the NG backend. |
| Form handler (`formsave.php`) | Would let forms post UTF-8 and store Unicode directly once `$u5ng_legacy_safe_writes` can be switched off. |
| Search | The V15 line's phrase search with suggestions can replace both search implementations. |
| Session cookies | Salted password hashes and server-side sessions, after all sign-in paths go through one module. |
