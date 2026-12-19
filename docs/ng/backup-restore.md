# Back up a site, and restore it

[Handbook](../README.md) · [Backend](backend.md#system) · [Update an installation](upgrade.md) · [What NG hardens](security.md)

## Summary

**System › Backup** makes three files: the structure of the database, its data, and an archive of the site's files. With these three files and the package of the same NG version, the site can be set up again from nothing. This page describes both directions; the restore is what the test of this page carries out.

**For** administrators. **Version** builds of `main` after NG 1.0.0-alpha.7. **You need** an account with higher admin rights (`$backupRqHIADRI`).

![System, Backup: the button, and the three files of a finished backup with their sizes](../images/ng/backup.png)

## Make a backup

1. Open **System** and choose **Make a backup now**. The server writes the database, then packs the files.
2. Download the three files and keep them somewhere else.
3. Choose **Remove the backup from the server**. A backup left there is a copy of everything in one place.

| File | Holds |
|---|---|
| `…_structure_<date>.sql.gz` | The tables of the database. |
| `…_data_<date>.sql.gz` | Their content: pages with all versions, form records, accounts, the log. |
| `…_FilesExclCMSsys.zip` | `r/` (pictures, documents, styles as files), the uploads of visitors, the two dumps once more, and the settings as `fileversions/configBACKUPED.php` with the password of the database and of the mail server replaced by question marks. |

The programs of the CMS are not in the backup: they come from the package of the version.

| Setting in `config.php` | Meaning |
|---|---|
| `$backup_compress = true;` | The dumps are compressed. |
| `$backup_send_mail = true;` | The dumps also go by e-mail to the signed-in user, if the sign-in name is an address. Set it to `false` where that is not wanted. |
| `$backupRqHIADRI = 'yes';` | A backup needs higher admin rights. |

The download addresses ask for the sign-in; without it they hand out nothing.

## Restore a site

1. Unpack the **update package of the same NG version** into an empty folder of the web server.
2. Unpack the archive of the files over it. It brings `r/` and `fileversions/`.
3. Copy `fileversions/configBACKUPED.php` to `config.php` in the main folder and write the password of the database, and of the mail server if one is used, in place of the question marks. For another database, change `$db`, `$username` and `$host` as well.
4. Create an empty database and import the structure file, then the data file: `gunzip -c …_structure_….sql.gz | mysql DATABASE`, then the same with `…_data_…`.
5. Open the site and sign in to the backend. The accounts are those of the backup.

## Reference

| Subject | Value |
|---|---|
| Made by | The backup of the classic backend (`u5admin/backupdb.php`, `backupfiles.php`), which **System** calls one after the other; the files lie in `fileversions/` until they are removed |
| Verified by | `python3 tests/ng-backup-restore.py NG_URL DOCROOT NG_TREE`: a backup made in System, its files refused without a sign-in and downloaded complete with one; a second site built from the code and the three files only; the settings file valid and equal to the site's but for the two passwords; the same numbers of pages, records, accounts and versions; every public page read on both sites and compared (23 pages on the standard site); pictures the same files; the administrator signed in to the restored site; the backup removed from the server. 11 checks |
| Corrected | The copy of the settings in the archive was not valid PHP for the settings as supplied: replacing the mail password also cut away the line that begins the mail options. A restored site did not start until the file was repaired by hand. The two passwords are now replaced exactly, and nothing else |
| Not verified | A restore into a newer version of NG, where signing in would run the update; a site of several gigabytes, where packing the files can take longer than the server allows (the files are then copied by FTP: `r/` and `fileversions/useruploads/`); a restore on another server or PHP version; the dumps sent by e-mail; pages that ask for a login, compared one by one |
