# u5CMS NG 1.0.0-alpha.6

[u5CMS NG](../ng.md) · [Update an installation](upgrade.md) · [Release notes of 1.0.0-alpha.5](release-1.0.0-alpha.5.md)

1.0.0-alpha.6 is copied over an earlier NG or over a classic installation in the same way; signing in runs the update. It has no new update step and no new table, and no stored text changes. This version is about the search of the site: it was played through as a visitor and as a member, and what the tests found is corrected.

## Corrected in the search

- **Phrases.** Words in quotation marks were searched as single words in any order: the input filter of the site wrote the quotation marks as an entity before the search read them. They are a phrase again, in the search of the site and in the search of the members, shown in their quotation marks and marked as a whole on the page a hit leads to.
- **Pages only NG can read.** A page whose record command sorts or chooses by an answer was not in the index: the worker made its text with the classic renderer. It was not found, had no title of its own, and a complete rebuild stopped at it. The index now holds the text NG's renderer shows; for all other pages that is word for word the text it held before.
- **Proposals.** A proposal for a misspelt word could be a word from the hidden excerpt of a page that asks for a login. Such a page lends the proposals its title only, which the results show anyway. With `$doesshowpreviewofsuchcontent='yes'` nothing changes.
- **Public pages lost.** With `$doesfindpasswordprotectedcontent='no'`, a public page whose access had never been set was neither found nor in the sitemap. It counts as public.
- **Documents.** A document could not be given a description in the NG backend, so the search could not find it. Documents and links have the field **Description (what the search finds)**.

## New

- **Rename and Copy** are dialogs of the NG backend. They run the classic transactions: files, versions and references go with the object, and the text of a renamed or copied page is the text that was typed. Before, **More › Rename…** opened a classic window that stayed empty when it was called from the NG backend. [Rename and copy an object](backend.md#rename-and-copy-an-object)

## Changed

- The proposals for a misspelt word no longer draw on the text of pages whose excerpt is hidden (see above). This is the one place where the search answers differently from classic u5CMS on purpose.

## Handbook

| New page | Replaces |
|---|---|
| [The search of the site](search.md) | — |
| [The search index](search-index.md) | The inherited page on search and index maintenance |

One inherited page on forms that the NG pages had made redundant is removed.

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
| Backend in the browser; Rename and Copy | 94 of 94; 18 of 18 |
| Form data in the backend: search, summary, CSV file | 21 of 21 |
| The search as a visitor; its settings and the search of a member; the index rebuilt from nothing on three sites; the index kept up by visits | 28 of 28; 28 of 28; 7 of 7 on each; 11 of 11 |
| Fifteen workflows carried out in a browser (records, editable records, the answer shared by all users, tabs, every kind of field, the directory with export, hidden text and notes, stock and remembered answers, the survey over two pages, Ctrl+S, the first page, the questionnaire with known answers, the conference site, the messages of a form and the ordered login with captured e-mail) | 25, 14, 10, 15, 18, 27, 14, 22, 15, 8, 20, 15, 17, 12 and 9 checks, all passed |

The figures are from the tree of this version. The packages tested were built from the version commit; what follows it adds these figures to this page and changes no other file, which a comparison of the packages file by file confirmed.

## Limits

The limits of 1.0.0-alpha.5 remain, but for Rename and Copy. Not verified: albums, media and links in the results of the search; the search of the members with a login by e-mail; a rebuild of the index taken over by a second visitor; a site with several thousand pages. Letters beyond the Western European ones are found as they are written, not without their accents. A reference to an object that does not exist is shown in the classic form in a text in the NG notation.
