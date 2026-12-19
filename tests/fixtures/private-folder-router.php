<?php
// Router for PHP's built-in server in tests: refuses the private folder and the folders with access
// rules under r/ the way a web server configured for the site does, and leaves every other request to the server.
if (preg_match('#^/fileversions(/|$)#', (string)parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH))) {
    http_response_code(403);
    echo 'Forbidden';
    return true;
}
// A folder under r/ with access rules of its own (.htaccess asking for a user): refused, as Apache does without a sign-in.
if (preg_match('#^/r/([^/]+)/#', (string)parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH), $m)
    && is_file($_SERVER['DOCUMENT_ROOT'].'/r/'.rawurldecode($m[1]).'/.htaccess')
    && preg_match('/Require valid-user|Deny from all/', (string)file_get_contents($_SERVER['DOCUMENT_ROOT'].'/r/'.rawurldecode($m[1]).'/.htaccess'))) {
    http_response_code(401);
    header('WWW-Authenticate: Basic realm="LOGIN"');
    echo 'Authorization Required';
    return true;
}
return false;
