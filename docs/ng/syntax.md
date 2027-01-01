# Write in the NG notation

[Handbook](../README.md) · [The NG backend](backend.md) · [Update an installation](upgrade.md) · [Design and reasons](syntax-design.md)

## Summary

After the update, the texts of a site are written in the NG notation: Markdown for titles, emphasis and lists, `[[name]]` for objects, and named blocks such as `:::form`. The update converts every text and checks each conversion by converting it back. Pages do not change: what the site stores and shows is the same as before.

**For** editors and administrators. **Version** NG 1.0.0-alpha.8. **You need** a backend account; an administrator account for the switch.

![The editor with a page in the NG notation: a title with #, a block :::justify, a picture ![[sneaker]] and bold text between asterisks.](../images/ng/editor.png)

## The forms

| To get | Write |
|---|---|
| Main title, subtitle, under-subtitle | `# Title`, `## Title`, `### Title` |
| Bold, italic, underlined, crossed out, highlighted | `**text**`, `*text*`, `__text__`, `~~text~~`, `==text==` |
| Superscript, subscript | `m^2^`, `H~2~O` |
| Literal characters in monospaced type | `` `text` `` |
| A list | lines that start with `- `, or with `1. `, `2. ` |
| A quotation | lines that start with `> ` |
| Preformatted text | the text between two lines of three backticks |
| A table | one line per row: `\|cell\|cell\|`; `#` at the start of a cell makes it a header cell |
| A link to a page or another object | `[[name]]`, with your own text `[[name\|text]]` |
| A button to a page | `[[name\|text\|button]]` |
| A picture, album, video or document on the page | `![[name]]`, with a layout `![[name\|right small]]` |
| Captions for the pictures of an album, in the album's text | `:::captions`, one line per picture such as `100: The hall`, then `:::` |
| Another page included | `![[name]]` |
| A centred, right-aligned, justified, noted or marked block | `:::center`, `:::right`, `:::justify`, `:::note` or `:::mark`, the text, then `:::` |
| Tabs; items that open under their title | `:::tab Title`, the text, then `:::`; `:::details Title`, the text, then `:::`; a button for all items: `:expandall[]` ([more](tabs-expandable.md)) |
| A note for editors that no visitor gets | `:::comment`, the note, then `:::`; inside a line `:comment[note]` ([more](hide-content.md)) |
| A form, a group of fields, the fields | `:::form` … `:::`, inside it `:::fieldset Legend` … `:::`, inside that `:::fields` with one line per field, such as `Name*: text` ([step by step](form-records.md)) |
| HTML | A line that is HTML from its first to its last character is taken as it is: `<table class="x">`. Inside a line, a tag such as `<b>`, `<span class="x">`, `<br>` or `<a href="…">` is HTML and the text around it is text. |
| Several lines of HTML or PHP, scripts | `:::html`, the code, then `:::`; a piece inside a line that is not a single tag: `` `<script>go()</script>`{=html} `` |
| Records of a form, as a list or as a table | `{{dat fields="name*,town" form="orders"}}`, `{{dat fields="name*,town" form="orders" table="Name,Town"}}` ([step by step](form-records.md)); with links to change and delete, add `actions="edit,delete"` ([step by step](edit-own-data.md)); as a list whose entries open a page for one record, `list=", " link="page"` ([step by step](form-records.md#a-directory-with-a-page-for-each-record)) |
| How often each choice of a form was given, as a chart on the page | `{{chart form="evaluation"}}`; the form must say `chart: public` ([step by step](questionnaires.md#show-visitors-the-result)) |
| Page name, language, site address, site mail | `{{pagename}}`, `{{language}}`, `{{myurl}}`, `{{mymail}}` |
| A character that would otherwise be notation | a backslash before it: `\*`, `\#`, `\<b>` |

The layouts are `left large`, `left scroll`, `right small`, `centre small`, `centre scroll`, `right large` and `centre large`. **Syntax** above the source inserts every form; **Insert object…** writes the reference for you.

Brackets around something that is not an object are plain text: `Price [1]` needs no escape, and `[contact]` is the word in brackets while `[[contact]]` is the link.

## Convert a site

The update does it. Its step `syntax` converts each text, converts the result back and keeps the conversion only if the result is the text it started from. **System** shows the outcome in the step list and in the card **Notation of the texts**.

| You see | It means |
|---|---|
| **NG** in the card | Texts are edited in the NG notation. |
| *n texts keep a part in a :::classic block* | A part of these texts is not well formed in the classic notation (for example a close without an open). It is shown unchanged between `:::classic` and `:::`. **Site check** lists these texts under **Classic notation**. |

A `:::classic` block works as before. To get rid of one, rewrite its content in the NG notation above or below it and delete the block.

## Go back and forth

**System → Notation of the texts → Edit in the classic notation** makes the editor show and save the classic notation; **Edit in the NG notation** returns. Nothing is converted or lost either way, because texts are stored compiled into the classic notation in both cases. The classic backend at `u5admin/` always shows the compiled form; a text saved there appears in the NG notation the next time it is opened in NG.

## If the result differs

| What you see | Likely cause | What to do |
|---|---|---|
| Asterisks or other marks show on the page | The mark has no partner in the same paragraph, so it is text. | Close it, or leave it: a single `*` is an asterisk. |
| `[name]` shows in brackets | Single brackets are text. | Write `[[name]]`. |
| Text inside a line of HTML shows its marks, for example `<td>**x**</td>` | A line that is HTML from start to end is taken as it is. | Put the text on its own line between the tags, or use the tag: `<td><b>x</b></td>`. |
| A tag shows as text | It is not one of the tags read inside a line (scripts, forms and their fields are not). | Put it on a line of its own, or in a `:::html` block. |
| A text looks different in the editor after it was saved in the classic backend | It was converted again from what the classic backend stored. | Nothing; the page is the same. |
| The visual editor warns before opening | The text contains forms the visual editor cannot show. | Stay in the source, or accept that those parts are shown as marks. |

## Reference

| Subject | Value |
|---|---|
| Update step | `syntax` |
| Table of NG texts | `u5ng_source` (name, language slot, NG text, fingerprint of the compiled text) |
| Setting | `notation` in `u5ng_meta`: `ng` or `classic` |
| Verified by | `php tests/ng-syntax-roundtrip.php` (every text of three test sites and 20 000 generated texts come back character for character), `php tests/ng-syntax-store.php`, the section on the notation in `tests/ng-backend-browser.py` |
| Not yet | The visual editor shows the compiled form while it is open. |
