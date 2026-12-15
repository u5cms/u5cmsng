<?php
/*
 * u5CMS NG backend API (JSON). See src/Admin/Api.php.
 *
 * Runs in the global scope inside the classic backend environment
 * (u5admin/connect.inc.php): the classic user check stays authoritative, and
 * writes use the classic save primitives in their Windows-1252 world.
 */
$u5ngRoot = dirname(__DIR__);
chdir($u5ngRoot . '/u5admin');
require $u5ngRoot . '/bootstrap.php';
U5\Admin\Api::guard();
ob_start();                       // classic includes must not leak markup into the JSON answer
require_once 'connect.inc.php';
ob_end_clean();
ini_set('default_charset', 'UTF-8');
U5\Admin\Api::dispatch((string)($_GET['a'] ?? ''));
