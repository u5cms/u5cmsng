<?php
/*
 * u5CMS NG front controller.
 *
 * Runs in the global scope on purpose: the classic environment (settings,
 * mysql_* API, language globals, session cookies, access gate) is prepared
 * exactly as the classic index.php did, so page PHP, SELF records, intranet
 * pages and classic modules see the same state. Rendering, templates, DAT,
 * navigation and search are done by NG in UTF-8.
 */

// On PHP older than 8.2 the installation stays classic (src/php-gate.php).
// The same applies while an administrator has placed the file "u5ng-off.txt"
// in fileversions/: one step back to the classic pages without restoring files.
if (PHP_VERSION_ID < 80200 || is_file(__DIR__ . '/fileversions/u5ng-off.txt')) { require __DIR__ . '/index-classic.php'; return; }

// Editor previews of the classic backend (p=1/p=2) and an explicit
// comparison view (?u5classic=1, administrators only) use the classic renderer.
if (in_array((string)($_GET['p'] ?? ''), ['1', '2'], true)) { require __DIR__ . '/index-classic.php'; exit; }

require __DIR__ . '/src/clean-urls.php';
require_once __DIR__ . '/src/classic-input.php';

require_once 'connect.inc.php';
require_once 'chglang.inc.php';
require_once 'aclan.inc.php';
require_once 'render.inc.php';
if (isset($_GET['q'])) $_GET['q'] = str_replace('</script', ' /script', str_replace(' ', ',', trim(str_replace(',', ' ', (string)$_GET['q']))));

require __DIR__ . '/bootstrap.php';

if (isset($_GET['u5classic']) && U5\App::get()->auth()->backendUser() !== null) { require __DIR__ . '/index-classic.php'; exit; }

// Short addresses, and old addresses of renamed pages: one redirect (src/Redirects.php).
U5\Redirects::visit(U5\App::get(), $GLOBALS['u5ngCleanQuery'] ?? null);

// Access gate, trusted browsers, cookie refresh and background indexing (classic).
ob_start();
if (($_COOKIE['hp'] ?? '') == '1' && ($_GET['p'] ?? '') != '') require_once 'hilite.inc.php';
require_once 'login.inc.php';
require_once 'htaccessandindexer.inc.php';
$u5ngPreamble = U5\Text::fromCp1252((string)ob_get_clean());

$u5ngFront = new U5\Front(U5\App::get());
require __DIR__ . '/src/run-pieces.php';
