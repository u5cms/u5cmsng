# Working in this repository

This repository is u5CMS NG. It is an independent project with its own branches, releases and issues. Keep references to other repositories out of NG, except for the link to the u5CMS Classic handbook in the version selector in `README.md` and `docs/README.md`.

## Writing

Write the handbook, release notes, commit messages and comments in British English. Keep literal interface labels, identifiers and code as they are. Use invented examples and reserved domains (`example.org`); never name a customer, an installation or a person.

State what was verified and how. A figure in the handbook comes from a test run of the version it describes.

## Versions and releases

Version numbers follow [docs/ng/versioning.md](docs/ng/versioning.md). The version is defined once, in `bootstrap.php`.

A release is made by pushing the tag `v<version>`: the workflow `.github/workflows/release.yml` builds the packages from the tagged tree and publishes them with the notes in `.github/release-notes/<version>.md`. Do not push a version tag unless the owner of the repository asks for the release. Before the tag, build the packages with `scripts/build-ng-packages.sh` from the committed tree and test the update package itself with `tests/dropin-upgrade-test.sh` and the full package with `tests/fresh-install-test.sh`.

## What to work on

NG is a product of its own, not a rebuild of classic u5CMS. Anything may be solved differently and better, as long as the update (`r/runonce.php`) converts an existing installation and a test proves the conversion. Before each round of work, ask what an editor, an administrator or a developer would miss if they had to go back, and build that.

NG must be able to do everything classic u5CMS is documented to do, equally well or better, and everything on the roadmap. [docs/ng/parity.md](docs/ng/parity.md) is the list by which the first is checked; a row is closed only by a test or a recorded exercise. [docs/ng/roadmap.md](docs/ng/roadmap.md) lists the capabilities NG is to have beyond that and the steps by which one is built. Keep it current: a row changes in the commit that changes the capability.

## Tests

[docs/ng/architecture.md](docs/ng/architecture.md#run-the-tests) lists the tests and their commands. Run the suite of the classic components on a clean checkout.
