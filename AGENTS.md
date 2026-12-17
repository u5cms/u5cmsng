# Working in this repository

This repository is u5CMS NG. It is a project of its own: it has no branch, release or issue in common with any other repository, and nothing here refers to one.

## Writing

Write the handbook, release notes, commit messages and comments in British English. Keep literal interface labels, identifiers and code as they are. Use invented examples and reserved domains (`example.org`); never name a customer, an installation or a person.

State what was verified and how. A figure in the handbook comes from a test run of the version it describes.

## Versions and releases

Version numbers follow [docs/ng/versioning.md](docs/ng/versioning.md). The version is defined once, in `bootstrap.php`.

A release is made by pushing the tag `v<version>`: the workflow `.github/workflows/release.yml` builds the packages from the tagged tree and publishes them with the notes in `.github/release-notes/<version>.md`. Do not push a version tag unless the owner of the repository asks for the release. Before the tag, build the packages with `scripts/build-ng-packages.sh` from the committed tree and test the update package itself with `tests/dropin-upgrade-test.sh` and the full package with `tests/fresh-install-test.sh`.

## What to work on

[docs/ng/roadmap.md](docs/ng/roadmap.md) lists the capabilities NG is to have and the steps by which one is built. Keep it current: a row changes in the commit that changes the capability.

## Tests

[docs/ng/architecture.md](docs/ng/architecture.md#run-the-tests) lists the tests and their commands. Run the suite of the classic components on a clean checkout.
