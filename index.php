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

// Editor previews of the classic backend (p=1/p=2) and an explicit
// comparison view (?u5classic=1, administrators only) use the classic renderer.
if (in_array((string)($_GET['p'] ?? ''), ['1', '2'], true)) { require __DIR__ . '/index-classic.php'; exit; }

require __DIR__ . '/src/clean-urls.php';

require_once 'connect.inc.php';
require_once 'chglang.inc.php';
require_once 'aclan.inc.php';
require_once 'render.inc.php';
if (isset($_GET['q'])) $_GET['q'] = str_replace('</script', ' /script', str_replace(' ', ',', trim(str_replace(',', ' ', (string)$_GET['q']))));

require __DIR__ . '/bootstrap.php';
ini_set('default_charset', 'UTF-8');

if (isset($_GET['u5classic']) && U5\App::get()->auth()->backendUser() !== null) { require __DIR__ . '/index-classic.php'; exit; }

// Access gate, trusted browsers, cookie refresh and background indexing (classic).
ob_start();
require_once 'login.inc.php';
require_once 'htaccessandindexer.inc.php';
$u5ngPreamble = U5\Text::fromCp1252((string)ob_get_clean());

$u5ngFront = new U5\Front(U5\App::get());
$u5ngFront->resolve();
$row_a = $u5ngFront->row();   // classic page code reads $row_a
$u5ngHtml = $u5ngFront->page($u5ngPreamble);

if (!headers_sent()) header('Content-Type: text/html; charset=UTF-8');
echo $u5ngHtml;
