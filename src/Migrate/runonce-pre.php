<?php
/*
 * First part of r/runonce.php (global scope, classic backend environment).
 *
 * The classic upgrade replaces the whole `inserts` table with the canonical
 * syntax definitions. Rows a site added itself would be lost; they are
 * remembered here and restored by runonce-post.php.
 */
if (isset($_SERVER['SCRIPT_FILENAME']) && realpath($_SERVER['SCRIPT_FILENAME']) === __FILE__) { http_response_code(404); exit; }   // never an address of its own
if (!defined('U5NG_RUNONCE')) return;                                   // only as a part of r/runonce.php
$u5ngRunonce = ['custom_inserts' => [], 'errors' => [], 'started' => microtime(true)];
try {
    require_once dirname(__DIR__, 2) . '/bootstrap.php';
    $u5ngRunonce['custom_inserts'] = U5\Migrate\Migrator::snapshotInserts();
} catch (Throwable $u5ngError) {
    $u5ngRunonce['errors'][] = 'pre: ' . $u5ngError->getMessage();
    error_log('u5CMS NG runonce (pre): ' . $u5ngError->getMessage());
}
unset($u5ngError);
