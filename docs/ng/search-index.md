# The search index

[Handbook](../README.md) · [The search of the site](search.md) · [Configuration](../configuration.md)

## Summary

The search reads an index: for each page and language the text a visitor gets, and a title made of its first words. Saving a page updates the index for that page at once. A complete rebuild runs in the background, started and carried on by the visits of the site, and needs no scheduled job on the server.

**For** administrators, and editors who wonder why a page is not found. **Version** builds of `main` after NG 1.0.0-alpha.5.

## What happens when

| Event | What the index does |
|---|---|
| An editor saves a page | The backend asks the index worker for this one page. The page is found by its new text a moment later. |
| A visitor opens a page, after a save | If the last save is older than the quiet period, the visit starts a complete rebuild. Within the quiet period nothing starts: editors who are still writing are not followed by a rebuild after every save. |
| The visitor stays on the page | The open page carries the rebuild on, in small portions with a rest between them. On the standard site that took eight requests and about a minute and a quarter. |
| The rebuild is complete | The date of the last complete rebuild is set. Later visits start nothing until a page is saved again. |

A complete rebuild is needed even though each save updates its page: a page can show the text of another (an included page, a list of records), and that text changes without the page being saved.

## The notice below the search

While saves are newer than the last complete rebuild, the search shows a line in small print: the index is not yet fully up to date, with the date of the last complete rebuild. Pages saved since are found all the same. The line goes when a rebuild has run to its end.

## Settings

In `config.php`:

| Setting | As supplied | Meaning |
|---|---|---|
| `$waitsecondstillindexingsincelastsave` | `1800` | The quiet period: seconds after the last save before a visit may start a rebuild. |
| `$blockautoincluderefresherforhtaccessandindex` | not set | `'yes'`: visits start no background work, neither the rebuild nor the update of access rules. Saving still updates the saved page. |
| `$maxwordsindocumenttitle` | `7` | The number of words of a page that make its title in the results. |

Whether a page is in the index at all is its status: only "public, indexing ok" is searched. What is found of pages that ask for a login, and which kinds of object are listed, is described with [the search](search.md#pages-that-ask-for-a-login).

## The text in the index

The text is what NG shows on the page, without its HTML: the worker has it made by NG's renderer. Notes for editors, HTML comments and PHP are left out; [veiled text](hide-content.md#where-hidden-text-still-appears) is kept, so that a page can be found by words it does not show. With NG switched off the worker uses the classic renderer; [what that means](search.md#the-index) for pages only NG can read.

## When a page is not found

| Check | How |
|---|---|
| Is it saved in this language, and public with indexing? | In the backend: the language button and the status of the page. |
| Does it ask for a login? | See [the three settings](search.md#pages-that-ask-for-a-login). |
| Was it changed through another page? | Text that comes from an included page or from records is current after the next complete rebuild; the notice below the search tells whether one is due. |
| Does the rebuild never finish? | A page the worker cannot read is put off: a quarter of an hour, then an hour, six hours, a day, while the other pages are done. The server's error log names it (`u5CMS indexer:`). Repair the page and save it. |

The files of a running rebuild are in `fileversions/`. Leave them: the worker goes on from them, and removing them hides the notice without bringing the index up to date.

## Reference

| Subject | Value |
|---|---|
| Worker | `indexer.php`: `?n=<name>` for one page after a save; `?u5indexauto=1` to start and `?u5indexcontinue=1` to go on with a complete rebuild, as the script of the open page calls them. At most eight objects in a portion |
| Verified by | `python3 tests/ng-index-visits.py NG_URL DOCROOT`: a page saved in the NG backend; a visitor within the quiet period and after it, the rebuild started by the visit and carried to its end by the open page, the notice shown and gone, a later visit that starts nothing, the automatic start switched off and on again. 11 checks, on the standard site. `python3 tests/ng-index-rebuild.py NG_URL DOCROOT DATABASE`: the index emptied and rebuilt, with NG and with NG switched off, and the two compared. 7 checks on each of three sites |
| Not verified | A rebuild taken over by a second visitor after the first has left; the longer waits after a page that cannot be read (the first, a quarter of an hour, was seen); a site with several thousand pages |
