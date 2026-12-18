# Hide text and leave notes for editors

[Handbook](../README.md) · [Write in the NG notation](syntax.md) · [The NG backend](backend.md)

## Summary

A note for editors is written as `:::comment` … `:::` or, inside a line, as `:comment[…]`. It stays in the text of the page and reaches no visitor: not the page, not its source, not the title, not the search. This page also shows the other ways to keep text from being seen and where each of them still appears.

**For** editors. **Version** builds of `main` after NG 1.0.0-alpha.2. **You need** a backend account and a site in the NG notation.

## Leave a note for editors

```
# Courses 2027
:::comment
Prices are not confirmed yet: ask Ada [see her mail of 3 March] before the launch.
Old table: <table>…</table>
:::
The courses start in spring. :comment[date to be confirmed]
```

A visitor gets the title and "The courses start in spring." and nothing else. The block goes with its line; the note inside a line leaves the line as it is.

| Rule | Reason |
|---|---|
| Anything may stand in a note: brackets, HTML, PHP, references to objects. | Nothing in a note is carried out or read; it is stored as text. |
| In `:comment[…]` write `\[` and `\]` for brackets. | A bracket ends the note. |
| A note is not a place for secrets. | Everyone who may edit the page, and everyone who may read the database, reads it. |
| **Syntax › comment** in the editor inserts the block. | |

## Where hidden text still appears

| Way | Write | On the page | In the source of the page | In the title | In the search |
|---|---|---|---|---|---|
| Note for editors | `:::comment` … `:::`, `:comment[…]` | no | no | no | no |
| Veiled text | `:veil[text]` | no | yes | yes, at the start of the text | yes |
| HTML comment | `<!-- text -->` on a line of its own | no | yes | no | no |
| Extended comment | `<!--<: text :>-->` on a line of its own | no | yes | no | no |
| PHP comment | `<?php /* text */ ?>` on a line of its own | no | no | no | no |

| Use | For |
|---|---|
| A note for editors | Reminders, drafts, text put aside. |
| Veiled text | Words by which the page should be found without being shown: other spellings, search terms. |
| An HTML comment | A remark that may be read by anyone who looks at the source. |
| A PHP comment | Only where PHP in pages is switched on (`$executephp` in `config.php`); with it switched off the comment is sent to the visitor as it stands. A note for editors does not depend on that setting. |

## If the result differs

| What you see | Likely cause | What to do |
|---|---|---|
| `:::comment` and the note show on the page | The closing `:::` is missing, or has something else on its line. | Close the block with a line that holds `:::` only. |
| `:comment[` shows on the page | A bracket inside the note is not written `\[` or `\]`, or the note runs over a line end. | Escape the brackets; use the block for several lines. |
| The classic backend shows `<!--u5ng-comment:…-->` with signs such as `%5B` | That is the stored form of a note. | Edit notes in the NG backend. |
| The note is in the source of the page | The site delivers classic pages (the file `fileversions/u5ng-off.txt` exists): there a note is an HTML comment. | Remove the file to deliver NG pages. [Compare and go back](upgrade.md#compare-and-go-back) |

## Reference

| Subject | Value |
|---|---|
| Stored as | `[h:]<!--u5ng-comment:…-->[:h]` in the compiled text, with `<`, `>`, `[`, `]`, `\` and `%` written as codes; the NG renderer removes it before anything else is read |
| Read by the site check | No: a reference inside a note is not reported |
| Verified by | `python3 tests/ng-tutorial-hide-content.py NG_URL`: the five ways on one page; for each the page, its source, its title and the search of the site; a note with brackets, HTML, PHP and a reference in it. 14 checks, on the standard site in the NG notation with PHP in pages switched on. `php tests/ng-syntax-roundtrip.php`: the stored form and its way back |
| Not verified | A PHP comment with PHP in pages switched off; a note on a site that delivers classic pages |
