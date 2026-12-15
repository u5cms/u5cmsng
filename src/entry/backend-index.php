<?php
/*
 * u5CMS NG backend: application shell and sign-in.
 *
 * The interface itself is u5/assets/app.js talking to u5/api.php.
 * Sessions are the classic u/p cookies, so signing in here also opens the
 * classic backend (u5admin/) and vice versa.
 */
if (isset($_SERVER['SCRIPT_FILENAME']) && realpath($_SERVER['SCRIPT_FILENAME']) === __FILE__) { http_response_code(404); exit; }   // never an address of its own
if (!defined('U5NG_ENTRY')) return;                                     // only through the stub in u5/
require $u5ngRoot . '/bootstrap.php';
$app = U5\App::get();
$auth = $app->auth();
$h = static fn($s) => U5\Text::h((string)$s);
header('Content-Type: text/html; charset=UTF-8');
header('X-Frame-Options: SAMEORIGIN');
header('Referrer-Policy: same-origin');
header('Cache-Control: no-store');

// $forcehttpsonbackend='yes' (config.php), with the installation's own HTTPS test.
if ((string)$app->config->get('forcehttpsonbackend') === 'yes') {
    $httpsisinuse = false;
    eval((string)$app->config->get('evaluateifhttpsisinuse', ''));
    if (!$httpsisinuse) {
        $url = str_replace((string)$app->config->get('searchforthisinhttpsurl', ''), (string)$app->config->get('replacewiththisinhttpsurl', ''),
            'https://' . ($_SERVER['HTTP_HOST'] ?? '') . ($_SERVER['REQUEST_URI'] ?? ''));
        header('Location: ' . $url);
        exit;
    }
}

if (isset($_GET['logout'])) {
    if ($auth->checkCsrf($_GET['logout'])) $auth->logout();
    header('Location: ./');
    exit;
}

$error = '';
if (!$auth->account()) {
    if ($auth->basicAuth()) {
        header('WWW-Authenticate: Basic realm="' . ($app->config->get('u5cmsrealm') ?: 'LOGIN') . '", charset="UTF-8"');
        http_response_code(401);
        exit('Sign in with your backend account.');
    }
    if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST') {
        $login = (string)($_POST['u'] ?? '');
        if (!$auth->checkCsrf($_POST['token'] ?? null)) {
            $error = 'The form expired. Please try again.';
        } elseif (($wait = $auth->throttled($login)) > 0) {
            $error = 'Too many attempts. Try again in ' . $wait . ' min.';
        } elseif ($auth->login($login, (string)($_POST['p'] ?? ''))) {
            header('Location: ./' . (isset($_GET['edit']) ? '?edit=' . rawurlencode((string)$_GET['edit']) . '&l=' . rawurlencode((string)($_GET['l'] ?? '')) : ''));
            exit;
        } else {
            $error = 'Unknown account or wrong password.';
        }
    }
    $token = $auth->csrf();
    ?><!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>u5CMS · Sign in</title><link rel="stylesheet" href="assets/app.css?v=<?= $h(U5NG_VERSION) ?>"></head>
<body class="login"><main class="login-card">
<div class="brand"><span class="brand-mark">u5</span><span>CMS</span></div>
<h1>Sign in</h1>
<?php if ($error !== '') echo '<p class="login-error" role="alert">' . $h($error) . '</p>'; ?>
<form method="post" autocomplete="on">
<input type="hidden" name="token" value="<?= $h($token) ?>">
<label>Account<input name="u" type="text" autocomplete="username" autofocus required></label>
<label>Password<input name="p" type="password" autocomplete="current-password" required></label>
<button type="submit" class="primary">Sign in</button>
</form>
<p class="login-links"><a href="../reset.php">Forgot password</a> · <a href="../u5admin/">Classic backend</a> · <a href="../">Website</a></p>
</main></body></html><?php
    exit;
}

$boot = [
    'token' => $auth->csrf(),
    'version' => U5NG_VERSION,
    'edit' => (string)($_GET['edit'] ?? ''),
    'lang' => (string)($_GET['l'] ?? ''),
];
?><!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>u5CMS</title>
<link rel="stylesheet" href="assets/app.css?v=<?= $h(U5NG_VERSION) ?>">
</head><body>
<div id="app" aria-busy="true"><p class="loading">u5CMS …</p></div>
<script>window.U5BOOT = <?= json_encode($boot, JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT) ?>;</script>
<script src="assets/visual.js?v=<?= $h(U5NG_VERSION) ?>"></script>
<script src="assets/app.js?v=<?= $h(U5NG_VERSION) ?>"></script>
</body></html>
