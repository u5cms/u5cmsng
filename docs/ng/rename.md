# Rename an object

[Handbook](../README.md) · [Backend](backend.md#rename-and-copy-an-object) · [Back up a site, and restore it](backup-restore.md)

## Summary

The name of an object is what pages, files and addresses refer to. **More › Rename…** changes it together with everything that belongs to the object and with the references to it. This page says what follows the new name and what does not, which two settings change that, and how a rename that stopped halfway is continued.

**For** editors and administrators. **Version** builds of `main` after NG 1.0.0-alpha.8. **You need** a backend account; for code objects, higher admin rights.

## Decide whether to rename

| You want to change | Do this |
|---|---|
| The heading or the text visitors read | Edit the page. |
| The title in the browser tab, the description | Edit the fields of the object. |
| The name in the address (`?c=…`, or the short address) | Rename. |
| A link somebody bookmarked or received by e-mail | It keeps working: the old name leads to the renamed page in one step. [Old addresses](#old-addresses) |

## Rename

1. Save what is open.
2. Open the object and choose **More › Rename…**.
3. Enter the new name: `a–z` and `0–9`, 4 to 20 characters, `!` only in front. A name in use is refused.
4. Leave **Also change the name wherever the object is used** ticked, and choose **Rename**.

The dialog closes when the whole work is done, and the object stays open under its new name. [The backend page](backend.md#rename-and-copy-an-object) shows the dialog.

## What follows the new name

| | Follows | Remark |
|---|---|---|
| The object, its versions, its files and their folder | always | Also without the tick. |
| Links, pictures, inclusions and buttons of the notation in other pages (`[[name]]`, `![[name]]`, …) | with the tick | In the text an editor sees and for visitors. |
| The page a form leads to (`thanks = name`) | with the tick | The form stays as it was written, field lines included. |
| Addresses typed by hand in HTML: `index.php?c=name&…`, `?c=name"`, `n=name`, `r/name/name_…` | with the tick | Unless `$ignoremanualfullpaths='yes'`. |
| The name as a bare word in a sentence, in a heading, in a script or a style rule | never | A word is not a reference. |
| References in the answers of form records | no | Unless `$alsorenamelinksinformdatadatacsv='yes'`. |
| The search | always | It leads to the new name once the page is indexed, which follows the rename. |
| Bookmarks, links from other sites, addresses in e-mails | always | The old name leads to the new one. [Old addresses](#old-addresses) |

## Two settings

| Setting in `config.php` | As supplied | Effect |
|---|---|---|
| `$ignoremanualfullpaths` | `'no'` | With `'yes'`, addresses typed by hand keep the old name. Use it where such addresses point somewhere else on purpose. A typed link to the renamed page still arrives there, by the [old address](#old-addresses). |
| `$alsorenamelinksinformdatadatacsv` | not set | With `'yes'`, references inside the answers of form records follow as well: a reference in brackets always, a typed address under the first setting. Records are what people sent; change them only where a site stores references in them on purpose. |

## Rehearse a rename

Builds of `main` after NG 1.0.0-alpha.8. The rename dialog says what the rename will do before anything is changed. Type the new name: below it appears the rehearsal, counted by the rename's own code from the site as it is now.

![The rename dialog of a members' page: the rehearsal warns that the page will be open to everyone, names the two pages that will be rewritten and says where bookmarks will lead.](../images/ng/rename-rehearsal.png)

| The rehearsal says | When |
|---|---|
| Which pages name the object and will be rewritten, by name (the first six) | always; with **Also change the name wherever the object is used** switched off, which pages keep the old name, and that what they name is found by the old address: a link leads on, a picture or an included page is still shown |
| Whether addresses typed by hand are rewritten | when pages name it; it follows the setting `$ignoremanualfullpaths` |
| How many records of its form move with it, and that a form a visitor has open still saves its answer | a page with a form |
| How many files are renamed with it | an object with files |
| Where bookmarks of the old name will lead, and that its earlier old addresses will lead to the new name directly | always |
| That the name becomes the page again | the new name is a former name of the same page |
| Which pages already name the new name: their links, which lead nowhere today or arrive by an old address, will lead to this page | a page names the new name before the rename |
| **Which links were there first**: before the object got its present name, a page already linked to that name. The rehearsal shows that link as it was written, language by language, how many links stand there now, and whether the older one can still be found | the object was renamed onto a name that pages linked to, and is renamed again |
| **That an old address will end**: the new name still leads visitors to another page today | the new name is an old address of another page |
| **That the page will be open to everyone** and its logins removed | a members' page (`!name`) gets a name without `!` |
| **That the rename would be refused**, in the words of the rename | the name is taken, a file is in the way, a stored text cannot take the change |

Nothing is written during a rehearsal, neither to the database nor to the files, and no rename is begun: **Cancel** leaves the site as it was. A code object is renamed by its own routine and is not rehearsed.

**There and back.** A rename can be taken back by renaming to the old name: every page that named the object reads exactly as before, in links, in addresses typed by hand and in the address a form is sent to. One case is different, and the rehearsal names it beforehand: a page that named the *new* name before the first rename. After the rename its link is one of the links to the object, so the rename back rewrites it with the others.

### Links that were there first

A page can link to a name before any page has it, as a promise of a page to come. When an object is renamed onto that name, the link leads to it, and from then on nothing in the text tells it from the links the rename rewrote. NG therefore notes such links at the moment of the rename, under the rename's lock and before anything is rewritten, each as it was written.

When the object is renamed again, back or onward, the rehearsal shows them in red: one heading with the name and the day of that rename, and under it a short line for each page.

![The rename dialog before a rename back. In red, a heading says that other pages linked to the name before this page had it; under it, one page whose older link has been reworded since, and one page on which two links came to read alike at that rename and one does now.](../images/ng/rename-rehearsal-first.png)

Each line gives the page, then every reference that was noted, as it was written, with what became of it, and last how many references to the name stand there now:

| After the reference, the line says | When |
|---|---|
| "still there in those words" | the text still has it as it was written, and nothing else there reads the same |
| "no longer there in those words, reworded or removed since" | it was reworded or removed |
| "at that rename 2 came to read exactly like that, now 1; nothing in the text, then or now, tells which is the older one" | the rename made a rewritten reference read exactly like the older one |
| "another has come to read exactly like that since, now 2; nothing in the text tells which is the older one" | a reference written after the rename reads exactly like the older one |

The third statement stays when an editor has since changed one of the two: the one that still reads as before may be the older one or the rewritten one, and NG does not claim either.

**Two things in one text.** Each noted wording has its own statement, so a line can say two things at once. A page showed a picture twice after the rename and held one more reference to it; then one of the two plain pictures was rewritten in the words of the third. The total is three as before, and the line says both: of the plain picture, two at the rename and one now; of the other wording, one more than was noted.

![The rename dialog for an image. Under the heading, one line with two statements: the plain picture had a twin at the rename and stands there once now; the picture with words has got a second of its kind since. Three references in all.](../images/ng/rename-rehearsal-first-pictures.png)

A reference draws what the object is. Words written as a link to a page to come, such as `[[trails|the picture]]`, show the picture once an image has the name `trails`; the line then shows them as the picture they have become, `![[trails|the picture]]`.

**Language by language.** On a site with more than one language the notes are kept for each language of a page, and each has a line of its own, named by its language. An editor reads and changes one language at a time: a link in the French text is no twin of a link in the English text, and a label changed in French says nothing about the English one.

![The rename dialog on a site with three languages. Under the heading, four lines: an older link in the English text of one page; the same older link in the German and in the English text of a second page, still there in German and reworded in English; and a page where a link written since reads like the older one.](../images/ng/rename-rehearsal-first-languages.png)

NG does not guess which of the present links is the older one: it notes at the rename how many links came to read alike, says what it knows and leaves the decision to the editor, who can reword a link before the rename or correct it afterwards. Every saved version of the page is in its history. **Rename** pressed before this warning has been read waits, as for the other warnings. The note is spent when the object leaves the name, because the rename has then rewritten the links. A page that holds such a link and is itself renamed keeps the note under its new name. When the object is deleted, in either backend, the note ends with it: a new page made under the same name was never renamed onto it.

The note covers references written as links and inclusions (`[[name]]`, `[[name|text]]`, `![[name]]`), to pages and to other objects such as images; an address typed by hand in an HTML block is not noted.

### If the site changes after the rehearsal

A rehearsal is true at the moment it is shown. Another editor can save a page before **Rename** is pressed. The rename therefore takes the rehearsal along and checks it once more at the only moment that counts: under its own lock, when no other editor can save. If the site has changed, the rename begins nothing and writes nothing. The dialog stays open and says what differs:

| The dialog says | When |
|---|---|
| "The site has changed since you looked. Nothing was renamed." | always, in red, above the new rehearsal |
| "New: `maps` now names it and will be rewritten." | a page names the object that did not before |
| "Gone: `home` no longer names it." | a page that named it does not any more |
| "Records of its form: 2 before, 3 now." | answers arrived in the meantime; the same for files |
| "Other lines below have changed too." | besides one of the lines above, a warning appeared or went |
| "The rehearsal below is not the one you read: a line or a warning has changed." | nothing of the above changed, but a warning appeared or went |

![The rename dialog after the site changed: in red, that nothing was renamed, the page that names it now and the page that no longer does; below, the rehearsal as it is now.](../images/ng/rename-rehearsal-stale.png)

Below stands the rehearsal as it is now. **Rename** renames as now rehearsed; **Cancel** leaves the site as the other editor left it. The check also catches a change that leaves every number the same, such as the only link moving from one page to another.

**Rename** pressed before the rehearsal has appeared fetches it first. If it holds a warning in red, the rename waits until the editor has read it and presses **Rename** again.

## Old addresses

Builds of `main` after NG 1.0.0-alpha.8. A rename does not break the addresses that people already have: bookmarks, links on other sites, addresses in e-mails and in search engines. The old name leads to the page under its new name.

| | What happens |
|---|---|
| A visitor asks for the old name, `?c=walks&l=de` | One redirect to `?c=trails&l=de`. Only the name changes. |
| A bookmark with filters, `?c=walks&l=de&tag=red&tag=blue` | The rest of the address is passed on exactly as it was sent: a parameter given twice arrives twice and in the same order, and nothing is encoded again. A script on the page that filters by both tags still shows both. |
| A bookmark with a place on the page, `…#hill` | The visitor arrives at that heading. A browser never sends this part to the server, and it keeps it across the redirect. |
| The short address `/de/walks` | The same, in one step as well. |
| Renamed again, `trails` → `paths` | `walks` and `trails` both lead to `paths` directly. There are no chains of redirects. |
| Renamed back, `paths` → `walks` | `walks` is the page again, with no redirect. `trails` and `paths` lead to `walks`. There are no loops. |
| A page names the object in its text, and the rename did not rewrite the names (the option **Also change the name wherever the object is used** was switched off) | The page still links to the object, shows the picture or includes the page: the reference is found by the old address, and a link leads straight to the new name. The text of the page stays as it was written. (Before, visitors read the name in brackets.) |
| A visitor had the form of the page open before the rename and sends it afterwards | The answer is stored with the renamed form, beside the earlier ones, and the visitor arrives at the thanks page of that form. (Before, the visitor got the error "Source form does not exist" and the answer was not stored.) |
| Another form has taken the old name in the meantime, even one with the same fields | Each answer is stored with the form its visitor filled in. An answer from a window that still shows the first form goes to the first form under its new name and never appears among the records of the form that took the name; a visitor of the new form is not affected. [How a form knows its page](#how-a-form-knows-its-page) |
| The form a visitor still had open was deleted | The visitor is told "This form is no longer available. Your answer was not saved." The answer is stored with no other form. |
| Anything else sent to an old name with POST | It is not redirected, because a redirect would lose what was sent. |

The redirect is permanent (status 301), so search engines move what they know to the new name. Browsers are asked to check again each time (`Cache-Control: no-cache`) instead of remembering the redirect for good, because an old name can later belong to a new page.

**The page shows its old addresses.** **Access** lists the old names that lead to the page, each with the date of the rename. **Stop** ends one of them: visitors who ask for it then get the homepage, as for any name that does not exist.

![Access of a renamed page: the old address with the date of the rename and the button Stop](../images/ng/rename-old-addresses.png)

**A new page under an old name.** When a page is created under a name that still leads somewhere, a bookmark of that name must not end on an empty draft.

1. The new page starts **offline**, and the editor is told so. Until it is public, its address keeps leading to the renamed page. **Access** says where it leads.
2. The page takes the address over the moment it is saved **public**, and the editor is told that too.

A page that is public always wins over an old name, including one made public from the classic backend.

**References in a text** follow the same list, with the same rule as a bookmark. Where a text names an object by a name it has left, the reference draws the object, as long as nothing public has that name:

| Under the old name there is | A link, a picture or an included page in a text that still says the old name |
|---|---|
| nothing | draws the renamed object; a link leads straight to its new name |
| a new page that is still offline | still draws the renamed object. Visitors do not meet a page they may not open, nor its title as the words of a link |
| a new page that is public | draws the new page |
| nothing, and the old address was stopped | shows the name in brackets, as for any name that nothing has |

An offline page that a text *includes* is always its own: pages kept offline to be included elsewhere are the normal case. An object that is no page, such as an image, is public as soon as it is made, and takes the references at once.

The site check says what it finds, and calls none of it lost:

| Level | Kind | What it means |
|---|---|---|
| note | **Reference by an old address** | A text, or an entry of the navigation, uses a name that its object has left. Visitors get the object there. Write the new name when convenient. |
| warning | **Reference waits for a new page** | The same, and a new page under that name is still offline. Until it is public, visitors get the renamed object; from then on, the new page. Publishing the new page changes what every such reference draws. |

A renamed object counts as used when a page names it by an old address.

### How a form knows its page

NG keeps the list of renames in their order. Every form is drawn with the number of the last rename at that moment, as `g=` in the address the form is sent to. When an answer arrives, the first rename of its name after that number tells where the page of that form went, whatever has taken the name since. A form drawn after the last rename of its name belongs to the page that has the name now.

A form on another page can send to a page by an address written by hand (`action="formsave.php?n=walks&l=en"`). A rename rewrites that address like a link. If the links are left as they are, the form keeps the old name and its answers reach the renamed form by the old address, as visitors do. Once another page has the name, that form sends its answers there: the address names the name. The site check reports both states: **Forms that send to an old name** and **Forms that send to a replaced page**, each with the page concerned. [The site check](backend.md) An address without `g=` (a request made by hand, or a page drawn by the classic renderer on a server below PHP 8.2) follows the same rule for visitors: the old name leads to the renamed form as long as no public page has taken it. The number is no secret and gives no access: it only chooses between forms that the sender could have sent to directly.

## If a rename stops halfway

A rename changes the database and moves files; the two cannot be done in one step. The work therefore keeps a record of its steps in `fileversions/` before it begins, and continues from that record instead of starting over.

When a rename stops (a file cannot be moved or written, the disk is full, the request is cut off), the dialog gives the reason and says that the rename has stopped. The object may by then be listed under its new name already. Nothing is lost.

1. Remove the cause the dialog names.
2. Open **System**. The card **Unfinished renames** lists the rename with both names.
3. Choose **Continue**. The work goes on from its record, with the choice for the references that was made at the start.

![System, Unfinished renames: the two names, the button Continue, the choice for the references and the time](../images/ng/rename-unfinished.png)

Continued while the cause is still there, it stops again with the reason, and the record stays. The card disappears with the last unfinished rename.

| | |
|---|---|
| To have the old name back | Rename back, after the rename is finished. That is a new rename; it does not undo edits made in between. |
| The files `resource-rename-*.pending.php` in `fileversions/` | They are the record. Do not delete them. |
| Before an update of the installation | Finish what is unfinished. |
| The classic list | `u5admin/renaming.php` shows the same records. |

## Verified

| Test | What it shows |
|---|---|
| `python3 tests/ng-backend-rename-copy.py NG_URL`, 19 checks | Rename and Copy from the NG dialog on a site in the NG notation: references follow, the text stays as typed, visitors and the search get the new name, a document keeps its file, names not allowed are refused, a rename without the tick; the stylesheets and scripts of the site, which a rename writes out again, are still UTF-8. |
| `python3 tests/ng-rename-settings.py NG_URL DOCROOT`, 10 checks | The table above for typed addresses, the bare word, the page a form leads to and form records, with the settings as supplied and with both set; a visitor follows the typed link; the referring texts are afterwards what was typed, with the new name. |
| `python3 tests/ng-rename-resume.py NG_URL DOCROOT`, 13 checks, on a throwaway copy | A rename that stops because a code file cannot be written: the dialog says so and leads to System; the card lists it; continued with the cause still there it stops again; with the cause removed it finishes, the file is written, the referring page and form read as typed with the new name, a visitor follows the link, the log has the rename once. |
| `python3 tests/ng-rename-old-addresses.py NG_URL`, 43 checks | Old addresses in a browser: `walks` renamed to `trails`, to `paths` and back to `walks`. After each rename, every old address is asked for without following redirects (one 301 straight to the current name, the other parameters kept, `no-cache`), and so is the short address. A bookmark with a parameter given twice, encoded and empty parameters and `#hill` is followed in a browser: the query arrives byte for byte, the visitor stands at the heading named and sees the results of both filters; a list sent as `tag[]` reaches code on the page as at the new address. A form sent to an old name is not redirected, and the old addresses are listed in Access. A new `trails` starts offline and the bookmark still leads to `walks`; saved public, it takes the address over. A stopped old address leads nowhere. References in a text: a page links twice to another page and shows a picture; both are renamed with the option switched off. The text of the page is as it was; the visitor still gets both links, now straight to the new name, and the picture from the folder of its new name; the site check reports nothing lost and counts both objects as used. The site check notes each of the three references with the object that visitors get. A new page is made under the old name and starts offline: the visitor of the referring page gets exactly what he got before, and the site check warns, in a sentence read in the backend, that the two links wait for the new page; made public, the new page takes both links. The picture's old address is stopped, and the visitor reads the name in brackets and the site check reports it. |
| `php tests/ng-sitecheck-addresses.php SITE_ROOT`, 12 checks | The site check for references by an old address, in the classic and in the NG notation: a link, a link with words and a picture are notes; a link whose name a new offline page has is a warning, not "links to an offline page"; the same for entries of the navigation; an entry by a stopped old address is an entry without a page; the renamed objects count as used; nothing waits once the new page is public. |
| `python3 tests/ng-rename-rehearse.py NG_URL`, 56 checks | The rehearsal in the rename dialog, read for a free name (the linking page by name, two records, where the bookmark leads), with links left as they are, a taken name (refused in the words of the rename), a name that is an old address of another page, the page's own former name and a members' page losing its `!`. After **Cancel** nothing has changed: the page, its records, the linking page, no old address, no rename begun. A rehearsal gone stale: while the dialog is open, a second editor moves the only link to another page and adds a form there that sends to the page. **Rename** begins nothing, names both pages, and after **Cancel** the site is as the second editor left it. **Rename** pressed before a rehearsal with a warning is shown waits. The rehearsal names the page that already names the new name. Then the rename for real: what was said is what happened, also the address of the form on the other page and the members' page, which a visitor is sent to the sign-in for before and sees afterwards. Last, a page is renamed and renamed back: a page that names it in a link, alone, in a typed address and in the address of a form reads exactly as before. Links that were there first: two pages link to the old and to the new name before the rename. Before the rename back, the rehearsal shows the older link as it was written, says that the page has two links now and, where the two became identical, that two came to read alike and that nothing tells them apart; after a second editor changes the label of the older link on one page and of one of the twins on the other, it says that the link is no longer on the page in those words, and that two read alike at the rename and one does now. Renamed back, the note is spent. The page that holds the earlier link is renamed in between: the rehearsal names it by its present name; the object is renamed onward to a third name: every link follows and the note is spent. The object is deleted, in the NG backend and in the classic one, and a new page made under its name: its rehearsal shows nothing from then. Language by language, on a site with more than one language: a link in one language and an older link in another that came to read alike are not twins, and the older one has one line, for its language; the same older link in two languages has a line for each; after only the label in the second language is changed, the line of the first says that the link is still there and the line of the second that it is not. A third link written above the other two: three links, and the older one still there; given the words of the older one: another link has come to read the same since (now: 2), and no claim that the older one is still there. An image renamed onto a name that a page already included and linked: both older references are shown, and the inclusion has a twin; one of the two plain pictures is then given the words of the other reference, and the one line says both, a plain picture short and one more of the other wording, with three references as before. Onto a name and away again: a page refers to a name twice in each of two languages while nothing has it (the visitor reads the words in brackets); an image is renamed onto the name (the pictures show); it is renamed away with the names left as they are (the rehearsal says that a picture is still shown, the text is what was typed at first, the visitor still sees the pictures); the old address is stopped (in each language the visitor reads again exactly what stood there at first). A rehearsal gone stale by a number and by a warning: a visitor answers the form while the dialog is open, and **Rename** begins nothing and says that the records were one before and are two now; the new name becomes an old address of another page meanwhile, and **Rename** begins nothing, says that the rehearsal is not the one that was read, and the rehearsal now carries the warning. |
| `python3 tests/ng-rename-form-open.py NG_URL`, 21 checks | A visitor fills in the form on `walks`, the editor renames the page to `trails`, the visitor sends: the thanks page without an error, the answer among the records of `trails`, nothing under `walks`. A name that never was a form is refused as before. Then a different form with the same field is published under `walks`: a visitor of the new form and a visitor who still has the first form open both send, and each answer is found only among the records of its own form, each visitor on the thanks page of that form. The second form is renamed as well, and windows of both forms, opened under the same name at different times, still reach their own records. A form on another page sends to the first form by an address written by hand, and the page is renamed with the links left as they are: drawn afresh, that form still reaches the renamed form, and the site check reports it, first as sending to an old name and then, once another page has the name, as sending to a replaced page. Last, the first form is deleted: the visitor who still has it open is told that the answer was not saved, and no other form receives it. |
| `tests/rename-regression.php`, `tests/rename-web-regression.py`, `tests/rename-packet-regression.py` in the suite of the classic components | The work itself: five languages, versions, files, failure and continuation from the record. |

**Not verified:** in a text that still says an old name, an included offline page and a new image under that name (the rule is as written above; the second was seen in an exercise, and no test covers either); links that were there first on a site that writes in classic notation (the line then shows them as they are stored); in a rehearsal gone stale, the line for a changed number of files; the rehearsal of an object with files or of a video with its poster, of a site with reset templates, and of a rename that a stored text refuses; a form with file uploads, a form that needs a sign-in and a form whose answers visitors edit later (`editformsave.php`), each sent across a rename; a rename started from the classic backend (it runs the same work and records the old address in the same step, but no test starts it from there); old addresses of the files of an object (`r/name/…`); old addresses on a server that uses the `.htaccess` block for short addresses (the redirect then comes from `index.php`, as for `?c=`); a rename cut off by the end of the request rather than by an error (the classic tests kill the process at each step; the card reads the same record); a code object renamed on a site with typed code objects; renaming while a large index rebuild runs.
