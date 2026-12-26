# The NG backend

[u5CMS NG](../ng.md) · [Update an installation](upgrade.md) · [Editing pages](first-page.md)

## Summary

Open `u5/` beneath your site's address and sign in with your backend account. Choose an object on the left, edit it in the middle and watch the real site on the right. **Save** (Ctrl+S) stores a text version each time. The classic backend at `u5admin/` uses the same session and the same data, so you can switch at any time.

**For** editors and administrators. **Version** NG 1.0.0-alpha.8. **You need** a backend account; code objects, the archive and form data follow the same higher-admin-rights settings as in the classic backend.

![The NG editor: object list, source with syntax toolbar, live preview with Desktop, Mobile and 1:1 widths.](../images/ng/editor.png)

## Edit and publish a page

| Click or enter | Check before continuing |
| --- | --- |
| Press **Ctrl+K**, type part of a name or title, press Enter. | The object opens; its name stands above the editor. |
| Choose the language button (for example **EN**). A dashed button marks a language without text. | The status line under the editor tells you which language visitors see while this one is empty. |
| Type in the source. | The preview on the right follows after a moment. Nothing is public yet. |
| Choose **Save** or press **Ctrl+S**. | **Saved** and the time appear beside the button. The page is public now. |
| Choose **View page**. | The visitor page opens in a new tab. |

The toolbar above the source inserts the syntax definitions of your installation; select text first to wrap it. **Insert object…** finds a page, image, album, document or link and offers its variants, such as *Large, centred* for an image or *Include content* for a page.

![The editor with the preview set to Mobile: the page in a 390-pixel window shows its small-screen layout.](../images/ng/preview-phone.png)

**Preview › Mobile** loads the page in a window 390 pixels wide, so it shows what a phone shows; **Tablet** uses 820 pixels, **Desktop** 1280. **All widths** shows the three side by side. At phone and tablet width the editor tells you beside the buttons whether the page fits, or which element is wider than the screen.

## Find the place, and add a picture, without leaving the text

| You do | It does |
|---|---|
| Choose a word in the preview | The same word is selected in the source, in the line it comes from. |
| Choose a picture or a link in the preview | Its reference is selected in the source. |
| Put the cursor somewhere in the source, with the mouse or the arrow keys | The preview scrolls to that place and marks it for a moment with a green bar at the left. |
| Drop a picture file on the source, or paste a picture from the clipboard | An image object is created and named after the file (`Team Photo 2027.png` becomes `teamphoto2027`), the file is uploaded, and the reference is written at the cursor. The preview shows the picture at once; the page is saved when you save it. |

The search goes by the words, so a word that occurs several times is taken where it is nearest to the place chosen. Words that page PHP prints are not in the source and select nothing.

## Use the visual editor

Choose **Visual** above the editor. Headings, bold, italic, lists and line breaks appear formatted. Everything else stays what it is: an image reference, a `:dat` command, a form or an `[h:]` section with HTML or PHP appears as a labelled block that you can move or delete, and double-click to edit its source.

![The visual editor showing headings and paragraphs; object references and HTML sections appear as labelled blocks.](../images/ng/visual.png)

The visual editor is a view of the same source. Switching back to **Code** shows what it wrote. If a source contains spacing or closing marks that the visual editor would write differently, it asks before opening and changes nothing when you decline.

## Define the homepage

