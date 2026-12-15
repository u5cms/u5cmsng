<?php
/*
 * First part of r/runonce.php (global scope, classic backend environment).
 *
 * The classic upgrade replaces the whole `inserts` table with the canonical
 * syntax definitions. Rows a site added itself would be lost; they are
 * remembered here and restored by runonce-post.php.
 */
if (!function_exists('u5ngRunonceColumnNeeds')) {
    /**
     * Does a classic column-widening statement still have work to do?
     * Repeating it on a current schema would reset the column to utf8mb3
     * (and, for mailsubject, shorten it to 255 characters) on every update.
     * Unknown state => true, so an old schema is always upgraded.
     */
    function u5ngRunonceColumnNeeds($table, $column, $target) {
        $r = mysql_query("SELECT DATA_TYPE, CHARACTER_MAXIMUM_LENGTH FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='"
            . mysql_real_escape_string($table) . "' AND COLUMN_NAME='" . mysql_real_escape_string($column) . "'");
        $row = $r ? mysql_fetch_assoc($r) : null;
        if (!$row) return true;
        $type = strtolower((string)$row['DATA_TYPE']);
        if ($target === 'mediumtext') return !in_array($type, array('mediumtext', 'longtext'), true);
        if ($target === 'wider-varchar') return $type === 'varchar' && (int)$row['CHARACTER_MAXIMUM_LENGTH'] < 255;
        return true;
    }
}

$u5ngRunonce = ['custom_inserts' => [], 'errors' => [], 'started' => microtime(true)];
try {
    require_once dirname(__DIR__, 2) . '/bootstrap.php';
    $u5ngRunonce['custom_inserts'] = U5\Migrate\Migrator::snapshotInserts();
} catch (Throwable $u5ngError) {
    $u5ngRunonce['errors'][] = 'pre: ' . $u5ngError->getMessage();
    error_log('u5CMS NG runonce (pre): ' . $u5ngError->getMessage());
}
unset($u5ngError);
