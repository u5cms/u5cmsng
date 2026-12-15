<?php
/*
 * Helper for the classic part of r/runonce.php. Plain syntax on purpose: this
 * file is read on every PHP version a classic installation runs on, also
 * where u5CMS NG itself stays switched off (see src/php-gate.php).
 */
if (isset($_SERVER['SCRIPT_FILENAME']) && realpath($_SERVER['SCRIPT_FILENAME']) === __FILE__) { http_response_code(404); exit; }   // never an address of its own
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
