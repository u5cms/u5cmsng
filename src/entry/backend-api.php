<?php
/*
 * u5CMS NG backend API (JSON). See src/Admin/Api.php.
 *
 * Runs in the global scope inside the classic backend environment
 * (u5admin/connect.inc.php): the classic user check stays authoritative, and
 * writes use the classic save primitives in their Windows-1252 world.
 */
if (isset($_SERVER['SCRIPT_FILENAME']) && realpath($_SERVER['SCRIPT_FILENAME']) === __FILE__) { http_response_code(404); exit; }   // never an address of its own
if (!defined('U5NG_ENTRY')) return;                                     // only through the stub in u5/
chdir($u5ngRoot . '/u5admin');
require $u5ngRoot . '/bootstrap.php';
U5\Admin\Api::guard();
ob_start();                       // classic includes must not leak markup into the JSON answer
require_once 'connect.inc.php';
ob_end_clean();
U5\Admin\Api::dispatch((string)($_GET['a'] ?? ''));
