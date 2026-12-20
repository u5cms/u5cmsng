# Show the records of a form on a page

[Handbook](../README.md) · [Write in the NG notation](syntax.md) · [The NG backend](backend.md)

## Summary

Visitors fill in a form; another page shows what they sent, as a list or as a table. You need two pages and one line: `{{dat fields="name*,town" form="orders" table="Name,Town"}}`. This page builds a small survey and its result page step by step.

**For** editors who know a little HTML. **Version** NG 1.0.0-alpha.8. **You need** a backend account and a site in the NG notation.

![The result page in the editor: one line with the record command, and the table in the live preview.](../images/ng/records-table.png)

## 1. Build the form

Create a page, for example `survey`, and write the form: one line per field.

```
# Jazz survey
:::form
:::fieldset Your answer
:::fields
thanks = thanks
Name*: text
E-mail*: email as youremail
Do you like jazz?*: select +1 | +2 | +3 | +4 | +5 as LikeJazz
Your photo: upload
send: submit
:::
:::
:::
```

![The form in the editor, its fields written one per line, and the form in the live preview.](../images/ng/form-fields.png)

| Line | Meaning |
|---|---|
| `Label: type` | A field with this label, for example `text`, `email`, `select a \| b`, `upload` or `submit`. [All kinds of field](forms.md#the-kinds-of-field) |
| `*` after the label | The field must be filled in. |
| `as name` at the end | The name under which the answer is stored. Without it the name is the label in small letters without spaces and signs: `Name` is stored as `name`. |
| `name = value` | A value sent with the form without being shown. `thanks` names the page a visitor sees after sending. |
| `captcha` | A question only a person answers; the form accepts the answer 99, so ask for that number in the label. |

The field for the visitor's address should be stored as `youremail`: the confirmation goes to it. The preview shows the form; it cannot be sent from there.

A form can also be written in HTML, in a `:::html` block inside `:::form`, and both can be mixed. In HTML a name that ends in `_mandatory` must be filled in, and `<script src="upload"></script>` is a field for a file. In a record command, write `name*` for a mandatory field either way.

## 2. Collect answers

Give visitors the address of the page (`index.php?c=survey`). Each answer becomes a record. A form with an empty mandatory field is not accepted.

## 3. Look at the records

Choose **Form data**, then the form. Each record has a **Status**: a new one has 1. Set the status of a record you want to release to 4; the change is saved at once. **Search the records** finds the records that contain the words typed, **Summary** shows per field how often each answer was given ([form data in the backend](backend.md#form-data)), and **CSV** gives the records as a file for a spreadsheet: [take the records to a spreadsheet](#take-the-records-to-a-spreadsheet).

![Form data: the records of the survey with status, time and the submitted fields.](../images/ng/records-backend.png)

## 4. Show the records

Create a second page and write a record command. `fields` and `form` are always needed; in `fields` a mandatory field is written with `*` in place of `_mandatory`.

| To show | Write |
|---|---|
| One field of every record | `{{dat fields="name*" form="survey"}}` |
| Only new records, only released ones | add `status="1"`, `status="4"` |
| Something before each record | add `before="<br>"` |
| Several fields | `fields="name*,youremail*,LikeJazz*"` |
| An uploaded picture, 100 pixels high | `fields="name*,userupload1"` and `images="0x100"` |
| A table | add `table="Name,E-mail,Jazz"`: one column per field, with these titles |
| A list with one entry per record | add `list=", "`: the text between the fields of an entry |
| A page of its own for each record | add `link="page"` to a table or a list: [a directory with a page for each record](#a-directory-with-a-page-for-each-record) |
| In the order of an answer, or only some records | `sort="~name* ASC"`, `where="~town=Bern"`: [order and choose by an answer](#order-and-choose-by-an-answer) |
| Only what the visitor sent | `where="SELF"`: [each visitor's own records](#each-visitors-own-records) |

`table` and `list` write the HTML around the records for you. To shape the output yourself, leave them out and give the HTML with `before`, `after` and `between`:

```
<table class="JazzTable"><tr><th>Name</th><th>E-mail</th><th>Jazz</th></tr>
{{dat fields="name*,youremail*,LikeJazz*" form="survey" status="1" before="<tr><td>" after="</td></tr>" between="</td><td>"}}
</table>
```

[All parts of a record command](syntax-design.md#the-parts-of-a-record-command)

## A directory with a page for each record

Three pages make a directory: a form, a list, and a page that shows one record. The example collects courses.

`courseentry`, the form:

```
# Add a course
:::form
:::fields
thanks = courses
Course*: text
Town*: text
add: submit
:::
:::
```

`courses`, the list. `link` names the page that shows one record; the first field of each entry becomes the link to it:

```
# Courses
{{dat fields="course*,town*" form="courseentry" id="ALL" status="1" sort="~course* ASC" list=" / " link="coursedetail"}}

[[courseentry|Add a course|button]]
```

`coursedetail`, the page for one record. `id="?"` takes the number of the record from the address the link leads to:

```
# Course
{{dat fields="course*,town*" form="courseentry" id="?" status="1" between=" in "}}

[[courses|All courses]]
```

![The list page in the editor: one record command with list and link, and the list of courses in the live preview.](../images/ng/records-list.png)

| Rule | Reason |
|---|---|
| Give the detail page the same `status` and `where` as the list. | The detail page chooses its record anew: it shows any record of the form that the command allows, whatever number stands in the address. |
| Do not put the detail page into the navigation. | Opened without a number it shows the first record. |
| `link` needs `list` or `table`, and the name of a page. | With your own `before` and `after`, write the link yourself: `<a href="index.php?c=coursedetail&id=$id">`. |

## Order and choose by an answer

| Write | Result |
|---|---|
| `sort="~course* ASC"` | In the order of the answers to `course`. Text sorts by the alphabet, with accented letters among their letters when PHP has `intl`; numbers sort as numbers. |
| `sort="~town* ASC, ~course* ASC"` | By town, then by course. |
| `sort="~age DESC LIMIT 2"` | The two records with the highest age. |
| `sort="id DESC"` | Newest first, by the number of the record. |
| `where="~town*=Biel"` | Only records whose town is Biel. |
| `where="~town*~=bie"` | Only records whose town contains the text, in capitals or small letters. |
| `where="~age=19 && ~town*~=bie"` | Both conditions. |
| `where="~age>=18"`, `where="~town*!=Biel"`, `where="~day*>=today"` | From a value on, not a value, from today on: [conditions on an answer](dates.md#conditions-on-an-answer). |
| `dates="long"` | Dates as people read them in the language of the page: [show a date](dates.md#show-a-date-as-people-read-it). |

A field that no record has sorts as empty, and a command the database cannot carry out shows a message in its place while the rest of the page is shown.

## Each visitor's own records

`where="SELF"` shows the records the signed-in user sent:

```
# My courses
{{dat fields="course*,town*" form="courseentry" id="ALL" where="SELF" status="1" table="Course,Town" link="coursedetail"}}
```

Put such a page, and the form, where only signed-in users get: on pages that ask for a login. To a visitor who is not signed in, `SELF` shows the records that were sent without signing in. Which users count as the same owner is a setting of the site: [accounts, permissions and SELF](../permissions.md).

## Take the records to a spreadsheet

In **Form data**, choose the form and **CSV**. The file holds the records shown: all of them, or those of the chosen status and those the search finds.

![Form data: the records of the course form, and the CSV button beside the choice of status.](../images/ng/records-export.png)

| Property | Value |
|---|---|
| Columns | `ID`, `Status`, `Notes`, `User`, one column per field that any record has (a mandatory field is marked `*`), `Sent`, `IP` |
| Format | UTF-8 with a byte order mark, semicolons between the cells, one line per record; a spreadsheet program opens it directly |
| A cell with a semicolon, quotation marks or a line break | Stays one cell |
| A cell that begins with `=`, `+`, `-` or `@` and is not a number | Gets an apostrophe in front, so that a spreadsheet shows it as text and does not calculate it |
| Who gets the file | Accounts that may open **Form data** |

## If the result differs

| What you see | Likely cause | What to do |
|---|---|---|
| Nothing where the records should be | No record has the status you ask for, or `form` is not the page name of the form. | Leave `status` out to see all records; check the name. |
| The command shows as text | A part has a name the command does not know; `table` or `list` is combined with `before`, `after` or `between`, or with each other; `link` stands without `table` or `list`. | Use the names of the table above; choose `table`, `list` or your own HTML. |
| The list is not in the order asked for | The field in `sort` is written differently from the form: a mandatory field needs its `*`. | Write `~course*` for a field entered as `Course*`. |
| The own list shows records of other people | The reader is not signed in and sees what was sent without signing in. | Put the list and the form on pages that ask for a login. |
| A notice that the e-mail could not be sent | The site has no working mail transport. The record is saved all the same. | Set up mail for the site. |

## Reference

| Subject | Value |
|---|---|
| Verified by | `python3 tests/ng-tutorial-render-form-data.py NG_URL`: the steps 1 to 4 in a browser, with the form written as field lines and written in HTML, 25 checks. `python3 tests/ng-handbook-forms-records.py NG_URL`: the directory with list, link and detail page, order and choice by an answer, own records signed in and not signed in, the CSV file read back cell by cell, 27 checks. Both on the standard site in the NG notation. Order by text and by number, a limit, and a command the database refuses: `tests/ng-backend-browser.py` |
| Not verified | Sending of the e-mail to the visitor (the test installation has no mail transport); own records with two user accounts, and with owners counted by domain; the CSV file opened in a spreadsheet program |
