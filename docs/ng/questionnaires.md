# A questionnaire and what its answers say

[Handbook](../README.md) · [Forms](forms.md) · [The NG backend: form data](backend.md#form-data)

## Summary

A questionnaire is a form with questions that have fixed answers. A line with the kind `scale` asks for agreement in steps; **Summary** in Form data then shows how often each step was chosen and the mean, median and deviation of the answers. This page builds a small evaluation, enters four answers whose result is known, and reads the summary against it.

**For** editors and whoever analyses the answers. **Version** NG 1.0.0-alpha.8. **You need** a backend account that may open **Form data**, and a site in the NG notation.

![The summary of the evaluation: the five steps of the scale with their counts and shares, "I do not know" set apart, and the figures of the three answers on the scale.](../images/ng/questionnaire-summary.png)

## 1. Write the questionnaire

```
# Workshop evaluation
Please evaluate the workshop you have just attended.
:::form
:::fieldset Your answers
:::fields
thanks = thanks
mail: none
Practice reference*: text as reference
The workshop was useful*: scale Strongly disagree | Disagree | Neither agree nor disagree | Agree | Strongly agree | (I do not know) as useful
Workshop session*: select Morning | Afternoon as session
What should we improve?: textarea as comments
Save evaluation: submit
:::
:::
:::
```

| Line | Meaning |
|---|---|
| `scale A \| B \| C` | A list to choose one step from. The steps are stored as `+1`, `+2`, `+3` in the order written, so their mean can be worked out. |
| `(I do not know)` at the end | A choice that is no step of the scale, in parentheses. It is stored as `+9` and counts among the answers, not in the figures. |
| `select Morning \| Afternoon` | A choice of words: counted, without figures. |
| `as useful` | A short name for the answer; the summary and the CSV file show it. |

Write the steps from the least to the most: the first is 1. A scale needs at least two steps.

## 2. Enter four answers

| Practice reference | The workshop was useful | Workshop session | What should we improve? |
|---|---|---|---|
| compass | Strongly disagree | Morning | More time for questions |
| lantern | Neither agree nor disagree | Morning | |
| atlas | Strongly agree | Afternoon | |
| harbour | I do not know | Afternoon | I had to leave early |

## 3. Read the summary

Choose **Form data**, the form, and **Summary**.

| Card | Shows | Worked out by hand |
|---|---|---|
| useful | "4 of 4 answered"; each step with its count and share: 1 · 25 % for the first, third and fifth step and for "I do not know", 0 · 0 % for the others | Four answers, one each |
| useful, figures | "3 on the scale · 1 to 5 · mean 3 · median 3 · deviation 2" | The answers 1, 3 and 5: mean (1 + 3 + 5) / 3; deviation of a sample, √((4 + 0 + 4) / 2) |
| session | Morning 2 · 50 %, Afternoon 2 · 50 %; no figures | |
| comments | "2 of 4 answered" and, as they are few, the two texts | |

| Rule | |
|---|---|
| A share is of the records that answered the question, "I do not know" included. | |
| The figures are of the answers on the scale only. | The card says how many those are when some are not. |
| The deviation is that of a sample; with one answer it is shown as 0 and says nothing. | |
| Mean and deviation of steps of agreement are figures about the numbers 1 to 5. | Whether they say something about opinions is for the reader of the survey to judge; the counts are always there. |

In builds of `main` after NG 1.0.0-alpha.8, the card shows the question under the name of the field. The steps of the scale are coloured from red (the first step) over grey (the middle) to blue (the last); "I do not know" stays grey and in italics. The colours repeat what the order says: every bar has its count and share. **SVG** saves the chart of a card as a picture for a report, and the summary begins with the days on which the answers came in. [Form data](backend.md#form-data)

## 4. Look at a part of the answers

The summary describes the records shown. Type `compass` into the search: one answer, 100 %. Choose the status "new": the summary leaves out records with another status. **CSV** gives the same records as a file, with the values `+1` to `+5` and `+9`, to check in a spreadsheet. [Form data](backend.md#form-data)

## Show visitors the result

A page can show how often each choice of a form was given. It takes two lines: the form says that its chart may be shown, and a page says where.

In the form, among its fields:

```
chart: public
```

On any page, on a line of its own:

```
{{chart form="evaluation"}}
```

![A page with the chart of a form: per question a table with the choices, the count and share of each, and a bar.](../images/ng/chart-page.png)

For every list, every scale and every group of radio buttons of the form, the page shows the question, how many answered it (`n = 5`), and each choice in the order and the words of the form with its count, its share and a bar. A choice that nobody made stands there with 0. What visitors typed as text is never shown.

The chart is a table for each question, with each choice as the heading of its row. It needs no script and no frame. On a narrow screen the bars go and the numbers stay:

![The same chart on a phone: the choices, counts and shares, without bars.](../images/ng/chart-page-narrow.png)

| To | Write |
|---|---|
| Show some questions only, in the order named | `{{chart form="evaluation" fields="session,useful"}}`, with the names the fields got after `as` |
| Count the records of one status only, such as those reviewed and set to **4) done** | `{{chart form="evaluation" status="4"}}` |
| Wait until there are enough answers | `{{chart form="evaluation" from="10"}}`: below ten answers visitors get nothing |

Without `status`, the chart counts the records with a status below 5. The options can be combined.

**The form decides, not the page.** Without `chart: public` in the form, a chart command that names it shows visitors nothing. An editor of one page cannot publish the answers of somebody else's form by naming it. A form written in HTML says the same with the word `ALLOW_CHART_PUBLICATION` in a comment.

**When no chart appears.** Visitors get nothing where the command stands; the page around it stays. The preview in the backend says why:

| The preview says | Meaning |
|---|---|
| "the form does not allow it" | The form has no `chart: public`. |
| "there is no such form" | The name after `form=` is not a page. |
| "it appears with the first answer; there is none yet" | Nobody has answered. |
| "it appears from 3 answers on with status 4; there is none yet" | The chart waits for `from` and `status`. |

**Few answers can name people.** With three answers and a question about the department, a chart can show who answered what. Use `from` for a form that few people fill in, and read the page as a visitor before you link to it.

**More than one language.** The chart takes the questions and the choices from the form's text in the visitor's language, and counts by what a choice stores. A scale stores its step, so it counts across languages. A list or a group of radio buttons stores the words of the choice, unless the choice names a value. For a form in several languages, give each choice a value and write the same values in every language:

```
When?*: select Morning => am | Afternoon => pm as slot
```

```
Wann?*: select Vormittag => am | Nachmittag => pm as slot
```

Answers given on the English and on the German page are then one count, and each page words it in its language. A form written in HTML does the same with `<option value="am">Morning</option>`. Questions come in the order of the form, lists and radio buttons alike.

**In the site check** ([check the whole site](backend.md#check-the-whole-site)) a chart that shows visitors nothing is reported with its page, the language and the command as it is written:

| Level | Kind | What it means |
|---|---|---|
| error | **Chart without form** | A page is to show the answers of a form that does not exist or is in the wastebasket. |
| warning | **Chart not allowed** | A page is to show the answers of a form that does not say `chart: public`. |

**A renamed form** keeps its charts: the rename rewrites the name in every chart command.

**The look** is in the site's hands. The chart carries the class `u5chart`; its built-in rules are written so that any rule of the site's stylesheet wins over them, for example `.u5chart caption { font-weight: 300 }`. The bar takes the colour of the text.

The page `chart.php?n=NAME`, with the name of the form, comes unchanged from classic u5CMS. It lists the same counts in a frame of its own and opens to visitors under the same condition.

## A scale written in HTML

A form written in HTML is read the same way: the summary takes the choices of a `<select>` or of radio buttons from the form, in their order, with their words.

```
<select name="clear">
<option value="">Please choose</option>
<option value="1">Not at all</option>
<option value="2">Hardly</option>
<option value="3">Mostly</option>
<option value="4">Fully</option>
<option value="9">No opinion</option>
</select>
```

| Values | Read as |
|---|---|
| Whole numbers in equal steps: 1, 2, 3, 4 | A scale. |
| A value after the end of those steps: 9 | A choice that is not part of the scale. Put such choices last. |
| Words, or numbers in unequal steps from the start | Choices without figures. |

## If the result differs

| What you see | Likely cause | What to do |
|---|---|---|
| The steps show as values only | The form page was renamed or deleted, so the summary cannot read the choices. | Keep the form page; the records stay in any case. |
| "I do not know" is in the mean | It is not in parentheses, or it stands before the steps. | Write it last, in parentheses. |
| The lines show as text | A choice in parentheses stands between steps, or there is only one step. | Put the steps first. |
| The scale changed and old answers look wrong | Values keep their meaning: an old `+3` is the third step of the present form. | Give a changed question a new name with `as`. |

## Reference

| Subject | Value |
|---|---|
| Stored as | A list whose choices have the values `+1`, `+2` … and, for choices in parentheses, `+9` onward (two more than the last step if there are more than seven) |
| Verified by | `python3 tests/ng-handbook-questionnaire.py NG_URL`: the form above, the four answers, every count, share and figure of this page; one record selected; one status; the CSV file; the scale written in HTML as a list with the answers 1, 4, 4 and 9 (mean 3, median 4, deviation 1.73) and as radio buttons. 15 checks, on the standard site in the NG notation |
| The chart on a page | Verified by `python3 tests/ng-chart-page.py NG_URL`, 27 checks: a form written in HTML with a group of radio buttons and a list, in two languages, three answers; a form written with fields whose choices carry a value, answered twice in each of two languages through the form itself and counted as one; the form above with five answers; every count, share and bar of the two pictures; the free text nowhere on the page; `fields`, `status` and `from`; a form without `chart: public` and a form that does not exist, for the visitor and in the preview; the form renamed; a narrow screen; a rule of the site against the built-in look |
| The site check for charts | Verified by `php tests/ng-sitecheck-charts.php SITE_ROOT`, 10 checks: the two kinds in the classic and in the NG notation, a chart that is in order, a mark that is no chart command, errors listed before warnings and notes |
| The inherited page `chart.php` | Verified by `python3 tests/ng-records-chart.py NG_URL`: without `ALLOW_CHART_PUBLICATION` a visitor gets the sign-in; with it, in a form written in the NG notation, the counts and shares (3 of 4, 75 %) |
| Not verified | More than seven steps. For the chart on a page: a form with thousands of records (the chart counts them each time the page is drawn). For the inherited page: `CHART_LOGINS_SAME_AS_[page]`, which asks for the logins of another page, and `ANONYMIZE_field_VALUES`, which hides a field's values; both are read by the same inherited page and were not exercised |
