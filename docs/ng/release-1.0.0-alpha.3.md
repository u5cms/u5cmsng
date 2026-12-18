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

FIGURES

## Limits

The limits of 1.0.0-alpha.2 remain. Of the tutorials listed in the [parity list](parity.md#tutorials-played-through), thirteen of 34 are played through or solved differently. Own records with two user accounts, the CSV file opened in a spreadsheet program, and a PHP comment with PHP in pages switched off are not verified.
