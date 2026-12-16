#!/bin/bash
# End-to-end "copy over and log in" test.
#
#   tests/dropin-upgrade-test.sh CLASSIC_TREE NG_TREE [WORKDIR]
#   U5_DROPIN_SEED=u5conference.sql tests/dropin-upgrade-test.sh ...   (the conference seed)
#   U5_DROPIN_PACKAGE=/path/to/unpacked-update-zip tests/dropin-upgrade-test.sh ...   (test the package itself)
#   U5_DROPIN_MOBILE=custom ...        (a site with its own mobile styles)
#   U5_DROPIN_BROWSER=1 ...            (adds tests/ng-responsive-browser.py; needs Playwright)
#   U5_DROPIN_WEBKIT=1 ...             (adds tests/ng-responsive-webkit.py; needs WebKitGTK, python3-gi, xvfb)
#   U5_DROPIN_KEEP=1 ...               (keep servers and database after a failure)
#
# 1. Installs the classic release into WORKDIR with its standard database
#    (plus the compatibility corpus), lets its own runonce.php run and records
#    every visitor page.
# 2. Copies the NG tree over the installation the way a site owner does:
#    everything except config.php and the site's own r/ content, but including
#    r/runonce.php.
# 3. Signs in to the classic backend entry point (u5admin/zr.php), which runs
#    r/runonce.php, and checks: runonce removed, no query errors, tables
#    converted, update report written, config.php untouched.
# 4. Compares every visitor page with the recording (tests/compare-frontend.py
#    normalisation) and runs runonce a second time.
set -u
CLASSIC="${1:?classic tree}"; NG="${2:?ng tree}"; WORK="${3:-/tmp/u5-dropin}"
DB="u5dropin_$$"; PORT_A=$((20000 + RANDOM % 5000)); PORT_B=$((PORT_A + 1))
DBUSER="${U5CMS_TEST_USER:-u5t}"; DBPASS="${U5CMS_TEST_PASSWORD-}"
fail() { echo "FAIL: $*"; [ -n "${U5_DROPIN_KEEP:-}" ] && { echo "kept: $WORK (servers $PID_A $PID_B, database $DB)"; exit 1; }; cleanup; exit 1; }
cleanup() { [ -n "${PID_A:-}" ] && kill "$PID_A" 2>/dev/null; [ -n "${PID_B:-}" ] && kill "$PID_B" 2>/dev/null; mariadb -u"$DBUSER" ${DBPASS:+-p"$DBPASS"} -h127.0.0.1 -e "DROP DATABASE IF EXISTS $DB" 2>/dev/null; }
sql() { mariadb -N -u"$DBUSER" ${DBPASS:+-p"$DBPASS"} -h127.0.0.1 "$DB" -e "$1"; }

rm -rf "$WORK"; mkdir -p "$WORK"
cp -r "$CLASSIC" "$WORK/site"; rm -rf "$WORK/site/.git"
mariadb -u"$DBUSER" ${DBPASS:+-p"$DBPASS"} -h127.0.0.1 -e "CREATE DATABASE $DB CHARACTER SET utf8mb3" || fail "create database"
mariadb -u"$DBUSER" ${DBPASS:+-p"$DBPASS"} -h127.0.0.1 "$DB" < "$CLASSIC/${U5_DROPIN_SEED:-u5standard.sql}" || fail "load seed"
iconv -f utf-8 -t cp1252 "$NG/tests/fixtures/corpus.sql" | mariadb --default-character-set=latin1 -u"$DBUSER" ${DBPASS:+-p"$DBPASS"} -h127.0.0.1 "$DB" || fail "load corpus"
sed -e "s/'ENTERDATABASEUSERNAMEHERE'/'$DBUSER'/;s/'ENTERDATABASEPASSWORDHERE'/'$DBPASS'/;s/'ENTERDATABASENAMEHERE'/'$DB'/;s/\$host= 'localhost'/\$host= '127.0.0.1'/" "$CLASSIC/config.php.sample" > "$WORK/site/config.php"
CONFIG_SUM=$(sha256sum "$WORK/site/config.php" | cut -d' ' -f1)

