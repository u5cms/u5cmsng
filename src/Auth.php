<?php
namespace U5;

/**
 * Backend and visitor sessions.
 *
 * NG keeps the classic session cookies (u = login, p = installation-bound
 * hash of the stored password hash). Every session therefore survives the
 * upgrade, and a login in the NG backend is also valid in the classic
 * backend and in classic modules (single sign-on in both directions).
 */
final class Auth
{
    private App $app;
    private ?array $account = null;
    private bool $checked = false;

    public function __construct(App $app) { $this->app = $app; }

    public static function normalise(string $login): string
    {
        $login = trim($login);
        if (function_exists('u5flatidnlower')) return (string)\u5flatidnlower(Text::toCp1252($login));
        return mb_strtolower($login, 'UTF-8');
    }

    /** The signed-in backend account (from the u/p cookies), or null. */
    public function account(): ?array
    {
        if ($this->checked) return $this->account;
        $this->checked = true;
        $basic = $this->basicAuth();
        $u = (string)($basic ? ($_SERVER['PHP_AUTH_USER'] ?? '') : ($_COOKIE['u'] ?? ''));
        $p = (string)($basic ? ($_SERVER['PHP_AUTH_PW'] ?? '') : ($_COOKIE['p'] ?? ''));
        if ($u === '' || $p === '') return null;
        try {
            $row = $this->app->db()->one("SELECT * FROM accounts WHERE TRIM(email)!='' AND TRIM(pw)!='' AND email=?", [self::normalise($u)]);
        } catch (\Throwable $e) { return null; }
        if (!$row) return null;
        $expected = $basic ? Legacy::shaHash($p) : Legacy::cookieFromStored((string)$row['pw']);
        $given = $basic ? (string)$row['pw'] : $p;
        if (hash_equals($expected, $given)) $this->account = $row;
        return $this->account;
    }

    /** $usesessioninsteadofbasicauth='no': HTTP basic authentication instead of the session cookies. */
    public function basicAuth(): bool
    {
        return $this->app->config->is('usesessioninsteadofbasicauth', 'no');
    }

    public function backendUser(): ?string { return $this->account()['email'] ?? null; }

    public function isSuperAdmin(): bool { return (int)($this->account()['accadmin'] ?? 0) === 1; }

    /** Higher admin rights (HIADRI) required for an area unless config.php relaxes it. */
    public function may(string $area): bool
    {
        if (!$this->account()) return false;
        $setting = $area . 'RqHIADRI';
        if ($this->app->config->get($setting) === 'no') return true;
        return $this->isSuperAdmin();
    }

    public function throttled(string $login): int
    {
        $c = $this->app->config;
        $minutes = max(1, (int)$c->get('minutestowaitaftertoomanyloginattempts'));
        $allowed = max(1, (int)$c->get('allowedloginattemptsbeforepausing'));
        $n = (int)$this->app->db()->value('SELECT COUNT(*) FROM loginattempts WHERE timestamp>? AND username=? AND ip=?',
            [time() - $minutes * 60, self::normalise($login), $_SERVER['REMOTE_ADDR'] ?? '']);
        return $n > $allowed ? $minutes : 0;
    }

    public function login(string $login, string $password): bool
    {
        $db = $this->app->db();
        $key = self::normalise($login);
        $row = $db->one("SELECT * FROM accounts WHERE TRIM(email)!='' AND TRIM(pw)!='' AND email=?", [$key]);
        if (!$row || !hash_equals((string)$row['pw'], Legacy::shaHash($password))) {
            $db->exec('INSERT INTO loginattempts (username, timestamp, ip) VALUES (?,?,?)', [$key, time(), $_SERVER['REMOTE_ADDR'] ?? '']);
            return false;
        }
        $cookie = Legacy::cookieFromStored((string)$row['pw']);
        $secure = $this->app->https();
        setcookie('u', $row['email'], ['expires' => 0, 'path' => '/', 'secure' => $secure, 'httponly' => true, 'samesite' => 'Lax']);
        setcookie('p', $cookie, ['expires' => 0, 'path' => '/', 'secure' => $secure, 'httponly' => true, 'samesite' => 'Lax']);
        $_COOKIE['u'] = $row['email'];
        $_COOKIE['p'] = $cookie;
        $db->exec('UPDATE accounts SET lastused=? WHERE email=?', [time(), $row['email']]);
        $this->checked = false;
        $this->app->trxlog('login (NG backend)', $row['email']);
        return true;
    }

    public function logout(): void
    {
        foreach (['u', 'p'] as $k) setcookie($k, '', ['expires' => time() - 3600, 'path' => '/']);
        unset($_COOKIE['u'], $_COOKIE['p']);
        $this->account = null;
    }

    public function setPassword(string $email, string $password): void
    {
        $this->app->db()->exec('UPDATE accounts SET pw=? WHERE email=?', [Legacy::shaHash($password), $email]);
    }

    // ------------------------------------------------------------ CSRF

    public function csrf(): string
    {
        $this->session();
        if (empty($_SESSION['u5ng_csrf'])) $_SESSION['u5ng_csrf'] = bin2hex(random_bytes(24));
        return $_SESSION['u5ng_csrf'];
    }

    public function checkCsrf(?string $token): bool
    {
        $this->session();
        return is_string($token) && !empty($_SESSION['u5ng_csrf']) && hash_equals($_SESSION['u5ng_csrf'], $token);
    }

    private function session(): void
    {
        if (session_status() === PHP_SESSION_ACTIVE) return;
        session_name('u5ngadmin');
        session_set_cookie_params(['path' => '/', 'httponly' => true, 'samesite' => 'Strict', 'secure' => $this->app->https()]);
        @session_start();
    }
}
