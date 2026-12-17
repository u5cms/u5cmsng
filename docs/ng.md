# u5CMS NG (version 20)

[Documentation home](README.md) · [Update an installation](ng/upgrade.md) · [The new backend](ng/backend.md) · [Compatibility](ng/compatibility.md) · [Small screens](ng/responsive.md) · [Architecture and tests](ng/architecture.md)

## Summary

u5CMS NG is a new u5CMS that you copy over an existing installation. Signing in to the backend once runs `r/runonce.php`, which brings the database up to date. Stored pages, forms, records, logins and settings keep working. Visitor pages are delivered as UTF-8 by a new renderer and are responsive by stylesheet, without the mobile script of the classic line, and editors get a new backend at `u5/` with live preview, a visual editor and version comparison. The classic backend stays available at `u5admin/`.

**For** site owners, editors and maintainers of an existing u5CMS. **Version** 1.0.0-alpha.2, built on stable 12.10.48. **Scope** one installation: its files, database and configuration.

![The NG editor with the source of a page on the left and the live preview of the site on the right.](images/ng/editor.png)

## Choose your task

| I want to… | Guide |
| --- | --- |
| Update my site and know what the update changes | [Copy over, sign in, check](ng/upgrade.md) |
| Edit pages in the new backend | [The NG backend](ng/backend.md) |
| Know what behaves exactly as before and what differs deliberately | [Compatibility](ng/compatibility.md) |
| Know how phones and narrow windows are served, and adjust it | [Small screens: responsive by stylesheet](ng/responsive.md) |
| Show, sort and choose the records of a form on a page | [Show the records of a form on a page](ng/form-records.md) |
| Understand the code, run the tests or continue the work | [Architecture and tests](ng/architecture.md) |

## What is new

| Area | Classic u5CMS 12.10 | u5CMS NG |
| --- | --- | --- |
| Visitor pages | Windows-1252 | UTF-8, same markup and same source syntax |
| Renderer | `render.inc.php`, one function | `src/Render/` (markup, objects, navigation, `:dat`), with the stored pages of the seed and a compatibility corpus rendering identically |
| Small screens | A script rewrites the page into a "web app", with a helper from another server | CSS: fluid stock design, navigation bar that works without JavaScript; the site's mobile styles are translated by the update |
| A failing `:dat` command | Stops the whole page on PHP 8 | Shows its message where the command stands; the rest of the page renders |
| `:dat` on submitted fields | Fixed columns only | `~field ASC` sorting and `~field=value` filters |
| Backend | PIDVESA frames (`u5admin/`) | Single-page backend at `u5/`; the classic backend remains |
| Editing | Source | Source and a visual editor on the same source, live preview of the real site |
| Database | MyISAM, utf8mb3 | InnoDB, utf8mb4 (converted by `r/runonce.php` after a backup) |
| Updates | One script | The same script plus journalled, repeatable NG steps and an update report |

## What stays

Everything a visitor or a classic module relies on stays in place: the addresses (`index.php?c=…&l=…`), the object model (P, I, D, V, E, S, A), the source syntax and its definitions in the database, `[h:]` sections with HTML and PHP, the `:dat` positions a–n, form storage (`headcsv`/`datacsv`), logins and intranet membership, session cookies, uploads, serial mail, the calendar, PayPal, SAML, the evidence box and `config.php`. These modules run unchanged; the [compatibility page](ng/compatibility.md) explains how the two halves share one installation.

## How it was checked

| Check | Result |
| --- | --- |
| Release test suite of the classic line (55 tests: Rename, indexing, backup and restore, mail queue, form evolution across 28 release lines, trusted browsers, provisioning, update regression) run against the NG tree | 55 passed |
| The same suite on an InnoDB/utf8mb4 schema | 55 passed |
| Copy-over test with the standard seed and with the conference seed: classic installation, NG copied over, sign-in, update twice | Tables converted once, one backup, `config.php` untouched; the backup restores byte-identical data |
| Visitor pages before and after the copy-over: every object in every language, signed out and signed in, plus search, sitemap, login, fallbacks and request-driven `:dat` | Standard seed with corpus 129 + 129 + 18, conference seed 177 + 177, all identical after normalising the documented differences |
| A server with PHP older than 8.2, simulated in the copy-over test | The installation stays classic: classic upgrade only, no NG table, 129 + 129 pages byte-identical apart from address, time stamps and the marker for pending background work; the NG update completes when the gate opens |
| One step back with `fileversions/u5ng-off.txt` after the update | Classic pages on the converted database, 129 + 129 byte-identical with the same exceptions |
| Direct requests for NG include files and `r/runonce.php` | 404, nothing started |
| The update package copied over the older release 12.9.5 | Same result. Search pages are left out there: the classic line itself changed one line of its search script after 12.9.5 |
| Browser test of the NG backend, of typing in the visual editor, of the preview at phone and tablet width with its fit hint, of the check of all pages, of uploads (picture, dropped file, forbidden extension, album), of deleting a file, of the usage list and of a form submitted on an NG page and on a classic page | 70 checks passed; stored records byte-identical |
| Responsive layout in the browser after the copy-over: every page at ten widths, wide windows pixel-compared with the classic installation, navigation without JavaScript ([details](ng/responsive.md#how-it-was-checked)) | Standard seed 288 page views and 21 pages pixel-identical at two widths, conference seed 336 and 25; 40 checks each. A site with its own mobile styles (threshold 900, changed header): 192 page views below its breakpoint, 21 pages pixel-identical, 40 checks |
| The responsive layout in a second engine, WebKit (WebKitGTK 2.52), after the copy-over | 12 checks: nothing sticks out at seven widths, wide pages pixel-identical to the classic installation in the same engine, navigation without page scripts |
| Stored texts of an updated standard installation and of the conference seed through the editor's load and save conversion | 544 texts, all reproduced exactly |

On the seed pages the NG front controller answered in 6.9 ms on average where the classic one took 12.5 ms (PHP built-in server, no opcode cache), because objects and syntax definitions are read once per request.

[Architecture and tests](ng/architecture.md#run-the-tests) gives the commands.

## Limits of this alpha

- NG has been exercised on the standard seed, the conference seed, a site with its own mobile styles, the older release 12.9.5 and a purpose-built corpus. It has not yet run on a production site. Update a copy first, as [the update guide](ng/upgrade.md#before-you-start) describes.
- The NG backend edits objects, metadata, access, code objects and form-record status, uploads and deletes files, and shows where an object is used. Rename, copy, mailings, backups, language and size settings open the classic dialogs.
- The responsive layout is verified in Chromium and in WebKit (WebKitGTK 2.52). Firefox and Safari itself have not been run.
- With trusted browsers or SAML, sign in through `u5admin/` first; the NG backend then uses the same session.
