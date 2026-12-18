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
| `kaffee zürich` | Pages that have both words, anywhere. |
| `"Crème brûlée in Zürich"` | Pages that have these words one after the other. If no page has the phrase, the search looks for its words instead. |
| `velounterstant` | No page; below it the proposal of the nearest word the site knows, "Velounterstand", with its pages. |

The list of results shows for each page its title and the sentences in which the words stand.

## From a hit to the place

A click on a result opens the page with the words marked in yellow, and the page moves to the first of them.

| Where the word stands | What the visitor sees |
|---|---|
| At the end of a long page | The page has moved there. |
| In an item that opens under its title | The item is open. |
| Typed without accents | The word with its accents is marked. |
| In quotation marks | The phrase is marked as a whole. |

## What is searched

| | |
|---|---|
| Found | The text of pages with the status "public, indexing ok", in the language the visitor reads, and their browser titles. |
| Not found | Pages that are offline or closed to indexing; [notes for editors and HTML comments](hide-content.md#where-hidden-text-still-appears); the HTML of a page as such. |
| Found though not shown | [Veiled text](hide-content.md#where-hidden-text-still-appears): words by which a page should be found. |
| Pages that ask for a login | Follow the settings `$doesfindpasswordprotectedcontent` and `$doeshideintranetcontenttopublic` in `config.php`. |
| Other objects | Which kinds of object appear in results is the setting `$excludedobjecttypesinsearchresults`. |

## Corrected

Words in quotation marks were searched as single words in any order: the input filter of the site wrote the quotation marks as an entity before the search read them. They are a phrase again, shown in their quotation marks in the line above the results and handed on to the page a hit leads to.

## Reference

| Subject | Value |
|---|---|
| Verified by | `python3 tests/ng-search-browser.py NG_URL`: as a visitor through the search field, on a page saved a moment before: capitals, accents and umlaut, two words, a phrase and the same words in another order, a misspelt word and its proposal; the hit marked and in view at the end of a long page, the word with accents marked, the phrase marked as a whole, a hit inside an item that opens; a page taken offline. 16 checks, on the standard site |
| Not verified | Pages that ask for a login; the search after a complete rebuild of the index (the test site runs no background work; the search reported its index as not up to date and found the page saved a moment before); other languages than the first; NG's own phrase search, an option (`$u5ng_search='phrase'`) that has no proposals and is not the search described here |
