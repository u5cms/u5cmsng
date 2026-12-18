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

| Check | Result |
| --- | --- |
| Tests of the classic components (backend, forms, Rename, indexer, mail, backup) on this tree | 55 of 55 |
| The update package copied over a classic installation with the standard starting site: update twice, every visitor page compared before and after, signed out and signed in | Passed; 129 of 129 pages identical |
| The same with the conference starting site, with a site that has its own mobile styles, and over the older classic release 12.9.5 | Passed; 177 of 177, 129 of 129 and 129 of 129 pages identical |
| Responsive layout after the copy-over, in Chromium and in WebKit (WebKitGTK 2.52) | 40 of 40 and 12 of 12 |
| A new site from the full package, with each of the two starting sites | Passed; 9 update steps without error |
| Converter between the notations: named cases, every page text of three test sites, 20 000 generated texts, each back character for character | 111 of 111 on each site |
| Store of NG texts and the update step; site check, on a site in the classic and on one in the NG notation | 13 of 13; 21 of 21 on each |
| Backend in the browser | 94 of 94 |
| Form data in the backend: search, summary, CSV file | 21 of 21 |
| Fourteen workflows carried out in a browser (records, editable records, tabs, every kind of field, the directory with export, hidden text and notes, stock and remembered answers, the survey over two pages, Ctrl+S, the first page, the questionnaire with known answers, the conference site, the messages of a form and the ordered login with captured e-mail) | 25, 14, 15, 18, 27, 14, 22, 15, 8, 20, 14, 17, 12 and 9 checks, all passed |

The figures are from the tree of this version. The packages were built from the version commit; one test of the classic components was then pointed at its example file, the packages were built again from the present tree and are the same, file for file.

## Limits

The limits of 1.0.0-alpha.4 remain. Not verified: a scale as radio buttons written in HTML, a scale of more than seven steps, the status "no indexing" against the search, a site with short addresses in the first-page lesson.
