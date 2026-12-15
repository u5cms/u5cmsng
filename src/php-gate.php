<?php
/*
 * u5CMS NG runs on PHP 8.2 or newer. An installation on an older PHP keeps
 * working after NG has been copied over it: visitor pages come from the
 * classic front controller (index-classic.php), the classic backend
 * (u5admin/) is unchanged, r/runonce.php performs the classic upgrade only.
 * NG switches itself on when the server's PHP is raised.
 *
 * Plain syntax on purpose: this file and every file that runs before the
 * check must be readable by old PHP versions. The same number stands in
 * index.php, authuser.php, sendintranetlogin.php, r/runonce.php and u5/*.php.
 */
if (isset($_SERVER['SCRIPT_FILENAME']) && realpath($_SERVER['SCRIPT_FILENAME']) === __FILE__) { http_response_code(404); exit; }   // never an address of its own
if (!defined('U5NG_MIN_PHP_ID')) define('U5NG_MIN_PHP_ID', 80200);

if (!function_exists('u5ngPhpTooOld')) {
    /** The page shown instead of the NG backend on an older PHP. */
    function u5ngPhpTooOld() {
        header('Content-Type: text/html; charset=UTF-8');
        header('Cache-Control: no-store');
        echo '<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            . '<title>u5CMS NG</title><style>body{font:16px/1.5 system-ui,sans-serif;max-width:38em;margin:12vh auto;padding:0 1.2em;color:#1d1d1b}'
            . 'a{color:#0b6b4f}code{background:#f0efe9;padding:.1em .3em;border-radius:3px}</style></head><body>'
            . '<h1>u5CMS NG needs PHP 8.2</h1>'
            . '<p>This server runs PHP ' . htmlspecialchars(PHP_VERSION, ENT_QUOTES, 'UTF-8') . '. The website and the '
            . '<a href="../u5admin/">classic backend</a> work as before.</p>'
            . '<p>After the server has been raised to PHP 8.2 or newer, copy <code>r/runonce.php</code> from the update package '
            . 'into <code>r/</code> once more and sign in: u5CMS NG then completes its update.</p></body></html>';
    }
}
