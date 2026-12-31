<?php
/*
 * The site check (src/Admin/SiteCheck.php) for charts on pages.
 *
 *   php tests/ng-sitecheck-charts.php SITE_ROOT
 *
 * SITE_ROOT is an installation with u5CMS NG and a working config.php (a
 * scratch copy). The test adds objects whose names start with "zzcc": a form
 * that allows its chart, a form that does not, and pages with chart commands
 * for them and for a form that does not exist. It runs the check in the
 * classic and in the NG notation, compares the findings and removes its
 * objects again.
 */
if (PHP_SAPI !== 'cli' || empty($argv[1]) || !is_file($argv[1] . '/bootstrap.php')) { fwrite(STDERR, "usage: php tests/ng-sitecheck-charts.php SITE_ROOT\n"); exit(2); }
$root = realpath($argv[1]);
chdir($root);
$_SERVER += ['REQUEST_URI' => '/', 'HTTP_HOST' => 'localhost', 'SERVER_NAME' => 'localhost'];
require $root . '/bootstrap.php';

use U5\App;
use U5\Admin\SiteCheck;
use U5\Render\Chart;
use U5\Syntax\Source;

$app = App::get(); $db = $app->db();
$pass = $fail = 0;
$check = function ($ok, $what, $detail = '') use (&$pass, &$fail) {
    if ($ok) { $pass++; echo "PASS $what\n"; } else { $fail++; echo "FAIL $what " . (is_string($detail) ? $detail : json_encode($detail)) . "\n"; }
};
$codes = $app->site()->codes();
$clean = function () use ($db) {
    $db->exec("DELETE FROM resources WHERE name LIKE 'zzcc%'");
    if ($db->tableExists('u5ng_source')) $db->exec("DELETE FROM u5ng_source WHERE name LIKE 'zzcc%'");
};
$put = function (string $name, string $typ, array $f = []) use ($db) {
    $f += ['content_1' => '', 'title_1' => '', 'hidden' => 0, 'deleted' => 0];
    $cols = array_merge(['name' => $name, 'typ' => $typ, 'lastmut' => time(), 'operator' => 'test'], $f);
    $db->exec('INSERT INTO resources (' . implode(',', array_keys($cols)) . ') VALUES (' . implode(',', array_fill(0, count($cols), '?')) . ')', array_values($cols));
};
$mark = static fn(string $form, ?string $fields = null) => '[h:]' . Chart::mark(Chart::options($form, $fields, null, null)) . '[:h]';
$form = "[fo:]\n[h:]\n%s<select name=\"session\"><option>Morning</option><option>Afternoon</option></select>\n<input type=\"submit\" value=\"Send\">[:h]\n[:fo]";

$before = SiteCheck::run($app);
$clean();
$hadTable = $db->tableExists(Source::TABLE);
$hadNotation = $db->tableExists('u5ng_meta') ? $db->value("SELECT v FROM u5ng_meta WHERE k='notation'") : null;
$notation = function (string $to) use ($db, $app) { $db->exec("REPLACE INTO u5ng_meta (k, v) VALUES ('notation', ?)", [$to]); Source::forget(); if ($to === 'ng') { Source::createTable($app); Source::sync($app); } };
try {
    $notation('classic');     // first as the text is stored
    $put('zzccopen', 'p', ['title_1' => 'A form that allows its chart', 'content_1' => sprintf($form, '<!-- ' . Chart::WORD . " -->\n")]);
    $put('zzccshut', 'p', ['title_1' => 'A form that does not', 'content_1' => sprintf($form, '')]);
    $put('zzcctrash', 'p', ['title_1' => 'A deleted form', 'deleted' => 1, 'content_1' => sprintf($form, '<!-- ' . Chart::WORD . " -->\n")]);
    $put('zzccpage', 'p', ['title_1' => 'Results', 'content_1' => "Results\n" . $mark('zzccopen') . "\n" . $mark('zzccshut', 'session') . "\n" . $mark('zzccnever') . "\n" . $mark('zzcctrash')
        . "\n[h:]<!--u5ng-chart|zzccnever|colour=red-->[:h]\n[zzccopen] [zzccshut]"]);

    $mine = static fn(array $r) => array_values(array_filter($r['findings'], static fn($f) => str_starts_with($f['object'], 'zzcc')));
    $has = static function (array $list, string $kind, string $target, string $ref) {
        foreach ($list as $f) if ($f['kind'] === $kind && $f['object'] === 'zzccpage' && $f['target'] === $target && $f['ref'] === $ref) return true;
        return false;
    };

    $r = SiteCheck::run($app); $found = $mine($r); $charts = array_values(array_filter($found, static fn($f) => str_starts_with($f['kind'], 'chart')));
    $check($has($found, 'chartgone', 'zzccnever', Chart::mark(Chart::options('zzccnever', null, null, null))), 'a chart of a form that does not exist is an error, with the page and the place', $charts);
    $check($has($found, 'chartgone', 'zzcctrash', Chart::mark(Chart::options('zzcctrash', null, null, null))), 'a chart of a form in the wastebasket is the same error', $charts);
    $check($has($found, 'chartshut', 'zzccshut', Chart::mark(Chart::options('zzccshut', 'session', null, null))), 'a chart of a form that does not allow it is a warning', $charts);
    $check(count($charts) === 3, 'a chart of a form that allows it is no finding, and neither is a mark that is no chart command', $charts);
    $check(!array_filter($charts, static fn($f) => SiteCheck::kinds()[$f['kind']] !== $f['level'] || $f['lang'] !== $codes[1]) , 'each carries the level of its kind and the language of the text it stands in', $charts);
    $check($r['levels']['error'] === $before['levels']['error'] + 2 && $r['levels']['warning'] === $before['levels']['warning'] + 1, 'the summary counts two more errors and one more warning', [$before['levels'], $r['levels']]);
    $levels = array_map(static fn($f) => $f['level'], $r['findings']); $sorted = $levels; usort($sorted, static fn($a, $b) => array_search($a, ['error', 'warning', 'info']) <=> array_search($b, ['error', 'warning', 'info']));
    $check($levels === $sorted, 'the report lists errors first, then warnings, then notes', array_values(array_unique($levels)));
    $check(!array_filter($found, static fn($f) => in_array($f['object'], ['zzccopen', 'zzccshut'], true) && in_array($f['kind'], ['orphan', 'unused'], true)), 'a form that a page shows a chart of counts as used', $found);

    // ---- the same site in the NG notation: the place is given as the editor writes it
    $notation('ng');
    $found = $mine(SiteCheck::run($app)); $charts = array_values(array_filter($found, static fn($f) => str_starts_with($f['kind'], 'chart')));
    $check($has($found, 'chartgone', 'zzccnever', '{{chart form="zzccnever"}}') && $has($found, 'chartshut', 'zzccshut', '{{chart form="zzccshut" fields="session"}}') && count($charts) === 3,
        'NG notation: the same three findings, each with the command as the editor writes it', $charts);
} finally {
    $clean();
    if ($hadNotation === null || $hadNotation === false) $db->exec("DELETE FROM u5ng_meta WHERE k='notation'"); else $db->exec("REPLACE INTO u5ng_meta (k, v) VALUES ('notation', ?)", [$hadNotation]);
    if (!$hadTable) $db->exec('DROP TABLE IF EXISTS ' . Source::TABLE);
    Source::forget();
}
$after = SiteCheck::run($app);
$check($after['summary'] === $before['summary'], 'the site is as it was', [$before['summary'], $after['summary']]);
echo "--- $pass passed, $fail failed ---\n";
exit($fail ? 1 : 0);
