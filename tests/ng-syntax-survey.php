<?php
/*
 * Survey of the classic syntax in the texts of a site: which constructs are
 * used how often, and how many texts are well formed (every span and block is
 * closed in order), which is what a faithful conversion to another notation
 * needs. Reads only.
 *
 *   php tests/ng-syntax-survey.php SITE_ROOT [DATABASE]
 *
 * DATABASE reads another database with the same account (for a second seed).
 */
if (PHP_SAPI !== 'cli' || empty($argv[1]) || !is_file($argv[1] . '/bootstrap.php')) { fwrite(STDERR, "usage: php tests/ng-syntax-survey.php SITE_ROOT [DATABASE]\n"); exit(2); }
$root = realpath($argv[1]);
chdir($root);
$_SERVER += ['REQUEST_URI' => '/', 'HTTP_HOST' => 'localhost', 'SERVER_NAME' => 'localhost'];
require $root . '/bootstrap.php';

use U5\App;
use U5\Text;

$db = App::get()->db();
if (!empty($argv[2])) $db->pdo()->exec('USE `' . str_replace('`', '', $argv[2]) . '`');

$dec = static fn($s) => html_entity_decode(Text::decode((string)$s), ENT_QUOTES | ENT_HTML5, 'UTF-8');
$tokens = []; $inlineOpen = []; $blockOpen = []; $pairs = [];
foreach ($db->all('SELECT source1, source2 FROM inserts') as $r) {
    $a = $dec($r['source1']); $b = $dec($r['source2']);
    if ($a === '' || $a === '[' || $a[0] !== '[') { if ($a !== '' && $a !== '[') $tokens[$a] = true; continue; }
    $tokens[$a] = true; if ($b !== '' && $b[0] === '[') $tokens[$b] = true;
    if ($b === '[/]') $inlineOpen[$a] = true; elseif ($b === '[-]') $blockOpen[$a] = true; elseif ($b !== '' && $b[0] === '[' && $a !== '[:fi]') $pairs[$a] = $b;
}
unset($tokens['[h:]'], $tokens['[:h]']);
$list = array_keys($tokens); usort($list, static fn($x, $y) => strlen($y) <=> strlen($x));
$tokenRe = '/' . implode('|', array_map(static fn($t) => preg_quote($t, '/'), $list)) . '|\[[^\[\]\n]*\]/u';

$types = [];
foreach ($db->all('SELECT name, typ FROM resources WHERE deleted!=1') as $r) $types[$r['name']] = $r['typ'];

$n = ['texts' => 0, 'wellformed' => 0, 'plain' => 0, 'html' => 0, 'php' => 0, 'onlyhtml' => 0, 'escape' => 0];
$use = []; $texts = []; $bad = []; $refs = []; $headings = ['own line' => 0, 'inside a line' => 0];
foreach ($db->all("SELECT * FROM resources WHERE deleted!=1 AND typ='p' ORDER BY name") as $r) {
    for ($i = 1; $i <= 5; $i++) {
        $src = str_replace(["\r\n", "\r"], "\n", Text::decode((string)$r['content_' . $i]));
        if (trim($src) === '') continue;
        $n['texts']++;
        $sections = preg_match_all('/\[h:\].*?(\[:h\]|$)/s', $src, $hm);
        if ($sections) { $n['html']++; if (str_contains(implode('', $hm[0]), '<?')) $n['php']++; }
        $plain = preg_replace('/\[h:\].*?(\[:h\]|$)/s', "\u{1}", $src);
        if ($sections && trim(str_replace("\u{1}", '', $plain)) === '') $n['onlyhtml']++;
        if (preg_match('/[*`~^\\\\]|==|__|\{\{|^:::|^#+ |^(-|\d+\.) /m', str_replace("\u{1}", '', $plain))) $n['escape']++;
        $seen = []; $inline = []; $block = []; $open = []; $why = [];
        preg_match_all($tokenRe, $plain, $m, PREG_OFFSET_CAPTURE);
        foreach ($m[0] as [$tok, $at]) {
            if (!isset($tokens[$tok])) {                       // a piece in brackets that is not syntax
                $inner = substr($tok, 1, -1); $p = strrpos($inner, ':');
                $name = explode('?', $p === false ? $inner : substr($inner, $p + 1), 2)[0];
                $kind = isset($types[$name]) ? 'object ' . $types[$name] . ($p === false ? '' : (trim(substr($inner, 0, $p), ':') === '' ? ' with layout' : (str_starts_with($inner, '$$$') ? ' included' : ' with text'))) : (preg_match('/^_.*_$/', $inner) ? 'placeholder' : 'text in brackets');
                $refs[$kind] = ($refs[$kind] ?? 0) + 1;
                continue;
            }
            $use[$tok] = ($use[$tok] ?? 0) + 1; $seen[$tok] = true;
            if (in_array($tok, ['[[[[', '[[[', '[['], true)) {
                $before = $at === 0 ? "\n" : $plain[$at - 1];
                $headings[$before === "\n" ? 'own line' : 'inside a line']++;
            }
            if (isset($inlineOpen[$tok])) $inline[] = $tok;
            elseif ($tok === '[/]') { if (!$inline) $why['[/] without an open span'] = true; else array_pop($inline); }
            elseif (isset($blockOpen[$tok])) $block[] = $tok;
            elseif ($tok === '[-]') { if (!$block) $why['[-] without an open block'] = true; else array_pop($block); }
            elseif (isset($pairs[$tok])) $open[] = $tok;
            elseif (in_array($tok, $pairs, true)) { $o = array_pop($open); if ($o === null || $pairs[$o] !== $tok) { $why[$tok . ' does not close what is open'] = true; if ($o !== null && $pairs[$o] !== $tok) $open[] = $o; } }
        }
        if ($inline) $why['span left open: ' . end($inline)] = true;
        if ($block) $why['block left open: ' . end($block)] = true;
        if ($open) $why['left open: ' . end($open)] = true;
        foreach ($seen as $tok => $_) $texts[$tok] = ($texts[$tok] ?? 0) + 1;
        if (!$seen && !$sections) $n['plain']++;
        if (!$why) $n['wellformed']++; else foreach ($why as $w => $_) $bad[$w][] = $r['name'] . '_' . $i;
    }
}
$pct = static fn($a) => $n['texts'] ? sprintf('%5.1f %%', 100 * $a / $n['texts']) : '-';
echo "texts (pages x languages with content): {$n['texts']}\n";
echo "  well formed (every span, block and pair closed in order): {$n['wellformed']} " . $pct($n['wellformed']) . "\n";
echo "  with HTML sections: {$n['html']}, of which with PHP: {$n['php']}, consisting of HTML sections only: {$n['onlyhtml']}\n";
echo "  without any syntax: {$n['plain']}\n";
echo "  with characters a Markdown notation would have to escape: {$n['escape']} " . $pct($n['escape']) . "\n";
echo "headings: {$headings['own line']} at the start of a line, {$headings['inside a line']} inside a line\n";
arsort($use); echo "constructs (uses / texts):\n";
foreach ($use as $tok => $c) echo sprintf("  %-10s %6d %5d\n", $tok, $c, $texts[$tok]);
arsort($refs); echo "pieces in brackets that are not syntax:\n";
foreach ($refs as $k => $c) echo sprintf("  %-28s %6d\n", $k, $c);
echo "not well formed:\n";
foreach ($bad as $w => $names) echo sprintf("  %-40s %4d  %s\n", $w, count($names), implode(' ', array_slice($names, 0, 6)));
