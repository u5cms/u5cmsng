<?php
/*
 * The site check (src/Admin/SiteCheck.php) on an installed site.
 *
 *   php tests/ng-sitecheck.php SITE_ROOT
 *
 * SITE_ROOT is an installation with u5CMS NG and a working config.php (a
 * scratch copy). The test adds objects whose names start with "zzck", runs
 * the check, compares the findings and removes its objects again.
 */
if (PHP_SAPI !== 'cli' || empty($argv[1]) || !is_file($argv[1] . '/bootstrap.php')) { fwrite(STDERR, "usage: php tests/ng-sitecheck.php SITE_ROOT\n"); exit(2); }
$root = realpath($argv[1]);
chdir($root);
$_SERVER += ['REQUEST_URI' => '/', 'HTTP_HOST' => 'localhost', 'SERVER_NAME' => 'localhost'];
require $root . '/bootstrap.php';

use U5\App;
use U5\Admin\SiteCheck;

$app = App::get(); $db = $app->db();
$pass = $fail = 0;
$check = function ($ok, $what, $detail = '') use (&$pass, &$fail) {
    if ($ok) { $pass++; echo "PASS $what\n"; } else { $fail++; echo "FAIL $what " . (is_string($detail) ? $detail : json_encode($detail)) . "\n"; }
};
$slots = $app->site()->activeSlots(); $codes = $app->site()->codes();
$second = $slots[1] ?? null;

