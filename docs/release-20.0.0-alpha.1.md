# u5CMS NG 20.0.0-alpha.1

[u5CMS NG](ng.md) · [Update an installation](ng/upgrade.md) · [Compatibility](ng/compatibility.md)

u5CMS NG is a new u5CMS that is copied over an existing installation and built on stable 12.10.48. It replaces the visitor front controller and renderer, adds a backend at `u5/` and extends the update script. All other modules are the classic code, unchanged apart from five files named in the [architecture guide](ng/architecture.md#map-of-the-tree).

## New

- Visitor pages are UTF-8. The renderer in `src/Render/` produces the markup of the classic renderer for the stored syntax, all object variants and `:dat` positions a–n.
- Page PHP and a site's own template slots run in the classic runtime at the top level of the request, with their Windows-1252 semantics.
- Small screens are laid out by CSS. The update translates the style settings of the mobile script `jsmobilespecific` into the code object `cssresponsive`; NG pages no longer load that script or its helper from another server. The stock design is fluid at every width, the navigation opens from a bar that works without JavaScript, and wide windows render pixel-identically to 12.10.48. Every navigation level opens in place. A script that does more than set styles is reported and stays in charge. The backend checks whether a page fits a phone while you edit it, and lists the pages of the whole site that do not. [Small screens](ng/responsive.md)
- `:dat` can sort and filter by submitted form fields (`~field ASC`, `~field=value`); a command the database rejects no longer stops the page. [DAT additions](ng/dat.md)
- A new backend at `u5/`: quick open, five-language editor with live preview at desktop and phone widths (a real window of that width, so the small-screen layout shows), a visual editor on the same source, version comparison and recovery, conflict handling, object creation, archive and deletion, form-record status and notes, update report and checks. [The NG backend](ng/backend.md)
- `r/runonce.php` runs the classic upgrade and then journalled NG steps: site-specific syntax rows are kept, the classic tables are converted to InnoDB and utf8mb4 after a backup, code exports with non-ASCII characters are written as UTF-8 with a byte order mark, and an inventory of the installation is recorded. [Update guide](ng/upgrade.md)
- Files are uploaded in the NG backend: choose or drop a file on an image, document, audio/video or album object. The classic upload handler stores it, so file names per language, allowed extensions, conversion to JPG and versions follow one set of rules. A file is deleted from its line in the list, and **Where is it used…** lists the referring objects as links into the editor, answered by the classic backend's search.
- Optional short addresses (`/de/page`), switched on from the backend with a self-test and automatic restore.

## Changed classic behaviour

The update no longer converts every table to MyISAM, and it widens the `logins` and `mailsubject` columns only when they still have their old type. The [compatibility page](ng/compatibility.md#deliberate-differences) lists the differences in visitor pages.

## Validation

The 55 non-browser release tests of the classic line pass on the NG tree and on an InnoDB/utf8mb4 schema. A copy-over test installs 12.10.48 with a seed and a comparison corpus, copies NG over it, signs in and updates twice. With the standard seed 129 visitor pages signed out, the same 129 signed in and 18 special requests are identical before and after once the documented differences are normalised; with the conference seed 177 pages signed out and signed in. A browser test with 70 checks covers the backend, types in the visual editor and submits a form on an NG page and on a classic page; the stored records are byte-identical. A second browser test with 40 checks, run after the copy-over with the standard seed, the conference seed and a site with its own mobile styles, loads every page at ten widths from 320 to 1346 pixels, compares wide windows pixel by pixel with the classic installation and uses the navigation without JavaScript. The responsive layout was verified in Chromium and in WebKit (WebKitGTK 2.52); Firefox was not run. On a server with PHP older than 8.2 the installation stays classic after the copy-over and completes the NG update once PHP has been raised and `r/runonce.php` is supplied again; an empty file `fileversions/u5ng-off.txt` returns the visitor pages to the classic front controller at any time. Both paths are part of the copy-over test, the first by simulation. NG has not yet run on a production site: update a copy first.

No setting in `config.php` changes. To go back, copy 12.10.48 over the installation; its code reads the converted tables.
