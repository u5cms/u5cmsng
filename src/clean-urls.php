<?php
/*
 * Short addresses for servers that route unknown paths to index.php with a
 * "u5path" parameter (nginx try_files, custom routers): /de/workshop is
 * redirected to the canonical index.php?c=workshop&l=de. Apache installations
 * use the optional .htaccess block instead (backend, "System").
 */
if (isset($_SERVER['SCRIPT_FILENAME']) && realpath($_SERVER['SCRIPT_FILENAME']) === __FILE__) { http_response_code(404); exit; }   // never an address of its own
(static function () {
    $path = (string)($_GET['u5path'] ?? '');
    if ($path === '') return;
    if (!preg_match('~^([A-Za-z0-9]{1,10})(?:/([A-Za-z0-9!_\-]{0,255}))?/?$~', $path, $m)) return;
    $query = $_GET;
    unset($query['u5path']);
    $query = ['l' => $m[1]] + $query;
    if (($m[2] ?? '') !== '') $query = ['c' => $m[2]] + $query;
    $dir = rtrim(str_replace('\\', '/', dirname((string)($_SERVER['SCRIPT_NAME'] ?? '/index.php'))), '/');
    header('Location: ' . $dir . '/index.php?' . http_build_query($query, '', '&', PHP_QUERY_RFC3986), true, 302);
    exit;
})();
