#!/bin/bash
# A new site from the full package, as docs/ng/install.md describes it:
# unpack, import a starting site, write config.php, request the homepage,
# sign in, run the update.
#
#   tests/fresh-install-test.sh FULL_PACKAGE.zip [SEED.sql]
#
# Needs php, the mariadb client and a local server; database user from
# U5CMS_TEST_USER / U5CMS_TEST_PASSWORD (default root without password).
set -u
ZIP="$(realpath "$1")"; SEED="${2:-u5standard.sql}"
DBUSER="${U5CMS_TEST_USER:-root}"; DBPASS="${U5CMS_TEST_PASSWORD:-}"
WORK="$(mktemp -d)"; DB="u5fresh_$$"
# A port that is free now, and below 32768: from there on a system hands ports out for outgoing connections,
# and a server that finds its port taken by one of them fails to start.
for _ in $(seq 1 50); do PORT=$((20000 + RANDOM % 10000)); (exec 3<>"/dev/tcp/127.0.0.1/$PORT") 2>/dev/null || break; done
B="http://127.0.0.1:$PORT"
sql() { mariadb -N -u"$DBUSER" ${DBPASS:+-p"$DBPASS"} -h127.0.0.1 "$@"; }
cleanup() { [ -n "${PID:-}" ] && kill "$PID" 2>/dev/null; sql -e "DROP DATABASE IF EXISTS $DB" 2>/dev/null; rm -rf "$WORK"; }
fail() { echo "FAIL: $*"; cleanup; exit 1; }
( cd "$WORK" && unzip -q "$ZIP" ) || fail "unpack"
for f in index.php u5/index.php u5admin r/runonce.php config.php.sample "$SEED"; do [ -e "$WORK/$f" ] || fail "the package has no $f"; done
[ -e "$WORK/config.php" ] && fail "the package brings a config.php"
sql -e "CREATE DATABASE $DB" && sql "$DB" < "$WORK/$SEED" || fail "import of $SEED"
sed -e "s/'ENTERDATABASEUSERNAMEHERE'/'$DBUSER'/;s/'ENTERDATABASEPASSWORDHERE'/'$DBPASS'/;s/'ENTERDATABASENAMEHERE'/'$DB'/;s/\$host= 'localhost'/\$host= '127.0.0.1'/" "$WORK/config.php.sample" > "$WORK/config.php"
php -S "127.0.0.1:$PORT" -t "$WORK" > "$WORK/server.log" 2>&1 & PID=$!
# Wait until the server answers (on a busy machine one second is not always enough).
for _ in $(seq 1 40); do curl -s -o /dev/null "http://127.0.0.1:$PORT/favicon.ico" && break; sleep 0.25; done
CODE="$(curl -s -o "$WORK/home.html" -w '%{http_code}' "$B/")"
[ "$CODE" = 200 ] && grep -q '<title>' "$WORK/home.html" || fail "homepage (HTTP $CODE; $(tail -1 "$WORK/server.log" | cut -c1-200))"
grep -q 'u5CMS NG' "$WORK/home.html" || fail "the homepage does not come from NG"
curl -s -c "$WORK/jar" -o /dev/null --data-urlencode "u=Temp" --data-urlencode "p=FirstPassword7" "$B/loginsave.php?u=u5admin"
curl -s -b "$WORK/jar" "$B/u5/api.php?a=boot" | grep -q '"updatePending":true' || fail "the backend does not report the waiting update"
[ "$(curl -s -b "$WORK/jar" -o "$WORK/update.html" -w '%{http_code}' "$B/u5admin/zr.php")" = 200 ] || fail "update"
grep -q 'migration steps, 0 with errors' "$WORK/update.html" || fail "the update reports errors: $(grep -o '<!-- u5CMS NG[^>]*-->' "$WORK/update.html")"
[ -f "$WORK/r/runonce.php" ] && fail "runonce.php was not removed"
[ "$(sql -e "SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA='$DB' AND ENGINE<>'InnoDB'")" = 0 ] || fail "tables are not InnoDB"
curl -s "$B/" | grep -q '<html class="u5r"' || fail "the site is not responsive after the update"
curl -s -b "$WORK/jar" "$B/u5/api.php?a=boot" | grep -q '"updatePending":false' || fail "the backend still reports an update"
grep -qi 'fatal\|warning\|deprecated' "$WORK/server.log" && fail "PHP messages: $(grep -i 'fatal\|warning\|deprecated' "$WORK/server.log" | head -3)"
echo "PASS: new site from $(basename "$ZIP") with $SEED: $(grep -o 'NG [^:]*: [0-9]* migration steps, 0 with errors' "$WORK/update.html")"
cleanup
