# The NG syntax: design

[Handbook](../README.md) · [Roadmap](roadmap.md) · [Architecture](architecture.md)

## Summary

u5CMS NG gets a syntax of its own for page text. Its core is Markdown; objects are referred to in one unmistakable form, `[[name]]`; everything else is a named block or span. The update converts the texts of a site: a text counts as converted only if converting it back gives the original text, character for character. Authors write and read the new notation; what is stored for the renderer is its compiled form, the classic notation, unchanged by the update.

**State** Built up to the backend: after the update a site is written in the NG notation ([Write in the NG notation](syntax.md)). The renderer and the classic components read the compiled form.

## Why

The classic notation is a table of replacements. That makes it short to type and impossible to read reliably:

| Weakness | Consequence |
|---|---|
| `[/]` and `[-]` close "whatever is open" | A text cannot be checked for mistakes; a missing close shows as a layout fault somewhere below. |
| `[text:name]` is a reference only while an object `name` exists | A reference to a deleted object silently turns into text in brackets, and only those whose name is still in the history can be found. In the NG notation the [site check](backend.md#check-the-whole-site) reports every `[[name]]` that leads nowhere. |
| The meaning of a token comes from a table per installation | No editor, tool or assistant outside u5CMS can read or write the text. |
| `[name]`, `[:name]`, `[::name]` … `[:::::::name]` choose among eight layouts by counting colons | Nobody remembers which is which. |

## Principles

1. **Markdown where Markdown has a form.** Headings, emphasis, lists, quotations, code and tables are written as authors already know them.
2. **One form for objects.** `[[name]]` links to an object, `![[name]]` puts it on the page. A reference is a reference whether or not the object exists, so a lost one can always be found.
3. **Named blocks and spans for the rest.** `:::name` … `:::` for a block, `:name[text]` for a span. A site's own syntax definitions get names the same way.
4. **Nothing is lost.** For every text, converting to the new notation and back gives the same characters. The renderer reads the new notation through that same step, so a converted page produces the same HTML by construction, without the update having to run any page.
5. **PHP stays PHP.** An HTML or PHP section is never rewritten; only its opening and closing marks change.
6. **A line break is a line break.** As in the classic notation, a new line starts a new line on the page and an empty line a new paragraph.

## The notation

| Meaning | Classic | NG |
|---|---|---|
| Main title, subtitle, under-subtitle | `[[[[Title]]]]`, `[[[Title]]]`, `[[Title]]` | `# Title`, `## Title`, `### Title` |
| Bold, italic | `[b]text[/]`, `[i]text[/]` | `**text**`, `*text*` |
| Underlined, crossed out | `[u]text[/]`, `[x]text[/]` | `__text__`, `~~text~~` |
| Highlighted, monospaced | `[h]text[/]`, `[m]text[/]` | `==text==`, `` `text` `` |
| Superscript, subscript | `[up]2[/]`, `[dn]2[/]` | `^2^`, `~2~` |
| Other spans: hot, larger, smaller, veiled | `[hot]text[/]`, `[<]text[/]`, `[>]text[/]`, `[v]text[/]` | `:hot[text]`, `:larger[text]`, `:smaller[text]`, `:veil[text]` |
| Abbreviation, acronym | `[ab]Learning Management System=LMS[/ab]` | `:abbr[LMS]{Learning Management System}` |
| Unordered and ordered list | `[u:]` `---item---` `[:u]`, `[o:]` … `[:o]` | `- item`, `1. item` |
| Quotation | `[bq:]text[:bq]` | `> text` |
| Preformatted text | `[pr:]text[:pr]` | text between two lines of three backticks; with notation in it, `:::pre` … `:::` |
| Centred, right, justified, note, marked | `[c]text[-]`, `[r]…`, `[j]…`, `[n]…`, `[!]…` | `:::center` … `:::`, and `right`, `justify`, `note`, `mark` |
| Captions of album pictures | `[ca:][ca]100>>>text[/]` … `[:ca]` | `:::captions`, lines `100: text`, `:::` |
| Tab | `[?:]Title???text[:?]`, tabs of one row joined by `\¶` at the line end | `:::tab Title` … `:::`, tabs of one row one after the other |
| Expandable item | `¶[??:]Title???text[:??]` | `:::details Title` … `:::` |
| Table | `[t:]`, rows `\|\|cell\|*header cell*\|\|;`, `[:t]` | one line per row, `\|cell\|# header cell\|` |
| Link to a page, with the page's title or with text | `[name]`, `[text:name]` | `[[name]]`, `[[name\|text]]` |
| Link with an address | an object of type link: `[name]`, `[text:name]` | `[[name]]`, `[[name\|text]]`; an address written out: `[text](https://example.org/)` |
| Picture, album, video, document on the page | `[name]` | `![[name]]` |
| The same with a layout | `[:name]` … `[:::::::name]` | `![[name\|right]]`, `![[name\|left small]]`, `![[name\|centre large]]` and so on, by name |
| Another page included | `[$$$:name]` | `![[name]]` |
| Button to a page | `[:text:name]` | `[[name\|text\|button]]` |
| Anchor and link to it | `[#a:]here[:#a]`, `[#:]here?#text[:#]` | `:anchor[here]`, `[text](#here)` |
| Page name, language, site address, site mail | `[_pagename_]`, `[_language_]`, `[_myurl_]`, `[_mymail_]` | `{{pagename}}`, `{{language}}`, `{{myurl}}`, `{{mymail}}` |
| Form, group of fields with its legend | `[fo:]` … `[:fo]`, `[fi:]` `[le:]Your data[:le]` … `[:fi]` | `:::form` … `:::`, `:::fieldset Your data` … `:::` |
| Records a visitor may edit | `[mf]`, `[mfs]` | `:editable[]`, `:editable-shared[]` |
| Signed-in user, redirect, banner picture, share | `[au:]text[:au]`, `[go:]page[:go]`, `[lo:]name[:lo]`, `[s:]text[:s]` | `:auth[text]`, `:goto[page]`, `:logo[name]`, `:share[text]` |
| Record command | `[course*,town\|courseentry\|?\|(authuser)\|1\|<li>\|</li>:dat]` | `{{dat fields="course*,town" form="courseentry" id="?" where="(authuser)" status="1" before="<li>" after="</li>"}}` |
| HTML or PHP section | `[h:]` … `[:h]` | `:::html` … `:::` |
| A site's own definition `[xy]` … `[/]` | from the table of the installation | `:xy[text]` or `:::xy`, named after the definition |
| Separator, clearing, non-breaking space, soft hyphen | `[_]`, `¶`, `¤`, `¸` | `---` on a line of its own, `:::clear`, `&nbsp;`, `&shy;` |
| A character that would otherwise be notation | `(¨ ¨)` for brackets | a backslash before it: `\[`, `\*` |
| Text the update could not convert | | `:::classic` … `:::`, unchanged inside |

Details that decide how a text reads:

| Rule | Example |
|---|---|
| A block written with `:::name` contains exactly the lines between its two marks. | `[c]Mon to Fri[-]` is `:::center`, `Mon to Fri`, `:::` on three lines. |
| Spaces at the end of a line stay where they are, after the mark that ends the line. | `[:fo]` followed by a space is `:::` followed by a space. |
| A list, a quotation and a table are their lines; nothing opens or closes them. | Two lists directly one after the other cannot be told apart, so the second stays in a `:::classic` block. |
| A span or block that does not fit its Markdown or line form has a general form, `:name[text]`. | `Before [[[x]]] after` is `Before :h2[x] after`; `[i][b]x[/][/]` is `:italic[:bold[x]]`. |
| A line that is HTML from its first to its last character is HTML, and a single tag of a fixed list is HTML inside a line. Anything else between tags and text is written between backticks with `{=html}` after them. | `[h:]<table>[:h]` on its line is `<table>`; `a [h:]<br>[:h] b` is `a <br> b`; ``Total: `<b>12</b>`{=html} items`` |
| Brackets around something that is not an object are text. | `Price [1]` stays `Price [1]`; typed anew, `[contact]` is text and `[[contact]]` the link. |
| Text between backticks is literal. | `` `[b]` `` shows the characters `[b]` in monospaced type. |

Names of layouts, blocks and spans are English words; the syntax helpers in the backend insert them, so nobody has to remember them.

### The parts of a record command

A record command shows records of a form on a page. The classic notation gives its up to fourteen parts by position; the NG notation names them, in any order, and leaves out the empty ones.

| Part | Position | Meaning |
|---|---|---|
| `fields` | a | Fields to show, separated by commas; `*` marks a mandatory field, `?` a system field. |
| `form` | b | Page name of the form. |
| `id` | c | A record number, `ALL`, or `?` for the number in the address. |
| `where` | d | Which records: `?`, `(authuser)`, `SELF`, a comparison of the notes, or `~field=value`. |
| `status` | e | Only records with this status. |
| `before`, `after` | f, g | HTML before and after each record. |
| `between` | h | HTML between the fields. |
| `sort` | i | Order and limit, or `~field ASC`. |
| `breaks` | j | What a line break in the data becomes. |
| `images` | k | Size of uploaded pictures, for example `300x0`. |
| `if`, `then` | l, m | A condition on the field, and the text shown in place of the value when it holds. |
| `html` | n | How HTML in the data is treated (0 to 5; `!` turns addresses into links). |
| `table` | NG only | Column titles separated by commas. The records are shown as a table; stands for the HTML of the table and for `before`, `after` and `between`, and cannot be combined with them. |
| `list` | NG only | The text between the fields of an entry. The records are shown as a list; stands for the HTML of the list and for `before`, `after` and `between`, and cannot be combined with them or with `table`. |
| `link` | NG only | The name of a page. The first field of each record becomes a link to that page, which gets the number of the record and shows it with `id="?"`. Needs `table` or `list`. |
| `actions` | NG only | `edit`, `delete` or both, separated by a comma, each optionally with the word to show (`edit=change`). Adds a last column to the table with the links that open a record in its form and delete it. Needs `table`. |

### Forms the NG notation has of its own

Because the NG text is the source and the stored form is compiled from it, the NG notation can have forms that say more with less. They compile to the classic notation and HTML; a text that uses them comes back as typed, and a text changed outside NG comes back in the longer form they stand for.

| Form | Stands for |
|---|---|
| `table="Name,Town"` in a record command | The HTML of a table around the command and its three separators. |
| `actions="edit,delete"` with `table` | A last column with the links that open a record in its form and delete it. |
| `:expandall[Open all\|Close all]` | A button with the script that opens and closes all expandable items of the page. |
| `:::comment` … `:::`, `:comment[…]` | An HTML comment with a mark, in a raw section; brackets, angle brackets, the backslash and the percent sign of the note are written as codes, so nothing in it is read. The renderer removes it before it reads the text. |
| `Apples: stock 82 each 10` in `:::fields` | A text field named `apples_MAX_1234_82_10`, the empty span after it and the script `MAX`. |
| `Useful: scale No \| Partly \| Yes \| (I do not know)` in `:::fields` | A list whose choices have the values `+1`, `+2`, `+3` and `+9`. |
| `save: submit ctrl+s` | The button and a script that sends the form on Ctrl+S or Cmd+S. |
| `remember` at the end of a field line | An `onchange` that writes the cookie, and one script after the fields that fills empty fields from it. |
| `mail: visitor, organiser` in `:::fields` | The hidden switches `in2my`, `em2cu`, `em2me` with the value `off` for those not named. |
| `list=", "`, `link="page"` in a record command | The HTML of a list around the command; a link around the first field of each record. |
| `:::fields` with lines such as `Name*: text`, `Town: select Bern \| Biel`, `thanks = thanks` | The HTML of the fields: a label tied to each field, the field names, `_mandatory`, hidden values, the upload script. |

## What the update does

The update step `syntax` runs with every update.

| Step | Result |
|---|---|
| 1. Read the site's syntax table and its objects | The converter knows the site's own definitions and which names are objects of which type. |
| 2. Convert each text of each object and language | The text in the NG notation, with a `:::classic` block around any part that is not well formed. |
| 3. Convert the result back and compare | Only a text that compares exactly is kept; anything else stays whole in one `:::classic` block. |
| 4. Store | The NG text goes to the table `u5ng_source`, with a fingerprint of the stored text it was made from. The update report names every object with a `:::classic` block; the site check lists them as their own kind. |

### Written in NG, stored compiled

A text has two forms. The NG text in `u5ng_source` is what authors write and read. The columns `content_1` to `content_5` of the table `resources` hold its compiled form, which is the classic notation: the renderer, the search index, Rename, the classic backend and the PHP of a site read these columns, and they keep reading exactly what they read before. The update does not change one stored character, so every page is the same after it by construction.

| Event | What happens |
|---|---|
| A text is saved in the NG backend | The NG text is compiled and stored in `resources`; the NG text and the fingerprint of the compiled form go to `u5ng_source`. A text comes back as it was typed. |
| A text is changed by something else (classic backend, Rename, a script) | The fingerprint no longer matches; the NG text is derived from the stored form when it is next read. |
| An old text version is opened | Versions are kept compiled and are shown in the notation of the editor. |
| An administrator chooses **Edit in the classic notation** | The editor shows and saves the compiled form. Nothing is converted; the choice can be reversed at any time. |

A few things exist in the NG notation only. Their compiled form is an HTML section with a mark that the NG renderer reads and that every other reader passes over:

| Written | Compiled | Read by the renderer as |
|---|---|---|
| `:::comment` and `:comment[…]` | `[h:]<!--u5ng-comment:…-->[:h]` | nothing: a note for editors reaches no visitor |
| `{{chart form="walks" fields="slot" status="4" from="5"}}` | `[h:]<!--u5ng-chart\|walks\|fields=slot;status=4;from=5-->[:h]` | the chart of the form's answers. The name stands between two bars, where Rename finds it, as in a record command. Only this one way of writing the mark is read back as a chart command; any other stays the HTML it is |

This order of things is deliberate. As long as a component reads the compiled form, that form has to exist; each component that learns to read the NG text directly is one reader less, and when none is left the compiled form can go.

## Where the classic notation remains

| Place | Why |
|---|---|
| The compiled form in `resources` | Read by the renderer, the classic components and the code of a site. Authors do not see it in the NG backend. |
| Text that page PHP prints while a page is built | The code of a site keeps working without being touched. |
| Object references inside `:::html` sections | Such sections are HTML written by hand; `[name]` in them keeps its meaning. |
| `:::classic` blocks | Parts the update could not convert. The aim is none; each version of NG is measured by how many remain on the test sites. |

The NG backend, its syntax helpers and this handbook use the new notation. The visual editor still works on the compiled form internally and returns the text in the NG notation.

## Survey of the test sites

Measured with `php tests/ng-syntax-survey.php` on NG 1.0.0-alpha.1, over the page texts (pages × languages with content) of the three test databases.

| Site | Texts | Well formed | With HTML sections | Of these with PHP | Only HTML sections | Need an escaped character |
|---|---|---|---|---|---|---|
| Standard seed with the test pages | 47 | 46 | 17 | 6 | 5 | 7 |
| Demo site | 42 | 41 | 12 | 3 | 4 | 7 |
| Conference seed | 42 | 42 | 20 | 0 | 8 | 5 |

"Well formed" means every span, block and pair is closed in the order it was opened; that is what a conversion without a `:::classic` block needs. The one text that is not is a test page with a deliberate stray `[/]`. All 118 headings start a line. The three sites are small and tidy; a site that has grown over years will have more irregular texts, and the survey is the tool to find out before an update.

## Build order

| Step | Verified by |
|---|---|
| 1. Converter both ways for spans, headings, references, placeholders, blocks closed by `[-]` and HTML sections. **Done** (`src/Syntax/Converter.php`) | `php tests/ng-syntax-roundtrip.php`: named cases, cases of text typed in the new notation, all page texts of the three test sites and generated texts come back character for character; 88 of 131 texts without a `:::classic` block at that stage. |
| 2. Lists, tables, quotations, blocks that open on a click, abbreviations, forms and groups of fields, the named pairs, a site's own pairs and single tokens. Record commands with named parts, preformatted text between backtick lines; each span chooses its form by itself. **Done**, captions of album pictures included. The one classic block left on the test sites is a layout that does not exist (`[::::::::album]`) | `php tests/ng-syntax-roundtrip.php` (figures of that stage: 58 named cases, 8 cases of typed text), all 131 page texts and 20 000 generated texts come back character for character. Without a `:::classic` block: 129 of 131 texts (46 of 47, 41 of 42, 42 of 42); the two others are the test page with captions and a layout that does not exist. |
| 3. The store of NG texts, the update step, reading and saving in the NG backend, preview, versions, the switch back. **Done** (`src/Syntax/Source.php`) | `php tests/ng-syntax-store.php` (13 checks) and the section on the notation in the backend browser test (14 checks); copy-over test. |
| 4. A renderer, a search index and a where-used list that read the NG text directly; the visual editor on the NG text | Copy-over test on the three seeds and on the 12.9.5 tree with identical pages. |
| 5. Handbook in the new notation | Every example on a handbook page is rendered by a test. |
