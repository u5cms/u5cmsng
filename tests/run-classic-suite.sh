#!/bin/bash
# Run the non-browser release tests of the classic line against a source tree.
#
#   tests/run-classic-suite.sh [TREE] [RESULT_FILE]
#
# The list mirrors .github/workflows/stable-release.yml. It is used to prove
# that u5CMS NG, copied over a classic installation, keeps every classic
# contract: run it once on the untouched 12.10.x tree (baseline) and once on
# the NG tree, then compare the two result files.
TREE="${1:-$(cd "$(dirname "$0")/.." && pwd)}"
OUT="${2:-/tmp/u5-suite-$(basename "$TREE").txt}"
export U5CMS_TEST_PORT="${U5CMS_TEST_PORT:-3306}" U5CMS_TEST_DB="${U5CMS_TEST_DB:-test}"
export U5CMS_TEST_USER="${U5CMS_TEST_USER:-u5t}" U5CMS_TEST_PASSWORD="${U5CMS_TEST_PASSWORD-}"
export U5_TEST_PHP="${U5_TEST_PHP:-php}" U5CMS_RENAME_AUDIT=1
cd "$TREE" || exit 2
: > "$OUT"
run() {  # name, command...
  local name="$1"; shift
  local log="/tmp/u5-suite-log-$(basename "$TREE")-$(echo "$name" | tr -c 'A-Za-z0-9._-' '_').log"
  local start=$(date +%s)
  if timeout "${U5_SUITE_TIMEOUT:-900}" "$@" >"$log" 2>&1; then r=PASS; else r="FAIL($?)"; fi
  echo "$r $name $(( $(date +%s) - start ))s" | tee -a "$OUT"
}
for t in background-work-regression indexer-batch-regression index-update-notice search-unicode-decoder-regression \
         search-legacy-memory-regression search-legacy-html-regression search-legacy-database-regression onlymine-domain \
         rename-regression international-email login-host-regression trusted-device-regression \
         trusted-device-database-regression trusted-device-rollout-regression; do
  run "$t.php" php "tests/$t.php"
done
run "search-legacy-database-regression(si)" php tests/search-legacy-database-regression.php u5sys._searchsi.php
run keep-filename.php php tests/keep-filename.php
for t in file-redirect-timestamp public-file-http; do run "$t.py" python3 "tests/$t.py"; done
run metadata-language-links-regression.php php tests/metadata-language-links-regression.php
run documentation-ownership.php php tests/documentation-ownership.php
run background-runner-regression.cjs node tests/background-runner-regression.cjs
for t in indexer-crash-regression indexer-database-lock-regression indexer-http-regression reset-recovery trx-view-regression; do
  run "$t.py" python3 "tests/$t.py"
done
run backend-saml-return-url.cjs node tests/backend-saml-return-url.cjs
run login-return-corpus.cjs node tests/login-return-corpus.cjs
for t in lock-permissions-regression provision-regression provision-http index-save-regression resource-activity-regression \
         rename-packet-regression backup-write-regression backup-restore-default-regression; do
  run "$t.py" python3 "tests/$t.py"
done
U5CMS_INDEX_SOURCE_ROOT="$PWD" U5_AUDIT_EXPECT_HTTP=200 run audit-save-during-index.py python3 tests/audit-save-during-index.py
for t in evidence-installation; do run "$t.py" python3 "tests/$t.py"; done
run evidence-archive.php php tests/evidence-archive.php
run evidence-codec.mjs node tests/evidence-codec.mjs
U5_FORM_FEEDBACK_DIR="/tmp/u5-form-feedback-$$" run form-evidence-regression.py python3 tests/form-evidence-regression.py
for t in form-version-http-regression formdata-admin-policy-regression runonce-update-regression formdata-csv-regression \
         formdata-list-memory-regression; do
  run "$t.py" python3 "tests/$t.py"
done
run formdata-write-lock-regression.php php tests/formdata-write-lock-regression.php
for t in mail-queue-concurrency-regression mail-failure-regression international-email-smtp form-mail-loopback international-email-native; do
  run "$t.py" python3 "tests/$t.py"
done
run form-evolution-regression.py python3 tests/form-evolution-regression.py
run provision-components-property.php php tests/provision-components-property.php
U5CMS_RENAME_HTTP_ONLY=1 run rename-web-regression.py python3 tests/rename-web-regression.py
echo "--- $(grep -c '^PASS' "$OUT") passed, $(grep -c '^FAIL' "$OUT") failed ---" | tee -a "$OUT"
