# Pictures for the worked handbook lessons

[Handbook](../../README.md) · [Writing a practical lesson](../../documentation-guide.md)

## Summary

These PNGs show the actual interface and results of the handbook's practice exercises. Page objects, answers and mail addresses are invented. Numbered circles and outlines are temporary teaching annotations placed around real controls during capture. The pictures contain no browser chrome or login credentials.

**For** readers opening a picture at full size and authors updating a lesson. **Version** u5CMS 12.10.20. **Scope** a disposable practice installation.

| Picture | What to find | Lesson |
| --- | --- | --- |
| [14 — DAT recipes](14-dat-recipes.png) | Table, latest reference, separators and non-answer label | [Recipes](../../dat/recipes.md) |
| [15 — PHP field report](15-gfdf-report.png) | A missing field versus a present, empty answer | [`gfdf`](../../forms/gfdf.md) |
| [16 — Staff review](16-review-note-and-status.png) | Status and Notes on the same row | [Review a record](../../dat/recipes.md#3-combine-a-staff-note-with-a-status) |
| [17 — Reviewed result](17-reviewed-dat-result.png) | Sample A in the reviewed list | [Review a record](../../dat/recipes.md#3-combine-a-staff-note-with-a-status) |
| [18 — Date picker](18-calendar-date-picker.png) | Date field and day 18 in February 2027 | [Calendar](../../calendar.md) |
| [19 — Saved dates](19-calendar-saved-dates.png) | Two dates in their documented entry order | [Calendar](../../calendar.md) |
| [20 — Mailing selection](20-mail-recipient-selection.png) | Exactly two completed respondents | [Select recipients](../../serial-mail.md#1-select-the-recipients) |
| [21 — Alex preview](21-mail-preview-alex.png) | Alex's address, name and online sentence | [Compare previews](../../serial-mail.md#compare-the-two-real-previews) |
| [22 — Jo preview](22-mail-preview-jo.png) | Jo's address, name and in-person sentence | [Compare previews](../../serial-mail.md#compare-the-two-real-previews) |
| [23 — Mail workspace](23-mail-three-panes.png) | Preview, editable template and job actions | [Compose the job](../../serial-mail.md#2-compose-the-job) |
| [24 — Spreadsheet import](24-spreadsheet-import.png) | Target, headings, pasted cells and import button | [Spreadsheet example](../../serial-mail.md#copy-a-concrete-spreadsheet-example) |
| [25 — Dry run](25-mail-test-nothing-sent.png) | Intended recipients and TESTED, NOTHING SENT | [Preview, test and send](../../serial-mail.md#3-preview-test-and-send) |

## Recreate the pictures

First configure the disposable database and browser dependencies described in the [documentation laboratory](../../labs/README.md#repeat-the-independent-exercises). Then run:

```sh
U5_DOCUMENTATION_ILLUSTRATIONS=/tmp/u5-handbook-pictures \
  python3 tests/documentation-walkthrough.py
```

In illustration mode, the two questionnaire objects are created, protected and saved through the real backend rather than inserted by the fixture. The other examples run their normal submission, data-view, chart, export and mail checks. Capture happens at the corresponding workflow state. Default test runs do not write these images.

Review every picture before replacing the checked-in PNGs. Keep the source code as selectable text in the chapter, preserve a readable crop, and update the caption whenever the depicted state changes. The capture helper is [documentation-illustrations.cjs](../../../tests/documentation-illustrations.cjs).
