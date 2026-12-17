# u5CMS NG 1.0.0-alpha.2

[u5CMS NG](../ng.md) · [Update an installation](upgrade.md) · [Write in the NG notation](syntax.md) · [Release notes of 1.0.0-alpha.1](release-1.0.0-alpha.1.md)

1.0.0-alpha.2 is copied over 1.0.0-alpha.1 or over a classic installation in the same way; signing in runs the update. It adds one update step, `syntax`, and one table, `u5ng_source`. No stored text, no setting in `config.php` and no visitor page changes.

## New

- **A notation for texts.** Markdown for titles, emphasis, lists, quotations and tables; `[[name]]` and `![[name]]` for objects; named blocks and spans for everything else; HTML directly in the text. [Write in the NG notation](syntax.md) · [Design and reasons](syntax-design.md)
- **Conversion by the update.** The step `syntax` converts every text, converts the result back and keeps the conversion only if it gives the text it started from; a part that cannot be written in the new notation stays in a `:::classic` block and is listed. The NG text is the source (`u5ng_source`); the columns of `resources` hold its compiled, classic form, which the renderer, the search index, Rename, the classic backend and the code of a site read as before. [Update an installation](upgrade.md)
- **Forms the notation has of its own.** Fields written one per line in `:::fields`, with ranges, a counted text, uploads and a question for people; `table` and `actions` in a record command; `:::tab`, `:::details` and `:expandall[]`; `:::captions`. They compile to the classic notation and HTML, and a text comes back as it was typed. [Forms](forms.md) · [Records](form-records.md) · [Editable records](edit-own-data.md) · [Tabs and expandable items](tabs-expandable.md)
- **Site check** as a view of the backend. In the NG notation a reference is a reference whether or not its object exists, so one that leads nowhere is always found. [Backend](backend.md#check-the-whole-site)
- **Editor.** Preview and source point at each other; a picture dropped on or pasted into the source becomes an image object; syntax helpers fold away; one line per object in the list. [Backend](backend.md)
- **Form data.** Status and staff notes first, short values on one line, long answers on three lines until chosen.

## Corrected

- The status column of form records was labelled as publicity status.
- The preview of a page with a form raised a script error from the form validator.
- A mandatory checkbox written as a field line is enforced (the form checks values, not boxes).

## Workflows carried out in a browser

| Workflow | Test | Handbook |
|---|---|---|
| A form, three visitors, records shown by field, status, picture and as a table | `tests/ng-tutorial-render-form-data.py` | [Records](form-records.md) |
| A form its user opens again; a list with entries added, changed and deleted | `tests/ng-tutorial-edit-own-data.py` | [Editable records](edit-own-data.md) |
| Tabs, expandable items, a button for all | `tests/ng-tutorial-tabs-expander.py` | [Tabs and expandable items](tabs-expandable.md) |
| A form with every kind of field, refused five ways and accepted | `tests/ng-tutorial-form-fields.py` | [Forms](forms.md) |
| The conference site: login by e-mail, abstract, registration, review, acceptance | `tests/ng-tutorial-conference.py` | [Conference](conference.md) |

## Validation

FIGURES

## Limits

The limits of 1.0.0-alpha.1 remain, except that the handbook now has verified pages for forms and records. In addition: the renderer, the search index and Rename read the compiled form of a text, and the visual editor works on it; of the tutorials listed in the [parity list](parity.md#tutorials-played-through), ten are played through.
