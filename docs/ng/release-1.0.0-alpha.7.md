# u5CMS NG 1.0.0-alpha.7

[u5CMS NG](../ng.md) · [Update an installation](upgrade.md) · [Release notes of 1.0.0-alpha.6](release-1.0.0-alpha.6.md)

1.0.0-alpha.7 is copied over an earlier NG or over a classic installation in the same way; signing in runs the update. It has no new update step and no new table, and no stored text changes. It does two things: **Form data** in the NG backend now covers the whole work with records, and the inherited code was searched for ways in which a link, a form on another site or the answer of a visitor could do harm.

## New in Form data

- **A message to the senders.** One e-mail per record with its answers in it: placeholders by a click, the e-mail of each record beside the text, a test that sends nothing, and Send only after a test of the text as it stands. Jobs, dispatch and queue are those of the classic mailing, shared by both backends. [A message to the people who sent a form](message-to-senders.md)
- **Import from a table.** Cells copied from a spreadsheet, or a CSV file, are shown as a table and stored as records of a form with the status 7. [Import records from a spreadsheet](backend.md#import-records-from-a-spreadsheet)
- **One status for many records**: for all records that the status and the search show.
- **Erase for good.** Classic u5CMS keeps every record and every earlier version for ever. Deleted records can now be removed from the database with their versions and uploaded files, in two steps, with higher admin rights and a log line. [Erase records for good](backend.md#erase-records-for-good)

## Hardened

[What NG hardens](security.md) describes each point and its test.

- **A link could run a script in the backend.** Several inherited backend pages wrote a request parameter or a cookie into their own script: the status in the lists of form data, the choice of records in the mailing pages, the languages and pages of the classic editor, the remembered characters, and others. Each value is restricted to what the page itself stores in it. Two pages that set any cookie on request take plain names and values only.
- **A foreign page could start a backend action.** Ten actions carried no token: status and note of a record, deletion of a message or a file, the order of an album, setting a cookie. They now refuse a request that does not come from a page of the same site.
- **HTML in an answer became HTML of an e-mail** in a message to the senders. An answer stays text; the plain-text part of an HTML e-mail shows characters instead of references.
- **The private folder.** **System** asks the web server whether `fileversions/` can be read from the web and says so in red if it can. The handbook names the rule a server other than Apache needs.

## Changed

- A message to the senders shows HTML that a visitor typed into a form as text. HTML that the editor writes into the text of the message works as before.
- The link from Form data to the classic view is under **More**.
- The actions named above answer 403 when they are opened from outside the backend: by an address typed in, a bookmark, or a link in an e-mail.

## Handbook

| New page | Replaces |
|---|---|
| [A message to the people who sent a form](message-to-senders.md) | The inherited page on serial mail |
| [What NG hardens](security.md) | — |
| [Backend](backend.md), with sections on the import, on erasing, and on Rename and Copy | — |

The tests that drove the exercises of the inherited handbook, and the notes of their runs, are removed: most of the pages they read have been replaced by pages with a test of their own.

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
| Backend in the browser; Rename and Copy; the check of the private folder | 94 of 94; 18 of 18; 5 of 5 |
| Form data: search, summary and CSV file; the message to the senders with the e-mails read back; the import; erasing | 21 of 21; 30 of 30; 16 of 16; 13 of 13 |
| Hardening: a hostile set of answers in every place that shows answers; backend actions opened from outside; every page requested with a marker in each parameter and cookie | 17 of 17; 7 of 7; 331 pages and 13 240 requests, no place found |
| The search as a visitor; its settings and the search of a member; the index rebuilt from nothing on three sites; the index kept up by visits | 28 of 28; 28 of 28; 7 of 7 on each; 11 of 11 |
| Fifteen workflows carried out in a browser (records, editable records, the answer shared by all users, tabs, every kind of field, the directory with export, hidden text and notes, stock and remembered answers, the survey over two pages, Ctrl+S, the first page, the questionnaire with known answers, the conference site, the messages of a form and the ordered login with captured e-mail) | 25, 14, 10, 15, 18, 27, 14, 22, 15, 8, 20, 15, 17, 12 and 9 checks, all passed |

The figures are from the tree of this version. The packages tested were built from the version commit; what follows it adds these figures to this page and changes no other file, which a comparison of the packages file by file confirmed.

## Limits

Not yet run on a production site. Not verified: delivery of a message through an SMTP server, and more than 99 recipients; an import of more than 500 rows; erasing with an account without higher admin rights; the access rules for protected objects under `r/` on a server other than Apache; request parameters sent by POST into pages that write them back. The chart of form data, backups and settings open the classic backend. Letters beyond the Western European ones are found by the search as they are written, not without their accents.
