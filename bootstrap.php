<?php
/*
 * u5CMS NG bootstrap. Include it from the GLOBAL scope of every entry script:
 * the private config.php assigns plain global variables, and page PHP written
 * for earlier versions reads them as globals ($lan1na, $mymail, ...).
 */
if (!defined('U5NG_VERSION')) {
    define('U5NG_VERSION', '20.0.0-alpha.1');
    define('U5NG_ROOT', __DIR__);

    spl_autoload_register(static function ($class) {
        if (strncmp($class, 'U5\\', 3) !== 0) return;
        $file = __DIR__ . '/src/' . str_replace('\\', '/', substr($class, 3)) . '.php';
        if (is_file($file)) require $file;
    });

    $u5ngDebug = getenv('U5NG_DEBUG') === '1';
    error_reporting($u5ngDebug ? E_ALL : (E_ALL & ~E_NOTICE & ~E_WARNING & ~E_DEPRECATED & ~E_USER_DEPRECATED));
    ini_set('display_errors', $u5ngDebug ? '1' : '0');
    ini_set('default_charset', 'UTF-8');
    mb_internal_encoding('UTF-8');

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
