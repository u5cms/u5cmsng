<?php
/*
 * The update step "responsive-layout" on an installed site.
 *
 *   php tests/ng-responsive-migration.php SITE_ROOT
 *
 * SITE_ROOT is an installation with u5CMS NG and a working config.php (a
 * scratch copy: the test rewrites jsmobilespecific, htmltemplate and
 * cssresponsive and puts them back at the end).
 */
if (PHP_SAPI !== 'cli' || empty($argv[1]) || !is_file($argv[1] . '/bootstrap.php')) { fwrite(STDERR, "usage: php tests/ng-responsive-migration.php SITE_ROOT\n"); exit(2); }
$root = realpath($argv[1]);
chdir($root);
$_SERVER += ['REQUEST_URI' => '/', 'HTTP_HOST' => 'localhost', 'SERVER_NAME' => 'localhost'];
require $root . '/bootstrap.php';

use U5\App;
use U5\Render\Responsive;

$db = App::get()->db();
$rc = new ReflectionClass('U5\Migrate\Migrator');
$migrator = $rc->newInstanceWithoutConstructor();
foreach (['app' => App::get(), 'db' => $db] as $k => $v) { $p = $rc->getProperty($k); $p->setAccessible(true); $p->setValue($migrator, $v); }
$step = $rc->getMethod('responsiveLayout'); $step->setAccessible(true);

$pass = $fail = 0;
$check = function ($ok, $what, $detail = '') use (&$pass, &$fail) {
    if ($ok) { $pass++; echo "PASS $what\n"; } else { $fail++; echo "FAIL $what " . (is_string($detail) ? $detail : json_encode($detail)) . "\n"; }
};
$get = static fn(string $name) => $db->one('SELECT * FROM resources WHERE name=? AND deleted!=1', [$name]);
$set = static function (string $name, string $content) use ($db) { $db->exec('UPDATE resources SET content_1=? WHERE name=? AND deleted!=1', [$content, $name]); };
$forget = static function () use ($db, $root) {
    $db->exec("DELETE FROM resources WHERE name='cssresponsive'");
    $db->exec("DELETE FROM resources_log WHERE name='cssresponsive'");
    @unlink($root . '/r/cssresponsive.css');
};
$run = static function () use ($step, $migrator, $get) {
    $r = $step->invoke($migrator);
    $row = $get('cssresponsive');
    return [$r, $row ? (string)$row['content_1'] : null, $row ? Responsive::directive((string)$row['content_1']) : null];
};

$keep = ['jsmobilespecific' => $get('jsmobilespecific'), 'htmltemplate' => $get('htmltemplate'), 'cssresponsive' => $get('cssresponsive')];
$keepLog = $db->all("SELECT * FROM resources_log WHERE name='cssresponsive'");
$keepFile = is_file($root . '/r/cssresponsive.css') ? file_get_contents($root . '/r/cssresponsive.css') : null;
if (!$keep['jsmobilespecific'] || !$keep['htmltemplate']) { fwrite(STDERR, "The site has no jsmobilespecific or htmltemplate object.\n"); exit(2); }
$stock = file_get_contents(__DIR__ . '/../r/jsmobilespecific.tpl');
$template = (string)$keep['htmltemplate']['content_1'];

