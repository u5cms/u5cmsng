<?php
// An action of the backend is started from a page of the backend. A link on another site, in an
// e-mail or typed into the address bar must not start it. The browser says where a request comes
// from (Sec-Fetch-Site); one that does not say is judged by the page it names as its origin.
if (!function_exists('u5RequireBackendOrigin')) {
function u5RequireBackendOrigin() {
    $site = isset($_SERVER['HTTP_SEC_FETCH_SITE']) ? strtolower($_SERVER['HTTP_SEC_FETCH_SITE']) : '';
    if ($site === 'same-origin') return;
    if ($site === '') {
        $from = isset($_SERVER['HTTP_REFERER']) ? parse_url($_SERVER['HTTP_REFERER'], PHP_URL_HOST) : null;
        $host = isset($_SERVER['HTTP_HOST']) ? preg_replace('/:[0-9]+$/', '', $_SERVER['HTTP_HOST']) : '';
        if ($from === null || $from === false || strcasecmp((string)$from, $host) === 0) return;
    }
    http_response_code(403);
    exit('This action can only be started from within the backend.');
}
}
u5RequireBackendOrigin();
