<?php
/*
 * Sends a page assembled by U5\Front. Include this file from the GLOBAL scope
 * of an entry script with $u5ngFront (U5\Front) and $u5ngPreamble (string).
 *
 * Classic tasks - page PHP and u5sys.<slot>.php includes - run right here, at
 * the top level, as they did in the classic index.php: variables they create
 * are real globals, visible to "global $x" in page functions and to the slots
 * that follow. Their Windows-1252 output is converted by an output-buffer
 * callback, so it is also converted when page code calls exit.
 */
if (isset($_SERVER['SCRIPT_FILENAME']) && realpath($_SERVER['SCRIPT_FILENAME']) === __FILE__) { http_response_code(404); exit; }   // never an address of its own
if (!headers_sent()) header('Content-Type: text/html; charset=UTF-8');
ob_start([$u5ngFront, 'finish']);
foreach ($u5ngFront->pieces($u5ngPreamble ?? '') as $u5ngPiece) {
    if (is_string($u5ngPiece)) { echo $u5ngPiece; continue; }
    ob_start(['U5\\Legacy', 'convertBuffer']);
    try {
        if ($u5ngPiece[0] === 'include') include $u5ngPiece[1];
        else eval($u5ngPiece[1]);
    } catch (Throwable $u5ngError) {
        error_log('u5CMS page code: ' . $u5ngError->getMessage() . ' in ' . $u5ngError->getFile() . ':' . $u5ngError->getLine());
        echo getenv('U5NG_DEBUG') === '1' ? '<pre>' . htmlspecialchars((string)$u5ngError, ENT_QUOTES, 'ISO-8859-1') . '</pre>' : '<!-- page code error (see the PHP error log) -->';
    }
    ob_end_flush();
}
ob_end_flush();
unset($u5ngPiece, $u5ngError);
