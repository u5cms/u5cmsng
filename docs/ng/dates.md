# Dates: collect them with a form, list what is to come

[Handbook](../README.md) · [Forms](forms.md) · [Show what was sent](form-records.md)

## Summary

A date is asked for with one line of a form, which gives the visitor the calendar of the browser. It is stored as year-month-day, and that makes dates sortable and comparable: a page can list what is still to come in the order of the dates, show the next date alone, or keep what is past apart. The word `today` in a condition stands for the day the page is read.

**For** editors. **Version** builds of `main` after NG 1.0.0-alpha.8. **You need** a backend account and a site in the NG notation.

![A page with four lists of the same three dates: to come, next, in the next thirty days, past](../images/ng/dates-list.png)

## The form

A page `evententry`:

```
# Add a workshop date
:::form
:::fields
thanks = eventsaved
mail: none
Workshop*: text as eventtitle
Date*: date as eventdate
Venue*: text
Save: submit
:::
:::
```

| Line | Result |
|---|---|
| `Date*: date as eventdate` | A field with the browser's calendar; the answer is stored as `2027-02-18`, under the name `eventdate`. |
| `Date*: date 2027-01-01..2027-12-31 as eventdate` | The same, and the calendar offers only days in the range. |

Where not everybody may add dates, make it a page that asks for a login. Give it a page `eventsaved` to lead to.

## The lists

On a page `events`:

```
## To come
{{dat fields="eventdate*,eventtitle*,venue*" form="evententry" id="ALL" status="1" where="~eventdate*>=today" sort="~eventdate* ASC" table="Date,Workshop,Venue"}}

## Next
{{dat fields="eventdate*,eventtitle*,venue*" form="evententry" id="ALL" status="1" where="~eventdate*>=today" sort="~eventdate* ASC LIMIT 1" between=", "}}

## Past
{{dat fields="eventdate*,eventtitle*,venue*" form="evententry" id="ALL" status="1" where="~eventdate*<today" sort="~eventdate* DESC" table="Date,Workshop,Venue"}}
```

`status="1"` lists what was sent as it comes in. To publish a date only after somebody has looked at it, list `status="4"` and release the records in **Form data** ([Show what was sent](form-records.md)).

## Show a date as people read it

A list shows what is stored, `2027-02-18`. With `dates="…"` it shows the date in the language of the page:

| Write | German | English | French |
|---|---|---|---|
| `dates="numeric"` | 18.02.2027 | 18/02/2027 | 18.02.2027 |
| `dates="long"` | 18. Februar 2027 | 18 February 2027 | 18 février 2027 |
| `dates="full"` | Donnerstag, 18. Februar 2027 | Thursday 18 February 2027 | jeudi, 18 février 2027 |
| `dates="EEE d MMM"` | Do., 18 Feb. | Thu 18 Feb | jeu. 18 févr. |

```
{{dat fields="eventdate*,eventtitle*,venue*" form="evententry" id="ALL" status="1" where="~eventdate*>=today" sort="~eventdate* ASC" dates="long" table="Date,Workshop,Venue"}}
```

Only answers written year-month-day change; every other answer is shown as it is. Sorting and conditions still use the stored form. A pattern is made of the letters of the Unicode date patterns (`d`, `M`, `y`, `E`). English is written the British way, German, French and Italian the Swiss way. Without the PHP extension `intl`, `numeric`, `long` and `full` all show the numeric form.

## Conditions on an answer

| Write | Lists the records whose answer |
|---|---|
| `where="~eventdate*>=today"` | is today or later |
| `where="~eventdate*<today"` | is before today |
| `where="~eventdate*>=today && ~eventdate*<=today+30"` | falls into the next thirty days |
| `where="~eventdate*>=today-7"` | is at most a week old, or to come |
| `where="~eventdate*>=2027-07-01"` | is on or after that day |
| `where="~seats>=10"` | is ten or more: numbers compare as numbers |
| `where="~venue*!=Library"` | is not that text |
| `where="~venue*=Library"`, `where="~venue*~=libr"` | is that text; contains that text |

`>`, `>=`, `<`, `<=` compare numbers as numbers and everything else as it is written, which puts dates written year-month-day in their order. A record without an answer to the field is left out by these four. Several conditions are joined with `&&`.

## If the result differs

| What you see | Look at |
|---|---|
| A date is listed among the past ones a day early or late | `today` is the day of the server. |
| Dates in an order that is not theirs | The answers are not year-month-day: they come from a text field, not a date field. |
| Nothing listed | The status in the command and the status of the records; the name of the form; the star for a required field (`eventdate*`). |

## Verified

`python3 tests/ng-handbook-dates.py NG_URL`, 15 checks, in Chromium: the page with the lists read back as typed; the date field with the browser's calendar; three dates sent, not in their order, one past, one in five days, one in forty, stored as year-month-day; what is to come in the order of the dates; the next one alone; the next thirty days; the past with `<`; `!=` and `>` together; `dates="long"`, `"numeric"`, `"full"` and a pattern in the first language of the site, `long` in a second language, and the lists without it unchanged.

**Not verified:** a site in another time zone than its server; a server without `intl`. Pages that use the calendar scripts in `calendar/` from earlier versions keep their scripts; they have not been run on NG.
