<?php
/*
 * Readable addresses: /de/startseite or /de/ map to index.php?l=de&c=...
 * (requires the rewrite block that r/runonce.php adds to .htaccess, or the
 * equivalent server rule). Classic addresses ?c=...&l=... keep working.
 */
(static function () {
    $path = (string)($_GET['u5path'] ?? '');
    unset($_GET['u5path']);
    if ($path === '') return;
    if (!preg_match('~^([A-Za-z0-9]{1,10})(?:/([A-Za-z0-9!_\-]{0,255}))?/?$~', $path, $m)) return;
    if (!isset($_GET['l'])) $_GET['l'] = $m[1];
    if (!isset($_GET['c']) && ($m[2] ?? '') !== '') $_GET['c'] = $m[2];
    $qs = $_GET;
    $_SERVER['QUERY_STRING'] = http_build_query($qs, '', '&', PHP_QUERY_RFC3986);
})();
