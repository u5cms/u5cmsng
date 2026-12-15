<?php
/*
 * Live preview for the NG backend: renders a page with unsaved source in the
 * site template, using the same NG renderer as visitor pages. Signed-in
 * backend users only (page PHP runs here exactly as it would after saving).
 */
$u5ngRoot = dirname(__DIR__);
chdir($u5ngRoot);
$_GET['l'] = (string)($_POST['l'] ?? ($_GET['l'] ?? ''));
$_GET['c'] = (string)($_POST['name'] ?? ($_GET['c'] ?? ''));
require_once 'connect.inc.php';
require_once 'chglang.inc.php';
require_once 'render.inc.php';
require $u5ngRoot . '/bootstrap.php';
ini_set('default_charset', 'UTF-8');
header_remove('Location');

$u5ngApp = U5\App::get();
if (!$u5ngApp->auth()->account() || !$u5ngApp->auth()->checkCsrf($_POST['token'] ?? null)) {
    http_response_code(403);
    exit('Preview requires a signed-in backend session.');
}
$_SERVER['PHP_AUTH_USER'] = (string)$u5ngApp->auth()->backendUser();

$u5ngSite = $u5ngApp->site();
$u5ngFront = new U5\Front($u5ngApp);
$u5ngFront->resolve();
$u5ngSite->previewMode = 1;
$row_a = $u5ngSite->resource($_GET['c']);
if (!$row_a) { http_response_code(404); exit('Unknown object.'); }
foreach (['content', 'title', 'desc', 'key'] as $u5ngField) {
    foreach ([1, 2, 3, 4, 5] as $u5ngSlot) {
        $u5ngKey = $u5ngField . '_' . $u5ngSlot;
        if (isset($_POST[$u5ngKey]) && is_string($_POST[$u5ngKey])) $row_a[$u5ngKey] = U5\Text::legacySafe($_POST[$u5ngKey]);
    }
}
$row_a['hidden'] = 0;             // an offline page can still be previewed
$u5ngFront->override($row_a);
$u5ngHtml = $u5ngFront->page('');
$u5ngBase = '<base href="' . U5\Text::h($u5ngApp->baseUrl()) . '" target="_blank" />'
    . '<script>document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a[href]");if(a&&!a.hasAttribute("data-fancybox"))e.preventDefault();},true);</script>';
$u5ngHtml = preg_replace('/<head([^>]*)>/i', '<head$1>' . $u5ngBase, $u5ngHtml, 1);
header('Content-Type: text/html; charset=UTF-8');
header('X-Frame-Options: SAMEORIGIN');
header('Cache-Control: no-store');
echo $u5ngHtml;
