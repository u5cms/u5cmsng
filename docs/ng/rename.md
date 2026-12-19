# Rename an object

[Handbook](../README.md) · [Backend](backend.md#rename-and-copy-an-object) · [Back up a site, and restore it](backup-restore.md)

## Summary

The name of an object is what pages, files and addresses refer to. **More › Rename…** changes it together with everything that belongs to the object and with the references to it. This page says what follows the new name and what does not, which two settings change that, and what to do when a rename stops halfway.

**For** editors and administrators. **Version** builds of `main` after NG 1.0.0-alpha.7. **You need** a backend account; for code objects, higher admin rights.

## Decide whether to rename

| You want to change | Do this |
|---|---|
| The heading or the text visitors read | Edit the page. |
| The title in the browser tab, the description | Edit the fields of the object. |
| The name in the address (`?c=…`, or the short address) | Rename. |
| A link somebody bookmarked or received by e-mail | It names the old name and stops working. Renaming a page that is known outside costs these links. |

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

## Two settings

| Setting in `config.php` | As supplied | Effect |
|---|---|---|
| `$ignoremanualfullpaths` | `'no'` | With `'yes'`, addresses typed by hand keep the old name. Use it where such addresses point somewhere else on purpose. A typed link to the renamed page then leads nowhere until it is changed. |
| `$alsorenamelinksinformdatadatacsv` | not set | With `'yes'`, references inside the answers of form records follow as well: a reference in brackets always, a typed address under the first setting. Records are what people sent; change them only where a site stores references in them on purpose. |

## If a rename stops halfway

A rename changes the database and moves files; the two cannot be done in one step. The work therefore keeps a record of its steps in `fileversions/` before it begins, and continues from that record instead of starting over.

| What you see | Do this |
|---|---|
| The dialog reports an error and the object still has its old name | Remove the cause it names (another editor saving, a full disk, a file that cannot be moved) and rename again. |
| The dialog reports an error and the object is already listed under its new name | Open **Classic backend**, choose Rename for the old name again (`u5admin/rename.php?name=<old name>`) and enter the same new name: it finds the record and finishes the work. |
| You want the old name back | Rename back. That is a new rename; it does not undo edits made in between. |

Do not delete the files `resource-rename-*.pending.php` in `fileversions/`: they are the record. Finish an unfinished rename before you update the installation.

## Verified

| Test | What it shows |
|---|---|
| `python3 tests/ng-backend-rename-copy.py NG_URL`, 19 checks | Rename and Copy from the NG dialog on a site in the NG notation: references follow, the text stays as typed, visitors and the search get the new name, a document keeps its file, names not allowed are refused, a rename without the tick; the stylesheets and scripts of the site, which a rename writes out again, are still UTF-8. |
| `python3 tests/ng-rename-settings.py NG_URL DOCROOT`, 10 checks | The table above for typed addresses, the bare word, the page a form leads to and form records, with the settings as supplied and with both set; a visitor follows the typed link; the referring texts are afterwards what was typed, with the new name. |
| `tests/rename-regression.php`, `tests/rename-web-regression.py`, `tests/rename-packet-regression.py` in the suite of the classic components | The work itself: five languages, versions, files, failure and continuation from the record. |

**Not verified:** continuing a stopped rename from the NG dialog (the second row of the table above is the classic form, as its own tests exercise it); renaming while a large index rebuild runs.
