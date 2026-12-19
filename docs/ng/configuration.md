# The settings of a site

[Handbook](../README.md) · [Backend](backend.md#system) · [Install a new site](install.md) · [Update an installation](upgrade.md)

## Summary

A site is configured in one file on the server, `config.php`: one line per setting, below a comment that says what it does. **System › Settings in force** shows what applies on the running site, beside the value each setting had when it was supplied, without anybody opening the file. Changing a setting is done in the file. The languages of the site, what its sign-in page says, the words after every page title and the sizes of pictures are kept in the database and changed in **System**.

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

## What the site keeps in its database

Four things are not in `config.php`: they are set in **System › Languages, title, sizes**, each with **Change…**.

![The Languages dialog: codes and names of three languages, and below them the phrases the site shows in each](../images/ng/site-languages.png)

| | What it is | To know |
|---|---|---|
| **Languages** | Up to five, each with a code of two letters and the name visitors choose it by. | The first is the language a visitor gets when a text is missing in another. Texts belong to the place (first, second, …), not to the code: changing a code or the order moves no text. |
| The phrases, in the same dialog | What the site itself says in each language: the words of the search (its name, one or several hits, no hit), a page that is not published, the hints at pictures and albums. | A language without phrases shows those of the first. |
| **Sign-in page** | What a visitor reads where a page asks for the sign-in: heading, the words for user name and password, the button, a text above and one below the form, per language. | The two texts are written like a page, in the notation of the site. |
| **After every page title** | Words that follow the title of each page in the browser tab and in search engines, one set per language. | Begin with a space and a dash. Any letter can be used. |
| **Sizes** | The widths of large and small pictures, the greatest size of an enlarged picture, the thumbnails of an album (height, square or in their proportions, crop), the players. | In pixels. A size of nought is refused. |

Each needs higher admin rights unless its setting says otherwise (`$definelanguagesRqHIADRI`, also for the sign-in page; `$definetitelfixumRqHIADRI`; `$definesizesRqHIADRI`). The changes are noted in **Activity**.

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

`python3 tests/ng-backend-site.py NG_URL`, 17 checks, on a throwaway copy: the words after the title, with letters beyond the Western European ones, in the tab of a page; a size of nought refused, a new width and shape stored and nothing else changed; a code given twice, a code of one letter and a language without a name refused; a fourth language in the backend and in the visitor's menu of languages; a changed phrase where a search finds nothing; a new heading, button and text on the sign-in page, the text with its emphasis and read back as typed; the changes in the log; everything as it was at the end.

**Not verified:** settings a site assigns in a file that `config.php` includes; settings that are lists or objects, which the card leaves out; pictures made anew in a changed size; a picture or a link in the texts of the sign-in page.