login() {  # base url, cookie jar
  curl -s -c "$2" -o /dev/null --data-urlencode "u=Temp" --data-urlencode "p=FirstPassword7" "$1/loginsave.php?u=u5admin" || fail "login"
}
( cd "$WORK/site" && exec php -S 127.0.0.1:$PORT_A >"$WORK/classic.log" 2>&1 ) & PID_A=$!
sleep 1
login "http://127.0.0.1:$PORT_A" "$WORK/jar-a"
curl -s -b "$WORK/jar-a" "http://127.0.0.1:$PORT_A/u5admin/zr.php" > "$WORK/classic-zr.html"
[ -f "$WORK/site/r/runonce.php" ] && fail "classic runonce did not run (login failed?)"
echo "classic installation ready ($(sql 'SELECT COUNT(*) FROM resources') resources, engine $(sql "SELECT ENGINE FROM information_schema.TABLES WHERE TABLE_SCHEMA='$DB' AND TABLE_NAME='resources'"))"

# U5_DROPIN_MOBILE=custom: the site changed its mobile script (threshold and styles) before the update.
if [ "${U5_DROPIN_MOBILE:-}" = custom ]; then
  sql "UPDATE resources SET content_1=REPLACE(REPLACE(content_1,'narrowerthan = 1000','narrowerthan = 900'),'style.height = \\'90px\\'','style.height = \\'120px\\'') WHERE name='jsmobilespecific'"
  [ "$(sql "SELECT COUNT(*) FROM resources WHERE name='jsmobilespecific' AND content_1 LIKE '%narrowerthan = 900%' AND content_1 LIKE '%120px%'")" = 1 ] || fail "custom mobile script not set"
  echo "custom mobile script: threshold 900, header 120px"
fi

# Keep a pristine copy to compare against, then copy NG over the installation.
cp -r "$WORK/site" "$WORK/classic"
kill "$PID_A"; wait "$PID_A" 2>/dev/null
( cd "$WORK/classic" && exec php -S 127.0.0.1:$PORT_A >"$WORK/classic.log" 2>&1 ) & PID_A=$!
if [ -n "${U5_DROPIN_PACKAGE:-}" ]; then
  # An unpacked update package is copied exactly as it is.
  ( cd "$U5_DROPIN_PACKAGE" && tar -cf - . ) | ( cd "$WORK/site" && tar -xf - ) || fail "copy over"
  RUNONCE="$U5_DROPIN_PACKAGE/r/runonce.php"
else
  ( cd "$NG" && tar --exclude=.git --exclude=./config.php --exclude='./r/*' --exclude=./tests --exclude=./temp --exclude='./fileversions/u5ng-backup-*' -cf - . ) | ( cd "$WORK/site" && tar -xf - ) || fail "copy over"
  RUNONCE="$NG/r/runonce.php"
  cp "$RUNONCE" "$WORK/site/r/runonce.php"
fi
( cd "$WORK/site" && exec php -S 127.0.0.1:$PORT_B >"$WORK/ng.log" 2>&1 ) & PID_B=$!
sleep 1

# NG include files and the update script have no address of their own: an
# anonymous request must not start a migration.
cp "$RUNONCE" "$WORK/site/r/runonce.php"
for f in r/runonce.php src/Migrate/runonce-post.php src/Migrate/runonce-pre.php src/run-pieces.php src/classic-input.php src/entry/backend-api.php bootstrap.php; do
  code=$(curl -s -o "$WORK/direct.txt" -w '%{http_code}' "http://127.0.0.1:$PORT_B/$f")
  [ "$code" = 404 ] && [ ! -s "$WORK/direct.txt" ] || fail "direct request for $f answered $code"
done
[ "$(sql "SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA='$DB' AND TABLE_NAME LIKE 'u5ng\\_%'")" = 0 ] || fail "a direct request started the migration"
[ -f "$WORK/site/r/runonce.php" ] || fail "a direct request consumed runonce.php"
echo "direct requests for include files: 404, nothing started"

