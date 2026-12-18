# A survey over several pages

[Handbook](../README.md) · [Forms](forms.md) · [The NG backend: form data](backend.md#form-data)

## Summary

Each page of the survey is a form of its own whose `thanks` names the next page. Every page asks for the same e-mail address, which the browser fills in from the second page on. In the backend, **Form data** puts the answers of the pages side by side, matched by that address, and exports them as one file.

**For** editors. **Version** builds of `main` after NG 1.0.0-alpha.3. **You need** a backend account and a site in the NG notation.

![Form data of the first page with the answers of the second page added: one row per person, empty cells for the person who stopped.](../images/ng/survey-joined.png)

## 1. Write the pages

Create the last page first, so that every page a form leads to exists.

`workshopthanks`:

```
# Survey complete
Thank you.
```

`workshopformat`, the second page:

```
# 2 of 2. How will you attend?
:::form
:::fields
thanks = workshopthanks
mail: none
E-mail*: email remember as youremail
First name*: text
Attendance*: select Online | In person
Finish survey: submit
:::
:::
```

`workshopchoice`, the first page:

```
# 1 of 2. Choose a workshop
:::form
:::fields
thanks = workshopformat
mail: none
E-mail*: email remember as youremail
Workshop*: select Map reading | Bookbinding
Save and continue: submit
:::
:::
```

| Line | Purpose |
|---|---|
| `thanks = workshopformat` | The page shown after this one was sent: the next page of the survey. |
| `E-mail*: email remember as youremail` | The same line on every page. `remember` fills the address in from the second page on; `as youremail` gives the field the same name everywhere, by which the answers are matched. |
| `mail: none` | No message per page. Leave it out on the last page if the participant should get one. [Messages a sent form causes](forms.md#messages-a-sent-form-causes) |

A third page is one more form: give it the e-mail line, let the second page's `thanks` name it, and let its `thanks` name the end.

## 2. Collect answers

Give participants the address of the first page. Each page is stored when it is sent: who stops after the first page has a record there and none on the second.

## 3. Read the answers of all pages together

1. Choose **Form data**, then the form of the first page.
2. In the choice **One form**, choose the form of the second page.

Each record of the first page now also shows what the same person answered on the second page, in columns named after that form. Beside the number of records stands how many have a partner and by which field they are matched. **Search**, **Summary** and **CSV** work on the combined rows: the summary of a field of the second page tells how many of those who started answered it.

| Rule | |
|---|---|
| Records are matched by the e-mail address if both forms ask for it, otherwise by the first field both have. | Capitals and small letters count as the same. |
| Of several answers of one person to the second page the latest counts. | Records with status 5 or 6 are left out. |
| A record of the first page without a partner keeps empty cells. | That is someone who stopped. |
| A record of the second page without a start is not shown. | Open the second form to see it. |

The address is what the participant typed: it proves nothing about who it belongs to, and someone who changes it on the second page has two records that do not match.

## If the result differs

| What you see | Likely cause | What to do |
|---|---|---|
| The address is not filled in on the second page | The line lacks `remember`, the field has another name there, or the browser refuses cookies. | Use the same line on every page. |
| "The two forms have no field in common" | The e-mail field is stored under different names. | Write `as youremail` on every page. |
| Fewer partners than expected | The address was typed differently on the two pages. | Search for the name in the second form. |

## Reference

| Subject | Value |
|---|---|
| Verified by | `python3 tests/ng-tutorial-multipage-survey.py NG_URL`: three people start, two finish; the address filled in on the second page; the two forms side by side in the backend, the count of partners, the row of who finished and of who stopped, capitals in the address, the later of two answers, search, summary, the CSV file, two forms without a common field. 15 checks, on the standard site in the NG notation |
| Not verified | A survey of three pages; more than two forms side by side (one can be added at a time); the classic way with a shared page `youremail` and the helper scripts `saveyouremail.php` and `writeyouremail.php`, which remain in NG |
