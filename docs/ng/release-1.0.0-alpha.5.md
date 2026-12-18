# u5CMS NG 1.0.0-alpha.5

[u5CMS NG](../ng.md) · [Update an installation](upgrade.md) · [Release notes of 1.0.0-alpha.4](release-1.0.0-alpha.4.md)

1.0.0-alpha.5 is copied over an earlier NG or over a classic installation in the same way; signing in runs the update. It has no new update step and no new table. No stored text and no setting changes; visitor pages are the same.

## New

- **Field line `scale`.** Steps stored as `+1`, `+2` …; a choice in parentheses at the end stored as `+9`. [A questionnaire and what its answers say](questionnaires.md)
- **Summary.** For a list or radio buttons the choices are read from the form page: all are listed, in their order and with their words. Whole numbers in equal steps are a scale; a choice after the end of the steps counts among the answers and stays out of the figures. Also for the fields of a second form shown beside the first.
- **Homepage.** More, Make this the homepage, for a page that is public and open to indexing, under the setting `$definehomepageRqHIADRI`. [Backend](backend.md#define-the-homepage)
- **Form data.** The toolbar keeps one line down to a width of 900 pixels.

## Changed

- In a summary, a field with choices lists all choices of the form, also those nobody chose; before, only the answers given.
- The link from Form data to the classic view reads **Classic view**.

## Handbook

| New page | Replaces |
|---|---|
| [Your first page](first-page.md) | The inherited pages on the first page, editing, navigation and media |
| [A questionnaire and what its answers say](questionnaires.md) | The inherited pages on questionnaires and statistics |
| [Forms](forms.md), [Let users edit what they sent](edit-own-data.md), [Records](form-records.md), which were there | The inherited pages on form uploads, revisable entries and survey results |

## Validation

FIGURES

## Limits

The limits of 1.0.0-alpha.4 remain. Not verified: a scale as radio buttons written in HTML, a scale of more than seven steps, the status "no indexing" against the search, a site with short addresses in the first-page lesson.
