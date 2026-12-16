<?php
/*
 * The update's reader for the classic mobile script (src/Migrate/MobileScript.php).
 *
 *   php tests/ng-mobile-translate.php
 *
 * The stock script of every release since 12.7 must translate completely and
 * to the same rules; changed styles must carry over; a script that does more
 * than set styles must be reported, never guessed at.
 */
$root = dirname(__DIR__);
require $root . '/src/Migrate/MobileScript.php';
use U5\Migrate\MobileScript;

$pass = $fail = 0;
$check = function ($ok, $what, $detail = '') use (&$pass, &$fail) {
    if ($ok) { $pass++; echo "PASS $what\n"; } else { $fail++; echo "FAIL $what $detail\n"; }
};
$has = static function (MobileScript $t, string $selector, string $property, string $value, array $ids = []) {
    foreach ($t->rules as $r) if ($r === [$selector, $property, $value, $ids]) return true;
    return false;
};

// ---- stock scripts ---------------------------------------------------------
$stock = [
    '12.7 to 12.9.4' => file_get_contents(__DIR__ . '/fixtures/jsmobilespecific-12.7.js'),
    '12.9.5 to 12.10.5' => file_get_contents(__DIR__ . '/fixtures/jsmobilespecific-12.9.js'),
    '12.10.48' => file_get_contents($root . '/r/jsmobilespecific.tpl'),
];
preg_match("~STOCK_MOBILE = '([0-9a-f]{32})'~", file_get_contents($root . '/src/Migrate/Migrator.php'), $m);
$known = $m[1] ?? '';
foreach ($stock as $release => $js) {
    $t = MobileScript::translate($js);
    $check($t->complete() && count($t->rules) === 39 && $t->threshold === 1000 && $t->usesHelper, "stock script of $release: 39 style rules, nothing left over", implode(' | ', $t->unknown));
    $check($t->signature() === $known, "stock script of $release is recognised as stock");
}
// Line ends and indentation of a script saved in a browser do not matter.
$t = MobileScript::translate(str_replace("\n", "\r\n", preg_replace('/^\t+/m', '  ', $stock['12.10.48'])));
$check($t->signature() === $known, 'the same script with other line ends and indentation is still stock');

$t = MobileScript::translate($stock['12.10.48']);
$check($has($t, '#header', 'height', '90px'), '#header height carries over');
$check($has($t, '#content', 'margin-top', '111px', ['#checkboxlang']), 'a style that depends on another element becomes a :has() rule');
$check($has($t, '#content', 'padding', '7px') && $has($t, '#footer', 'padding', '20px'), 'padding of the wrappers the script created lands on #content and #footer');
$check($has($t, '#content', 'border-right', '0') && !$has($t, '#content', 'width', '5'), 'zero carries over as 0');
$check($has($t, '#header img', 'width', 'calc(40 * var(--u5r-width) / 100)') && $has($t, '#content fieldset', 'width', '91%'), 'loops over child elements become descendant selectors');
$check($has($t, '[name="fsearch"]', 'visibility', 'hidden'), 'getElementsByName(...)[0] becomes an attribute selector');
$check($t->vars === ['--u5r-nav-font-size' => '120%', '--u5r-bar-background' => '#fafafa', '--u5r-accent' => '#e63320'], 'colours and type size of the web-app menu become settings of the navigation bar', json_encode($t->vars));
$check(count($t->dropped) === 9 && !array_filter($t->rules, static fn($r) => strpos($r[0], 'webapp_') !== false), 'geometry of the web-app menu is listed as not carried over');
$css = $t->css();
$check(substr_count($css, '{') === substr_count($css, '}') && !preg_match('~[<>]~', $css) && preg_match('~^  \.u5r #header \{\n(    [a-z-]+: [^;{}]+ !important;\n)+  \}~m', $css), 'the stylesheet is well formed');
$check(strpos($css, '.u5r:has(#checkboxlang) #content {') !== false, 'the :has() rule is written with the .u5r prefix');

