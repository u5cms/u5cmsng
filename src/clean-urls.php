<?php
/*
 * Short addresses for servers that route unknown paths to index.php with a
 * "u5path" parameter (nginx try_files, custom routers): /de/workshop is
 * redirected to the canonical index.php?c=workshop&l=de, in one step also for
 * the old name of a renamed page. Apache installations
 * use the optional .htaccess block instead (backend, "System").
 */
if (isset($_SERVER['SCRIPT_FILENAME']) && realpath($_SERVER['SCRIPT_FILENAME']) === __FILE__) { http_response_code(404); exit; }   // never an address of its own
(static function () {
    $path = (string)($_GET['u5path'] ?? '');
    if ($path === '') return;
    if (!preg_match('~^([A-Za-z0-9]{1,10})(?:/([A-Za-z0-9!_\-]{0,255}))?/?$~', $path, $m)) return;
    $fromPath = ['l' => $m[1]];
    if (($m[2] ?? '') !== '') $fromPath = ['c' => $m[2]] + $fromPath;
    // The redirect itself is sent by U5\Redirects::visit() after the bootstrap,
    // so that a short address of a renamed page also arrives in one step. It
    // passes the rest of the query on as it was sent.
    $GLOBALS['u5ngCleanQuery'] = $fromPath;
    $query = $_GET;
    unset($query['u5path']);
    $_GET = $fromPath + $query;
})();
