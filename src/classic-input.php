<?php
/*
 * Request parameters for classic code.
 *
 * Visitor pages used to be Windows-1252 documents, so browsers encoded the
 * non-ASCII characters of links and iframe addresses in Windows-1252, and
 * classic page code and endpoints expect exactly those bytes. Pages are
 * UTF-8 now, so the same link arrives UTF-8 encoded. This file turns UTF-8
 * parameters back into what a Windows-1252 page would have sent: the byte
 * for characters Windows-1252 has, &#NNN; for all others.
 *
 * Included by the entry points that take free text from page addresses:
 * index.php, authuser.php ([au:]) and sendintranetlogin.php ([in:]).
 * Not applied to "q" (the search decodes every form itself) and "u"
 * (login return addresses are passed on unchanged).
 */
if (isset($_SERVER['SCRIPT_FILENAME']) && realpath($_SERVER['SCRIPT_FILENAME']) === __FILE__) { http_response_code(404); exit; }   // never an address of its own
if (!function_exists('u5ngClassicChar')) {
    function u5ngClassicChar(string $char): string
    {
        $byte = @mb_convert_encoding($char, 'Windows-1252', 'UTF-8');
        if (is_string($byte) && strlen($byte) === 1 && $byte !== '?' && mb_convert_encoding($byte, 'UTF-8', 'Windows-1252') === $char) return $byte;
        return '&#' . mb_ord($char, 'UTF-8') . ';';
    }

    function u5ngClassicValue($value)
    {
        if (is_array($value)) return array_map('u5ngClassicValue', $value);
        if (!is_string($value) || !preg_match('/[\x80-\xFF]/', $value) || !mb_check_encoding($value, 'UTF-8')) return $value;
        return preg_replace_callback('/[^\x00-\x7F]/u', static fn($m) => u5ngClassicChar($m[0]), $value);
    }

    /** The raw query string: percent-encoded UTF-8 sequences become percent-encoded Windows-1252. */
    function u5ngClassicQuery(string $query): string
    {
        $utf8 = '(?:%C[2-9A-F]|%D[0-9A-F])%[89AB][0-9A-F]|%E[0-9A-F](?:%[89AB][0-9A-F]){2}|%F[0-4](?:%[89AB][0-9A-F]){3}';
        return preg_replace_callback('/' . $utf8 . '/i', static function ($m) {
            $char = rawurldecode($m[0]);
            return mb_check_encoding($char, 'UTF-8') ? rawurlencode(u5ngClassicChar($char)) : $m[0];
        }, $query);
    }

    function u5ngClassicInput(): void
    {
        foreach ($_GET as $u5ngKey => $u5ngValue) {
            if ($u5ngKey === 'q' || $u5ngKey === 'u') continue;
            $_GET[$u5ngKey] = u5ngClassicValue($u5ngValue);
        }
        if (isset($_SERVER['QUERY_STRING']) && is_string($_SERVER['QUERY_STRING']) && !preg_match('/(?:^|&)(?:q|u)=/', $_SERVER['QUERY_STRING'])) {
            $_SERVER['QUERY_STRING'] = u5ngClassicQuery($_SERVER['QUERY_STRING']);
        }
    }
}
u5ngClassicInput();
