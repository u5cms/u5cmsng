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

A form on another page can send to a page by an address written by hand (`action="formsave.php?n=walks&l=en"`). A rename rewrites that address like a link. If the links are left as they are, the form keeps the old name and its answers reach the renamed form by the old address, as visitors do. Once another page has the name, that form sends its answers there: the address names the name. An address without `g=` (a request made by hand, or a page drawn by the classic renderer on a server below PHP 8.2) follows the same rule for visitors: the old name leads to the renamed form as long as no public page has taken it. The number is no secret and gives no access: it only chooses between forms that the sender could have sent to directly.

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
| `python3 tests/ng-rename-form-open.py NG_URL`, 19 checks | A visitor fills in the form on `walks`, the editor renames the page to `trails`, the visitor sends: the thanks page without an error, the answer among the records of `trails`, nothing under `walks`. A name that never was a form is refused as before. Then a different form with the same field is published under `walks`: a visitor of the new form and a visitor who still has the first form open both send, and each answer is found only among the records of its own form, each visitor on the thanks page of that form. The second form is renamed as well, and windows of both forms, opened under the same name at different times, still reach their own records. A form on another page sends to the first form by an address written by hand, and the page is renamed with the links left as they are: drawn afresh, that form still reaches the renamed form. Last, the first form is deleted: the visitor who still has it open is told that the answer was not saved, and no other form receives it. |
| `tests/rename-regression.php`, `tests/rename-web-regression.py`, `tests/rename-packet-regression.py` in the suite of the classic components | The work itself: five languages, versions, files, failure and continuation from the record. |

**Not verified:** in a text that still says an old name, an included offline page and a new image under that name (the rule is as written above; the second was seen in an exercise, and no test covers either); a form with file uploads, a form that needs a sign-in and a form whose answers visitors edit later (`editformsave.php`), each sent across a rename; a rename started from the classic backend (it runs the same work and records the old address in the same step, but no test starts it from there); old addresses of the files of an object (`r/name/…`); old addresses on a server that uses the `.htaccess` block for short addresses (the redirect then comes from `index.php`, as for `?c=`); a rename cut off by the end of the request rather than by an error (the classic tests kill the process at each step; the card reads the same record); a code object renamed on a site with typed code objects; renaming while a large index rebuild runs.