// ---- a site that changed its mobile styles -----------------------------------
$custom = str_replace(
    ['narrowerthan = 1000', "style.height = '90px'", "style.background = '#fafafa';\n\t\t\t\tdocument.getElementById('news')", '//END SITE SPECIFIC CODE'],
    ['narrowerthan = 800', "style.height = '140px'", "style.background = '#fafafa';\n\t\t\t\tdocument.getElementById('news')",
     "document.getElementById('header').style.backgroundColor = '#003366';\n"
     . "var teasers = document.getElementsByClassName('teaser');\nfor (var k = 0; k < teasers.length; k++) { teasers[k].style.cssFloat = 'none'; teasers[k].style.zIndex = 5; teasers[k].style.width = 300; }\n"
     . "if (document.querySelector('#outer .box')) document.querySelector('#outer .box').style.borderRadius = '0';\n"
     . "document.body.style.WebkitTextSizeAdjust = '100%';\n//END SITE SPECIFIC CODE"],
    $stock['12.10.48']);
$t = MobileScript::translate($custom);
$check($t->complete(), 'a script with changed and added styles translates completely', implode(' | ', $t->unknown));
$check($t->threshold === 800 && $t->signature() !== $known, 'its threshold is read and it is not taken for stock');
$check($has($t, '#header', 'height', '140px') && $has($t, '#header', 'background-color', '#003366'), 'changed and added styles carry over');
$check($has($t, '.teaser', 'float', 'none') && $has($t, '.teaser', 'z-index', '5') && !array_filter($t->rules, static fn($r) => $r[0] === '.teaser' && $r[1] === 'width'), 'class loops: cssFloat becomes float, a number stays where CSS takes numbers, a length without unit is left out as in the browser');
$check($has($t, '#outer .box', 'border-radius', '0') && $has($t, 'body', '-webkit-text-size-adjust', '100%'), 'querySelector and document.body are understood');
$check(strpos($t->css(), "  .u5r body {\n    -webkit-text-size-adjust: 100% !important;") !== false, 'body rules are written below .u5r');

// ---- scripts that do more than set styles -------------------------------------
$extra = $stock['12.10.48'] . "\nfunction openTeaser(id) { document.getElementById(id).classList.toggle('open'); }\nwindow.addEventListener('load', function () { openTeaser('first'); });\n";
$t = MobileScript::translate($extra);
$check(!$t->complete() && count($t->unknown) === 2 && strpos($t->unknown[0], 'function openTeaser') === 0 && count($t->rules) === 39, 'own functions and event handlers are reported, the styles are still read', implode(' | ', $t->unknown));

$inside = str_replace('//END SITE SPECIFIC CODE', "document.getElementById('content').innerHTML += '<p>App</p>';\nif (window.innerWidth < 400) document.getElementById('news').style.display = 'none';\n//END SITE SPECIFIC CODE", $stock['12.10.48']);
$t = MobileScript::translate($inside);
$check(!$t->complete() && count($t->unknown) === 2 && !$has($t, '#news', 'display', 'none'), 'content changes and conditions on anything but elements are reported, not guessed', implode(' | ', $t->unknown));

$computed = str_replace("style.height = '90px'", "style.height = (window.innerHeight / 4) + 'px'", $stock['12.10.48']);
$t = MobileScript::translate($computed);
$check(!$t->complete() && count($t->unknown) === 1, 'a computed value is reported', implode(' | ', $t->unknown));

$inject = str_replace("style.height = '90px'", "style.height = '90px} body{display:none'", $stock['12.10.48']);
$t = MobileScript::translate($inject);
$check(!$t->complete() && strpos($t->css(), 'display:none') === false, 'a value with braces never reaches the stylesheet');

foreach (['an open string' => "document.getElementById('a').style.color = 'red", 'an open bracket' => 'function u5mkmobile() { if (x) {', 'not a script' => '<html><body>Not found</body></html>'] as $what => $js) {
    $t = MobileScript::translate($js);
    $check(!$t->complete() && !$t->rules, "$what is reported and yields no rules");
}
$t = MobileScript::translate('');
$check($t->complete() && !$t->rules && !$t->usesHelper, 'an empty script has no rules and nothing to report');
$t = MobileScript::translate(str_replace('narrowerthan = 1000', 'narrowerthan = 0', $stock['12.10.48']));
$check($t->threshold === 0, 'a threshold of 0 (mobile view disabled) is read as such');

echo "--- $pass passed, $fail failed ---\n";
exit($fail ? 1 : 0);