try {
    // 1. stock
    $set('jsmobilespecific', $stock); $forget();
    [$r, $css, $d] = $run();
    $check($r['status'] === 'ok' && $d && $d['on'] && $d['breakpoint'] === 999 && strpos($css, '@media (max-width: 1346px)') !== false && strpos($css, '!important') === false,
        'stock script: responsive layout on with the stock design, fluid below 1346px', $r);
    $file = @file_get_contents($root . '/r/cssresponsive.css');
    $check(is_string($file) && strpos($file, 'u5ng-responsive: on') !== false && strpos($file, '.u5r #outer') !== false, 'the object is exported to r/cssresponsive.css');
    $check((int)$db->value("SELECT COUNT(*) FROM resources_log WHERE name='cssresponsive'") === 1 && (int)$db->value("SELECT COUNT(*) FROM resources WHERE name='cssresponsive' AND typ='c' AND deleted=0") === 1, 'one object, one text version');
    $check(strpos($css, "\r\n") !== false && !preg_match('/[^\r]\n/', $css) && !preg_match('/[^\x00-\x7f]/', $css), 'stored with CRLF line ends, ASCII only');

    // 2. a second run changes nothing, also after the owner edited the object
    $db->exec("UPDATE resources SET content_1=CONCAT(content_1, '/* edited */') WHERE name='cssresponsive'");
    $before = $get('cssresponsive')['content_1'];
    [$r, $css] = $run();
    $check($css === $before && strpos($r['detail'], 'not changed') !== false && strpos($r['detail'], 'on') !== false, 'an existing object is never changed', $r);
    $db->exec("UPDATE resources SET deleted=2 WHERE name='cssresponsive'");
    [$r, $css] = $run();
    $check($css === $before && strpos($r['detail'], 'responsive layout off') !== false && (int)$db->value("SELECT COUNT(*) FROM resources WHERE name='cssresponsive'") === 1, 'an archived object is kept as well and counts as off', $r);

    // 3. changed styles and threshold
    $custom = str_replace(['narrowerthan = 1000', "style.height = '90px'"], ['narrowerthan = 800', "style.height = '140px'"], $stock);
    $set('jsmobilespecific', $custom); $forget();
    [$r, $css, $d] = $run();
    $check($r['status'] === 'ok' && $d && $d['on'] && $d['breakpoint'] === 799 && strpos($css, '@media (max-width: 799px)') !== false && preg_match('~\.u5r #header \{[^}]*height: 140px !important~', $css),
        'changed script: translated rules, breakpoint from the threshold', $r);
    $check(strpos($css, 'Not carried over') !== false && strpos($css, '#webapp_mona {') !== false, 'what has no counterpart is listed in the object');

    // 4. a script that does more than styles
    $set('jsmobilespecific', $stock . "\nfunction openTeaser(id) { document.getElementById(id).classList.toggle('open'); }\n"); $forget();
    [$r, $css, $d] = $run();
    $check($r['status'] === 'warning' && $d && !$d['on'] && strpos($css, 'function openTeaser') !== false && strpos($css, '.u5r #header') !== false && ($r['data'] ?? []) === ['function openTeaser() { … }'],
        'script with own functions: translated but switched off, with a warning that names them', $r);

    // 5. mobile view disabled
    $set('jsmobilespecific', str_replace('narrowerthan = 1000', 'narrowerthan = 0', $stock)); $forget();
    [$r, $css, $d] = $run();
    $check($r['status'] === 'ok' && $d && !$d['on'], 'threshold 0: the site had no mobile view, the layout stays off', $r);

    // 6. the template does not load the script
    $set('jsmobilespecific', $stock); $forget();
    $set('htmltemplate', preg_replace('~<script[^>]*jsmobilespecific[^>]*></script>~', '<!-- <script src="r/jsmobilespecific.css"></script> -->', $template));
    [$r, $css, $d] = $run();
    $check($r['status'] === 'ok' && $d && !$d['on'] && strpos($r['detail'], 'did not use') !== false, 'template without the script (also when commented out): off', $r);

    // 7. the template brings its own responsive design
    $forget();
    $set('htmltemplate', str_replace('<body id="body"', '<body id="body" data-u5-layout="responsive"', $template));
    [$r, $css] = $run();
    $check($r['status'] === 'ok' && $css === null && strpos($r['detail'], 'own responsive layout') !== false, 'template with data-u5-layout="responsive": nothing is added', $r);

    // 8. no script object at all
    $set('htmltemplate', $template); $forget();
    $db->exec("UPDATE resources SET deleted=1 WHERE name='jsmobilespecific'");
    [$r, $css, $d] = $run();
    $check($r['status'] === 'ok' && $d && !$d['on'], 'deleted script object: off', $r);
    $db->exec("UPDATE resources SET deleted=0 WHERE name='jsmobilespecific'");
} finally {
    $set('jsmobilespecific', (string)$keep['jsmobilespecific']['content_1']);
    $set('htmltemplate', $template);
    $forget();
    foreach (array_merge($keep['cssresponsive'] ? [['resources', $keep['cssresponsive']]] : [], array_map(static fn($r) => ['resources_log', $r], $keepLog)) as [$table, $row]) {
        $row = array_filter($row, static fn($k) => !is_int($k) && $k !== 'id', ARRAY_FILTER_USE_KEY);
        $db->exec("INSERT INTO $table (" . implode(',', array_keys($row)) . ') VALUES (' . implode(',', array_fill(0, count($row), '?')) . ')', array_values($row));
    }
    if ($keepFile !== null) file_put_contents($root . '/r/cssresponsive.css', $keepFile);
}
$after = $get('cssresponsive');
$check(($after['content_1'] ?? null) === ($keep['cssresponsive']['content_1'] ?? null) && $get('jsmobilespecific')['content_1'] === $keep['jsmobilespecific']['content_1'], 'the site is as it was before the test');

echo "--- $pass passed, $fail failed ---\n";
exit($fail ? 1 : 0);
