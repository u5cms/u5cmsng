# Backend users and what they may do

[Handbook](../README.md) · [Backend](backend.md) · [What NG hardens](security.md) · [Records that belong to their sender](../permissions.md)

## Summary

A backend user is an **editor** or has **higher admin rights**. An editor writes pages and manages pictures and documents; what touches the whole site or the data of visitors needs the higher rights. The users are listed in **System**, where an administrator invites a new one, grants or withdraws the higher rights, and deletes an account.

**For** administrators. **Version** NG 1.0.0-alpha.8. **You need** an account with higher admin rights, and for an invitation a site whose e-mail works.

![System, Backend users: the accounts with their rights and last use, and the field for an invitation](../images/ng/accounts.png)

## Invite, grant, withdraw, delete

| To | Do this in **System › Backend users** |
|---|---|
| Add a user | Type the e-mail address and choose **Invite**. The address is the sign-in name. A first password goes to it by e-mail and is shown to you once, in case the e-mail gets lost. The new account is an editor. |
| Give higher admin rights | **Grant higher rights** in the row of the account. It holds from the user's next step, without a new sign-in. |
| Take them back | **Withdraw higher rights**. |
| Remove a user | **Delete**, and confirm. The person is signed out at the next step and cannot sign in again. Pages, versions and the log keep the name. |

You cannot delete the account you are signed in with or withdraw its rights; another administrator can.

## What an editor may do, and what needs higher admin rights

| In the NG backend | Editor | Setting in `config.php` that decides |
|---|---|---|
| Create, write, save, rename and copy pages; upload pictures and documents | yes | — |
| Read and save code objects (styles, scripts, the template) | no | `$cssRqHIADRI` |
| Open archived objects, archive and restore | no | `$archiveRqHIADRI` |
| **Form data**: records, summary, CSV, message to the senders, import, one status for many | no | `$formdataRqHIADRI` |
| Erase records for good | no | `$formdataRqHIADRI` and `$eraseformdataRqHIADRI` |
| Make a page the homepage | no | `$definehomepageRqHIADRI` |
| Make a [backup](backup-restore.md), download it, remove it from the server | no | `$backupRqHIADRI` |
| Manage the [intranet members](intranet-members.md): the list, changes, sending a sign-in | no | `$manageintranetmembersRqHIADRI` |
| Send the [test message](mail-delivery.md) of the e-mail route | no | none: always higher admin rights |
| Read the [activity log](backend.md#activity) | no | `$viewtrxlistRqHIADRI` |
| See the [settings in force](configuration.md) | no | none: always higher admin rights |
| Change the [languages and their phrases, the sign-in page, the words after every title, the sizes](configuration.md#what-the-site-keeps-in-its-database) | no | `$definelanguagesRqHIADRI`, `$definetitelfixumRqHIADRI`, `$definesizesRqHIADRI` |
| Continue a [rename that stopped](rename.md#if-a-rename-stops-halfway) | yes, as for renaming | — |
| See the backend users; invite; grant and withdraw rights; delete | no | `$viewbackenduserlistRqHIADRI`, `$invitebackendusersRqHIADRI`, `$upgradebackendusersRqHIADRI`, `$deletebackendusersRqHIADRI` |
| Change the notation of the site | no | always higher admin rights |

A setting is `'yes'` as supplied: the area requires higher admin rights. `'no'` opens it to every backend user. `$eraseformdataRqHIADRI` is not in `config.php` as supplied; without it, erasing requires the higher rights.

The server decides, not the page: a request an account may not make is answered with 403, whatever the page shows.

## Reference

| Subject | Value |
|---|---|
| Stored in | Table `accounts`; `accadmin` 1 is higher admin rights. Shared with the classic backend, whose **A › manage backend users** lists the same accounts |
| A forgotten password | Renewed by the person on the sign-in page |
| Verified by | `python3 tests/ng-backend-accounts.py NG_URL MAIL_DIR`: an invitation with the e-mail read back, the first sign-in of the new user, an editor creating and saving a page, each refusal in the table above but the archive, the rights granted and withdrawn seen from the user's side, the account deleted and the user signed out, what the server refuses to an administrator about the own account. 19 checks, on the conference starting site |
| Corrected | An editor could read code objects in the NG backend, though not save them. Reading is refused as saving is |
| Not verified | Rename, Copy and uploads with an editor's account; the settings set to `'no'`; archived objects with an editor; a site that signs in through single sign-on, where an invitation sends no password; sign-in by HTTP authentication (`$usesessioninsteadofbasicauth = 'no'`) |
