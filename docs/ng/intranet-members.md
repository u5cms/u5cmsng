# Decide who reads the intranet

[Handbook](../README.md) · [Backend](backend.md#system) · [Let visitors order a login by e-mail](intranet-logins.md) · [Backend users and what they may do](accounts-rights.md)

## Summary

The intranet of a site is every page whose name begins with an exclamation mark, with the pictures and documents these pages use. Who may read it is one list of e-mail addresses. **System › Intranet members** shows the list and changes it: paste any text, and the addresses in it are found. A member's sign-in can be sent from there, and every change can be taken back from the journal.

**For** administrators. **Version** builds of `main` after NG 1.0.0-alpha.7. **You need** an account with higher admin rights (`$manageintranetmembersRqHIADRI`), and for the sign-in to be sent, [working e-mail](mail-delivery.md).

![Intranet members: a pasted text with two new addresses and one member, the buttons Add 2 and Remove 1, the filtered list](../images/ng/members.png)

## How the intranet works

| Part | What it is |
|---|---|
| An intranet page | A page named `!…`, for example `!minutes`. A visitor who opens it is asked to sign in. Made in **Content** like any page; it is protected from the moment it exists. |
| A member | An e-mail address in the list. The address is the user name. |
| The password | Belongs to the address and is made by the site. The member orders it on a page with the login order form (`:intranetlogin[…]`, classic `[in:]`), or an administrator sends it. |
| A backend user | Reads the intranet with the backend sign-in and needs no entry in the list. |

The line under the title says how many members and intranet pages there are, and on which page members order their sign-in. If no page offers the order form, or ordering is switched off in `config.php`, it says that instead.

## Add members

1. Open **System** and go to **Intranet members**.
2. Paste into the field: a column from a spreadsheet, the recipients of an e-mail, the minutes of a meeting. The line below counts the addresses that are new and those that are members already. Everything else in the text is ignored.
3. Choose **Add n**.

Addresses are stored in small letters. An address is taken once, however often it occurs.

## Remove members

| To remove | Do this |
|---|---|
| One member | Find the address with the filter and choose **×**. |
| Several | Paste the addresses and choose **Remove n**. |

The backend asks before it removes. From then on the sign-in is refused, for the pages and for their files.

## Send a member the sign-in

Choose **✉** beside the address. The member receives the address of the site, the user name and the password. Use it for somebody you have just added, or who cannot find the earlier message.

The order form on the site answers one order per waiting time for the whole site (`$waitsecondsbetweenintranetpworders`, as supplied ten minutes). Sending from the backend does not wait and does not use up that turn.

A backend user gets no such message: the backend password is the intranet password. On a site that signs its members in through an identity provider there is no password to send.

## Take a change back

**Changes** lists the last twelve changes: the day, who made it, the number of members after it, and how many were added and removed. **Take this list** makes the list what it was after that change. Taking a list is itself a change and appears at the top.

A list that was never in the journal, because it is older than the journal, is entered as found before the first change from this view.

## A site where visitors enrol themselves

On a site with the form `getaloginstep1` (see [Let visitors order a login by e-mail](intranet-logins.md)) the list follows the records of that form: every record with a status below 5 is a member, and the site writes the list anew from the records each time a visitor reaches the order page. The card then shows the list without the field and the buttons, and **Open the records** leads to the form in **Form data**. Set a record to status 5 to remove its sender. To let somebody in without the form, [import](form-records.md) a row with the address and give it a status from 1 to 4.

## What happens on the server

| Step | Carried out by |
|---|---|
| Finding the addresses in the pasted text | The browser, as you type. |
| Checking them, and making the new list from the stored one | The NG backend (`src/Admin/Members.php`). |
| Saving the list, the journal entry, renewing the access rules of every intranet page and its files | The classic transaction, as from the classic members page. A list changed in one backend is the list of the other. |
| Sending the sign-in | The NG backend, by [the site's e-mail route](mail-delivery.md). With `$doublepasswordmailing` (as supplied: on) a second copy goes by the mail program of the web server, as for every password the site sends. |

## Verified

`tests/ng-backend-members.py`, 19 checks on a site with a list kept by hand, in Chromium with captured e-mail:

| Checked | Result |
|---|---|
| A new intranet page | Not readable by a visitor, who is asked to sign in, without anything further being done. |
| A pasted text | Two new addresses found, a member recognised, fragments ignored; both added, in small letters, nobody else touched. |
| The sign-in sent from the card | Received; the member reads the page with it. A wrong password, and the right password with another address, are refused. |
| A removed member | Asked first; no longer in the list; the sign-in refused. |
| Addresses with umlauts, with letters beyond Western European, with an apostrophe and a plus sign | Kept as written and removed again. |
| The journal | Three changes with their numbers; an earlier list taken again. |
| The end | The list is the one the site had. |

On a site where visitors enrol themselves, 7 checks: the card names the form and the number of records, has no field and no remove button, refuses a change by hand with the reason, and leads to the records.

An account without higher admin rights is answered 403 for the list, a change and a sign-in (`tests/ng-backend-accounts.py`).

**Not verified:** the sign-in of a member whose address has letters beyond ASCII; lists of more than a few hundred members (the list shows 300 at a time, the filter finds the rest); a site with an identity provider.
