# The search of the site

[Handbook](../README.md) · [Search index and its upkeep](../search-indexing.md) · [Hide text and leave notes for editors](hide-content.md)

## Summary

Every page has a search field. It finds a word whatever its capitals and accents, proposes the word that was meant when one is misspelt, treats words in quotation marks as a phrase, and leads from a hit to the place on the page: the page moves there and the words are marked. Nothing has to be set up; a page is found as soon as it is saved.

**For** editors and administrators who want to know what visitors can find, and how. **Version** builds of `main` after NG 1.0.0-alpha.5.

## What a visitor types, and what is found

| Typed | Found |
|---|---|
| `velounterstand` | "Velounterstand": capitals and small letters count as the same. |
| `creme brulee`, `zurich` | "Crème brûlée", "Zürich": a word typed without its accents is found with them. |
| `résumé` | "Resume": and a word typed with accents is found without them. |
| `Sankt-Gotthard-Pass` | The word with its hyphens, as one: the search field sets quotation marks around it. |
| `kaffee zürich` | Pages that have both words, anywhere. |
| `"Crème brûlée in Zürich"` | Pages that have these words one after the other. If no page has the phrase, the search looks for its words instead. |
| `velounterstant` | No page; below it the proposal of the nearest word the site knows, "Velounterstand", with its pages. |

The list of results shows for each page its title and the sentences in which the words stand.

## From a hit to the place

A click on a result opens the page with the words marked in yellow, and the page moves to the first of them.

| Where the word stands | What the visitor sees |
|---|---|
| At the end of a long page | The page has moved there. |
| In an item that opens under its title, or behind a tab | The item or the tab is open. |
| A word with hyphens | It is marked as one. |
| Typed without accents | The word with its accents is marked. |
| In quotation marks | The phrase is marked as a whole. |

## What is searched

| | |
|---|---|
| Found | The text of pages with the status "public, indexing ok" and their browser titles. Each language is searched in its own text: a word that stands only in the English text is found by a visitor who reads English. |
| Not found | Pages that are offline or closed to indexing; [notes for editors and HTML comments](hide-content.md#where-hidden-text-still-appears); the HTML of a page as such. |
| Found though not shown | [Veiled text](hide-content.md#where-hidden-text-still-appears): words by which a page should be found. |
| Pages that ask for a login | Not found, as supplied: neither listed, nor shown in an excerpt, nor used for a proposal. The settings `$doesfindpasswordprotectedcontent`, `$doesshowpreviewofsuchcontent` and `$doeshideintranetcontenttopublic` in `config.php` change that. |
| Other objects | Which kinds of object appear in results is the setting `$excludedobjecttypesinsearchresults`. |

## The index

The search reads an index, not the pages: for each page and language the text a visitor gets, and a title made of its first words. The index learns of a page when it is saved, and it is rebuilt as a whole in the background, in small portions, by the visits of the site. [Search index and its upkeep](../search-indexing.md) describes the waiting times and the settings.

| | |
|---|---|
| The text in the index | What NG shows on the page: the worker has the text made by NG's renderer. For pages both renderers understand, that is word for word the text the classic renderer makes; the test compares the two indexes of a whole site. |
| With NG switched off | The worker uses the classic renderer. A page in a form only NG knows (records sorted or chosen by an answer, for instance) stays out of the index until NG is on again, and holds a rebuild up for a quarter of an hour before the worker goes on. |
| Letters beyond the Western European ones | Found as they are written (`Łódź`), not without their accents (`Lodz`): the index keeps such letters as character numbers. |

## Corrected

A page whose record command sorts or chooses by an answer (`sort="~course"`) was not in the index: the worker made its text with the classic renderer, which does not know that form, and gave up on the page. The page was not found by the search and had no title of its own; a complete rebuild stopped at it. The worker now takes the text from NG's renderer.

Words in quotation marks were searched as single words in any order: the input filter of the site wrote the quotation marks as an entity before the search read them. They are a phrase again, shown in their quotation marks in the line above the results and handed on to the page a hit leads to. With that, a word with hyphens is one word again, too.

## Reference

| Subject | Value |
|---|---|
| Verified by | `python3 tests/ng-search-browser.py NG_URL`: as a visitor through the search field, on pages saved a moment before: capitals, accents typed and not typed, a word in letters beyond the Western European ones, two words, a phrase and the same words in another order, a word with hyphens, a misspelt word and its proposal; the hit marked and in view at the end of a long page, inside an item that opens and behind a tab; the phrase and the hyphenated word marked as a whole; a word found in its language only; a page taken offline; a page that asks for a login, also against proposals; a page whose records are sorted by an answer, indexed when it is saved, found and titled. 28 checks, on the standard site |
| The index, verified by | `python3 tests/ng-index-rebuild.py NG_URL DOCROOT DATABASE`: the index emptied and rebuilt by the worker as a browser drives it, every page with its text and title again, the page with sorted records in it and found; then the same with NG switched off and the two indexes compared. 7 checks on each of three sites: 61 objects with the same text on the standard site, 63 on the conference site |
| Not verified | The three settings for pages that ask for a login; the rebuild started by visits and its waiting times (the test drives the worker itself); documents and other kinds of object in the results; NG's own phrase search, an option (`$u5ng_search='phrase'`) that has no proposals and is not the search described here |
