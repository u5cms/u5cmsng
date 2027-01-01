<?php
/*
 * The site check (src/Admin/SiteCheck.php) for references that work by an old address.
 *
 *   php tests/ng-sitecheck-addresses.php SITE_ROOT
 *
 * SITE_ROOT is an installation with u5CMS NG and a working config.php (a
 * scratch copy). The test adds objects whose names start with "zzca" and old
 * addresses for them, appends three entries to the navigation for the time of
 * the run, checks the findings in the classic and in the NG notation, and
 * removes what it added. Its last check compares the site check's summary
 * before and after, in the same notation.
 */
if (PHP_SAPI !== 'cli' || empty($argv[1]) || !is_file($argv[1] . '/bootstrap.php')) { fwrite(STDERR, "usage: php tests/ng-sitecheck-addresses.php SITE_ROOT\n"); exit(2); }
$root = realpath($argv[1]);
chdir($root);
$_SERVER += ['REQUEST_URI' => '/', 'HTTP_HOST' => 'localhost', 'SERVER_NAME' => 'localhost'];
require $root . '/bootstrap.php';

use U5\App;
use U5\Admin\SiteCheck;
use U5\Redirects;
use U5\Syntax\Source;

$app = App::get(); $db = $app->db();
$pass = $fail = 0;
$check = function ($ok, $what, $detail = '') use (&$pass, &$fail) {
    if ($ok) { $pass++; echo "PASS $what\n"; } else { $fail++; echo "FAIL $what " . (is_string($detail) ? $detail : json_encode($detail)) . "\n"; }
};
$create = "CREATE TABLE IF NOT EXISTS u5ng_redirect (id INT NOT NULL AUTO_INCREMENT, old VARCHAR(64) NOT NULL, target VARCHAR(64) NOT NULL, since INT NOT NULL DEFAULT 0, retired INT NOT NULL DEFAULT 0, "
    . "PRIMARY KEY (id), KEY old (old), KEY target (target)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin";     // as u5RedirectTable() makes it
$hadRedirects = $db->tableExists('u5ng_redirect');
$hadTable = $db->tableExists(Source::TABLE);
$hadNotation = $db->tableExists('u5ng_meta') ? $db->value("SELECT v FROM u5ng_meta WHERE k='notation'") : null;
$nav = $db->one("SELECT content_1 FROM resources WHERE name='navigation' AND deleted!=1");
$notation = function (string $to) use ($db, $app) {
    $db->exec("REPLACE INTO u5ng_meta (k, v) VALUES ('notation', ?)", [$to]); Source::forget();
    if ($to === 'ng') { Source::createTable($app); Source::sync($app); }
};
$clean = function () use ($db, $nav) {
    $db->exec("DELETE FROM resources WHERE name LIKE 'zzca%'");
    if ($db->tableExists('u5ng_redirect')) $db->exec("DELETE FROM u5ng_redirect WHERE old LIKE 'zzca%'");
    if ($db->tableExists('u5ng_source')) $db->exec("DELETE FROM u5ng_source WHERE name LIKE 'zzca%'");
    if ($nav) $db->exec("UPDATE resources SET content_1=? WHERE name='navigation' AND deleted!=1", [$nav['content_1']]);
};
$put = function (string $name, string $typ, array $f = []) use ($db) {
    $f += ['content_1' => '', 'title_1' => '', 'hidden' => 0, 'deleted' => 0];
    $cols = array_merge(['name' => $name, 'typ' => $typ, 'lastmut' => time(), 'operator' => 'test'], $f);
    $db->exec('INSERT INTO resources (' . implode(',', array_keys($cols)) . ') VALUES (' . implode(',', array_fill(0, count($cols), '?')) . ')', array_values($cols));
};
$old = fn(string $from, string $to, int $retired = 0) => $db->exec('INSERT INTO u5ng_redirect (old, target, since, retired) VALUES (?, ?, ?, ?)', [$from, $to, time(), $retired]);