$clean = function () use ($db, $root) {
    $db->exec("DELETE FROM resources WHERE name LIKE 'zzck%'");
    if ($db->tableExists('resources_log')) $db->exec("DELETE FROM resources_log WHERE name LIKE 'zzck%'");
    if ($db->tableExists('u5ng_source')) $db->exec("DELETE FROM u5ng_source WHERE name LIKE 'zzck%'");
    foreach (glob($root . '/r/zzck*') ?: [] as $d) { array_map('unlink', glob($d . '/*') ?: []); @rmdir($d); }
};
$put = function (string $name, string $typ, array $f = []) use ($db) {
    $f += ['content_1' => '', 'title_1' => '', 'hidden' => 0, 'deleted' => 0];
    $cols = array_merge(['name' => $name, 'typ' => $typ, 'lastmut' => time(), 'operator' => 'test'], $f);
    $db->exec('INSERT INTO resources (' . implode(',', array_keys($cols)) . ') VALUES (' . implode(',', array_fill(0, count($cols), '?')) . ')', array_values($cols));
};
$nav = $db->one("SELECT content_1 FROM resources WHERE name='navigation' AND deleted!=1");
$before = SiteCheck::run($app);
$clean();
try {
    $put('zzckpage', 'p', ['title_1' => 'Check page', 'content_1' => "Text [see this:zzckdeleted] and [zzcktrash] and [b]bold[/] and [not a name!] and [word:zzcknever].\n"
        . "[zzckimage] [zzckimagealt] [here:zzckoffline] [\$\$\$:zzckincluded] [zzckdoc]\n[h:]<a href=\"?c=zzckhtml\">[x:zzckdeleted]</a>[:h]"]);
    $put('zzcktrash', 'p', ['deleted' => 1, 'content_1' => 'gone']);
    if ($db->tableExists('resources_log')) $db->exec("INSERT INTO resources_log (name, typ, lastmut) VALUES ('zzckdeleted', 'p', ?)", [time()]);
    $put('zzckimage', 'i');                                         // no file, no title
    $put('zzckimagealt', 'i', ['title_1' => 'A described picture']);
    @mkdir($root . '/r/zzckimagealt'); file_put_contents($root . '/r/zzckimagealt/zzckimagealt_' . $codes[1] . '.jpg', 'x');
    $put('zzckoffline', 'p', ['hidden' => 1, 'content_1' => 'offline page']);
    $put('zzckincluded', 'p', ['hidden' => 1, 'content_1' => 'included text']);
    $put('zzckhtml', 'p', ['title_1' => 'Only linked from HTML', 'content_1' => 'x']);
    $put('zzckdoc', 'd'); @mkdir($root . '/r/zzckdoc'); file_put_contents($root . '/r/zzckdoc/zzckdoc_' . $codes[1] . '.pdf', 'x');
    $put('zzckalone', 'p', ['content_1' => 'nobody links here']);
    $put('zzckunused', 'd'); @mkdir($root . '/r/zzckunused'); file_put_contents($root . '/r/zzckunused/zzckunused_' . $codes[1] . '.pdf', 'x');
    $put('zzcknavpage', 'p', ['content_1' => 'in the navigation, no title']);
    $db->exec("UPDATE resources SET content_1=CONCAT(content_1, ?) WHERE name='navigation' AND deleted!=1",
        ["\n#[Check:zzcknavpage]\n#[Lost:zzckmissing]\n##[Hidden:zzckoffline]\n#[Elsewhere:https://example.org/]"]);

    // forms that send to another page by an address written by hand, and where those names have gone since
    $hadRenames = $db->tableExists('u5ng_redirect');
    if (!$hadRenames) $db->exec("CREATE TABLE u5ng_redirect (id INT NOT NULL AUTO_INCREMENT, old VARCHAR(64) NOT NULL, target VARCHAR(64) NOT NULL, since INT NOT NULL DEFAULT 0, retired INT NOT NULL DEFAULT 0, PRIMARY KEY (id), KEY old (old), KEY target (target)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin");
    $put('zzckform', 'p', ['title_1' => 'Forms', 'content_1' => '[h:]<form action="formsave.php?n=zzckform&l=en"></form><form action="formsave.php?n=zzckfnone&l=en"></form>'
        . '<form action="formsave.php?n=zzckfold&l=en"></form><form action="formsave.php?n=zzckftaken&l=en"></form><form action="formsave.php?n=zzckfsame&l=en"></form>[:h]']);
    foreach (['zzckfnew', 'zzckftaken', 'zzckfmoved', 'zzckfsame'] as $n) $put($n, 'p', ['title_1' => $n, 'content_1' => 'x']);
    $db->exec('INSERT INTO u5ng_redirect (old, target, since, retired) VALUES (?,?,?,0), (?,?,?,?)', ['zzckfold', 'zzckfnew', time(), 'zzckftaken', 'zzckfmoved', time(), time()]);

    $r = SiteCheck::run($app);
    $mine = array_values(array_filter($r['findings'], static fn($f) => str_starts_with($f['object'], 'zzck') || str_starts_with($f['target'], 'zzck')));
    $has = static function (string $kind, string $object, string $target = '', string $ref = '') use ($mine) {
        foreach ($mine as $f) if ($f['kind'] === $kind && $f['object'] === $object && ($target === '' || $f['target'] === $target) && ($ref === '' || $f['ref'] === $ref)) return true;
        return false;
    };
    $count = static fn(string $kind) => count(array_filter($mine, static fn($f) => $f['kind'] === $kind));

    $check($has('gone', 'zzckpage', 'zzckdeleted', '[see this:zzckdeleted]'), 'a link to an object that exists only in the history is reported with its place', $mine);
    $check($has('gone', 'zzckpage', 'zzcktrash', '[zzcktrash]'), 'a reference to an object in the wastebasket is reported');
    $check($count('gone') === 2, 'syntax tokens, plain text in brackets, never-existing names and HTML sections are not reported as lost', $count('gone'));
    $check($has('nofile', 'zzckimage') && !$has('nofile', 'zzckimagealt') && !$has('nofile', 'zzckdoc'), 'media without a file are reported, media with a file are not');
    $check($has('noalt', 'zzckimage', 'zzckpage') && !$has('noalt', 'zzckimagealt'), 'a picture used on a page without alternative text is reported with the page');
    $check($has('offline', 'zzckpage', 'zzckoffline', '[here:zzckoffline]'), 'a link from a public page to an offline page is reported');
    $check(!$has('offline', 'zzckpage', 'zzckincluded'), 'including an offline page is not reported');
    $check($has('navgone', 'navigation', 'zzckmissing') && $has('navoffline', 'navigation', 'zzckoffline'), 'navigation entries without a page and to an offline page are reported');
    $check($count('navgone') === 1, 'navigation entries to pages and to addresses elsewhere are accepted', $count('navgone'));
    $check($has('notitle', 'zzcknavpage') && !$has('notitle', 'zzckalone'), 'a page in the navigation without a title is reported');
    $check($has('orphan', 'zzckalone') && !$has('orphan', 'zzckhtml') && !$has('orphan', 'zzcknavpage'),
        'a page nobody mentions is reported; a page mentioned in an HTML section or in the navigation is not', array_column(array_filter($mine, fn($f) => $f['kind'] === 'orphan'), 'object'));
    $check($has('unused', 'zzckunused') && !$has('unused', 'zzckdoc'), 'a document nobody mentions is reported as unused');
    $check($has('formgone', 'zzckform', 'zzckfnone', 'formsave.php?n=zzckfnone'), 'a form that sends its answers to a name that does not exist is reported as an error');
    $check($has('formold', 'zzckform', 'zzckfnew', 'formsave.php?n=zzckfold'), 'a form that sends to an old name is reported with the name its page has now');
    $check($has('formtaken', 'zzckform', 'zzckfmoved', 'formsave.php?n=zzckftaken'), 'a form that sends to a name another page has taken is reported with the page that had the name');
    $check($count('formgone') + $count('formold') + $count('formtaken') === 3, 'a form that sends to its own page, or to another page that never moved, is not reported',
        array_values(array_filter($mine, static fn($f) => str_starts_with($f['kind'], 'form'))));
    if ($second) {
        $check($has('fallback', 'zzcknavpage') && !$has('fallback', 'zzckalone'), 'a reachable page without text in a second language is reported once, with the languages');
    }
    // ---- the same site written in the NG notation: [[name]] is a reference whether or not the object exists
    $hadTable = $db->tableExists(\U5\Syntax\Source::TABLE);
    $hadNotation = $db->tableExists('u5ng_meta') ? $db->value("SELECT v FROM u5ng_meta WHERE k='notation'") : null;
    \U5\Syntax\Source::createTable($app); $db->exec("REPLACE INTO u5ng_meta (k, v) VALUES ('notation', 'ng')"); \U5\Syntax\Source::forget(); \U5\Syntax\Source::sync($app);
    $conv = \U5\Syntax\Source::converter($app);
    $typed = "See [[zzcknever]] and [[zzckhtml|the page]], ![[zzckdeleted]], [plain] and `[[zzckcode]]`.\n:::html\n<p>[[zzckinhtml]]</p>\n:::";
    $compiled = str_replace("\n", "\r\n", $conv->toClassic($typed));
    $put('zzckng', 'p', ['title_1' => 'Typed in NG', 'content_1' => $compiled]);
    \U5\Syntax\Source::write($app, 'zzckng', 1, $typed, $compiled);
    $n = SiteCheck::run($app);
    $ours = array_values(array_filter($n['findings'], static fn($f) => str_starts_with($f['object'], 'zzck') || str_starts_with($f['target'], 'zzck')));
    $hasNg = static function (string $kind, string $object, string $target, string $ref = '') use ($ours) {
        foreach ($ours as $f) if ($f['kind'] === $kind && $f['object'] === $object && $f['target'] === $target && ($ref === '' || $f['ref'] === $ref)) return true;
        return false;
    };
    $check($hasNg('missing', 'zzckng', 'zzcknever', '[[zzcknever]]'), 'NG notation: a reference to an object that never existed is reported', $ours);
    $check($hasNg('gone', 'zzckng', 'zzckdeleted', '![[zzckdeleted]]'), 'NG notation: a reference to a deleted object is reported with the place as the editor shows it');
    $check(count(array_filter($ours, static fn($f) => $f['object'] === 'zzckng' && in_array($f['kind'], ['missing', 'gone'], true))) === 2, 'NG notation: existing objects, plain brackets, literal text and HTML blocks are not reported',
        array_values(array_filter($ours, static fn($f) => $f['object'] === 'zzckng')));
    $check($hasNg('gone', 'zzckpage', 'zzckdeleted', '[see this:zzckdeleted]') && count(array_filter($ours, static fn($f) => $f['object'] === 'zzckpage' && $f['kind'] === 'gone')) === 2,
        'NG notation: lost references in texts that were converted are still found, once each', array_values(array_filter($ours, static fn($f) => $f['object'] === 'zzckpage' && $f['kind'] === 'gone')));
    $check($hasNg('offline', 'zzckpage', 'zzckoffline', '[[zzckoffline|here]]'), 'NG notation: a place found in the stored text is given as the editor shows it', array_values(array_filter($ours, static fn($f) => $f['kind'] === 'offline')));
    $db->exec("DELETE FROM resources WHERE name='zzckng'");
    if ($hadNotation === null || $hadNotation === false) $db->exec("DELETE FROM u5ng_meta WHERE k='notation'"); else $db->exec("REPLACE INTO u5ng_meta (k, v) VALUES ('notation', ?)", [$hadNotation]);
    if (!$hadTable) $db->exec('DROP TABLE IF EXISTS ' . \U5\Syntax\Source::TABLE);
    \U5\Syntax\Source::forget();

    $levels = array_unique(array_map(static fn($f) => $f['level'] . ':' . $f['kind'], $mine));
    $check(!array_filter($mine, static fn($f) => SiteCheck::KINDS[$f['kind']] !== $f['level']), 'every finding carries the level of its kind', $levels);
    $check($r['levels']['error'] === $before['levels']['error'] + 5, 'the summary counts the five new errors', [$before['levels'], $r['levels']]);
} finally {
    $clean();
    if ($db->tableExists('u5ng_redirect')) { if (empty($hadRenames)) $db->exec('DROP TABLE u5ng_redirect'); else $db->exec("DELETE FROM u5ng_redirect WHERE old LIKE 'zzck%'"); }
    if ($nav) $db->exec("UPDATE resources SET content_1=? WHERE name='navigation' AND deleted!=1", [$nav['content_1']]);
}
$after = SiteCheck::run($app);
$check($after['summary'] === $before['summary'], 'the site is as it was', [$before['summary'], $after['summary']]);
echo "--- $pass passed, $fail failed ---\n";
exit($fail ? 1 : 0);