# A server on PHP older than 8.2, simulated by raising the number the gate
# compares with: the installation must stay classic in every respect, and
# complete the NG update when the gate opens and runonce.php is supplied again.
GATED="index.php authuser.php sendintranetlogin.php r/runonce.php src/php-gate.php"
mkdir -p "$WORK/gate-backup/r" "$WORK/gate-backup/src"
for f in $GATED; do cp "$WORK/site/$f" "$WORK/gate-backup/$f"; sed -i 's/80200/990000/g' "$WORK/site/$f"; done
login "http://127.0.0.1:$PORT_B" "$WORK/jar-b"
code=$(curl -s -b "$WORK/jar-b" -o "$WORK/old-zr.html" -w '%{http_code}' "http://127.0.0.1:$PORT_B/u5admin/zr.php")
[ "$code" = 200 ] || fail "older PHP: zr.php returned $code"
grep -q "Query did not work!\|Query failed!" "$WORK/old-zr.html" && fail "older PHP: query error in update output"
grep -q "u5CMS NG needs PHP 8.2" "$WORK/old-zr.html" || fail "older PHP: update output does not say that NG stays off"
[ -f "$WORK/site/r/runonce.php" ] && fail "older PHP: runonce.php not removed"
[ "$(sql "SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA='$DB' AND TABLE_NAME LIKE 'u5ng\\_%'")" = 0 ] || fail "older PHP: NG tables were created"
[ "$(sql "SELECT ENGINE FROM information_schema.TABLES WHERE TABLE_SCHEMA='$DB' AND TABLE_NAME='resources'")" = MyISAM ] || fail "older PHP: tables were converted"
ls "$WORK/site/fileversions"/u5ng-backup-* >/dev/null 2>&1 && fail "older PHP: a backup was written"
for f in u5/ u5/api.php?a=boot u5/preview.php; do
  curl -s -b "$WORK/jar-b" "http://127.0.0.1:$PORT_B/$f" | grep -q "u5CMS NG needs PHP 8.2" || fail "older PHP: $f does not explain itself"
done
curl -s "http://127.0.0.1:$PORT_B/index.php?c=start&l=de" | grep -qi '<meta charset="UTF-8"' && fail "older PHP: visitor pages come from NG"
python3 "$NG/tests/compare-frontend.py" "http://127.0.0.1:$PORT_A" "http://127.0.0.1:$PORT_B" --db "$DB" --dbuser "$DBUSER" --show 12 --exact || fail "older PHP: visitor pages differ"
python3 "$NG/tests/compare-frontend.py" "http://127.0.0.1:$PORT_A" "http://127.0.0.1:$PORT_B" --db "$DB" --dbuser "$DBUSER" --login "Temp:FirstPassword7" --show 12 --exact || fail "older PHP: signed-in pages differ"
for f in $GATED; do [ "$f" = r/runonce.php ] || cp "$WORK/gate-backup/$f" "$WORK/site/$f"; done
sleep 3   # PHP's opcode cache looks at a changed file again after opcache.revalidate_freq (2 seconds)
echo "older PHP (simulated): classic upgrade only, pages unchanged, NG backend explains itself"

for run in 1 2; do
  cp "$RUNONCE" "$WORK/site/r/runonce.php"
  login "http://127.0.0.1:$PORT_B" "$WORK/jar-b"
  code=$(curl -s -b "$WORK/jar-b" -o "$WORK/ng-zr-$run.html" -w '%{http_code}' "http://127.0.0.1:$PORT_B/u5admin/zr.php")
  [ "$code" = 200 ] || fail "zr.php returned $code (run $run)"
  grep -q "Query did not work!\|Query failed!" "$WORK/ng-zr-$run.html" && fail "query error in update output (run $run)"
  [ -f "$WORK/site/r/runonce.php" ] && fail "runonce.php not removed (run $run)"
  grep -q "u5CMS NG .* migration steps, 0 with errors" "$WORK/ng-zr-$run.html" || fail "NG migrations reported errors (run $run): $(grep -o '<!-- u5CMS NG[^>]*-->' "$WORK/ng-zr-$run.html")"
