# Working in this repository

This repository is u5CMS NG. It is a project of its own: it has no branch, release or issue in common with any other repository, and nothing here refers to one.

## Writing

Write the handbook, release notes, commit messages and comments in British English. Keep literal interface labels, identifiers and code as they are. Use invented examples and reserved domains (`example.org`); never name a customer, an installation or a person.

State what was verified and how. A figure in the handbook comes from a test run of the version it describes.

## Versions and releases

Version numbers follow [docs/ng/versioning.md](docs/ng/versioning.md). The version is defined once, in `bootstrap.php`.

Do not create a tag or a release unless the owner of the repository asks for it. Build packages with `scripts/build-ng-packages.sh` from a committed tree, and test the update package itself with `tests/dropin-upgrade-test.sh` before it is handed to anyone.

## Tests

[docs/ng/architecture.md](docs/ng/architecture.md#run-the-tests) lists the tests and their commands. Run the suite of the classic components on a clean checkout.
