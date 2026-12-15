<?php
/*
 * u5CMS NG bootstrap. Include it from the GLOBAL scope of every entry script:
 * the private config.php assigns plain global variables, and page PHP written
 * for earlier versions reads them as globals ($lan1na, $mymail, ...).
 */
if (isset($_SERVER['SCRIPT_FILENAME']) && realpath($_SERVER['SCRIPT_FILENAME']) === __FILE__) { http_response_code(404); exit; }   // never an address of its own
if (!defined('U5NG_VERSION')) {
    define('U5NG_VERSION', '20.0.0-alpha.1');
    define('U5NG_ROOT', __DIR__);

    spl_autoload_register(static function ($class) {
        if (strncmp($class, 'U5\\', 3) !== 0) return;
        $file = __DIR__ . '/src/' . str_replace('\\', '/', substr($class, 3)) . '.php';
        if (is_file($file)) require $file;
    });

    // NG never relies on PHP's character-set defaults (default_charset,
    // mbstring's internal encoding): classic code sets them to Windows-1252 and
    // page PHP depends on that, e.g. htmlspecialchars($x) without a charset.
    // NG passes 'UTF-8' explicitly and sends its own Content-Type headers.
    if (getenv('U5NG_DEBUG') === '1') { error_reporting(E_ALL); ini_set('display_errors', '1'); }

    $u5ngConfigFile = getenv('U5NG_CONFIG') ?: __DIR__ . '/config.php';
    if (!is_file($u5ngConfigFile)) {
        http_response_code(503);
        header('Content-Type: text/plain; charset=UTF-8');
        exit("u5CMS: config.php is missing. Copy config.php.sample to config.php and enter the database settings.\n");
    }
    require_once __DIR__ . '/myfunctions.inc.php';
    // The classic connect.inc.php may already have loaded config.php; loading it
    // twice would redeclare functions a site defined there (UPLOADexec, ...).
    if (!isset($GLOBALS['db'], $GLOBALS['host'])) require $u5ngConfigFile;
    if (is_file(__DIR__ . '/config.ng.php')) require __DIR__ . '/config.ng.php'; // optional NG-only settings

    U5\App::boot();
}
