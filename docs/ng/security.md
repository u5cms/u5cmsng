# What NG hardens

[Handbook](../README.md) · [Architecture and tests](architecture.md) · [Update an installation](upgrade.md)

## Summary

NG keeps the pages and the backend of classic u5CMS, and with them code written over many years. This page lists what was looked for in that code, what was found, and how it is closed. Each point has a test that would find it again.

**For** administrators and maintainers. **Version** NG 1.0.0-alpha.7. **Scope** the code of the product; the settings of the server, TLS and passwords are the administrator's.

## What a visitor types stays text

Answers to a form are stored as typed and shown as text wherever they appear: on a page that lists records, in the search, in Form data (list, summary, message to the senders), in the classic view of the records, and in the e-mails of the form. HTML, a script, PHP and the notation of the site in an answer do nothing.

| Found | Closed |
|---|---|
| In a message to the senders, an answer that contained HTML became HTML of the e-mail: the dispatch resolved the character references of the whole text once more. | An answer is written into the message so that it is still text after that. The plain-text part of an HTML e-mail shows characters, not references. |
| An answer that begins like a formula (`=`, `+`, `-`, `@`) | In the CSV file of the NG backend it is marked as text for the spreadsheet. |

## What a link brings stays out of the script of a page

A page must not write a request parameter or a cookie into its own script, an event handler or an attribute in a form that lets it end the string and go on as code. Otherwise a prepared link runs a script in the browser of whoever follows it, and in the backend that is a signed-in editor.

| Found, all in backend pages or pages that answer only when signed in | Closed |
|---|---|
| Three pages of the mailing wrote their own address into the page. | The lines are removed. |
| The status in the lists of form data and the choice of records in the mailing pages came back inside a script. | A status is a number, the choice of records is base64: nothing else is taken. |
| The switch `a` of the pages that edit or delete a record. | A number. |
| Cookies written into scripts: languages and pages of the classic editor, the remembered characters, the save history, the character picker, the number of the record in the mail preview, the address to return to after an edit. | Each is restricted to what the page itself stores in it. |
| Two backend pages set any cookie on request, and the page that remembers a character did so without a sign-in: with the point above, a script in two steps. | Plain names and values only, never the cookies of the session. |

## An action of the backend starts in the backend

Most actions of the classic backend carry a token that a foreign page cannot know. Some did not: a link or a form on another page could change the status of a record or write its note, delete a message or a file of an object, sort an album, or set a cookie, with the session of the signed-in editor who followed it.

These actions now ask the browser where the request comes from (`Sec-Fetch-Site`, or the referring page where a browser does not say) and refuse anything that does not come from a page of the same site. The same holds for the two addresses that make a backup; the classic backup page, reached by a link from elsewhere or typed into the address bar, shows a button **Start the backup** instead of starting. The actions of the NG backend carry a token of their own, and the server checks for each what the account may do ([backend users and their rights](accounts-rights.md)).

## A person's data can be removed

Classic u5CMS never removes a form record: deleting sets a status, and a corrected record keeps its earlier versions. In the NG backend an administrator can [erase deleted records for good](backend.md#erase-records-for-good), with their versions and the files uploaded with them.

## The private folder

`fileversions/` holds what must not be public: the files visitors upload with a form, backups, earlier versions of files, and the working files of the index and of Rename. The CMS hands these out itself, to those who may have them. Whether the folder can also be fetched directly is decided by the web server, not by the CMS.

| Web server | What closes the folder |
|---|---|
| Apache | The file `fileversions/.htaccess` that comes with the package (`Deny from all`). It needs `AllowOverride` for the site and, on Apache 2.4, the module `mod_access_compat`. |
| nginx and others, which do not read `.htaccess` | A rule of their own, for nginx: `location ^~ /fileversions/ { deny all; }`. The same holds for the access rules the CMS writes into the folders of protected objects under `r/`: on such a server they have to be expressed in its configuration. |

**System** in the NG backend checks it each time it is opened: it puts a file with a random name into the folder, asks the web server for it without a session, and says whether it came back. A red line there means that the folder is open.

## The files of protected pages

The text of a page that asks for a login is handed out by the CMS, which checks the login. Its pictures and documents are files in folders under `r/`, and what closes those is a set of access rules the CMS writes into each folder for the web server (`.htaccess` with the users in `.htpasswd`). A web server that does not read these rules hands the files to anyone who knows their address, although the page itself asks for the login.

**System** checks this as well: it makes a folder with such rules and no user who could pass them, asks for a file in it without a session, and removes the folder. The line is green when the file was refused. It is red, with the number of protected folders, when the file came back; where nothing is protected yet, it says what would happen.

| Web server | What to do |
|---|---|
| Apache | `AllowOverride AuthConfig Limit` (or `All`) for the site, so that the rules in `r/` count. |
| nginx and others | They do not read `.htaccess`. Keep protected pictures and documents off such a server, or express the protection in its configuration for the folders concerned. |

## Reference

| Test | What it proves |
|---|---|
| `python3 tests/ng-stored-input.py NG_URL MAIL_DIR` | One hostile set of answers (script, event handler, PHP, raw-HTML and record notation, formula, a header line for an e-mail) looked at in every place that shows answers, and in the e-mails. 17 checks, on the conference starting site |
| `python3 tests/ng-reflection-scan.py NG_URL DOCROOT` | Every page requested with a marker in each parameter and cookie it reads, signed out and signed in: 331 pages, 13 240 requests, no place where the marker comes back as script. On a throwaway copy of a site, because the requests change data |
| `python3 tests/ng-backend-origin.py NG_URL` | The address of an action typed into the address bar, clicked on a foreign page, and sent by a foreign form: refused, nothing changed; the same actions from the classic view and from the NG backend work. 7 checks |
| `python3 tests/ng-private-folder.py NG_URL DOCROOT` | The check of the private folder in **System**: it warns on a server that hands out every file, says "closed" on a second server that refuses the folder, and leaves no file behind; the same for the access rules of protected files under `r/`, with the number of protected folders. 7 checks |
| Not verified | The probes on Apache itself (the second server of the test is PHP's own, taught to refuse as Apache does); parameters sent by POST into pages that write them back; actions outside `u5admin/` that a signed-in visitor can start; uploads; the sign-in itself (waiting times, password rules); headers such as a content security policy, which the pages of a site with inline scripts do not yet allow |

The same places exist in classic u5CMS up to the release NG is built on.