Open a page, choose **More** and **Make this the homepage**. The page must be public and open to indexing; the former homepage stays a normal page. Whether an account may do this follows the setting `$definehomepageRqHIADRI`, as in the classic backend (`tests/ng-handbook-first-page.py`). [Your first page](first-page.md#6-make-it-the-homepage)

## Compare and recover versions

1. Choose **Versions**. The list shows every saved version with its time and editor.
2. Select a version. The comparison shows removed lines in red and added lines in green, for the language you are editing.
3. Choose **Put this version into the editor**, check the preview and save.

If someone else saved the object while you were editing, saving shows who and when. Your text is kept as a version marked `(!)`. Choose **Load the newer version**, **Keep editing** or **Overwrite with my version**. The installation's `$checksaveversionconflictinbackend` setting applies as in the classic backend.

## Images, documents and other objects

Select the type above the list (**Images**, **Documents**, …). The form shows the fields the renderer uses for that type, for example *Alt text*, *Short caption* and *Long caption* for an image, in the language you choose.

### Upload a file

| Step | Action | Check |
| --- | --- | --- |
| 1 | Open the image, document, audio/video or album object. **Files** stands at the top of the form. | Existing files are listed, pictures with a thumbnail. |
| 2 | For a file that differs by language, choose the language beside **Choose file**. The first language is the main version, which every language without a file of its own uses. | — |
| 3 | Drop the file on the dashed zone, or select **Choose file**. For an album, choose or drop several pictures at once. | *Uploaded* appears and the list shows the file under the object's name, for example `teamphoto_en.jpg`. |

The file goes to the upload handler of the classic backend, so one set of rules applies in both backends: PNG, GIF, WebP, BMP and AVIF pictures are stored as JPG and the original is kept in `fileversions/`; a file whose extension is not in `configallowedfileextensions.php` gets `.txt` appended and the editor shows the handler's message. To delete a file, select **×** at the end of its line and confirm; the classic handler removes it, and pages that show the file miss it from then on. To keep an original file name or to sort an album, open **Classic upload dialog** below the zone.

![An image object in the NG backend: files with thumbnails and the zone to choose or drop a file.](../images/ng/upload.png)

### Find where an object is used

**More › Where is it used…** lists the pages and other objects that refer to the object: in their source, in links and in file paths. Select a name to open that object in the editor. The answer comes from the same search the classic backend uses, so both backends agree.

### Rename and copy an object

**More › Rename…** asks for the new name and renames the object with all that belongs to it: its files, its versions, and the references to it. The pages that link to the object, show it or include it name the new one afterwards, in their text as an editor sees it and for visitors, and the search leads to the new name. Save your changes first; with unsaved changes the backend says so.

![The Rename dialog: the new name and the choice to change the name wherever the object is used](../images/ng/rename-dialog.png)

| In the dialog | Meaning |
|---|---|
| **New name** | `a–z`, `0–9`, 4 to 20 characters; `!` only in front. A name that is in use is refused. |
| **Also change the name wherever the object is used** | Ticked as supplied. Without it the references keep the old name and lead nowhere until they are changed by hand. |

**More › Copy…** makes a second object with the same texts, settings and files under a new name and opens it. References stay with the original.

The text of a renamed or copied page is the text that was typed, notes for editors included. The work itself is the classic Rename, with its record of the steps; [Rename an object](rename.md) lists what follows the new name and the two settings. A rename that stops halfway is listed in **System** and [continued there](rename.md#if-a-rename-stops-halfway).

*Corrected: in earlier builds **Rename…** opened a classic window that stayed empty when it was called from the NG backend. And a form written as field lines that led to a renamed page came back as HTML in the editor after the rename; the texts of referring pages now follow in the form they were typed.*

**New** creates an object. Names use `a–z`, `0–9` and `!`, with 4 to 20 characters; a leading `!` makes an intranet object.

## Work on a small screen

The backend is laid out to show as much of the work as possible. At 1280 × 720 the list shows 21 objects and the source 22 lines beside the preview (measured with the standard site in the classic notation). **Syntax** above the source folds the syntax helpers to one line, which leaves 29 lines; **Insert object…** stays beside it, and the choice is remembered in this browser.

## Form data

Choose **Form data**, then a form. Each record is a row: number, **Status** and **Staff notes** first, then time and user, then the submitted fields. Change the status, or type staff notes and leave the field; both save at once. A long answer takes three lines; choose it to read all of it. An uploaded picture is shown small and opens the file; another uploaded file shows its kind and opens as well (`tests/ng-tutorial-form-fields.py`). The answers stand before the switches a form sends along. The chart opens the classic form-data view (**More › Classic view…**).

| To | Do |
|---|---|
| Find records | Type into **Search the records**. The list shows the records that contain every word typed, in any answer, in the staff notes, the user or the number; capitals and small letters count as the same. |
| See only one status | Choose it beside the search field. Search and status work together. |
| See what the answers say | Choose **Summary**: one card per field with the number of records that answered. A field with up to twelve different answers shows how often each was given, as a bar and a share; a field of numbers also shows range, mean, median and standard deviation, and its answers in the order of the scale. For a list or radio buttons the choices are read from the form: all of them are listed, in their order and with their words, and a scale is told from a choice that is not part of it. Under the name of the field stands the question a visitor read. The steps of a scale are coloured from red over grey to blue; every bar also has its count and share. [A questionnaire and what its answers say](questionnaires.md) The summary describes the records found. |
| See when the records came in | **Summary** begins with a row of columns: one per day from the first record to the last, also for days without a record. A longer span is counted by the week (from Monday), by the month or by the year. Point at a column to read its period and count. Records of a single day are named in words, without a row. |
| Put a chart into a report | **SVG** on a card saves that chart as a picture: the question, the form, how many answered, each answer with its bar, count and share, on a white ground. It opens in a browser and can be placed in a text document or on a slide. The picture shows the records found, so search or choose a status first. |
| Read two forms together | In **One form**, choose a second form: each record also shows what the same person answered there. [A survey over several pages](multipage-surveys.md#3-read-the-answers-of-all-pages-together) |
| Write to the senders | **Message** writes one e-mail per record, with its answers in it: [A message to the people who sent a form](message-to-senders.md). |
| Bring records in from a table | **More › Import from a table…**: [below](#import-records-from-a-spreadsheet). |
| Give many records one status | **More › Set the status of the n shown…** gives every record the list shows the status you choose. The status beside the search field and the search say which records these are; the dialog names their number. |
| Erase records for good | Set the records to **5) deleted by user**, choose that status beside the search field, and **Erase for good…**: [below](#erase-records-for-good). |
| Take the records away | **CSV** downloads the records found as a file for a spreadsheet: [its format](form-records.md#take-the-records-to-a-spreadsheet). |

![Form data, summary: when the records came in, then a card per field; the steps of a scale from red to blue, with counts and shares.](../images/ng/records-chart.png)

The picture saved from the card "useful":

![The saved chart: the question as its heading, the form and the figures below, one bar per step with its count and share.](../images/ng/records-chart-useful.svg)

![Form data, summary: a card per field; towns with bars and shares, ages with range, mean, median and deviation.](../images/ng/records-summary.png)

Verified by `python3 tests/ng-records-browser.py NG_URL` (21 checks: search by one and two words, accents, signs, staff notes, with a status; the summary's counts, shares and figures; the CSV file of a search), by `python3 tests/ng-records-chart.py NG_URL SITE_ROOT` (20 checks: the row of columns over ten days, the question on the card, the colours of a scale, the saved pictures read back and compared with the answers, a form written in HTML, the chart for visitors) and by `php tests/ng-records-timeline.php SITE_ROOT` (9 checks of the periods: days without a record, midnight, the day the clocks change, weeks from Monday, months, years). The share is of the records that answered the field; the deviation is that of a sample. Builds of `main` after NG 1.0.0-alpha.8. Not verified: a saved picture opened in an office program, and a question longer than the 84 characters the picture has room for (it is cut there).

![Form data: one row per record with status, time, the submitted fields and staff notes.](../images/ng/formdata.png)

### Import records from a spreadsheet

A list of people kept in a spreadsheet becomes records of a form: to write to them with **Message**, to show them on a page, or to continue a list by a form.

![The import dialog: the form, the pasted cells, the choice that the first row holds the names, status and note, and the table as it will be stored](../images/ng/records-import.png)

1. In the spreadsheet, select the cells with their heading row and copy them. In **Form data**, choose **More › Import from a table…** and paste them into **Table**. A CSV file can be chosen instead: semicolons or commas, cells in quotation marks, UTF-8 or the Western character set of older spreadsheets.
2. Name the **Form**: an existing one, or a new name.
3. Look at the table below: the number of rows and columns, and the first rows as they were understood.
4. **Import n records**. The form opens with the imported records.

| | |
|---|---|
| Names of the columns | The first row, if the box is ticked. A star at the end makes a mandatory field (`E-mail*`); spaces and signs are left out of the stored name (`First name` becomes `Firstname`). Without names in the table, the columns take the fields of the form in their order. |
| Status | **7) imported**, so that the imported records can be found, written to and set aside together; or **1) new**. |
| Staff notes | One note for all records of this import, to find them again. |
| Cells | Stored as they are: line breaks, semicolons, accents, letters of any script. A cell that looks like a formula is text. |
| Refused | Two columns with the same name; a column named like a switch of a form (`thanks`, `in2my`, `em2cu`, `em2me`); more than 2000 rows in one step, which the dialog sends in portions of 500. |

An import that was a mistake is undone in two steps: choose the status **7) imported**, search for the note of the import, set the records shown to **5) deleted by user** with **More**, and [erase them for good](#erase-records-for-good).

Verified by `python3 tests/ng-records-import.py NG_URL` (16 checks: pasted cells with a quoted line break and an empty line, a second table without names, a CSV file with semicolons in the Western character set, the stored records read back, the message to the senders for imported records, one status for the records a search finds, what is refused). Not verified: more than 500 rows; a file in UTF-16, as some spreadsheets save "Unicode text".

### Erase records for good

"Deleted" is a status: a deleted record stays in the database, and a record that was corrected keeps every earlier version. That is what an organiser wants day to day, and not enough when a person asks for their data to be removed.

1. Find the records, with the search field if need be, and set each to **5) deleted by user**.
2. Choose **5) deleted by user** beside the search field. The list shows the deleted records; the search narrows it.
3. **Erase for good…** names the number of records and asks. It removes the records shown, every earlier version of them, and the files uploaded with them, from the database and from the disk. A file that another record names is kept.

| | |
|---|---|
| Who may | An account with [higher admin rights](accounts-rights.md). `$eraseformdataRqHIADRI = 'no';` in `config.php` lets every account that may open Form data erase. |
| What is kept | A line in the log: the form and the numbers of records, versions and files, not their content. A backup made earlier still holds the records; so do e-mails the form sent. |
| What cannot be erased | A record with another status: erasing always takes the two steps. |

Verified by `python3 tests/ng-records-erase.py NG_URL [DOCROOT]` (13 checks: a corrected record with its earlier version, a second deleted record kept by the search, the record in use kept, the file of the erased record removed and a shared file kept, the question, the log, what the server refuses). Not verified: an account without higher admin rights; a record with more than one earlier version.

## Check the whole site

Choose **Site check**. NG reads every object once and lists what a visitor or an editor would stumble over; the line under the title tells how many objects and which languages were read. Choose a kind to see only its findings, and choose an object to open it in the editor; where the finding is a place in the text, that place is selected.

| Level | Kind | What it means |
|---|---|---|
| error | **Lost references** | A page refers to an object that has been deleted. Visitors see the brackets as text. |
| error | **References to nothing** | A text in the NG notation refers with `[[name]]` or `![[name]]` to an object that does not exist. Visitors see the name in brackets. |
| error | **Navigation without page** | A navigation entry names a page that does not exist. |
| error | **No file** | An image, document or media object has no uploaded file. |
| error | **No homepage** | No object is marked as the homepage. |
| warning | **Links to offline pages**, **Navigation to offline pages** | A public page or the navigation leads to a page that is offline or archived. Including an offline page is normal and is not reported. |
| warning | **No alternative text** | A picture is used on a page and has no title; its title is its alternative text. |
| note | **Language missing** | A reachable page has no text in one of the site's languages; visitors there read another language. |
| note | **No title** | A page in the navigation has no title for the browser tab and search results. |
| warning | **Not reachable** | No route leads to a public page from the homepage, the navigation or a link of the template, in the languages named. Pages that only link to one another (an island) are reported, although each has an incoming link. |
| note | **Direct link only** | A page can be reached only through a page marked **Direct link only**; the finding shows that route. |
| note | **Not used** | An image, album, document or link is not mentioned by any page or code object. |

The check only reads: it changes nothing and does not run page PHP. It counts an object as used as soon as its name appears in another object, also inside HTML or PHP sections and in code objects, so **Not used** errs on the side of silence. **Not reachable** follows [routes](#routes-and-islands) instead. In the NG notation `[[name]]` is a reference whether or not the object exists, so one that leads nowhere is always found. In a text that came from the classic notation, a name in single brackets that never was an object cannot be told from ordinary text and is not reported.

![Site check: findings by kind with level, object, language and an explanation.](../images/ng/sitecheck.png)

### Routes and islands

A page is reachable when a visitor can click their way there: from the homepage, from an entry of the navigation or from a link the template puts on every page, one link after another. Only what a visitor can click counts: links in public pages, written `[[name|text]]` or as `href` in HTML, per language. A page included with `![[name]]` passes on its links; it is not itself a route. Pages whose names begin with `!` ask for a login and are not counted.

**How visitors get here**, in **Access** of a page, shows the shortest route in each language, such as `menu → maps → walks`.

**Before a save.** When a save would cut pages off, NG says so first and names each page with the route it had. Only pages this save cuts off are named; older islands stay in the site check, so the question comes when the editor has just caused it.

![Pages would lose their route: two pages with their last route, a note, and the choices Keep the link, Save anyway, Mark as direct link only](../images/ng/route-warning.png)

| Choice | Result |
|---|---|
| **Keep the link** | Nothing is saved; the text stays in the editor. |
| **Save anyway** | Saved. The site check reports the pages. |
| **Mark as direct link only** | The pages whose link this save removes are marked, with the note, and the save goes ahead. |

**Direct link only**, in **Access**, is for a page meant to be reached from outside: a newsletter, a poster. Such a page is never reported. Pages it links to count as reachable through it, and the site check names the route (`direct link → spring → maps`). Taking the mark away brings the warnings back, which is the reminder when a campaign ends. A rename keeps the mark; a copy does not.

Verified by `python3 tests/ng-route-island.py NG_URL` on a throwaway copy of a site, 15 checks: the island exercise of the public notebook of the two projects (three pages, a link removed, an entry added to the menu), "Keep the link" saving nothing, a later save that cuts nothing asking nothing, unpublishing a page naming only the pages behind it, the mark with its note and its removal, an included part passing on its link. `php tests/ng-sitecheck.php SITE_ROOT`, 21 checks, on two sites.

*Changed: **Not reachable** used to mean "mentioned by no other object", so two pages that link only to one another passed, and a page linked only from an unreachable page passed too.* It is now a warning, not a note.

**Not verified:** links that a page's PHP writes; links in the template written other than as `href` or `[text:name]`; sites with thousands of pages (the routes are computed on every save that changes a page's text).

## System

**System** shows the last update with its steps, checks of the installation, [how the site sends e-mail, with a test message](mail-delivery.md), [the backup](backup-restore.md), [the backend users](accounts-rights.md), [the members of the intranet](intranet-members.md), the activity log, [the settings in force](configuration.md), [the languages, the sign-in page, the words after every title and the sizes](configuration.md#what-the-site-keeps-in-its-database), and the engine and collation of each table. A rename that stopped halfway appears there as a card of its own. One of the checks asks the web server whether the private folder `fileversions/` can be read from the web; [a red line there](security.md#the-private-folder) is for the administrator of the server; a second one asks whether the access rules for [the files of protected pages](security.md#the-files-of-protected-pages) are applied. The line **Small screens** tells whether pages are responsive by stylesheet or use the classic mobile script, and switches between the two; **Edit the rules** opens the code object `cssresponsive`, and **Check all pages at phone width** lists the pages with content wider than a phone ([Small screens](responsive.md#find-content-that-does-not-fit)). Administrators can switch on **short addresses** there: `/de/workshop` then redirects to `index.php?c=workshop&l=de`. The backend writes the rule to `.htaccess`, tests it with a real request and restores the previous file if the server does not answer as expected.

### Activity

**Activity** answers who did what, and when: every page saved, created, deleted or renamed, every change to records, members, users and backups, and every sign-in, with the account, the time and the address it came from. The newest entry is on top.

![Activity: a filter word, the lists for account and period, five entries of one account](../images/ng/activity.png)

| To find | Do this |
|---|---|
| What happened to an object | Type its name. Several words must all be in the entry: `deleted contact`. |
| What one person did | Choose the account. |
| What happened lately | Choose the last 24 hours, 7 days or 30 days. |
| The object itself | Choose its name in the entry. A deleted object is plain text. |
| Older entries | The list shows a hundred at a time; **Older entries** adds the next hundred. |

The log needs [higher admin rights](accounts-rights.md) (`$viewtrxlistRqHIADRI`). Verified by `python3 tests/ng-backend-activity.py NG_URL`, 14 checks on each of two sites.

## If the result differs

| What you see | Where to look |
| --- | --- |
| The sign-in page returns after signing in | Cookies for the site are blocked, or the installation uses SAML or trusted browsers: sign in at `u5admin/` and open `u5/` again. |
| *Session token missing or expired* | Reload the backend page; unsaved text stays in the editor until you reload, so copy it first. |
| The preview is empty | Sign in again; the preview needs the backend session. |
| A type or the archive is missing | Your account lacks higher admin rights for that area (`…RqHIADRI` settings in `config.php`). |