$notation('classic');
$clean();
$before = SiteCheck::run($app);
try {
    $db->exec($create);
    // cabin was hut; photo was pic; lodge was inn, and a new inn is offline; barn was shed, and that old address was stopped
    $put('zzcacabin', 'p', ['title_1' => 'The cabin', 'content_1' => 'Open from May.']);
    $put('zzcaphoto', 'i', ['title_1' => 'A photo']);
    $put('zzcalodge', 'p', ['title_1' => 'The lodge', 'content_1' => 'Open all year.']);
    $put('zzcainn', 'p', ['title_1' => 'A new inn', 'content_1' => 'Not ready.', 'hidden' => 1]);
    $put('zzcabarn', 'p', ['title_1' => 'The barn', 'content_1' => 'Hay.']);
    $old('zzcahut', 'zzcacabin'); $old('zzcapic', 'zzcaphoto'); $old('zzcainn', 'zzcalodge'); $old('zzcashed', 'zzcabarn', 1);
    $put('zzcapage', 'p', ['title_1' => 'Where to stay', 'content_1' => "See [zzcahut] and [Stay:zzcahut].\n[zzcapic]\n[The inn:zzcainn]\n[zzcashed]\n[zzcacabin]"]);
    if ($nav) $db->exec("UPDATE resources SET content_1=CONCAT(content_1, ?) WHERE name='navigation' AND deleted!=1", ["\n#[Hut:zzcahut]\n#[Inn:zzcainn]\n#[Shed:zzcashed]\n"]);

    $mine = static fn(array $r) => array_values(array_filter($r['findings'], static fn($f) => str_starts_with($f['object'], 'zzca') || str_contains($f['ref'] . $f['target'], 'zzca')));
    $has = static function (array $list, string $kind, string $object, string $ref, string $target) {
        foreach ($list as $f) if ($f['kind'] === $kind && $f['object'] === $object && $f['ref'] === $ref && $f['target'] === $target) return true;
        return false;
    };
    $kinds = static fn(array $list, string $object) => array_count_values(array_column(array_filter($list, static fn($f) => $f['object'] === $object), 'kind'));
    $onNav = static fn(array $list) => array_values(array_filter($list, static fn($f) => $f['object'] === 'navigation'));

    Redirects::forget();     // this process read the old addresses before it added its own
    $r = SiteCheck::run($app); $found = $mine($r);
    $check($has($found, 'refold', 'zzcapage', '[zzcahut]', 'zzcacabin') && $has($found, 'refold', 'zzcapage', '[Stay:zzcahut]', 'zzcacabin') && $has($found, 'refold', 'zzcapage', '[zzcapic]', 'zzcaphoto'),
        'a link, a link with words and a picture by an old address are each a note that names the object visitors get', $found);
    $check($has($found, 'refwaits', 'zzcapage', '[The inn:zzcainn]', 'zzcalodge') && !array_filter($found, static fn($f) => $f['kind'] === 'offline' && $f['object'] === 'zzcapage'),
        'a link to a name that a new offline page has taken is a warning that names what visitors get until then, not "links to an offline page"', $found);
    $check(!array_filter($found, static fn($f) => in_array($f['kind'], ['gone', 'missing'], true) && in_array($f['target'], ['zzcahut', 'zzcapic', 'zzcainn'], true)), 'none of them is called lost', $found);
    $page = $kinds($found, 'zzcapage'); ksort($page);
    $check($page === ['orphan' => 1, 'refold' => 3, 'refwaits' => 1],
        'the page has these four findings about its references and no other (it is also a page that nothing links to): a reference by the present name is none, and one by a stopped old address is none in the classic notation', $page);
    $check(!array_filter($found, static fn($f) => in_array($f['object'], ['zzcacabin', 'zzcaphoto', 'zzcalodge'], true) && in_array($f['kind'], ['orphan', 'unused'], true)),
        'the three renamed objects count as used, also the one whose old name a new offline page has', $found);
    if ($nav) {
        $check($has($found, 'refold', 'navigation', '#[Hut:zzcahut]', 'zzcacabin') && $has($found, 'refwaits', 'navigation', '#[Inn:zzcainn]', 'zzcalodge'),
            'a navigation entry by an old address is the same note, and one whose name a new offline page has the same warning', $onNav($found));
        $check($has($found, 'navgone', 'navigation', '#[Shed:zzcashed]', 'zzcashed') && !array_filter($found, static fn($f) => in_array($f['kind'], ['navgone', 'navoffline'], true) && in_array($f['target'], ['zzcahut', 'zzcainn'], true)),
            'only the entry by the stopped old address is an entry without a page', $onNav($found));
    }
    $more = []; foreach (['refold', 'refwaits', 'navgone', 'navoffline', 'offline', 'gone'] as $k) $more[$k] = $r['summary'][$k] - $before['summary'][$k];
    $check($more === ['refold' => $nav ? 4 : 3, 'refwaits' => $nav ? 2 : 1, 'navgone' => $nav ? 1 : 0, 'navoffline' => 0, 'offline' => 0, 'gone' => 0],
        'the summary counts them by kind: four notes, two warnings, one entry without a page, and nothing as offline or lost', $more);

    // ---- the new page is made public: it has the name now
    $db->exec("UPDATE resources SET hidden=0 WHERE name='zzcainn'");
    $found = $mine(SiteCheck::run($app));
    $check(!array_filter($found, static fn($f) => $f['kind'] === 'refwaits') && !array_filter($found, static fn($f) => $f['kind'] === 'refold' && $f['target'] === 'zzcalodge'), 'the new page is public: nothing waits any more', $found);
    $db->exec("UPDATE resources SET hidden=1 WHERE name='zzcainn'");

    // ---- the same site in the NG notation, the page written in it: the place is given as the editor writes it
    $notation('ng');
    $ng = "See [[zzcahut]] and [[zzcahut|Stay]].\n![[zzcapic]]\n[[zzcainn|The inn]]\n[[zzcashed]]\n[[zzcacabin]]";
    $classic = Source::converter($app)->toClassic($ng);
    $db->exec("UPDATE resources SET content_1=? WHERE name='zzcapage'", [$classic]);
    Source::write($app, 'zzcapage', 1, $ng, $classic);
    $found = $mine(SiteCheck::run($app)); $page = $kinds($found, 'zzcapage'); $onPage = array_values(array_filter($found, static fn($f) => $f['object'] === 'zzcapage'));
    $check($has($found, 'refold', 'zzcapage', '[[zzcahut]]', 'zzcacabin') && $has($found, 'refold', 'zzcapage', '[[zzcahut|Stay]]', 'zzcacabin') && $has($found, 'refold', 'zzcapage', '![[zzcapic]]', 'zzcaphoto')
        && $has($found, 'refwaits', 'zzcapage', '[[zzcainn|The inn]]', 'zzcalodge') && ($page['refold'] ?? 0) === 3 && ($page['refwaits'] ?? 0) === 1,
        'NG notation: the same findings, each once, with the reference as the editor wrote it', $onPage);
    $check(!array_filter($found, static fn($f) => in_array($f['kind'], ['gone', 'missing', 'offline'], true) && in_array($f['target'], ['zzcahut', 'zzcapic', 'zzcainn'], true))
        && $has($found, 'missing', 'zzcapage', '[[zzcashed]]', 'zzcashed'),
        'NG notation: none of them is called lost or offline; the reference by the stopped old address is a reference to nothing', $onPage);
} finally {
    $clean();
    if (!$hadRedirects) $db->exec('DROP TABLE IF EXISTS u5ng_redirect');     // only a table this test made itself
    Redirects::forget();
}
// the site as it was found, measured in the notation of the first measurement; then its own notation again
$notation('classic');
$after = SiteCheck::run($app);
if ($hadNotation === null || $hadNotation === false) $db->exec("DELETE FROM u5ng_meta WHERE k='notation'"); else $db->exec("REPLACE INTO u5ng_meta (k, v) VALUES ('notation', ?)", [$hadNotation]);
if (!$hadTable) $db->exec('DROP TABLE IF EXISTS ' . Source::TABLE);     // only a table this test made itself
Source::forget();
$check($after['summary'] === $before['summary'], 'after the test the site check counts what it counted before it', [$before['summary'], $after['summary']]);
echo "--- $pass passed, $fail failed ---\n";
exit($fail ? 1 : 0);
