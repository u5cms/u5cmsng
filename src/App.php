<?php
namespace U5;

/** Service locator for one request. */
final class App
{
    private static ?App $instance = null;

    public Config $config;
    private ?Db $db = null;
    private ?Site $site = null;
    private ?Auth $auth = null;
    public string $root;

    private function __construct()
    {
        $this->config = new Config();
        $this->root = U5NG_ROOT;
    }

    public static function boot(): App
    {
        if (!self::$instance) self::$instance = new App();
        return self::$instance;
    }

    public static function get(): App
    {
        if (!self::$instance) throw new \LogicException('u5CMS NG is not booted.');
        return self::$instance;
    }

    public function db(): Db { return $this->db ??= new Db($this->config); }
    public function site(): Site { return $this->site ??= new Site($this); }
    public function auth(): Auth { return $this->auth ??= new Auth($this); }

    public function path(string $rel = ''): string { return $this->root . ($rel === '' ? '' : '/' . ltrim($rel, '/')); }

    public function https(): bool
    {
        return (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off')
            || strtolower($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? '') === 'https';
    }

    /** Base URL of the installation (directory of the front controller), with trailing slash. */
    public function baseUrl(): string
    {
        $script = $_SERVER['SCRIPT_NAME'] ?? '/index.php';
        $dir = rtrim(str_replace('\\', '/', dirname($script)), '/');
        if (preg_match('~/u5admin$~', $dir)) $dir = substr($dir, 0, -8);
        return ($this->https() ? 'https://' : 'http://') . ($_SERVER['HTTP_HOST'] ?? 'localhost') . $dir . '/';
    }

    public function trxlog(string $trx, string $operator = ''): void
    {
        try {
            $this->db()->exec('INSERT INTO trxlog (operator, trx, ts, ip) VALUES (?,?,?,?)',
                [$operator !== '' ? $operator : ($this->auth()->backendUser() ?? ''), mb_substr($trx, 0, 255), time(), $_SERVER['REMOTE_ADDR'] ?? '']);
        } catch (\Throwable $e) { /* logging must never break a request */ }
    }
}