done
[ "$(sha256sum "$WORK/site/config.php" | cut -d' ' -f1)" = "$CONFIG_SUM" ] || fail "config.php changed"
BAD=$(sql "SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA='$DB' AND TABLE_NAME IN ('resources','formdata','accounts','inserts','resources_log','languages') AND (ENGINE!='InnoDB' OR TABLE_COLLATION!='utf8mb4_general_ci')")
[ "$BAD" = 0 ] || fail "$BAD core tables not converted"
ls "$WORK/site/fileversions"/u5ng-backup-*.sql* >/dev/null 2>&1 || fail "no backup written"
[ "$(ls "$WORK/site/fileversions"/u5ng-backup-*.sql* | wc -l)" = 1 ] || fail "second run wrote another backup (not idempotent)"
sql "SELECT v FROM u5ng_meta WHERE k='version'" | grep -q . || fail "version not recorded"
echo "update ran twice: tables InnoDB/utf8mb4, one backup, report stored, config untouched"

# Small screens: the update translated the site's mobile script into the object
# cssresponsive; NG pages no longer load the script, the classic template still names it.
head -c 300 "$WORK/site/r/cssresponsive.css" | grep -q "u5ng-responsive: on" || fail "r/cssresponsive.css missing or not switched on"
[ "$(sql "SELECT COUNT(*) FROM resources WHERE name='cssresponsive' AND typ='c' AND deleted=0")" = 1 ] || fail "object cssresponsive missing or duplicated by the second run"
[ "$(sql "SELECT COUNT(*) FROM resources_log WHERE name='cssresponsive'")" = 1 ] || fail "second run wrote another version of cssresponsive"
grep -q "jsmobilespecific" "$WORK/site/r/htmltemplate.css" || fail "the template was changed"
curl -s "http://127.0.0.1:$PORT_B/index.php?c=&l=de" > "$WORK/page-b.html"
grep -q '<html class="u5r"' "$WORK/page-b.html" || fail "NG page is not responsive"
grep -q 'id="u5r-nav"' "$WORK/page-b.html" || fail "NG page has no navigation bar"
grep -q 'src="r/jsmobilespecific' "$WORK/page-b.html" && fail "NG page still loads the classic mobile script"
if [ "${U5_DROPIN_MOBILE:-}" = custom ]; then
  grep -q "breakpoint: 899px" "$WORK/site/r/cssresponsive.css" && grep -q "height: 120px !important" "$WORK/site/r/cssresponsive.css" || fail "custom mobile styles were not translated"
  echo "custom mobile script: translated with breakpoint 899px"
fi
echo "responsive layout: object cssresponsive written once and switched on, template untouched"

