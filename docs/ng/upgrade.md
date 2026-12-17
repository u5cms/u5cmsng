# Update an installation to u5CMS NG

[u5CMS NG](../ng.md) · [Compatibility](compatibility.md) · [Updates, backups and recovery](../updates-backups.md)

## Summary

Copy the NG package over the installation, keep your `config.php` and your `r/` content, and sign in to the backend. The backend runs `r/runonce.php` once and removes it. The script first performs the classic schema upgrade, then the NG steps: journal tables, conversion of the classic tables to InnoDB and utf8mb4 after a backup, re-encoding of code exports and an inventory. Supplying the script again is safe.

**For** installation administrators. **Version** NG 1.0.0-alpha.2 over any installation that the 12.10 update script supports. **You need** file access and a backend account with higher admin rights. NG itself runs on PHP 8.2 or newer; on an older PHP the installation [stays classic](#a-server-with-php-older-than-82) until the server is raised.

## Before you start

1. Make a copy of the site: all files and a database dump. Update the copy first and check the workflows your site uses.
2. Note local changes to application files. Files you edited inside the CMS directory are overwritten when the package contains a file of the same name. `config.php`, `favicon.ico` and your `r/` and `fileversions/` content are not part of the package.
3. Finish or cancel a running Rename.
4. NG builds on the stable classic line. An installation of a development line (V13–V17) is outside this alpha: its typed code objects, phrase search and OpenID Connect modules are not part of this tree. The update report shows a `base-line` warning for such an installation.

## Procedure

| Step | Action | Check before continuing |
| --- | --- | --- |
| 1 | Unpack `u5cms-ng-<version>-update.zip`. It contains `r/runonce.php` and nothing else under `r/`, and no `config.php`, `favicon.ico`, `fileversions/` or database seed. (From a full tree, remove those yourself.) | The unpacked tree contains `r/runonce.php` and no other file under `r/`. |
| 2 | Copy the unpacked tree over the installation directory. | `index.php`, `index-classic.php`, `bootstrap.php`, `src/` and `u5/` exist beside your `config.php`. |
| 3 | Open `u5/` (or `u5admin/`) beneath the installation address and sign in. | In `u5/` a banner reports the waiting update. Choose **Run update now**. The classic backend runs it on sign-in. |
| 4 | Open **System** in the NG backend. | **Last update** lists the steps with `ok`; **Checks** shows `r/runonce.php` as processed. |
| 5 | Open the website signed out, then a protected page, a form and the search. | Pages look as before. The page source starts with `<meta charset="UTF-8" />` inside the head. |

![The System view after an update: steps of the last update, checks and the engine and collation of each table.](../images/ng/system.png)

## What the update does

| Step in the report | What happens | Repeating it |
| --- | --- | --- |
| *(classic upgrade)* | The schema upgrade of 12.10.48: language columns, login tables, syntax definitions, template dependencies, stylesheet export. | Unchanged, with two refinements: it no longer converts every table to MyISAM, and it widens `logins` and `mailsubject` only when they still have their old type. |
| `journal` | Creates `u5ng_migrations` and `u5ng_meta`. | No change when present. |
| `base-line` | Checks that the installation belongs to the stable line. | Reports a warning for a development-line installation. |
| `custom-syntax` | Restores rows of the `inserts` table that your site added. The classic upgrade replaces the table with the canonical definitions. | Lists the restored opening tokens. |
| `database-utf8mb4-innodb` | Writes `fileversions/u5ng-backup-<date>.sql.gz`, then converts the classic tables to InnoDB and `utf8mb4_general_ci`. Stored bytes do not change. A table with another collation is left alone and named in the report. | Tables already converted are skipped; no second backup. |
| `code-exports` | Writes exported stylesheets and scripts that contain non-ASCII characters as UTF-8 with a byte order mark. | No change when current. |
| `responsive-layout` | Reads the style settings of the mobile script `jsmobilespecific` and writes them as CSS into the new code object `cssresponsive`. NG pages then lay out small screens by stylesheet. A script that does more than set styles is reported with status `warning`, and the classic script stays in charge. [Small screens](responsive.md) | An existing `cssresponsive` is never changed. |
| `syntax` | Converts every text to the NG notation, checks each conversion by converting it back and stores the NG texts in `u5ng_source`. The stored texts of the site are not changed. [Write in the NG notation](syntax.md) | Brought up to date; a site set to the classic notation stays there. |
| `inventory` | Counts objects and features in use (pages with PHP, `:dat`, forms, uploads, logins). | Refreshed. |
| `version` | Records the NG version and adds a transaction-log entry. | Updated. |

A failing NG step never interrupts the classic upgrade. It is recorded with status `error` in the report and in the PHP error log, and the other steps continue.

## A server with PHP older than 8.2

The package can be copied over an installation whose server still runs an older PHP. Nothing breaks, and nothing of NG becomes active:

| Part | Behaviour on PHP older than 8.2 |
| --- | --- |
| Visitor pages | `index.php` hands every request to `index-classic.php`, the front controller of 12.10.48. |
| Classic backend `u5admin/` | Unchanged. |
| `r/runonce.php` | Performs the classic upgrade only and says so in the page source. No NG table, no conversion, no backup. |
| NG backend `u5/` | Shows that PHP 8.2 is needed and links to the classic backend. |

After the server has been raised to PHP 8.2 or newer, copy `r/runonce.php` from the package into `r/` once more and sign in. NG then completes its steps as described above.

The files that an older PHP still reads are written in syntax every PHP 7 version understands. This path is tested by simulation on PHP 8.3 and by a static syntax check; it has not been run on a PHP 7 server.

## Settings

Add these optional lines to `config.php`, or to a separate `config.ng.php` beside it.

| Setting | Default | Effect |
| --- | --- | --- |
| `$u5ng_convert_database` | `'yes'` | `'no'` keeps the tables as they are. |
| `$u5ng_convert_database_max_mb` | `2048` | Above this size the conversion is skipped and reported, so that it can be run in a quiet window. |
| `$u5ng_legacy_safe_writes` | `'yes'` | NG stores characters outside Windows-1252 as `&#NNN;`, as browsers did on the earlier pages. Keep it while classic modules are in use. |
| `$u5ng_layout` | *(unset)* | `'classic'` keeps the classic mobile script on every page, whatever `cssresponsive` says. |
| `$u5ng_search` | `'classic'` | `'phrase'` selects the NG phrase search instead of the classic search with spelling suggestions. |

## If something differs

| What you see | Check | Next action |
| --- | --- | --- |
| The banner stays after **Run update now** | Whether `r/runonce.php` is still present and writable by PHP | Sign in at `u5admin/`; delete the file by hand only after the report shows the steps. |
| `database-utf8mb4-innodb` is `skipped` or `partial` | Its detail text: size limit, missing InnoDB, a table with another collation, or `fileversions/` not writable | Resolve the cause and supply `r/runonce.php` again. The site works with unconverted tables. |
| Umlauts in a hand-made stylesheet or script are wrong | Whether the file was uploaded by hand rather than exported by the CMS | Save the file as UTF-8 with a byte order mark, or use `\u` escapes. Exports of the CMS are handled automatically. |
| A form created by a script stores wrong characters | Whether the script posts with `fetch` or `XMLHttpRequest` | Those requests were always UTF-8. Forms submitted by the browser are set to Windows-1252 automatically. |
| The website itself misbehaves after the update | Whether the page works with `fileversions/u5ng-off.txt` in place (see [Compare and go back](#compare-and-go-back)) | Leave the file in place, the site is classic again; report the page. |
| The site looks different on a phone | **System › Small screens**; [what the update translated](responsive.md#what-the-update-does) | Adjust the rules in `cssresponsive`, or use **Use the classic mobile script** to return to the earlier behaviour at once. |
| A custom page behaves differently | The [list of deliberate differences](compatibility.md#deliberate-differences) | Compare with `index-classic.php` (see below) and report the difference. |

## Compare and go back

- While signed in to the backend, add `&u5classic=1` to a page address to render that page with the classic renderer and compare.
- To return to the classic visitor pages in one step, create an empty file `fileversions/u5ng-off.txt`. `index.php` then hands every request to the classic front controller, also on the converted database; **System** shows the switch under **Checks**. Delete the file to return to NG. Forms, logins, data and both backends are unaffected.
- To return to 12.10.48 entirely, copy that release over the installation. Its code reads the converted tables. To restore the former table engine as well, import the backup named in the update report.
