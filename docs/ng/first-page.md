# Your first page

[Handbook](../README.md) · [The NG backend](backend.md) · [Write in the NG notation](syntax.md)

## Summary

Create a page, write it, and see it as visitors do. Then link to it, give it a title for the browser, a picture and a document, put it into the menu, and make it the homepage. Each step takes a minute; do them on a copy of your site or on a new installation.

**For** editors. **Version** NG 1.0.0-alpha.8. **You need** a backend account; making a page the homepage may need higher admin rights.

![The editor with the new page: the text on the left, the page as visitors will see it on the right.](../images/ng/first-page-editor.png)

## 1. Create the page and write it

1. Sign in at the address of your site followed by `/u5/`.
2. Choose **New**, type the name `workshopnotes`, leave the kind **Pages** and choose **Create**. A name has 4 to 20 small letters and digits; it is part of the address of the page.
3. Type the text:

   ```
   # Workshop notes
   Meet at the **library** on Saturday.

   - Bring a pen
   - Bring a map
   ```

   The preview beside the text shows the page while you type. Visitors do not see it yet.
4. Choose **Save**, or press Ctrl+S. Now the page is on the site.
5. Choose **View page** to open it as a visitor. Its address is `index.php?c=workshopnotes`.

A site with several languages has a button per language above the text; each language has its own text. [Titles, lists, links and everything else you can write](syntax.md)

## 2. Link to it from another page

In the text of another page write:

```
[[workshopnotes|Read the workshop notes]]
```

Save that page. The words are the link. Without them (`[[workshopnotes]]`) the link reads the title of the page it leads to: the title typed in step 3, or, as long as none is typed, the first words of that page followed by ` . . .`.

## 3. Give it a title for the browser

Choose **Metadata**. **Browser title** is what the tab of the browser and search results show; **Description** is the sentence search engines print below it. Save.

The title is also the text of every link to the page that has no words of its own, on other pages and in the menu. So a new title changes pages you did not open. Under the field the backend names them before you save:

![Under the field Browser title: four links will read the new title, two on each of two pages; two links have words of their own and keep them.](../images/ng/link-words.png)

| Under the title you read | It means |
|---|---|
| "This title is the text of 3 links: news, courses ×2." | Three links without words of their own read this title: one on `news`, two on `courses`. A link inside a section of HTML counts, and so does a button without words. |
| "3 links will read “…”: …" | You changed the title and have not saved. After saving, these links read the new title. |
| "No title is typed here, so 3 links read the first words of this page's text and change with them: …" | The links read the first words of the text. Whoever rewrites the beginning of the text rewrites the links; the line under the text says so too: "the first words are the text of 3 links (see Title)". Type a title to keep the links steady. |
| "Without a typed title, 3 links will read the first words of this page's text: …" | You emptied the title and have not saved. |
| "1 link has words of its own and keeps them: news “…”." | That link was written with words, `[[workshopnotes\|…]]`. It keeps them whatever the title becomes, also when the words equal the old title. A button with words is such a link. |

Each language has its own title and its own links: the note counts the links in the texts of the language chosen above the field. Nothing is shown for a page no link leads to.

## 4. Add a picture and a document

1. Choose **New**, the name `workshopmap`, the kind **Images**, and **Create**.
2. Drop the picture on the field for files, or choose it there. It is uploaded at once.
3. Type the **Alt text**: what the picture says, for people who cannot see it. A **Short caption** is shown below the picture. Save.
4. In the text of the page, on a line of its own, write `![[workshopmap|centre large]]` and save.

A document works the same way: **New**, the kind **Documents**, upload the file, type the **Link text** and, so that the [search](search.md#what-is-searched) finds the document, a **Description**, save. In the page write `[[workshopguide|Download the workshop guide (PDF)]]`.

Without leaving the text: drop or paste a picture into the text, and the editor creates the image object and writes the line for you. [The backend: add a picture without leaving the text](backend.md#find-the-place-and-add-a-picture-without-leaving-the-text) · [Replace a file](backend.md#upload-a-file)

## 5. Put it into the menu

The menu is the object `navigation`. Open it and add one line per entry:

```
#[[workshops|Workshops]]
##[[workshopnotes|Workshop notes]]
```

| Write | Meaning |
|---|---|
| `#` directly before the link | An entry of the first level. |
| `##`, `###` | An entry one or two levels below the entry above it. |
| The words after `\|` | The label in the menu. Each language has its own navigation text, so the label can be translated while the page stays the same. |

Save, and look at any page of the site.

## 6. Make it the homepage

Open the page, choose **More**, then **Make this the homepage**, and confirm. The page is now what the address of the site shows without a page name, and it is marked ⌂ in the list. The page that was the homepage stays a normal page.

The homepage is also shown in place of a page that cannot be shown, so it must be a page everyone may read, with the status "public, indexing ok".

## 7. Take a page offline, or keep it out of the search

Choose **Access** and a **Publicity status**, then save. The status holds for all languages of the page.

| Status | Effect |
|---|---|
| public, indexing ok | Visitors get the page; the search of the site and search engines may list it. |
| public, no indexing | Visitors get the page; the search of the site leaves it out and search engines are asked to. |
| offline | Visitors do not get the page. Links and menu entries that lead to it stay; the [site check](backend.md#check-the-whole-site) lists them. |

## 8. Go back to an earlier text

Every save is kept. Choose **Versions** to compare an earlier text with the present one and to take it back. [Compare and recover versions](backend.md#compare-and-recover-versions)

## If the result differs

| What you see | Likely cause | What to do |
|---|---|---|
| The name is refused | It is taken, shorter than 4 characters, or has other signs than small letters and digits. | Choose another name. |
| Visitors see the old text | The text is not saved, or it was typed for another language than the one looked at. | Save; check the language button. |
| `[[workshopnotes]]` shows as text in brackets | No object has that name. | Check the spelling; the [site check](backend.md#check-the-whole-site) finds such references. |
| **Make this the homepage** is missing | The page is the homepage already, it is archived, or your account may not define the homepage. | Ask an administrator. |
| "The homepage must be public" | The page is offline or closed to indexing. | Set the status first and save. |

## Reference

| Subject | Value |
|---|---|
| Verified by | `python3 tests/ng-handbook-first-page.py NG_URL`: the steps 1 to 8 in a browser, with what a visitor without a login sees after each: preview before saving, the saved page, the link, title and description, the picture with its alternative text and caption, the document delivered, the menu entry, the homepage at the address of the site, a page offline and public again, the versions kept. 20 checks, on the standard site in the NG notation |
| Verified by, for the links that read the title | `python3 tests/ng-link-words.py NG_URL [SHOTS]`: a page linked from two others: without words, without words inside a section of HTML, twice on one page, in a second language, with words, and by a button with words. Every sentence under the title and under the text is compared with what a visitor without a login reads in the links: the first words of the page while no title is typed, the new first words after the text is changed, the title once typed, the new title after a change and the old words in the link that has its own, the second language with its own title, the first words again after the title is emptied; each of the sentences in English and German, for one link and for several. 35 checks, on the standard site in the NG notation |
| Not verified | The status "no indexing" against the search; for the links that read the title: a button without words (seen once on a visitor's page, in no test), a link in the menu (it is counted like any other, and the test does not change the menu), a page that has never been saved (nothing is said for it), archived pages (their links are not counted), links added by someone else while the form is open (the count is taken when the page is opened); taking an earlier version back in this test (the backend test does it: `tests/ng-backend-browser.py`); a site with a clean address form (`/workshopnotes`) |