python3 "$NG/tests/compare-frontend.py" "http://127.0.0.1:$PORT_A" "http://127.0.0.1:$PORT_B" --db "$DB" --dbuser "$DBUSER" --show 12 || fail "visitor pages differ"
# The same pages signed in (protected and intranet pages, SELF and authuser selections, edit corner state).
python3 "$NG/tests/compare-frontend.py" "http://127.0.0.1:$PORT_A" "http://127.0.0.1:$PORT_B" --db "$DB" --dbuser "$DBUSER" --login "Temp:FirstPassword7" --show 12 || fail "signed-in pages differ"
# Special pages, fallbacks and request-driven DAT selection.
# The classic line changed its search script after 12.9.5; search pages are compared only from the same release.
SEARCHES="c=_search&l=de&q=Schuh c=_search&l=de&q=Shcuh c=_search&l=en&q=Gotthard,Tunnel "
grep -q "u5CMS version $(grep -o 'u5CMS version [0-9.]*' "$NG/index-classic.php" | cut -d' ' -f3) " "$CLASSIC/index.php" || { SEARCHES=""; echo "older release: search pages not compared"; }
[ -n "${U5_DROPIN_SEED:-}" ] || python3 "$NG/tests/compare-frontend.py" "http://127.0.0.1:$PORT_A" "http://127.0.0.1:$PORT_B" --show 12 --queries "${SEARCHES}c=_sitemap&l=de c=_sitemap&l=fr c=_login&l=fr c=&l=de l=en c=doesnotexist&l=de c=zzdat&l=de&id=102 c=zzdat&l=de&notes=staff&sort=ORDER%20BY%20id%20DESC c=start&l=de&q=Schuh c=start c=start&l=2 c=gotthard&l=xx c=news c=navigation&l=de n=formular&l=en" || fail "special requests differ"
# One step back: with fileversions/u5ng-off.txt the classic front controller
# answers again, on the converted database.
touch "$WORK/site/fileversions/u5ng-off.txt"
curl -s "http://127.0.0.1:$PORT_B/index.php?c=start&l=de" | grep -qi '<meta charset="UTF-8"' && fail "switch file: visitor pages still come from NG"
python3 "$NG/tests/compare-frontend.py" "http://127.0.0.1:$PORT_A" "http://127.0.0.1:$PORT_B" --db "$DB" --dbuser "$DBUSER" --show 12 --exact || fail "switch file: visitor pages differ"
python3 "$NG/tests/compare-frontend.py" "http://127.0.0.1:$PORT_A" "http://127.0.0.1:$PORT_B" --db "$DB" --dbuser "$DBUSER" --login "Temp:FirstPassword7" --show 12 --exact || fail "switch file: signed-in pages differ"
rm "$WORK/site/fileversions/u5ng-off.txt"
curl -s "http://127.0.0.1:$PORT_B/index.php?c=start&l=de" | grep -qi '<meta charset="UTF-8"' || fail "switch file removed: NG does not answer"
echo "switch file: classic pages on the converted database, NG again after removing it"
php "$NG/tests/ng-responsive-migration.php" "$WORK/site" > "$WORK/responsive-migration.txt" 2>&1 || { cat "$WORK/responsive-migration.txt"; fail "responsive-layout step scenarios"; }
tail -1 "$WORK/responsive-migration.txt" | sed 's/^---/responsive-layout step scenarios:/; s/ ---$//'
# With U5_DROPIN_BROWSER=1 (needs Playwright): every page at ten widths, pixel
# comparison of wide windows with the untouched classic copy, navigation without JavaScript.
if [ -n "${U5_DROPIN_BROWSER:-}" ]; then
  python3 "$NG/tests/ng-responsive-browser.py" "http://127.0.0.1:$PORT_B" "http://127.0.0.1:$PORT_A" --db "$DB" --dbuser "$DBUSER" > "$WORK/responsive-browser.txt" 2>&1 || { grep -v '^PASS' "$WORK/responsive-browser.txt"; fail "responsive layout in the browser"; }
  grep '^---' "$WORK/responsive-browser.txt" | sed 's/^---/responsive layout in the browser:/; s/ ---$//'
fi
# With U5_DROPIN_WEBKIT=1 (needs WebKitGTK, python3-gi and xvfb): the same questions in a second browser engine.
if [ -n "${U5_DROPIN_WEBKIT:-}" ]; then
  xvfb-run -a -s "-screen 0 1920x1400x24" python3.12 "$NG/tests/ng-responsive-webkit.py" "http://127.0.0.1:$PORT_B" "http://127.0.0.1:$PORT_A" --db "$DB" --dbuser "$DBUSER" > "$WORK/responsive-webkit.txt" 2>&1 || { grep -v '^PASS' "$WORK/responsive-webkit.txt" | tail -20; fail "responsive layout in WebKit"; }
  grep '^---' "$WORK/responsive-webkit.txt" | sed 's/^---/responsive layout in WebKit:/; s/ ---$//'
fi
cleanup
echo "PASS: drop-in upgrade"
