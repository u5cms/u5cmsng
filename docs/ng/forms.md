# Forms

[Handbook](../README.md) · [Write in the NG notation](syntax.md) · [Show the records of a form on a page](form-records.md) · [Let users edit what they sent](edit-own-data.md)

## Summary

A form is a block `:::form` with a block `:::fields` in it: one line per field. This page lists every kind of field, what a visitor must do to have the form accepted, and where the answers go.

**For** editors. **Version** NG 1.0.0-alpha.8. **You need** a backend account and a site in the NG notation. A page has one form at most; the page name of the form is the name under which its records are kept.

![A form with a text field, a number, a date, choices, two boxes, a counted text, two files and a question for people.](../images/ng/form-all-fields.png)

## Write a form

```
# Workshop
:::form
:::fieldset Your booking
:::fields
thanks = thanks
Name*: text
Seats*: number 1..4
Day*: date 2027-03-01..2027-03-31
Meal*: radio meat | fish | vegetarian
I accept the rules*: checkbox
Newsletter: checkbox
Why do you want to come?*: textarea 40..200 as motivation
Portrait*: upload
Poster: upload
How much is hundred minus one (enter digits)?: captcha
book: submit
:::
:::
:::
```

`:::fieldset Legend` groups fields under a heading and can be left out.

## The kinds of field

