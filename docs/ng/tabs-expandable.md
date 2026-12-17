# Tabs and expandable items

[Handbook](../README.md) · [Write in the NG notation](syntax.md)

## Summary

Text that not every visitor needs at once can wait behind a title. A **tab** shows one text at a time under a row of titles; an **expandable item** opens under its own title, and one button can open and close all items of a page.

**For** editors. **Version** builds of `main` after 1.0.0-alpha.1. **You need** a backend account and a site in the NG notation.

![A page with three tabs in a row, one open, and two expandable items opened by the button above them.](../images/ng/tabs-expandable.png)

## Tabs

```
:::tab Beethoven
Born in **Bonn**.
:::
:::tab Mozart
Born in Salzburg.
:::
```

| Write | Effect |
|---|---|
| `:::tab Title`, the text, `:::` | A tab. The text may be several lines and contain anything a page can. |
| Tabs directly one after the other, or with one empty line between them | Their titles stand in one row. |
| Other text between two tabs | A new row starts after it. |

All tabs are closed when the page opens. A title opens its text; another title replaces it; the cross closes it.

## Expandable items

```
:expandall[Open all|Close all]
:::details Where is the concert?
In the town hall.
:::
:::details When does it start?
At eight.
:::
```

| Write | Effect |
|---|---|
| `:::details Title`, the text, `:::` | An item. Each item stands on its own row and opens and closes by itself. |
| `:expandall[Open all\|Close all]` | A button that opens all items of the page and, chosen again, closes them. The two labels are yours; `:expandall[]` shows ▼ and △. |

## If the result differs

| What you see | Likely cause | What to do |
|---|---|---|
| The tabs stand one below the other | There is more than one empty line, or other text, between them. | Put them directly one after the other. |
| A block shows as text | The opening line has no title, or the closing `:::` is missing. | Write `:::tab Title` or `:::details Title`, and `:::` on a line of its own after the text. |

## Reference

| Subject | Value |
|---|---|
| Stored as | Tabs: `[?:]Title???text[:?]`, joined with `\¶` at the line end. Items: `¶[??:]Title???text[:??]`. The button: a `<button class="u5expandall">` with its script. A site that has these in the classic notation shows them in the forms of this page after the update. |
| Verified by | `python3 tests/ng-tutorial-tabs-expander.py NG_URL`: the page above in a browser, 15 checks, including the keyboard for the button |
| Not verified | Opening the items that contain a search hit when a visitor arrives from the site's search; printing |
