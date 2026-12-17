# u5CMS NG handbook

## Summary

This handbook explains how to install, update, edit and maintain a website with u5CMS NG. Each page states what it was checked against.

**Version** NG 1.0.0-alpha.2. [What NG is](ng.md) · [Release notes](ng/release-1.0.0-alpha.2.md) ([1.0.0-alpha.1](ng/release-1.0.0-alpha.1.md)) · [Version numbers](ng/versioning.md)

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
| Edit a page with live preview, in source or visually | [The backend](ng/backend.md) |
| Upload or delete a picture, a document or album pictures | [The backend: upload a file](ng/backend.md#upload-a-file) |
| Find the pages that use an object | [The backend: find where an object is used](ng/backend.md#find-where-an-object-is-used) |
| See a page as phone, tablet and desktop, and find content that does not fit | [Small screens: find content that does not fit](ng/responsive.md#find-content-that-does-not-fit) |
| Adjust the look on phones and narrow windows | [Small screens](ng/responsive.md) |
| Sort and filter a list of form records in the page | [`:dat` in NG](ng/dat.md) |

## Reference for the classic components

NG contains the form engine, the classic backend (`u5admin/`), mailings, accounts and maintenance tools of the software it is derived from. The following pages describe them as they work in NG. They were written before NG had a handbook of its own and are being replaced, chapter by chapter, by pages written and checked for NG; until then their screenshots show the classic backend.

| Topic | Pages |
| --- | --- |
| Writing pages | [Your first page](first-page.md) · [Editing and formatting](editing.md) · [Pages, navigation and the homepage](navigation.md) · [Images and documents](media.md) · [Rename a resource](renaming.md) |
| Forms | [Registration form](forms.md) · [Questionnaires](questionnaires.md) · [Statistics](statistics.md) · [Multipage surveys](forms/multipage-surveys.md) · [Form uploads](forms/uploads.md) · [Revisable entries](forms/manage-entries.md) · [`gfdf`](forms/gfdf.md) · [Calendar](calendar.md) · [DynaForm](dynaform.md) |
| Records in pages | [Display records with DAT](dat.md) · [DAT recipes](dat/recipes.md) · [DAT parameters](dat/parameters.md) |
| Mail | [Personalised serial mail](serial-mail.md) · [Email delivery](email.md) · [Authenticated messaging](authenticated-messaging.md) |
| Accounts and access | [Accounts, permissions and SELF records](permissions.md) · [Trusted browsers](trusted-browsers.md) · [SAML](saml.md) · [Login host policy](login-host-policy.md) |
| Running a site | [Configuration](configuration.md) · [Stylesheets](stylesheets.md) · [Search and indexing](search-indexing.md) · [Updates, backups and recovery](updates-backups.md) · [Server monitoring](server-monitoring.md) |

## Build and test

| I want to… | Guide |
| --- | --- |
| Understand how NG is built and run its tests | [Architecture and tests](ng/architecture.md) |
| Know what a version number promises | [Version numbers](ng/versioning.md) |
| See what is planned and what is done | [Roadmap](ng/roadmap.md) |
| Write texts in the NG notation | [Write in the NG notation](ng/syntax.md) |
| Build a form: every kind of field | [Forms](ng/forms.md) |
| Show what visitors sent with a form on a page | [Show the records of a form on a page](ng/form-records.md) |
| Let a user change an answer, or keep a list of entries | [Let users edit what they sent](ng/edit-own-data.md) |
| Put text behind tabs or titles that open | [Tabs and expandable items](ng/tabs-expandable.md) |
| Run a conference with registration, abstracts and review | [Run a conference site](ng/conference.md) |
| Read the design of the NG syntax and how the update converts texts | [The NG syntax: design](ng/syntax-design.md) |
| Check that NG can do what classic u5CMS is documented to do | [Parity with classic u5CMS](ng/parity.md) |
| Write a handbook page | [Documentation guide](documentation-guide.md) · [Topic template](_templates/topic.md) |
