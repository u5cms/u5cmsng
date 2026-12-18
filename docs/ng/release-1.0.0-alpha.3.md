# u5CMS NG 1.0.0-alpha.3

[u5CMS NG](../ng.md) · [Update an installation](upgrade.md) · [Release notes of 1.0.0-alpha.2](release-1.0.0-alpha.2.md)

1.0.0-alpha.3 is copied over an earlier NG or over a classic installation in the same way; signing in runs the update. It has no new update step and no new table. No stored text and no setting changes; visitor pages are the same.

## New

- **Record command.** `list` shows the records as a list, `link` leads from each record to a page that shows it. [A directory with a page for each record](form-records.md#a-directory-with-a-page-for-each-record)
- **Form data.** Search across the answers, staff notes, user and number; a summary per field; a CSV file of the records shown; the answers stand before the switches a form sends along. [Backend](backend.md#form-data) · [The CSV file](form-records.md#take-the-records-to-a-spreadsheet)
- **Forms.** A line `mail:` in a block of fields says who gets a message when the form is sent. [Messages a sent form causes](forms.md#messages-a-sent-form-causes)
- **Notes for editors.** `:::comment` … `:::` and `:comment[…]`. The renderer removes a note before it reads the text; the site check does not read it. [Hide text and leave notes for editors](hide-content.md)
- **Handbook.** [Forms](forms.md) and [records](form-records.md) cover what the inherited pages on forms and record lists described, in the NG notation and verified; those pages are removed.

## Workflows carried out in a browser

| Workflow | Test | Handbook |
|---|---|---|
| A course form, a list whose entries open a detail page, own records, what the site refuses, the CSV file | `tests/ng-handbook-forms-records.py` | [Records](form-records.md) |
| Search and summary of form data | `tests/ng-records-browser.py` | [Backend](backend.md#form-data) |
| The messages a sent form causes, with captured e-mail | `tests/ng-tutorial-email-notification.py` | [Forms](forms.md#messages-a-sent-form-causes) |
| Five ways to keep text from the visitor, each looked for on the page, in its source, in the title and in the search | `tests/ng-tutorial-hide-content.py` | [Hide text](hide-content.md) |

## Validation

| Check | Result |
| --- | --- |
| Tests of the classic components (backend, forms, Rename, indexer, mail, backup) on this tree | 55 of 55 |
| The update package copied over a classic installation with the standard starting site: update twice, every visitor page compared before and after, signed out and signed in | Passed; 129 of 129 pages identical |
| The same with the conference starting site, with a site that has its own mobile styles, and over the older classic release 12.9.5 | Passed; 177 of 177, 129 of 129 and 129 of 129 pages identical |
| Responsive layout after the copy-over, in Chromium and in WebKit (WebKitGTK 2.52) | 40 of 40 and 12 of 12 |
| A new site from the full package, with each of the two starting sites | Passed; 9 update steps without error |
| Converter between the notations: named cases, every page text of three test sites, 20 000 generated texts, each back character for character | 105 of 105 on each site |
| Store of NG texts and the update step; site check, on a site in the classic and on one in the NG notation | 13 of 13; 21 of 21 on each |
| Backend in the browser | 94 of 94 |
| Form data in the backend: search, summary, CSV file | 21 of 21 |
| Eight workflows carried out in a browser (records, editable records, tabs, every kind of field, the conference site, the directory with export, the messages of a form with captured e-mail, hidden text and notes) | 25, 14, 15, 16, 17, 27, 12 and 14 checks, all passed |

All figures are from the tree of this version; the packages were built from it and the copy-over and installation tests used the built packages.

## Limits

The limits of 1.0.0-alpha.2 remain. Of the tutorials listed in the [parity list](parity.md#tutorials-played-through), thirteen of 34 are played through or solved differently. Own records with two user accounts, the CSV file opened in a spreadsheet program, and a PHP comment with PHP in pages switched off are not verified.
