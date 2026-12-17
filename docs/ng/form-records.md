# Show the records of a form on a page

[Handbook](../README.md) · [Write in the NG notation](syntax.md) · [The NG backend](backend.md)

## Summary

Visitors fill in a form; another page shows what they sent, as a list or as a table. You need two pages and one line: `{{dat fields="name*,town" form="orders" table="Name,Town"}}`. This page builds a small survey and its result page step by step.

**For** editors who know a little HTML. **Version** builds of `main` after 1.0.0-alpha.1. **You need** a backend account and a site in the NG notation.

![The result page in the editor: one line with the record command, and the table in the live preview.](../images/ng/records-table.png)

## 1. Build the form

Create a page, for example `survey`, and write the form. The fields are HTML; a name that ends in `_mandatory` must be filled in. `<script src="upload"></script>` is a field for a file.

```
# Jazz survey
:::form
:::fieldset Your answer
:::html
<input type="hidden" name="thanks" value="thanks" />
<label>Name* <input type="text" name="name_mandatory" /></label>
<label>E-mail* <input type="text" name="youremail_mandatory" /></label>
<label>Do you like jazz?*
<select name="LikeJazz_mandatory"><option value="">please select</option><option>+1</option><option>+2</option><option>+3</option><option>+4</option><option>+5</option></select></label>
<label>Your photo <script src="upload"></script></label>
<input type="submit" value="send" />
:::
:::
:::
```

The preview shows the form; it cannot be sent from there. `thanks` names the page a visitor sees after sending.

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
| Verified by | `python3 tests/ng-tutorial-render-form-data.py NG_URL`: the steps of this page in a browser, 20 checks, on the standard site in the NG notation |
| Not verified | Sending of the e-mail to the visitor (the test installation has no mail transport) |
