# u5CMS NG 1.0.0-alpha.4

[u5CMS NG](../ng.md) · [Update an installation](upgrade.md) · [Release notes of 1.0.0-alpha.3](release-1.0.0-alpha.3.md)

1.0.0-alpha.4 is copied over an earlier NG or over a classic installation in the same way; signing in runs the update. It has no new update step and no new table. No stored text and no setting changes; visitor pages are the same.

## New

- **Field lines.** `stock` with `each` and `all`; `remember`; `submit ctrl+s`. [Articles with a limited stock](forms.md#articles-with-a-limited-stock) · [Answers the browser remembers](forms.md#answers-the-browser-remembers) · [The kinds of field](forms.md#the-kinds-of-field)
- **Form data.** The answers of a second form beside the records of the first, matched by the e-mail address; uploaded pictures shown small. [A survey over several pages](multipage-surveys.md) · [Backend](backend.md#form-data)
- **Handbook.** [A survey over several pages](multipage-surveys.md) replaces the inherited page; [Let visitors order a login by e-mail](intranet-logins.md) is new.

## Corrected

| Where | Fault | Now |
|---|---|---|
| Stock control, order | An article left empty stopped the order with an error on PHP 8. | An empty article counts as none. |
| Stock control, display | It counted no orders when the address of the page had further parameters, and stopped with an error for a limit per user. | The name of the form is taken from the form; the display works with a limit per user. |
| Stock control, limit per user | It counted the orders of all users. | It counts the orders of the user. |
| Ordering a login | The address was read from the first field of the record. | The field `youremail`, wherever it stands. |
| Backend browser test | A preview of an object the test itself had deleted made a check fail now and then. | The check leaves that case out. |

## Workflows carried out in a browser

| Workflow | Test | Handbook |
|---|---|---|
| Stock in all and per user; answers remembered | `tests/ng-tutorial-stock-remember.py` | [Forms](forms.md#articles-with-a-limited-stock) |
| A survey of two pages with three people, read as one | `tests/ng-tutorial-multipage-survey.py` | [A survey over several pages](multipage-surveys.md) |
| A form sent by Ctrl+S | `tests/ng-tutorial-form-ctrl-s.py` | [Forms](forms.md#the-kinds-of-field) |
| A login ordered by e-mail, with captured e-mail | `tests/ng-tutorial-auto-intranet.py` | [Let visitors order a login](intranet-logins.md) |

## Validation

FIGURES

## Limits

The limits of 1.0.0-alpha.3 remain. Of the 34 tutorials listed in the [parity list](parity.md#tutorials-played-through), twenty are played through, solved differently or read. Not verified: `all` in a stock line, a stock form on the homepage, a survey of three pages, the waiting time between two orders of a login.
