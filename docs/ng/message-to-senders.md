# A message to the people who sent a form

[Handbook](../README.md) · [Backend](backend.md#form-data) · [Forms](forms.md) · [E-mail delivery](../email.md)

## Summary

In **Form data**, **Message** writes to the senders of a form: one e-mail for each record, with the answers of that record in it. You write the text once with placeholders, look at it record by record, test it, and send. Nothing leaves before **Send**, and **Send** is offered only after a test of the text as it stands.

**For** editors who may open **Form data** and may write to the people concerned. **Version** builds of `main` after NG 1.0.0-alpha.6. **You need** a form with an address in each record, and a site whose e-mail works ([E-mail delivery](../email.md)).

![Form data with Message open: the text with placeholders on the left, the first record's e-mail on the right](../images/ng/message-to-senders.png)

## Who gets it

The message goes to the records **Form data** shows: all with a status from 1 to 4, or the one status chosen, narrowed by the search field if something is typed there. Deleted records never get a message. People who are in a spreadsheet and not in a form are [imported](backend.md#import-records-from-a-spreadsheet) first; choose their status, **7) imported**, to write to them. The line above the text says how many records that is, which field holds the addresses, and what to look at before sending:

| The line says | Meaning |
|---|---|
| **Used more than once** | Two records have the same address. Each record gets its message, so this address gets two. Move the pointer over the note for the addresses. |
| **Records without an address** | They are tested like the others and get nothing. |
| **This site sends … per call of its mail queue** | The site sends step by step; see [A large dispatch](#a-large-dispatch). |

## Write the text

| Field | What to enter |
|---|---|
| **From** | `Workshop office <office@example.org>`: a name and an address the site may send from. |
| **To** | The placeholder of the address field. It is filled in when the form has a field whose name contains `mail`. |
| **Copies** | An address in **Cc** or **Bcc** gets a copy of every single message. |
| **Subject**, **Text** | Text with placeholders. |

A click on a placeholder under the text puts it where the cursor is, in the subject or in the text.

| Placeholder | Becomes |
|---|---|
| `[firstname*]` | The answer of the record. A mandatory field carries its star. |
| `[attendance*\|Online\|We will send your joining link.]` | The text, if the answer is `Online`; nothing otherwise. Put one such placeholder per answer side by side. |
| `[?ID]` | The number of the record. `[?sent]` is the time it was sent, `[?status]`, `[?notes]` and `[?authuser]` its status, its note and the signed-in user who sent it. |

```text
Dear [firstname*],
[attendance*|Online|We will send your joining link.][attendance*|In person|Please meet us at the library.]
Your reference is [?ID].
Thank you for registering with the workshop office.
```

The right half shows the e-mail of one record as it will go out: sender, recipient, subject and text. The arrows go from record to record. What is wrong with a record's e-mail is written in red: an address that is none, a subject of fewer than five characters, a text of fewer than thirty.

## Test, then send

1. **Test** saves the message and lets the site put every e-mail together without sending it. The result says how many are ready and lists the others with their fault.
2. **Send n messages** asks once more and sends. Records with a fault get nothing.
3. The message is then a record of what went out: who sent it, when, and to whom. It cannot be changed or sent again. **Use as a new message** starts a new draft with the same text.

A change of the text after the test, or another choice of records, needs a new test. Messages are kept in the list **Message** at the top, as drafts, tested or sent, and are the same the classic backend lists under **mail**: a message can be worked on from either.

## A large dispatch

As supplied, a site sends at once and refuses more than 99 messages in one go. An administrator can let it send step by step in `config.php`:

| Setting | Meaning |
|---|---|
| `$serialmailmethod = 5;` | **Send** hands the messages to the queue of the site; every call of `mailingcron.php` sends five. |
| `$minimumwaitingbetweenserialmailcroncallinseconds = 60;` | The least time between two calls that send. |

`mailingcron.php` has to be called regularly, by a scheduled job of the server. The list of messages shows how far a queued message has got.

## Reference

| Subject | Value |
|---|---|
| Stored in | Table `mailing`, shared with the classic backend; the queue in `mailingcron` |
| E-mail | HTML with a plain-text part; line breaks of the text are kept |
| Verified by | `python3 tests/ng-formdata-message.py NG_URL MAIL_DIR [SHOTS] [DOCROOT]`: five records, one address twice, one that is none, one deleted record; placeholders, the preview of three records, test without dispatch, a change that needs a new test, the search that narrows the recipients, dispatch with the e-mails read back (recipients, sender, copy, subjects, texts), what the server refuses, and the dispatch through the queue with three calls of `mailingcron.php`. 30 checks, on the conference starting site with the e-mails kept as files |
| Not verified | Delivery through an SMTP server; more than 99 records; a message begun in one backend and sent from the other |
| Corrected | Three pages of the classic mailing wrote their own address into the page unescaped; a prepared link could run a script in the backend of a signed-in editor. The lines are removed |
