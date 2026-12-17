# Show the records of a form on a page

[Handbook](../README.md) · [Write in the NG notation](syntax.md) · [The NG backend](backend.md)

## Summary

Visitors fill in a form; another page shows what they sent, as a list or as a table. You need two pages and one line: `{{dat fields="name*,town" form="orders" table="Name,Town"}}`. This page builds a small survey and its result page step by step.

**For** editors who know a little HTML. **Version** builds of `main` after 1.0.0-alpha.1. **You need** a backend account and a site in the NG notation.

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
| `Label: type` | A field with this label. The types are `text`, `email`, `number`, `date`, `textarea`, `select a \| b`, `radio a \| b`, `checkbox`, `upload`, `captcha` and `submit`. |
| `*` after the label | The field must be filled in. |
| `as name` at the end | The name under which the answer is stored. Without it the name is the label in small letters without spaces and signs: `Name` is stored as `name`. |
| `name = value` | A value sent with the form without being shown. `thanks` names the page a visitor sees after sending. |
| `captcha` | A question only a person answers; the form accepts the answer 99, so ask for that number in the label. |

The field for the visitor's address should be stored as `youremail`: the confirmation goes to it. The preview shows the form; it cannot be sent from there.

A form can also be written in HTML, in a `:::html` block inside `:::form`, and both can be mixed. In HTML a name that ends in `_mandatory` must be filled in, and `<script src="upload"></script>` is a field for a file. In a record command, write `name*` for a mandatory field either way.

## 2. Collect answers

Give visitors the address of the page (`index.php?c=survey`). Each answer becomes a record. A form with an empty mandatory field is not accepted.

## 3. Look at the records

Choose **Form data**, then the form. Each record has a **Status**: a new one has 1. Set the status of a record you want to release to 4; the change is saved at once.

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

`table` writes the HTML of a table around the records for you. To shape the output yourself, leave it out and give the HTML with `before`, `after` and `between`:

```
`<table class="JazzTable"><tr><th>Name</th><th>E-mail</th><th>Jazz</th></tr>`{=html}
{{dat fields="name*,youremail*,LikeJazz*" form="survey" status="1" before="<tr><td>" after="</td></tr>" between="</td><td>"}}
`</table>`{=html}
```

[All parts of a record command](syntax-design.md#the-parts-of-a-record-command)

## If the result differs

| What you see | Likely cause | What to do |
|---|---|---|
| Nothing where the records should be | No record has the status you ask for, or `form` is not the page name of the form. | Leave `status` out to see all records; check the name. |
| The command shows as text | A part has a name the command does not know, or `table` is combined with `before`, `after` or `between`. | Use the names of the table above; choose `table` or your own HTML. |
| A notice that the e-mail could not be sent | The site has no working mail transport. The record is saved all the same. | Set up mail for the site. |

## Reference

| Subject | Value |
|---|---|
| Verified by | `python3 tests/ng-tutorial-render-form-data.py NG_URL`: the steps of this page in a browser, with the form written as field lines and written in HTML, 24 checks, on the standard site in the NG notation |
| Not verified | Sending of the e-mail to the visitor (the test installation has no mail transport); the field types `number`, `date`, `radio`, `checkbox` and `captcha` in a browser (their HTML is checked by `tests/ng-syntax-roundtrip.php`) |
