<?php
/*
 * u5CMS NG backend: application shell and sign-in.
 * The code is src/entry/backend-index.php. This stub is plain syntax so that an
 * older PHP can read it and say what is missing (src/php-gate.php).
 */
$u5ngRoot = dirname(__DIR__);
require $u5ngRoot . '/src/php-gate.php';
if (PHP_VERSION_ID < U5NG_MIN_PHP_ID) { u5ngPhpTooOld(); exit; }
define('U5NG_ENTRY', 1);
require $u5ngRoot . '/src/entry/backend-index.php';
