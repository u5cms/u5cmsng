# Change the styles of a site

[Handbook](../README.md) · [Backend](backend.md) · [Small screens](responsive.md) · [Backend users and what they may do](accounts-rights.md)

## Summary

The look of a site is written in code objects: stylesheets, the frame of the pages, a script. They are edited in the NG backend like a page, saved with versions like a page, and written out on every save as the files a visitor's browser loads. This page shows the way with one rule for one paragraph.

**For** administrators and designers. **Version** builds of `main` after NG 1.0.0-alpha.7. **You need** an account with higher admin rights (`$cssRqHIADRI`). A stylesheet is shared by every page: try a change on a copy of the site first.

## The code objects of a site as supplied

| Object | Holds | File for visitors |
|---|---|---|
| `cssbase` | The one stylesheet a page loads. It imports the others, in the order below, and sets colours as variables. | `r/cssbase.css` |
| `csslayout` | The areas of a page: head, navigation, content, foot. | `r/csslayout.css` |
| `cssstyle` | Type, headings, links, lists: what text looks like. | `r/cssstyle.css` |
| `csshot` | The class `hot`. | `r/csshot.css` |
| `cssnavtop`, `cssnavleftsubtop`, `cssnavleft` | The navigations. | `r/….css` |
| `csstable`, `cssform` | Tables and forms. | `r/….css` |
| `cssresponsive` | The layout on small screens; see [Small screens](responsive.md). | `r/cssresponsive.css` |
| `cssauthuser` | The line that greets a signed-in visitor. | `r/cssauthuser.css` |
| `htmltemplate` | The frame of every page: its HTML with the places for navigation and content. | read by the CMS, not by browsers |
| `jsmobilespecific` | The script of the classic layout for small screens. | `r/jsmobilespecific.css` |

A site may have others. In **Content**, the filter **code** lists them.

## Give one paragraph a border

1. On a practice page, write a paragraph with a class of its own and save:

   ```
   :::html
   <p class="workshop-time">The workshop starts at 10.00.</p>
   :::
   ```

2. In **Content**, choose the filter **code** and open `cssstyle`.
3. At the end of its text, add the rule, and save (Ctrl+S):

   ```css
   .workshop-time {
       border-inline-start: 4px solid currentColor;
       padding-inline-start: 1em;
   }
   ```

4. Open the practice page as a visitor. The paragraph has a line at its side and a gap between line and text. Pages name the stylesheets with the time of the last save, so a browser does not show an old copy.
5. To take the rule back, delete it and save, or open **Versions** and take the text from before.

## Letters in a rule

A rule may hold any letter: `content: "Zürich → Łódź: "` reaches the page as written. The file is written as UTF-8 with a mark at its beginning that tells browsers so.

*Corrected: a letter beyond the Western European ones arrived in the file as its character number (`&#8594;`), which a stylesheet shows as those seven signs. And after any Rename the files were written without the mark, so that every umlaut in a stylesheet or a script of the site was mis-read until the next save of a code object.*

## If the result differs

| What you see | Look at |
|---|---|
| The backend refuses to open or save the object | The account needs higher admin rights; see [Backend users](accounts-rights.md). |
| A conflict message on saving | Somebody else saved the object meanwhile. Your text stays in the editor; compare it with the new version in **Versions** and save again. |
| The rule is in the editor, but the page is unchanged | Open `r/cssstyle.css` in the browser. If the rule is missing there, the web server cannot write to `r/`: **System** says so in its checks. |
| The rule is in the file, but the paragraph has no border | In the browser's developer tools, look at the paragraph: its class, and whether a later rule wins. `cssresponsive` is loaded last. |

## Verified

`python3 tests/ng-handbook-stylesheet.py NG_URL`, 10 checks, on a throwaway copy of the standard site: the practice page without a border; the stylesheet opened as stored; after saving, the rule in the file a visitor loads and the border on the page; `Zürich → Łódź` in a rule shown as written; the save among the versions; the rule in the editor when opened again; rule removed, file and page as before; the stylesheet at the end as it was.

`python3 tests/ng-backend-rename-copy.py NG_URL`, 19 checks, includes: after renames, every stylesheet and script a visitor loads is still UTF-8.

An account without higher admin rights is refused reading and saving code objects (`tests/ng-backend-accounts.py`).

**Not verified:** a site with a template of its own that loads other stylesheets; scripts with letters beyond the Western European ones (a script keeps the character number, which is right inside HTML it writes and wrong in plain text).
