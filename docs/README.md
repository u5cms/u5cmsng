# u5CMS NG handbook

## Which version of u5CMS are you using?

| Feature | u5CMS Classic | u5CMS NG |
| --- | --- | --- |
| Status | Stable | Alpha |
| Version | 12.x | 1.x |
| Backend | `/u5admin/` | `/u5/` with live preview or `/u5admin/` |
| Syntax | Classic u5CMS syntax | Markdown-based NG syntax |
| Guide | **[Classic handbook](https://github.com/u5cms/u5cms/blob/main/docs/README.md)** | **[NG handbook](#summary)** |

[Moving from Classic to NG?](ng/upgrade.md) Try the upgrade on a copy of your site first.

## Summary

This handbook explains how to install, update, edit and maintain a website with u5CMS NG. Each page states what it was checked against.

**Version** NG 1.0.0-alpha.8. [What NG is](ng.md) · [Release notes](ng/release-1.0.0-alpha.8.md) ([1.0.0-alpha.7](ng/release-1.0.0-alpha.7.md), [1.0.0-alpha.6](ng/release-1.0.0-alpha.6.md), [1.0.0-alpha.5](ng/release-1.0.0-alpha.5.md), [1.0.0-alpha.4](ng/release-1.0.0-alpha.4.md), [1.0.0-alpha.3](ng/release-1.0.0-alpha.3.md), [1.0.0-alpha.2](ng/release-1.0.0-alpha.2.md), [1.0.0-alpha.1](ng/release-1.0.0-alpha.1.md)) · [Version numbers](ng/versioning.md)

## Start

| I want to… | Guide |
| --- | --- |
| Know what NG is and how it was verified | [u5CMS NG](ng.md) |
| Start a new site | [Install a new site](ng/install.md) |
| Move an existing classic u5CMS site to NG | [Update an installation](ng/upgrade.md) |
| Judge what stays the same and what differs after the update | [Compatibility](ng/compatibility.md) |

## Edit a website

| I want to… | Guide |
| --- | --- |
| Create my first page, link it, illustrate it, put it into the menu, make it the homepage | [Your first page](ng/first-page.md) |
| Edit a page with live preview, in source or visually | [The backend](ng/backend.md) |
| Write texts: titles, lists, links, pictures, blocks | [Write in the NG notation](ng/syntax.md) |
| Upload or delete a picture, a document or album pictures | [The backend: upload a file](ng/backend.md#upload-a-file) |
| Find the pages that use an object | [The backend: find where an object is used](ng/backend.md#find-where-an-object-is-used) |
| Find what is broken or missing on the whole site | [The backend: check the whole site](ng/backend.md#check-the-whole-site) |
| Put text behind tabs or titles that open | [Tabs and expandable items](ng/tabs-expandable.md) |
| Know what the search finds, and how a visitor gets from a hit to the place | [The search of the site](ng/search.md) |
| Leave a note for editors, or hide text from visitors | [Hide text and leave notes for editors](ng/hide-content.md) |
| See a page as phone, tablet and desktop, and find content that does not fit | [Small screens: find content that does not fit](ng/responsive.md#find-content-that-does-not-fit) |
| Adjust the look on phones and narrow windows | [Small screens](ng/responsive.md) |

## Forms and records

| I want to… | Guide |
| --- | --- |
| Build a form: every kind of field, and what the site accepts | [Forms](ng/forms.md) |
| Show what visitors sent on a page, as a list or a table | [Show the records of a form on a page](ng/form-records.md) |
| Build a directory with a page for each record | [A directory with a page for each record](ng/form-records.md#a-directory-with-a-page-for-each-record) |
| Sort the records or show only some | [Order and choose by an answer](ng/form-records.md#order-and-choose-by-an-answer) |
| Decide who gets an e-mail when a form is sent | [Forms: messages a sent form causes](ng/forms.md#messages-a-sent-form-causes) |
| Search the records and see what the answers say | [The backend: form data](ng/backend.md#form-data) |
| Take the records to a spreadsheet | [Take the records to a spreadsheet](ng/form-records.md#take-the-records-to-a-spreadsheet) |
| Build a questionnaire with a scale and read mean, median and shares | [A questionnaire and what its answers say](ng/questionnaires.md) |
| Run a survey over several pages and read its answers together | [A survey over several pages](ng/multipage-surveys.md) |
| Let a user change an answer, or keep a list of entries | [Let users edit what they sent](ng/edit-own-data.md) |
| Let visitors order a login for protected pages | [Let visitors order a login by e-mail](ng/intranet-logins.md) |
| Decide who reads the intranet | [Decide who reads the intranet](ng/intranet-members.md) |
| Run a conference with registration, abstracts and review | [Run a conference site](ng/conference.md) |

## Reference for the classic components

NG contains the form engine, the classic backend (`u5admin/`), mailings, accounts and maintenance tools of the software it is derived from. The following pages describe them as they work in NG. They were written before NG had a handbook of its own and are being replaced, chapter by chapter, by pages written and checked for NG; until then their screenshots show the classic backend.

| Topic | Pages |
| --- | --- |
| Writing pages | [Rename an object](ng/rename.md) |
| Forms | [`gfdf`](forms/gfdf.md) · [Dates](ng/dates.md) · [DynaForm](dynaform.md) |
| Records in pages, in the classic notation | [DAT recipes](dat/recipes.md) · [DAT parameters](dat/parameters.md) |
| Mail | [A message to the senders of a form](ng/message-to-senders.md) · [Set up e-mail, and prove that it works](ng/mail-delivery.md) · [Authenticated messaging](authenticated-messaging.md) |
| Accounts and access | [Backend users and what they may do](ng/accounts-rights.md) · [Records that belong to their sender](permissions.md) · [Trusted browsers](trusted-browsers.md) · [SAML](saml.md) · [Login host policy](login-host-policy.md) |
| Running a site | [The settings of a site](ng/configuration.md) · [Change the styles of a site](ng/stylesheets.md) · [The search index](ng/search-index.md) · [Back up a site, and restore it](ng/backup-restore.md) · [Server monitoring](server-monitoring.md) · [What NG hardens](ng/security.md) |

## Build and test

| I want to… | Guide |
| --- | --- |
| Understand how NG is built and run its tests | [Architecture and tests](ng/architecture.md) |
| Know what a version number promises | [Version numbers](ng/versioning.md) |
| See what is planned and what is done | [Roadmap](ng/roadmap.md) |
| Read the design of the NG syntax and how the update converts texts | [The NG syntax: design](ng/syntax-design.md) |
| Check that NG can do what classic u5CMS is documented to do | [Parity with classic u5CMS](ng/parity.md) |
| Write a handbook page | [Documentation guide](documentation-guide.md) · [Topic template](_templates/topic.md) |
