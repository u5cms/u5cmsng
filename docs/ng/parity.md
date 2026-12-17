# Parity with classic u5CMS

[Handbook](../README.md) · [Roadmap](roadmap.md) · [Compatibility](compatibility.md) · [Architecture and tests](architecture.md)

## Summary

u5CMS NG must be able to do everything that classic u5CMS is documented to do, equally well or better. The measure is the documentation of classic u5CMS: its website documentation, its handbook and the documentation of its development lines. This page is the list by which that is checked. A row is closed only by evidence: a test in this repository, or a recorded exercise of the documented steps on an NG installation.

**State** 1.0.0-alpha.1. The list below is by area. Reading the sources page by page, and adding one row per documented capability, is under way; an area marked *to be itemised* has not been read in full yet.

## How a row is closed

| State | Meaning |
| --- | --- |
| Verified | A test or a recorded exercise shows the capability on NG. |
| Present | The component that provides it is part of NG and its own tests pass, but the documented steps have not been exercised on NG. |
| Better | NG does it in a way that removes a documented limitation; the difference is described. |
| Missing | NG cannot do it yet; it is on the [roadmap](roadmap.md). |

## By area

| Area | State | Evidence or gap |
| --- | --- | --- |
| Page syntax: headings, lists, links, tables, raw HTML sections, PHP in pages, custom syntax definitions | Verified | Every page of both starting sites and of a corpus written for the purpose renders identically before and after the copy-over (`tests/compare-frontend.py`). |
| Objects in pages: pictures, free pictures, albums, documents, audio and video, embedded video, external links | Verified | The same comparison; players and pictures additionally keep their size as a preferred maximum on small screens. |
| Record lists in pages (`:dat`) | Better | The classic selections are ported and compared on the corpus; NG adds sorting, limits and filters by form field, and contains a faulty command instead of failing the page. [`:dat` in NG](dat.md) |
| Navigation, languages, homepage, sitemap, search, login page | Verified | Compared as special requests, signed out and signed in. |
| Small screens | Better | By stylesheet at every width, without a script and without another server. [Small screens](responsive.md) |
| Forms: saving, required fields, uploads, thanks mail, CSV export, revisable entries, multipage forms, calendar, generated forms | Present | The form engine is the classic one; its tests pass on NG, and a form submitted on an NG page and on a classic page stores byte-identical records. The handbook's form exercises have not been repeated on NG: *to be itemised*. |
| Form data in the backend: lists, status, export, statistics | Present | NG backend shows and filters records and changes their status; export and statistics open the classic backend. *To be itemised.* |
| Protected pages, intranet, page logins, accounts and rights | Present | Signed-in comparison of every page; the classic access tests pass. *To be itemised.* |
| Mailings and mail delivery | Present | The classic mail-queue tests pass; mailings open the classic dialogs. *To be itemised.* |
| Editing: source, versions, conflicts, preview | Better | NG backend: live preview at three widths, visual editor, version comparison, conflict handling; the classic backend remains. [The backend](backend.md) |
| Files: upload, replace, delete, per-language versions, where used | Verified | Backend browser test. Keeping an original file name and sorting an album open the classic dialog. |
| Rename, copy | Present | Classic dialogs; the classic Rename tests pass. |
| Search index, background work, provisioning of access rules | Present | Classic tests pass on NG. |
| Backup and restore | Present | Classic tests pass; the NG update writes its own backup before it converts data. |
| Sign-in: trusted browsers, SAML | Present | Classic tests pass; sign-in starts at `u5admin/`. |
| Sign-in: OpenID Connect | Missing | [Roadmap](roadmap.md) 1.1 |
| Typed code objects, design export and reset, private files, further picture formats | Missing or partial | [Roadmap](roadmap.md) 1.3 and 1.4 |
| Configuration settings | Present | NG reads the same `config.php`; each setting has not been exercised on NG: *to be itemised*. |
