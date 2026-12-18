# Let users edit what they sent

[Handbook](../README.md) · [Show the records of a form on a page](form-records.md) · [Write in the NG notation](syntax.md)

## Summary

A signed-in user can come back to a form and change the answer, or keep a list of entries to add, change and delete. For the first, end the form with `:editable[]`. For the second, show the entries with `{{dat … table="…" actions="edit,delete"}}`. Both need pages in the intranet, whose names start with `!`.

**For** editors who know a little HTML. **Version** NG 1.0.0-alpha.5. **You need** a backend account, a site in the NG notation and users who can sign in to the intranet.

![The list page in the editor: a button to add, one line with the record command, and the table with links to change and remove in the preview.](../images/ng/records-actions.png)

## A form its user can open again

Create a page whose name starts with `!`, for example `!profile`. A new intranet page gets the logins of the intranet. Write the form and put `:editable[]` after the group of fields:

```
# Your profile
:::form
:::fieldset Your data
:auth[You are signed in as]
:::fields
thanks = thanks
in2my = off
em2cu = off
em2me = off
Town*: text
Instrument: select piano | bass | drums
save: submit
:::
:::
:editable[]
:::
```

| The user | Sees |
|---|---|
| opens the page for the first time | the empty form, and under **You are signed in as** the own name |
| sends it and opens it again | the form filled in with what was sent |
| sends it again | the new answer from then on |

Each user sees only the own answer. In **Form data** the current answer has the status *new* and each earlier one is kept with the status *earlier version*.

### One answer for all users of the page

`:editable-shared[]` in place of `:editable[]` makes one answer that all users of the page share: a list everyone adds to, a text a group writes together.

| Who | Does | Result |
|---|---|---|
| The first user | opens the form and sends "Milk, bread" | |
| The second user | opens the form | It holds "Milk, bread". |
| The second user | sends "Milk, bread, eggs" | The first user finds that text. Form data keeps the earlier text as *earlier version*, each record with its author. |
| Both | open the form; the first saves, then the second sends the older copy | With the line `firstsaverwins =` the first change stays; the second is not stored over it, and the second user stays on the form. |
| A visitor without a login | opens the page | Gets the sign-in page: neither form nor answer. |

Which saves are checked against a newer version is a setting of the site, `$checksaveversionconflictinfrontendforms` in `config.php`: `all`, `foreign` (only another author's) or `none`.

The three lines `in2my = off`, `em2cu = off` and `em2me = off` switch off the messages a sent form causes.

## A list with entries to add, change and delete

You need two intranet pages: the form for one entry, and the list.

**The form**, for example `!jokesform`. `thanks` names the list, so that a user returns to it after saving. The two comment lines say who may change and delete entries: the users who may open the form.

```
# A joke
:::form
:::fieldset Your joke
:::fields
thanks = !jokeslist
firstsaverwins =
Name*: text
Joke*: textarea
save: submit
:::
:::html
<a href="index.php?c=!jokeslist">cancel</a>
<!-- TOEDITITEMS_LOGINS_SAME_AS_[!jokesform] -->
<!-- TODELETEITEMS_LOGINS_SAME_AS_[!jokesform] -->
:::
:::
:::
```

**The list**, for example `!jokeslist`:

```
# Jokes
[[!jokesform|add|button]]
{{dat fields="name*,joke*" form="!jokesform" id="ALL" status="1" sort="id desc" table="Name,Joke" actions="edit,delete"}}
```

| Part | Effect |
|---|---|
| `[[!jokesform\|add\|button]]` | A button that opens the empty form. |
| `table="Name,Joke"` | The entries as a table with these column titles. |
| `actions="edit,delete"` | A last column with a link that opens the entry in the form and a link that deletes it after a confirmation. Other words for the links: `actions="edit=change,delete=remove"`. |
| `sort="id desc"` | The newest entry first. |
| `firstsaverwins` in the form | When two users change the same entry at once, the one who saves first keeps the change. Leave the field out to let the last one win. |

To shape the list yourself, leave `table` and `actions` out and write the links into `after`: `e?n=!jokesform&id=$id` opens an entry, `d?n=!jokesform&id=$id` deletes it.

## If the result differs

| What you see | Likely cause | What to do |
|---|---|---|
| The form is empty when opened again | `:editable[]` is missing, or the answer no longer has the status *new*. | Add it; check the status in **Form data**. |
| The command shows as text | `actions` without `table`, an action other than `edit` and `delete`, or `table` together with `before`, `after` or `between`. | Use the forms of the table above. |
| A visitor sees the sign-in page | The page is in the intranet and the visitor is not signed in. | That is intended. |

## Reference

| Subject | Value |
|---|---|
| Verified by | `python3 tests/ng-tutorial-edit-own-data.py NG_URL`: both parts of this page in a browser, 14 checks, on the standard site in the NG notation, signed in with a backend account. `python3 tests/ng-handbook-shared-answer.py NG_URL MAIL_DIR`: two signed-in users on the conference starting site; the shared answer read and changed by both, its versions and authors, two saves at once, and one answer per user that the other does not see. 10 checks (builds of `main` after 1.0.0-alpha.5) |
| Not verified | Users who may only change their own entries in a list (the `SELF_` forms and the `u5onlymine` links); the settings `foreign` and `none` for saves at once; an answer chosen by a key in the address; saving without leaving the form |
