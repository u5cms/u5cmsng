<?php
// Router for PHP's built-in server in tests: refuses the private folder the way a web server
// configured for the site does, and leaves every other request to the server.
if (preg_match('#^/fileversions(/|$)#', (string)parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH))) {
    http_response_code(403);
    echo 'Forbidden';
    return true;
}
return false;
