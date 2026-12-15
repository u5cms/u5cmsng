<?php
/*
 * Two static guarantees of the copy-over.
 *
 * 1. Every file that an installation on an older PHP still reads after NG has
 *    been copied over it (src/php-gate.php) contains no syntax newer than
 *    PHP 7.0: no arrow functions, match, nullsafe calls, ??=, attributes,
 *    enums, readonly, typed properties, union types or constructor promotion.
 * 2. Every NG script file (not a class) refuses to be requested directly.
 *
 *   php tests/ng-gate-syntax.php
 */
$root = dirname(__DIR__);
$fail = 0; $guarded = 0;
$check = function ($ok, $what) use (&$fail) { if (!$ok) { $fail++; echo "FAIL $what\n"; } };

$plain = ['index.php', 'authuser.php', 'sendintranetlogin.php', 'r/runonce.php', 'src/php-gate.php', 'src/Migrate/runonce-columns.php',
          'u5/index.php', 'u5/api.php', 'u5/preview.php', 'u5admin/stylesheet-query.inc.php', 'u5admin/putcss.inc.php'];
$newer = [T_FN => 'fn', T_MATCH => 'match', T_NULLSAFE_OBJECT_OPERATOR => '?->', T_COALESCE_EQUAL => '??=', T_ATTRIBUTE => '#[',
          T_ENUM => 'enum', T_READONLY => 'readonly', T_ELLIPSIS => '...'];
foreach ($plain as $file) {
    $src = file_get_contents("$root/$file");
    $tokens = token_get_all($src);
    $found = [];
    $depth = 0; $inClass = false;
    foreach ($tokens as $i => $t) {
        if (is_array($t) && isset($newer[$t[0]])) $found[] = $newer[$t[0]] . ' (line ' . $t[2] . ')';
        if (is_array($t) && in_array($t[0], [T_CLASS, T_TRAIT, T_INTERFACE], true)) $found[] = 'class declaration (line ' . $t[2] . ')';
        if (is_array($t) && in_array($t[0], [T_PUBLIC, T_PRIVATE, T_PROTECTED], true)) $found[] = 'visibility keyword (line ' . $t[2] . ')';
        // return types and parameter types: none are used in plain files
        if ($t === ':' ) {
            $j = $i - 1; while ($j > 0 && is_array($tokens[$j]) && $tokens[$j][0] === T_WHITESPACE) $j--;
            if ($tokens[$j] === ')') {
                $k = $i + 1; while (is_array($tokens[$k]) && $tokens[$k][0] === T_WHITESPACE) $k++;
                // "cond ? (a) : b" is fine; a declared return type is followed by a name and "{"
                if (is_array($tokens[$k]) && in_array($tokens[$k][0], [T_STRING, T_ARRAY, T_STATIC, T_CALLABLE], true)) {
                    $m = $k + 1; while (is_array($tokens[$m]) && $tokens[$m][0] === T_WHITESPACE) $m++;
                    if ($tokens[$m] === '{') $found[] = 'return type (line ' . $tokens[$k][2] . ')';
                }
            }
        }
    }
    if (preg_match('/function\s*&?\s*\w*\s*\(([^)]*)\)/', $src) && preg_match_all('/function\s*&?\s*\w*\s*\(([^)]*)\)/', $src, $m)) {
        foreach ($m[1] as $params) {
            foreach (explode(',', $params) as $param) {
                if (preg_match('/^\s*(\?|[A-Za-z_\\\\|]+\s+)[&.]*\$/', $param)) $found[] = 'typed parameter "' . trim($param) . '"';
            }
            if (preg_match('/,\s*$/', $params)) $found[] = 'trailing comma in parameters';
        }
    }
    $check(!$found, "$file is not plain PHP 7.0 syntax: " . implode(', ', $found));
}

$scripts = array_merge(glob("$root/src/*.php"), glob("$root/src/Migrate/runonce-*.php"), glob("$root/src/entry/*.php"), ["$root/bootstrap.php"]);
foreach ($scripts as $file) {
    $src = file_get_contents($file);
    if (preg_match('/^\s*(final\s+|abstract\s+)?(class|trait|interface)\s+\w+/m', $src)) continue;   // classes do nothing when requested
    $guarded++;
    $check(strpos($src, "realpath(\$_SERVER['SCRIPT_FILENAME']) === __FILE__") !== false, substr($file, strlen($root) + 1) . ' has no direct-request guard');
}
$check(strpos(file_get_contents("$root/r/runonce.php"), "realpath(\$_SERVER['SCRIPT_FILENAME']) === __FILE__") !== false, 'r/runonce.php has no direct-request guard');
foreach (['index.php', 'authuser.php', 'sendintranetlogin.php', 'r/runonce.php', 'src/php-gate.php'] as $file) {
    $check(strpos(file_get_contents("$root/$file"), '80200') !== false, "$file does not carry the PHP 8.2 gate");
}
echo $fail ? "--- $fail failed ---\n" : "PASS: gate files are plain syntax (" . count($plain) . "), script files are guarded (" . $guarded . ")\n";
exit($fail ? 1 : 0);
