# Version numbers

[Handbook](../README.md) · [What NG is](../ng.md) · [Release notes](release-1.0.0-alpha.6.md)

## Summary

u5CMS NG counts its own versions, starting at 1.0.0. A number tells an administrator what an update asks of them. The numbers are unrelated to those of any other software, including the classic u5CMS that NG is derived from.

## The scheme

A version is `MAJOR.MINOR.PATCH`, optionally followed by a pre-release label: `1.0.0-alpha.1`, `1.0.0`, `1.1.0`, `1.1.1`.

| Part | Rises when | What an administrator does |
| --- | --- | --- |
| MAJOR | An update needs a decision or a manual step, or ends something a site may depend on | Reads the release notes before updating |
| MINOR | Capabilities are added | Copies the package over the installation and signs in |
| PATCH | Faults are corrected, nothing is added | Copies the package over the installation and signs in |

| Label | Meaning |
| --- | --- |
| `-alpha.N` | Verified by the tests in the repository; not yet run on a production site |
| `-beta.N` | Runs on production sites; the features of the version are complete |
| `-rc.N` | Candidate for the version without label; only corrections follow |

## Rules that hold for every version

| Rule | Consequence |
| --- | --- |
| Every version is installed the same way: copy the package over the installation, sign in. | There is no separate upgrade path per version. |
| The update steps are recorded and safe to repeat. | Versions can be skipped; an update that was interrupted is completed by supplying `r/runonce.php` again. |
| A step that converts stored data writes a backup first. | [Go back](upgrade.md#compare-and-go-back) |

## Where the version is

| Place | Use |
| --- | --- |
| `bootstrap.php`, constant `U5NG_VERSION` | The one definition |
| **System** in the backend | Version of the files and version the database was last updated to |
| Table `u5ng_meta`, key `version` | Written by the update |
| Package names `u5cms-ng-<version>-update.zip` and `-full.zip` | Built by `scripts/build-ng-packages.sh` |
| Tag `v<version>` and the release of that name | Pushing the tag makes the release: a workflow builds both packages from the tagged tree and publishes them with their checksums |

## Classic installations

NG can be copied over a classic u5CMS installation of version 12.7 or later. That statement describes which installations the update accepts; it is not part of NG's numbering.
