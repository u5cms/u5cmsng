<?php
/*
 * Live preview for the NG backend: renders a page with unsaved source in the
 * site template, using the same NG renderer as visitor pages. Signed-in
 * backend users only (page PHP runs here exactly as it would after saving).
 */
if (isset($_SERVER['SCRIPT_FILENAME']) && realpath($_SERVER['SCRIPT_FILENAME']) === __FILE__) { http_response_code(404); exit; }   // never an address of its own
if (!defined('U5NG_ENTRY')) return;                                     // only through the stub in u5/
chdir($u5ngRoot);
$_GET['l'] = (string)($_POST['l'] ?? ($_GET['l'] ?? ''));
$_GET['c'] = (string)($_POST['name'] ?? ($_GET['c'] ?? ''));
require_once 'connect.inc.php';
require_once 'chglang.inc.php';
require_once 'render.inc.php';
require $u5ngRoot . '/bootstrap.php';
header_remove('Location');

$u5ngApp = U5\App::get();
if (!$u5ngApp->auth()->account() || !$u5ngApp->auth()->checkCsrf($_POST['token'] ?? null)) {
    http_response_code(403);
    exit('Preview requires a signed-in backend session.');
}
$_SERVER['PHP_AUTH_USER'] = (string)$u5ngApp->auth()->backendUser();

$u5ngSite = $u5ngApp->site();
$u5ngSite->previewMode = 1;
$u5ngRow = $u5ngSite->resource($_GET['c']);
if (!$u5ngRow) { http_response_code(404); exit('Unknown object.'); }
foreach (['content', 'title', 'desc', 'key'] as $u5ngField) {
    foreach ([1, 2, 3, 4, 5] as $u5ngSlot) {
        $u5ngKey = $u5ngField . '_' . $u5ngSlot;
        if (!isset($_POST[$u5ngKey]) || !is_string($_POST[$u5ngKey])) continue;
        $u5ngText = $_POST[$u5ngKey];
        // The editor sends texts in the NG notation, except the fields it names in "classic".
        if ($u5ngField === 'content' && $u5ngRow['typ'] !== 'c' && U5\Syntax\Source::on($u5ngApp) && !in_array($u5ngKey, explode(',', (string)($_POST['classic'] ?? '')), true)) {
            $u5ngText = U5\Syntax\Source::converter($u5ngApp)->toClassic($u5ngText);
        }
        $u5ngRow[$u5ngKey] = U5\Text::legacySafe($u5ngText);
    }
}
$u5ngRow['hidden'] = 0;           // an offline page can still be previewed
$u5ngFront = new U5\Front($u5ngApp);
$u5ngFront->override($u5ngRow);
$u5ngFront->headInsert = '<base href="' . U5\Text::h($u5ngApp->baseUrl()) . '" target="_blank" />'
    . '<script>document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a[href]");if(a&&!a.hasAttribute("data-fancybox"))e.preventDefault();},true);</script>';
header('X-Frame-Options: SAMEORIGIN');
header('Cache-Control: no-store');
$u5ngPreamble = '';
unset($u5ngRow, $u5ngField, $u5ngSlot, $u5ngKey, $u5ngSite, $u5ngApp, $u5ngText);
require $u5ngRoot . '/src/run-pieces.php';
