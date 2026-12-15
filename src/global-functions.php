<?php
/*
 * Function-scope execution of PHP inside a :dat parameter, as the classic
 * renderspecialphp() did (global scope is used for page content instead, see
 * src/run-pieces.php).
 */
if (isset($_SERVER['SCRIPT_FILENAME']) && realpath($_SERVER['SCRIPT_FILENAME']) === __FILE__) { http_response_code(404); exit; }   // never an address of its own
function u5ng_snippet_eval(string $__u5code): string
{
    global $executephp, $row_a;
    ob_start();
    try {
        eval($__u5code);
    } finally {
        $__u5out = ob_get_clean();
    }
    return (string)$__u5out;
}
