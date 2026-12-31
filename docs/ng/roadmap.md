# Roadmap

[Handbook](../README.md) · [What NG is](../ng.md) · [Version numbers](versioning.md) · [Release notes](release-1.0.0-alpha.8.md)

## Summary

This page lists the capabilities u5CMS NG is to have, what the current version already does, and in which version the rest is planned. A capability counts as done when it is built in NG's own architecture, verified by a test in this repository and described in the handbook.

Besides these, NG must be able to do everything classic u5CMS is documented to do: [Parity with classic u5CMS](parity.md).

**State** 1.0.0-alpha.8. The versions on the right are plans, not promises of dates.

## Capabilities

| Capability | In 1.0.0-alpha.8 | Planned |
| --- | --- | --- |
| Responsive pages by stylesheet, at every width, without a mobile script | Done. [Small screens](responsive.md) | 1.0 |
| One renderer for page markup, objects and record lists | Done. [Architecture](architecture.md) | 1.0 |
| An update whose steps are recorded and safe to repeat | Done. [Update an installation](upgrade.md) | 1.0 |
| A syntax of its own: Markdown at the core, one form for objects, named blocks; the update converts a site's texts and proves each conversion | The backend writes and reads the NG notation; the update converts every text and proves each conversion; texts are stored compiled, so pages are unchanged. 129 of 131 test texts convert without a classic remainder, and the remainder of the two is one layout that does not exist. Open: renderer, search and visual editor on the NG text itself. [Write in the NG notation](syntax.md) | 1.1 |
| Every tutorial for classic u5CMS and the conference site played through on NG, each step easier or as easy | Listed. [Parity](parity.md#tutorials-played-through) | 1.1 |
| Sign-in with OpenID Connect, for the backend and for protected pages | Not yet | 1.2 |
| Sign-in with SAML, started from NG's own sign-in page | The SAML bridge of the classic backend works through `u5admin/`; NG's sign-in page does not start it | 1.2 |
| A search of NG's own that does all the site search does, and more | The site search is the classic one, unchanged: found whatever the capitals and accents, a proposal for a misspelt word, phrases in quotation marks, the hit marked on its page and moved into view, also inside an item that opens (`tests/ng-search-browser.py`). In 1.0.0-alpha.8 its index holds the text NG shows (`tests/ng-index-rebuild.py`). NG's own phrase search (`$u5ng_search='phrase'`) is optional and has no proposals; it does not replace the site search before it does all of this, and then it folds the accents of letters beyond the Western European ones as well (`Lodz` for `Łódź`), which the index of the site search keeps as character numbers | 1.3 |
| Code objects with a kind (stylesheet, script, template) and exports that follow the kind | Not yet: code objects are of one kind, and the update reports an installation that has typed ones | 1.4 |
| Site designs: standard and conference design, export of a design, reset to a supplied template | The supplied design is responsive; export and reset are not in the NG backend | 1.4 |
| Further picture formats and correct media types on upload | The upload stores PNG, GIF, WebP, BMP and AVIF pictures as JPG; verified for PNG | 1.5 |
| Files that only signed-in visitors can fetch | To be specified | 1.5 |
| Backup and restore from the NG backend | The update writes a backup before it converts data; backup and restore otherwise open the classic dialogs | 1.5 |
| Settings in the NG backend | In System. A backup is made in System (`tests/ng-backup-restore.py`), the intranet members are managed there (`tests/ng-backend-members.py`), and the e-mail route is named and tested there (`tests/ng-mail-route.py`). The settings of `config.php` are shown there as they are in force (`tests/ng-backend-settings.py`), and the languages, the sign-in page, the words after every title and the sizes are changed there (`tests/ng-backend-site.py`). The chart of form data is part of **Summary** in Form data (`tests/ng-records-chart.py`). Rename and Copy, the message to the senders of a form, the import from a spreadsheet and erasing records are part of the NG backend | 1.6 |
| A handbook written and checked for NG | Started: installation, update, backend, small screens. The reference pages for forms, mail, accounts and maintenance are being replaced. [Handbook](../README.md) | Every version |
| A backend that uses the screen economically | Editor, form data and system reviewed: one line per object, syntax helpers that fold away, 24 px controls. [Backend](backend.md#work-on-a-small-screen) | Every version |
| Preview and source point at each other; a picture dropped on or pasted into the source becomes an image object | Done. [Backend](backend.md#find-the-place-and-add-a-picture-without-leaving-the-text) | 1.0 |
| Rehearse a rename: before anything is changed, the dialog says which pages will be rewritten, how many records move, where bookmarks will lead and what would be refused | Done. [Rename an object](rename.md#rehearse-a-rename) | 1.0 |
| Old addresses after a rename: one redirect to the current name, no chains or loops, a new page under an old name takes over only when public | Done. [Rename an object](rename.md#old-addresses) | 1.0 |
| A check of the whole site: lost references, missing files, pictures without alternative text, missing languages, unreachable pages | Done. [Backend](backend.md#check-the-whole-site) | 1.0 |

## What NG is measured by

NG is a product of its own, not a rebuild. Anything may be solved differently and better than before, on one condition: the update converts an existing installation, and proves it. For each round of work the question is what an editor, an administrator or a developer would miss if they had to go back.

## How a capability is built

| Step | Result |
| --- | --- |
| 1. Specify | A handbook page in draft: what an administrator, an editor or a visitor can do, and what stays as it was for a site that is copied over. |
| 2. Build | Code in NG's own structure (`src/`, `u5/`), reusing the classic components where their rules must stay the same for both backends. |
| 3. Verify | A test in `tests/` that fails without the capability; the copy-over test still passes. |
| 4. Describe | The handbook page, with what was checked and what was not. |

## Not planned

| Item | Reason |
| --- | --- |
| A second update path besides copying the package over the installation | One path keeps every update the same. [Version numbers](versioning.md) |
| A layout that depends on JavaScript | Pages must be usable without it. |
