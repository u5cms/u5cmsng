#!/bin/bash
# Build the u5CMS NG packages from the committed tree (git HEAD).
#
#   scripts/build-ng-packages.sh [OUTPUT_DIR]
#
#   u5cms-ng-<version>-update.zip   copy over an existing installation, then
#                                   sign in to the backend. Contains
#                                   r/runonce.php and nothing else under r/,
#                                   and none of the files an installation
#                                   owns: config.php, favicon.ico,
#                                   fileversions/, the database seeds.
#   u5cms-ng-<version>-full.zip     a complete tree for a new installation
#                                   (import u5standard.sql or u5conference.sql).
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${1:-$ROOT/temp}"
VERSION="$(sed -n "s/.*define('U5NG_VERSION', '\([^']*\)').*/\1/p" "$ROOT/bootstrap.php")"
[ -n "$VERSION" ] || { echo "version not found"; exit 1; }
mkdir -p "$OUT"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
git -C "$ROOT" archive --format=tar --prefix=full/ HEAD | tar -xf - -C "$WORK"
( cd "$WORK/full" && rm -rf .github tests && rm -f .editorconfig .gitignore )
cp -a "$WORK/full" "$WORK/update"
( cd "$WORK/update"
  find r -mindepth 1 -maxdepth 1 ! -name runonce.php -exec rm -rf {} +
  rm -rf fileversions favicon.ico u5standard.sql u5conference.sql config.php )
rm -f "$OUT/u5cms-ng-$VERSION-update.zip" "$OUT/u5cms-ng-$VERSION-full.zip"
( cd "$WORK/update" && zip -q -r -X "$OUT/u5cms-ng-$VERSION-update.zip" . )
( cd "$WORK/full" && zip -q -r -X "$OUT/u5cms-ng-$VERSION-full.zip" . )
ls -la "$OUT"/u5cms-ng-"$VERSION"-*.zip
