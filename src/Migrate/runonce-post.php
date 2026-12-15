<?php
/*
 * Last part of r/runonce.php (global scope, classic backend environment):
 * the u5CMS NG migrations. Nothing here may interrupt the classic upgrade or
 * print database errors into the backend frame; the outcome is stored in the
 * update report instead.
 */
if (isset($_SERVER['SCRIPT_FILENAME']) && realpath($_SERVER['SCRIPT_FILENAME']) === __FILE__) { http_response_code(404); exit; }   // never an address of its own
if (!defined('U5NG_RUNONCE')) return;                                   // only as a part of r/runonce.php
try {
    require_once dirname(__DIR__, 2) . '/bootstrap.php';
    $u5ngReport = U5\Migrate\Migrator::run($u5ngRunonce ?? []);
    echo '<!-- u5CMS NG ' . U5NG_VERSION . ': ' . count($u5ngReport['steps']) . ' migration steps, '
        . count(array_filter($u5ngReport['steps'], static fn($s) => $s['status'] === 'error')) . ' with errors. See the update report in the backend. -->';
} catch (Throwable $u5ngError) {
    error_log('u5CMS NG runonce (post): ' . $u5ngError->getMessage());
    echo '<!-- u5CMS NG migrations could not run; see the PHP error log. -->';
}
unset($u5ngError);
