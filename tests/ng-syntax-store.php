<?php
/*
 * The store of texts in the NG notation (src/Syntax/Source.php) and the update step that fills it.
 *
 *   php tests/ng-syntax-store.php SITE_ROOT
 *
 * SITE_ROOT is an installation with u5CMS NG and a working config.php (a
 * scratch copy: the test adds an object "zzstore", changes the notation
 * setting and puts both back).
 */
if (PHP_SAPI !== 'cli' || empty($argv[1]) || !is_file($argv[1] . '/bootstrap.php')) { fwrite(STDERR, "usage: php tests/ng-syntax-store.php SITE_ROOT\n"); exit(2); }
$root = realpath($argv[1]);
chdir($root);
$_SERVER += ['REQUEST_URI' => '/', 'HTTP_HOST' => 'localhost', 'SERVER_NAME' => 'localhost'];
require $root . '/bootstrap.php';

use U5\App;
use U5\Syntax\Source;

$app = App::get(); $db = $app->db();
$pass = $fail = 0;
$check = function ($ok, $what, $detail = '') use (&$pass, &$fail) {
    if ($ok) { $pass++; echo "PASS $what\n"; } else { $fail++; echo "FAIL $what " . (is_string($detail) ? $detail : json_encode($detail, JSON_UNESCAPED_UNICODE)) . "\n"; }
};
$rc = new ReflectionClass('U5\Migrate\Migrator');
$migrator = $rc->newInstanceWithoutConstructor();
foreach (['app' => $app, 'db' => $db] as $k => $v) { $p = $rc->getProperty($k); $p->setAccessible(true); $p->setValue($migrator, $v); }
$step = $rc->getMethod('syntax'); $step->setAccessible(true);

$before = $db->all('SELECT name, content_1, content_2, content_3, content_4, content_5 FROM resources ORDER BY name, deleted, lastmut');
$hadTable = $db->tableExists(Source::TABLE);
$hadNotation = $migrator->meta('notation');
$db->exec("DELETE FROM resources WHERE name='zzstore'");
try {
    if ($hadTable) $db->exec('DELETE FROM ' . Source::TABLE);
    $db->exec("DELETE FROM u5ng_meta WHERE k='notation'");
    Source::forget();
    $check(!Source::on($app), 'before the update step the site is edited in the classic notation');

    $db->exec("INSERT INTO resources (name, typ, deleted, hidden, lastmut, operator, content_1, content_2) VALUES ('zzstore','p',0,0,?,?,?,?)",
        [time(), 'test', "[[[[Title]]]]\r\nA [b]bold[/] word and Zürich € &#26085;.\r\n[u:]\r\n---one---\r\n[:u]", "stray [/] here"]);
    $r = $step->invoke($migrator);
    $texts = (int)$db->value('SELECT COUNT(*) FROM ' . Source::TABLE);
    $check($r['status'] === 'ok' && $r['data']['texts'] === $texts && $texts > 0, 'the step writes one NG text per text of the site', $r);
    $check(Source::on($app) && $migrator->meta('notation') === 'ng', 'the site is then edited in the NG notation');
    $check(in_array('zzstore (2)', $r['data']['remainder'], true) && !in_array('zzstore', $r['data']['remainder'], true), 'the report names the texts that keep a classic part', $r['data']['remainder']);
    $now = $db->all('SELECT name, content_1, content_2, content_3, content_4, content_5 FROM resources WHERE name!=? ORDER BY name, deleted, lastmut', ['zzstore']);
    $check($now === array_values(array_filter($before, static fn($x) => $x['name'] !== 'zzstore')), 'no stored text of the site has changed');

    $row = $db->one("SELECT * FROM resources WHERE name='zzstore'");
    $ng = Source::read($app, 'zzstore', 1, $row['content_1']);
    $check($ng === "# Title\nA **bold** word and Zürich € 日.\n- one", 'a text reads in the NG notation, with its characters', $ng);
    $conv = Source::converter($app);
    $bad = [];
    foreach ($db->all("SELECT name, content_1, content_2, content_3, content_4, content_5 FROM resources WHERE deleted!=1 AND typ!='c'") as $o) for ($i = 1; $i <= 5; $i++) {
        $classic = Source::classic($o['content_' . $i]); if ($classic === '') continue;
        if ($conv->toClassic(Source::read($app, $o['name'], $i, $o['content_' . $i])) !== $classic) $bad[] = $o['name'] . '_' . $i;
    }
    $check(!$bad, 'every NG text compiles to exactly what is stored', $bad);

    // what an author typed is kept as typed, as long as the compiled text is the one stored
    $typed = "# Title\nType `[b]` for :bold[bold]";
    $compiled = $conv->toClassic($typed);
    $db->exec("UPDATE resources SET content_1=? WHERE name='zzstore'", [str_replace("\n", "\r\n", $compiled)]);
    Source::write($app, 'zzstore', 1, $typed, str_replace("\n", "\r\n", $compiled));
    $row = $db->one("SELECT * FROM resources WHERE name='zzstore'");
    $check(Source::read($app, 'zzstore', 1, $row['content_1']) === $typed && $conv->toNg($compiled) !== $typed, 'a text comes back as it was typed, not as the converter would write it');
    $again = $step->invoke($migrator);
    $check(Source::read($app, 'zzstore', 1, $row['content_1']) === $typed && $again['data']['texts'] === $texts, 'running the step again keeps it');

    // the compiled text changed elsewhere (classic backend, Rename, a script)
    $db->exec("UPDATE resources SET content_1='[[[Changed]]] elsewhere' WHERE name='zzstore'");
    $row = $db->one("SELECT * FROM resources WHERE name='zzstore'");
    $check(Source::read($app, 'zzstore', 1, $row['content_1']) === ':h2[Changed] elsewhere', 'a text changed outside NG is read from its stored form', Source::read($app, 'zzstore', 1, $row['content_1']));

    // an administrator set the site back: the step does not switch it on again
    $migrator->setMeta('notation', 'classic'); Source::forget();
    $back = $step->invoke($migrator);
    $check(!Source::on($app) && $back['data']['notation'] === 'classic', 'a site set back to the classic notation stays there');
    $db->exec("DELETE FROM resources WHERE name='zzstore'");
    $step->invoke($migrator);
    $check((int)$db->value('SELECT COUNT(*) FROM ' . Source::TABLE . " WHERE name='zzstore'") === 0, 'the NG text of a removed object is removed');
} finally {
    $db->exec("DELETE FROM resources WHERE name='zzstore'");
    if ($hadNotation === null) $db->exec("DELETE FROM u5ng_meta WHERE k='notation'"); else $migrator->setMeta('notation', $hadNotation);
    if (!$hadTable) $db->exec('DROP TABLE IF EXISTS ' . Source::TABLE); else { Source::forget(); Source::sync($app); }
    Source::forget();
}
$after = $db->all('SELECT name, content_1, content_2, content_3, content_4, content_5 FROM resources ORDER BY name, deleted, lastmut');
$check($after === $before, 'the site is as it was');
echo "--- $pass passed, $fail failed ---\n";
exit($fail ? 1 : 0);
