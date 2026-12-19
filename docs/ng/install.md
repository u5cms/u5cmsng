# Install a new site

[Handbook](../README.md) · [What NG is](../ng.md) · [Update an existing site](upgrade.md) · [The backend](backend.md)

## Summary

A new u5CMS NG site needs the files of the full package, an empty database with one of the two supplied starting sites, and a `config.php`. The first sign-in completes the installation.

**For** administrators. **Version** NG 1.0.0-alpha.8. **You need** a web server that keeps `fileversions/` closed ([Apache with `.htaccess`, or a rule of its own](security.md#the-private-folder)), with PHP 8.2 or newer (`mysqli`, `pdo_mysql`, `mbstring`, `iconv`, `gd`), MariaDB or MySQL, and file access. **Result** the example site answers, and you are signed in to the backend.

## Steps

| Step | Action | Check |
| --- | --- | --- |
| 1 | Unpack `u5cms-ng-<version>-full.zip` into the directory the site is served from. | `index.php`, `u5/`, `u5admin/` and `r/runonce.php` are there. |
| 2 | Create an empty database and a database user for it. | — |
| 3 | Import one starting site into the database: `u5standard.sql` (a small example site) or `u5conference.sql` (a conference site with registration). | The database contains the table `resources`. |
| 4 | Copy `config.php.sample` to `config.php` and set `$host`, `$username`, `$password` and `$db`. Set `$mymail` to the address the site sends mail from. | — |
| 5 | Open the site's address. | The example homepage appears. |
| 6 | Open `u5/` beneath that address and sign in with the initial account named in `___readme_howtoinstall_and_license.txt`. Choose **Run update now** when the banner offers it. | **System** shows the update with its steps, all without error; the tables are InnoDB with `utf8mb4`; **Small screens** says *responsive by stylesheet*. |
| 7 | Create an account of your own with higher admin rights in the classic backend (`u5admin/`, **A** for accounts), sign in with it, and remove or re-password the initial account. | You are signed in under your own name. |

Do step 7 before the site is reachable from the internet: the initial account is the same in every package.

## After the installation

| Task | Read |
| --- | --- |
| Edit the first page, upload a picture | [The backend](backend.md) |
| See the site on a phone and adjust it | [Small screens](responsive.md) |
| Short addresses such as `/en/contact` | [The backend: System](backend.md) |
| Sender address, languages, image sizes and other settings | [The settings of a site](configuration.md) |

## If it does not work

| Symptom | Check | Action |
| --- | --- | --- |
| A blank page or a database error | The four connection values in `config.php`; whether the import in step 3 finished | Correct the values; import again into an empty database. |
| `u5/` says that NG needs PHP 8.2 | The PHP version of the web server, which can differ from the command line | Raise PHP, then supply `r/runonce.php` from the package again and sign in. |
| The banner about the update does not go away | Whether PHP may write to `r/` and `fileversions/` | Give the web server's user write access to both directories. |

## How this was checked

The steps 1 to 6 are run by a test before every package is handed on: unpack the full package, import `u5standard.sql`, write `config.php`, request the homepage, sign in, run the update. For 1.0.0-alpha.8 the update reported nine steps without error, and the PHP log stayed empty.