| Line | Field | Stored as |
|---|---|---|
| `Name: text` | One line of text. | the text |
| `E-mail: email` | An address; the browser checks its form. | the address |
| `Seats: number 1..4` | A number; the range is optional (`1..`, `..4`). | the number |
| `Day: date 2027-03-01..2027-03-31` | A date with the browser's own calendar; the range is optional. | the date as year-month-day |
| `Message: textarea` | Several lines of text. | the text |
| `Message: textarea ..200` | Text of 200 characters at most; the field takes no more. | the text |
| `Message: textarea 40..200` | Counted text: a counter beside the field, and the form is only accepted while the length is in the range. Runs of spaces and line ends count as one character. | the text, and `ok` under the name with `length` added |
| `Town: select Bern \| Biel` | A list to choose one from. | the chosen word |
| `Slot: select Morning => am \| Afternoon => pm` | A list or a group of radio buttons whose choices store a value of their own: the visitor reads the words, the record holds `am`. Write the same values in every language of the form, and answers given in different languages count as one choice. A value is made of letters, digits, `_` and `-`. | the value after `=>` |
| `Useful: scale No \| Partly \| Yes \| (I do not know)` | A list of steps, from the least to the most; a choice in parentheses at the end is no step. [A questionnaire](questionnaires.md) | `+1`, `+2`, `+3`; `+9` for the choice in parentheses |
| `Meal: radio meat \| fish` | Choices of which one is taken. | the chosen word |
| `Newsletter: checkbox` | A box to tick. | `yes`, or nothing |
| `Portrait: upload` | A file. It cannot be fetched by its address alone; a page shows it through a record command. | the address of the file |
| `Poster: upload public` | A file anyone may fetch. Needs `$allowuserPuploads='yes'` in `config.php`. | the address of the file |
| `Question: captcha` | A question for people: the form is accepted when the answer is 99. `captcha 98` expects 98, and so on from 97 to 122. | the answer |
| `Apples: stock 82` | A number of pieces of which 82 can be ordered in all: [articles with a limited stock](#articles-with-a-limited-stock). | the number |
| `send: submit` | The button; the label is its text. | |
| `save: submit ctrl+s` | The button, and the form is also sent by Ctrl+S (Cmd+S on a Mac) wherever on the page the cursor is; it goes through the same checks. For forms people fill in at length. | |
| `name = value` | A value that is sent without being shown. | the value |

## Names and mandatory fields

| Write | Effect |
|---|---|
| `*` after the label | The form is not accepted while the field is empty, the box is not ticked or the file is missing. |
| `remember` at the end of the line, before `as` | The browser keeps the answer and fills it in the next time: [answers the browser remembers](#answers-the-browser-remembers). |
| `as name` at the end of the line | The answer is stored under this name. Without it the name is the label in small letters without spaces and signs. |
| Files | They are stored as `userupload1`, `userupload2` and so on, in the order of the fields. |

In a record command a mandatory field is written with `*`: `fields="name*,userupload1*,motivation*"`.

## Values with a meaning

| Line | Meaning |
|---|---|
| `thanks = page` | The page shown after the form was accepted. |
| `E-mail*: email as youremail` | The address of the visitor; the confirmation goes to it. |
| `ouremail = office@example.org` | The address of the organiser: the sender of the message to the visitor, and the receiver of a copy. |
| `mail: visitor` | Who gets a message when the form is sent: [messages a sent form causes](#messages-a-sent-form-causes). |
| `chart: public` | Pages may show how often each choice of this form was given: [show visitors the result](questionnaires.md#show-visitors-the-result). |
| `firstsaverwins =` | In a form that changes a record: the first of two people who save at once keeps the change. |

## Articles with a limited stock

```
# Fruit
:::form
:::fields
thanks = thanks
Name*: text
Apples: stock 5
Pears: stock 6 each 2
order: submit
:::
:::
```

Beside each article the form shows how many pieces are left (`R=5`). An order for more than is left is not accepted and its field is marked; the site checks this again when the order arrives.

| Line | Limit |
|---|---|
| `Apples: stock 5` | 5 pieces in all orders together. |
| `Pears: stock 6 each 2` | 6 in all, and 2 for one user over all of that user's orders. The form shows `U=` for what is left to the user. |
| `Pears: stock 6 each 2 all 4` | In addition, a user gets 4 pieces at most of all articles of the form together. |

| Rule | Reason |
|---|---|
| Orders with status 1 to 4 count; set an order to status 5 and its pieces are free again. | A cancelled order is kept as a record. |
| Limits for one user belong on a page that asks for a login. | All visitors without a login count as one user. |
| The field takes digits only and cannot be mandatory. | |
| Change a limit in the line; the orders stay. | The limit is part of the name the answer is stored under: after a change, earlier orders of the article still count, in their own column. |

## Answers the browser remembers

```
Name*: text remember
Town: select Bern | Biel | Thun remember
```

When the visitor leaves such a field, the browser stores the answer in a cookie named like the field. An empty field of that name, in this form or in another form of the site, is filled in from it the next time. `remember` goes with `text`, `email`, `number`, `date`, `select` and `textarea` without a count.

| Consider | |
|---|---|
| The answer stays in that browser until the end of 2037 or until the visitor deletes the cookies. | Use it for what a visitor types often, not for what others at the same computer should not see. |
| The cookie is the one forms written by hand in HTML set for this purpose. | Both kinds of form on a site fill each other's fields. |
| A site that asks visitors for consent to cookies must name these. | |

## Messages a sent form causes

A sent form can cause three messages. One line says who gets one; without the line all three are sent.

| Message | To | Sent when |
|---|---|---|
| A notice that the form has a new record, with the address of the form data | The owner of the site (`$mymail` in `config.php`) | always |
| The answers | The visitor: the address in the field stored as `youremail` | the form has `ouremail` and the visitor gave an address |
| The same answers | The organiser: the address in `ouremail` | the form has `ouremail` and the visitor gave an address |

| Line | Messages |
|---|---|
| `mail: visitor` | Only the one to the visitor. |
| `mail: visitor, organiser` | Those two, no notice to the owner. Any of `owner`, `visitor`, `organiser`, separated by commas. |
| `mail: none` | None. The record is stored all the same. |

```
:::form
:::fields
thanks = thanks
ouremail = office@example.org
mail: visitor
Name*: text
E-mail*: email as youremail
send: submit
:::
:::
```

The line stands for the switches `in2my = off` (owner), `em2cu = off` (visitor) and `em2me = off` (organiser), which can also be written themselves.

## What the site accepts

The browser checks a form before it is sent; the site checks it again when it arrives, whoever sent it and however.

| Sent | Result |
|---|---|
| A form with an empty mandatory field | Not stored. In the browser the field is marked. |
| A field the form on the page does not have | Not stored: the site compares the names that arrive with the form as it is saved. Change the form on its page, not in the browser. |
| Text in any script, signs and emoji | Stored and shown as sent. |

The records are in the backend under **Form data**, where they can be read, given a status and a note, and taken away as a CSV file. A page shows them with a record command. [Show the records of a form on a page](form-records.md)

The languages of a page each have their own text of the form. Labels may differ between them; the names under which the answers are stored must be the same, so give translated fields their name with `as`.

## If the result differs

| What you see | Likely cause | What to do |
|---|---|---|
| The lines show as text | One line is not a field: a kind that does not exist, an option the kind does not have, brackets in a label, or two fields with the same name. | Compare with the table; give one of two equal labels its own name with `as`. |
| "ERROR: Pupload not available" in place of a field | Public uploads are switched off. | Set `$allowuserPuploads='yes'` in `config.php`, or use `upload`. |
| A file type is refused | It is not among the allowed endings. | The list is in `configallowedfileextensions.php`. |
| The form is not accepted and nothing is marked | A counted text is too short or too long, or the answer to the question is not the expected number. | Read the counter; check the question. |
| "ERROR: Data cannot be saved" after sending | A field arrived that the saved form does not have, for example because the form was changed in one language only. | Give the fields the same names in every language. |

## Reference

| Subject | Value |
|---|---|
| Stored as | The HTML of the fields inside the form: a label tied to each field, names with `_mandatory` for mandatory fields, the upload script, a small script for a counted text and for a mandatory box |
| Verified by | `python3 tests/ng-tutorial-form-fields.py NG_URL`: the form above in a browser; refused with a text too short, a wrong answer, no file, no tick, a number out of range; accepted when right; the stored record read back. 16 checks. `python3 tests/ng-handbook-forms-records.py NG_URL`: an empty mandatory field and an unknown field sent straight to the site, text in several scripts stored and read back. 27 checks. `python3 tests/ng-tutorial-email-notification.py NG_URL MAIL_DIR`: seven forms with no switch, each switch, all switches and the line `mail:`, the messages captured and counted by receiver. 12 checks. `python3 tests/ng-tutorial-stock-remember.py NG_URL`: stock shown, used up, refused in the browser and by the site, freed by status 5, the limit for one user with two users; answers remembered in the same and in another form, not in another browser. 22 checks. `python3 tests/ng-tutorial-form-ctrl-s.py NG_URL`: Ctrl+S with an empty mandatory field, with a complete form, away from the fields. 8 checks |
| Not verified | `email`, `select` and `upload public` in this test (the first two are used in `tests/ng-tutorial-render-form-data.py`; the HTML of the third is checked by `tests/ng-syntax-roundtrip.php`); a date outside its range; `textarea ..200`; `captcha` with another number than 99; a counted text in a form that is opened again to change a record; a form with different labels in two languages; `all` in a stock line; a stock limit changed while orders exist; protection of a public form by a challenge service (`$requireturnstileonfrontendformsave` in `config.php`), which needs keys of that service |
