# u5CMS NG

**[Handbook →](docs/README.md)** · [What NG is](docs/ng.md) · [Install a new site](docs/ng/install.md) · [Update an existing site](docs/ng/upgrade.md) · [Release notes](docs/ng/release-1.0.0-alpha.1.md) · [Version numbers](docs/ng/versioning.md) · [Roadmap](docs/ng/roadmap.md)

u5CMS NG is a content management system in PHP and MariaDB or MySQL for multilingual websites with forms, form data, an intranet and mailings. Visitor pages are UTF-8 and responsive by stylesheet; editors work in a backend with live preview, a visual editor and a check that every page fits a phone.

NG can be copied over an existing classic u5CMS installation (12.7 or later): signing in once runs the update, which backs up and converts the database and translates the site's mobile styles. Stored pages, forms, records, logins and settings keep working.

![The NG editor with the source of a page on the left and the live preview of the site on the right.](docs/images/ng/editor.png)

## State

Version **1.0.0-alpha.1**. Alpha means: verified by the test suites in this repository, not yet run on a production site. Update a copy of your site first.

| You want to | Read |
| --- | --- |
| Start a new site | [Install a new site](docs/ng/install.md) |
| Move an existing u5CMS site to NG | [Update an installation](docs/ng/upgrade.md) |
| Edit pages, upload files, check small screens | [The backend](docs/ng/backend.md) |
| Know what is the same and what differs after an update | [Compatibility](docs/ng/compatibility.md) |
| Understand phones, tablets and narrow windows | [Small screens](docs/ng/responsive.md) |
| Build or test NG | [Architecture and tests](docs/ng/architecture.md) |

## Requirements

PHP 8.2 or newer with `mysqli`, `pdo_mysql`, `mbstring`, `iconv` and `gd`; MariaDB or MySQL; a web server that runs PHP. On an older PHP a copied-over installation stays on its classic pages until the server is raised.

## Origin and licence

u5CMS NG is derived from u5CMS 12.10.48 and contains its backend, form, mail and maintenance components. It is developed in this repository as a project of its own, with its own version numbers. The licence is in `___readme_howtoinstall_and_license.txt`.
