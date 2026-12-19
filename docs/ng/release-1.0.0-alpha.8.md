# u5CMS NG 1.0.0-alpha.8

[u5CMS NG](../ng.md) · [Update an installation](upgrade.md) · [Release notes of 1.0.0-alpha.7](release-1.0.0-alpha.7.md)

1.0.0-alpha.8 is copied over an earlier NG or over a classic installation in the same way; signing in runs the update. It has no new update step and no new table, and no stored text changes. It does two things: the running of a site (users, members, backups, e-mail, the log) is now done in **System** of the NG backend, and each of these was played through to its end, which brought out defects in inherited code and in NG's own.

## New in System

- **Backend users.** Who can sign in, with which rights, last used when; invite, grant and withdraw higher admin rights, delete. The server refuses what an account may not do, also for reading code objects. [Backend users and what they may do](accounts-rights.md)
- **Intranet members.** The list of who reads the pages named `!…`: paste any text and the addresses in it are found; remove one or many; send a member the sign-in; a journal of the changes with the earlier lists to take again. On a site where visitors enrol by form, the card leads to its records. [Decide who reads the intranet](intranet-members.md)
- **Backup.** Made, downloaded and removed from the server in one place, and proven by building a second site from its three files. [Back up a site, and restore it](backup-restore.md)
- **E-mail.** The route the site sends by and its sender, what is still as supplied in `config.php`, and a test message; a refusal of the mail server is shown with the server's reason. [Set up e-mail, and prove that it works](mail-delivery.md)
- **Activity.** Who did what, and when: the log of the site, narrowed by words, account and period; the name of an object opens it. [Activity](backend.md#activity)
- **Protected files.** A second question to the web server: whether it applies the access rules the CMS writes for the pictures and documents of pages that ask for a login. [The files of protected pages](security.md#the-files-of-protected-pages)

## The search

- **The search of a member** is proven from the invitation to the marked word: added in System, the sign-in received by e-mail, site and intranet searched together from an intranet page, with excerpt, proposal, a word typed without its accent, and the hit marked and in view. A visitor and a removed member get none of it.
- **Links to elsewhere, videos and albums** in the results, where a site lists them (`$excludedobjecttypesinsearchresults`): found by description, caption and title.
- **A misspelt title** of a picture, document, link or video now gets its proposal; before, only the indexed texts lent words. A word of a text still wins a tie.

[The search of the site](search.md)

## Corrected

- **A restored site did not start.** The copy of the settings in a backup was not valid PHP for the settings as supplied: replacing the mail password cut away a line. Inherited.
- **After any Rename, umlauts in stylesheets and scripts were mis-read.** A rename writes the code files of the site out again and did so without the mark that tells browsers the file is UTF-8, until a code object was next saved. The update repairs files left in that state.
- **After a Rename, a form written as field lines came back as HTML** in the editor, if it led to the renamed page. The texts of referring pages now follow in the form they were typed.
- **A letter beyond the Western European ones in a stylesheet** arrived in the file as its character number, which a rule shows as those signs. A stylesheet gets the letter.
- **Code objects could be read** through the backend's interface by an account that may not open them. Reading asks for the right as saving does.
- **A backup could be started by a link** on another site or in an e-mail that a signed-in administrator followed. The classic backup page reached that way shows a button instead; the two addresses that do the work refuse requests from outside the backend.

## Changed

- For a misspelt word, the search may now propose a word from the title of a picture, document, link or video.
- A stylesheet written out by the CMS holds letters instead of character numbers from 160 upwards. Scripts and the template are written as before.
- `u5admin/backup.php` opened from outside the backend (an address typed in, a bookmark, a link) asks before it starts.

## Handbook

| New page | Replaces |
|---|---|
| [Backend users and what they may do](accounts-rights.md) | — |
| [Decide who reads the intranet](intranet-members.md) | — |
| [Back up a site, and restore it](backup-restore.md) | The part on backups of the inherited page on updates |
| [Set up e-mail, and prove that it works](mail-delivery.md) | The inherited page on e-mail delivery |
| [Rename an object](rename.md) | The two inherited pages on Rename |
| [Change the styles of a site](stylesheets.md) | The inherited page on stylesheets |

## Validation

| Check | Result |
| --- | --- |
| Tests of the classic components (backend, forms, Rename, indexer, mail, backup) on this tree | 55 of 55 |
| The update package copied over a classic installation with the standard starting site: update twice, every visitor page compared before and after, signed out and signed in | Passed; 129 of 129 pages identical |
| The same with the conference starting site, with a site that has its own mobile styles, and over the older classic release 12.9.5 | Passed; 177 of 177, 129 of 129 and 129 of 129 pages identical |
| Responsive layout after the copy-over, in Chromium and in WebKit (WebKitGTK 2.52) | 40 of 40 and 12 of 12 |
| A new site from the full package, with each of the two starting sites | Passed; 9 update steps without error |
| Converter between the notations: named cases, every page text of three test sites, 20 000 generated texts, each back character for character | 111 of 111 on each site |
| Store of NG texts and the update step; site check, on a site in the classic and on one in the NG notation; every stored text of three databases through the editor's load and save | 13 of 13; 21 of 21 on each; 3537 texts, none changed |
| Backend in the browser; Rename and Copy; what Rename changes with its two settings | 94 of 94; 19 of 19; 10 of 10 |
| System: backend users and rights; intranet members on a list kept by hand and on a site with enrolment; the e-mail route against an SMTP server of the test; a backup and a second site restored from it; the activity log on two sites; the two probes of the web server | 19 of 19; 19 of 19 and 7 of 7; 15 of 15; 11 of 11; 14 of 14 on each; 7 of 7 |
| Form data: search, summary and CSV file; the message to the senders with the e-mails read back; the import; erasing | 21 of 21; 30 of 30; 16 of 16; 13 of 13 |
| Hardening: a hostile set of answers in every place that shows answers; backend actions opened from outside, the backup among them; every page requested with a marker in each parameter and cookie | 17 of 17; 8 of 8; 331 pages and 13 240 requests, no place found |
| The search as a visitor; its settings, the kinds of object and the search of a member; a member from invitation to marked word; the index rebuilt from nothing on three sites; the index kept up by visits | 28 of 28; 34 of 34; 14 of 14; 7 of 7 on each; 11 of 11 |
| The handbook page on styles played through on a throwaway copy | 10 of 10 |
| Fifteen workflows carried out in a browser (records, editable records, the answer shared by all users, tabs, every kind of field, the directory with export, hidden text and notes, stock and remembered answers, the survey over two pages, Ctrl+S, the first page, the questionnaire with known answers, the conference site, the messages of a form and the ordered login with captured e-mail) | 25, 14, 10, 15, 18, 27, 14, 22, 15, 8, 20, 15, 17, 12 and 9 checks, all passed |

The figures are from the tree of this version. The packages tested were built from the version commit; what follows it adds these figures to this page and changes no other file, which a comparison of the packages file by file confirmed.

## Limits

Not yet run on a production site. Not verified: a real mail provider, and encryption on the way to it; the sign-in and the search of a member whose address has letters beyond ASCII; lists of more than a few hundred members; a restore into a newer version, and backups of large sites; continuing a stopped rename from the NG dialog; the two probes of System on Apache itself; request parameters sent by POST into pages that write them back. The chart of form data and the settings open the classic backend. Letters beyond the Western European ones are found by the search as they are written, not without their accents. A script written out by the CMS keeps such letters as character numbers.
