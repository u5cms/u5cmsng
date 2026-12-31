# Compatibility of u5CMS NG with classic installations

[u5CMS NG](../ng.md) · [Update an installation](upgrade.md) · [Architecture and tests](architecture.md)

## Summary

NG renders stored content as the classic release did and leaves every classic module in place. The differences are few and deliberate: UTF-8 pages, no Flash fallback, contained `:dat` errors and three attributes that keep classic handlers and scripts working on UTF-8 pages. This page lists what is identical, what differs and how the two halves share one installation.

**For** administrators and maintainers who need to judge an update. **Version** NG 1.0.0-alpha.1 compared with stable 12.10.48. **Scope** visitor pages, stored data and classic modules.

## Identical by construction or by test

| Area | Status |
| --- | --- |
| Addresses `index.php?c=…&l=…`, language detection and redirects, homepage fallback, offline pages | Same code path (`aclan`, `chglang`) or same rules, compared by test |
| Source syntax, including the definitions in the `inserts` table, `[h:]` sections, includes `[$$$:name]`, placeholders such as `[_pagename_]` | Ported step by step; every definition of the seed is in the comparison corpus |
| Objects P, I, F, A, D, V, Y, E with all colon variants | Compared for every variant |
| `:dat` positions a–n, modes 0–5, `?` selection, notes filters, `SELF`, `(authuser)`, full `WHERE`, `@@`, placeholders, linkification | 23 command variants compared, plus request-driven selection |
| Page PHP in `[h:]` sections: `def()`, `ehtml()`, `render()`, `mysql_*`, global variables, `global` inside page functions, `exit`, Windows-1252 string semantics | Runs in the classic runtime at the top level of the request, as before |
| Template slots `{{{name}}}`, including a site's own `u5sys.<name>.php` files | Native for meta, content, navigation, languages and right; all others run as classic includes |
| Search, sitemap, login page, intranet search | Classic code, unchanged |
| Forms: saving, validation, MF/MFS, uploads, edit and delete, mail, Turnstile, evidence | Classic handlers, unchanged; forms on NG pages post Windows-1252 |
| Logins, intranet membership, trusted browsers, SAML, session cookies | Classic code, unchanged; existing sessions stay signed in |
| Backend `u5admin/`, Rename, indexer, provisioning, backup and restore, mailings, calendar, PayPal | Unchanged; the classic release tests pass on the NG tree |
| `config.php` | Read as it is; no setting is renamed |

## Deliberate differences

| Difference | Reason |
| --- | --- |
| Pages are sent as UTF-8 with `<meta charset="UTF-8" />`. Text that the classic renderer wrote as named entities is written the same way, so the markup is equal after decoding. | One encoding for visitors and for the new backend. |
| `<form>` elements receive `accept-charset="windows-1252"`; a short script in the head does the same for forms that page scripts create. | Classic handlers store what they always stored. A browser test confirms byte-identical records. |
| The address a form is sent to ends in `&g=` and a number, the number of the last rename on the site when the form was drawn (`formsave.php?n=name&l=en&g=0`). | An answer follows the form its visitor filled in, also when the page was renamed or another form took its name while the form was open. The classic handler ignores the parameter. [Rename an object](rename.md#how-a-form-knows-its-page) |
| A reference in a text to a name that its object left by a rename (`[walks]` after `walks` was renamed to `trails` without rewriting the names) draws the object: the link, the picture or the included page; also while a new page under that name is still offline. | In classic u5CMS visitors read the name in brackets. A site has such references only after a rename in NG, so a site that was just copied over shows none. [Old addresses](rename.md#old-addresses) |
| Local `<script src>` elements receive `charset="windows-1252"`. Code exports with non-ASCII characters are written as UTF-8 with a byte order mark. | Scripts keep the encoding they were always read with; exports work on UTF-8 and Windows-1252 pages. |
| The Flash `<embed>` fallback of audio and video objects is not written. | Flash is no longer available in browsers; the `<audio>`/`<video>` element is unchanged. |
| A `:dat` command the database rejects prints its message in place. | On PHP 8 the classic renderer stopped the page there. |
| The background-work script and the edit corner stand at the end of the body. The classic renderer wrote the script before the doctype. | Valid HTML; behaviour unchanged. |
| With the code object `cssresponsive` switched on (the update does this when it could translate the site's mobile script completely): `<html>` carries `class="u5r"`, two stylesheets, a theme colour and a navigation bar are added, the classic mobile script is replaced by a stub, and players carry their size as a preferred maximum. | Small screens are laid out by CSS. Wide windows render pixel-identically. One switch in **System** returns to the classic script. [Small screens](responsive.md) |
| Double-clicking the top-left corner opens the NG editor (`u5/?edit=…`). | The classic editor remains at `u5admin/`. |

## Encoding rules

| Data | Rule |
| --- | --- |
| Database | The classic code connects as before; NG connects with `utf8mb4`. The stored characters are the same for both. |
| Text written by NG | Characters outside Windows-1252 are stored as `&#NNN;`, exactly as browsers submitted them on the earlier pages (`$u5ng_legacy_safe_writes`). The classic backend therefore reads everything NG writes. |
| Page PHP | Receives and returns Windows-1252, as before: `strlen('ü')` is 1 and the record separator `·` is one byte. |
| Links and iframe addresses with non-ASCII characters | Browsers now encode them as UTF-8. `index.php`, `authuser.php` and `sendintranetlogin.php` turn them back into the Windows-1252 form before classic code reads them. The parameters `q` and `u` are passed on unchanged. |

## Known limits

| Limit | Workaround |
| --- | --- |
| A stylesheet or script that was **uploaded by hand** with Windows-1252 umlauts and loaded with `<link>` is read as UTF-8. | Save it as UTF-8 with a byte order mark. CMS code objects are exported that way automatically. |
| Text that is literally the Windows-1252 spelling of a UTF-8 sequence (for example `Ã¼`) in a page address is read as the UTF-8 character. | Does not occur in ordinary use. |
| The responsive layout reproduces the settings of the classic mobile script, not the pixels of the former web app. | Check pages in **Preview › Mobile** and adjust `cssresponsive`. [Limits](responsive.md#limits) |
| With trusted browsers or SAML the NG sign-in form does not start those flows. | Sign in at `u5admin/`, then open `u5/`. |

## Report a difference

Open the page signed in to the backend with `&u5classic=1` appended to its address to see the classic rendering. `tests/compare-frontend.py` compares two installations that share a database and prints the differing lines; see [Architecture and tests](architecture.md#run-the-tests).
