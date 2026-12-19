# The settings of a site

[Handbook](../README.md) · [Backend](backend.md#system) · [Install a new site](install.md) · [Update an installation](upgrade.md)

## Summary

A site is configured in one file on the server, `config.php`: one line per setting, below a comment that says what it does. **System › Settings in force** shows what applies on the running site, beside the value each setting had when it was supplied, without anybody opening the file. Changing a setting is done in the file.

**For** administrators. **Version** builds of `main` after NG 1.0.0-alpha.8. **You need** an account with higher admin rights to see the settings; access to the files of the site to change one.

![System, Settings in force: three settings that differ from the ones supplied, each with its value on this site](../images/ng/settings.png)

## See what applies

Open **System** and go to **Settings in force**.

| In the card | Meaning |
|---|---|
| **only what differs from the settings as supplied** | Ticked when the site differs anywhere: the short list of what somebody decided for this site. Without the tick, every setting. |
| **On this site** | The value the running program has. |
| **As supplied** | The value in `config.php.sample`; `=` when it is the same; *not in the sample* for a setting the sample does not list. |
| **What config.php.sample says about it** | The comment of the sample, in full when the pointer rests on it. |
| The field above | Narrows by name, value and the words of the comment: `intranet`, `RqHIADRI`, `https`. |

Not shown, by name: the database connection, passwords, salts, secrets, keys and tokens. The mail server is in the line **E-mail** of the checks.

## Change a setting

1. Open `config.php` in the folder of the site, with an editor that keeps the file as it is encoded (Windows-1252).
2. Change the one line. A value is written as in the sample: `'yes'` and `'no'` in quotation marks, numbers without.
3. A setting the file does not have yet goes on a line of its own at the end.
4. Open **System**: the setting is listed as differing, with the new value. A server that caches its programs takes a few seconds.

A line that is not valid PHP stops the whole site. Keep a copy of the file before you change it; `php -l config.php` on the server checks it. A setting assigned twice has the value of the later line.

`config.php` is yours: the update never replaces it. Settings that appear with a new version are in `config.php.sample`; a setting your file does not state takes the program's own default, where it has one.

## Where each group is described

| Settings | Page |
|---|---|
| What needs higher admin rights (`…RqHIADRI`) | [Backend users and what they may do](accounts-rights.md) |
| The sender, the mail program or SMTP server (`$mymail`, `$usesmtp`, `$mysmtpoptions`) | [Set up e-mail, and prove that it works](mail-delivery.md) |
| What the search finds of protected pages, and which kinds of object (`$does…`, `$excludedobjecttypesinsearchresults`) | [The search of the site](search.md) |
| When the index learns of a change (`$waitsecondstillindexingsincelastsave`) | [The search index](search-index.md) |
| Ordering the intranet sign-in (`$orderingintranetpasswordsisforbidden`, `$waitsecondsbetweenintranetpworders`) | [Decide who reads the intranet](intranet-members.md) |
| What a rename changes (`$ignoremanualfullpaths`, `$alsorenamelinksinformdatadatacsv`) | [Rename an object](rename.md) |
| Backups (`$backup_compress`, `$backup_send_mail`) | [Back up a site, and restore it](backup-restore.md) |
| Records a user may change (`$mfwhereclause`) | [Let users edit what they sent](edit-own-data.md) |
| Small screens | [Small screens](responsive.md), set in **System**, not in the file |

## Verified

`python3 tests/ng-backend-settings.py NG_URL DOCROOT`, 12 checks: with three settings added to `config.php`, the card lists the changed one with both values and the sample's comment, and the one the sample does not know; a secret, a token and the password of the database are in no answer of the server; every setting without the tick, the rights settings among them; the filter; after the file is restored the list is as before; nothing without a sign-in.

**Not verified:** settings a site assigns in a file that `config.php` includes; settings that are lists or objects, which the card leaves out.
