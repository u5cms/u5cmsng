<?php
namespace U5;

/**
 * Bridge to the classic (12.10) runtime.
 *
 * u5CMS NG replaces the frontend renderer and the backend, but pages may
 * contain PHP written for the classic runtime ([h:]<?php ... ?>[:h]), and
 * several modules (serial mail, calendar, PayPal, uploads, SAML, evidence
 * box, ...) remain classic code. That code works in Windows-1252 with the
 * mysql_* API. This class is the single charset boundary:
 *
 *   NG (UTF-8)  --Text::toCp1252-->  classic PHP  --Text::fromCp1252-->  NG
 *
 * The classic environment (connect.inc.php: mysql_* shim, def(), ehtml(),
 * render(), $lan1na ... globals) is loaded by the entry script in the global
 * scope before NG boots, exactly like the classic index.php did.
 */
final class Legacy
{
    public static function loaded(): bool
    {
        return function_exists('mysql_query') && function_exists('def');
    }

    /** May PHP in a resource run? ($executephp: onallpages | inarchiveonly | nowhere) */
    public static function phpAllowed(?array $row = null): bool
    {
        $mode = (string)App::get()->config->get('executephp');
        if ($mode === 'onallpages') return true;
        if ($mode === 'inarchiveonly') return $row !== null && (int)($row['deleted'] ?? 0) === 2;
        return false;
    }

    public static function hasPhp(string $s): bool
    {
        return stripos($s, '<?php') !== false || str_contains($s, '<?=');
    }

    /**
     * Execute rendered output that contains PHP (legacy: eval('?>'.$echo)),
     * in the global scope and in Windows-1252, and return UTF-8.
     */
    public static function evalOutput(string $html, ?array $row = null): string
    {
        if (!self::hasPhp($html) || !self::phpAllowed($row)) return $html;
        return self::globalEval('?>' . $html);
    }

    /** DAT parameters (legacy renderspecialphp): PHP may appear escaped as &lt;? */
    public static function runSnippet(string $s): string
    {
        if (strpos('x' . $s, '&lt;?') === false && strpos('x' . $s, '<?') === false) return $s;
        $row = $GLOBALS['row_a'] ?? null;
        if (!self::phpAllowed(is_array($row) ? $row : null)) return $s;
        return self::globalEval('?>' . str_replace(['&lt;', '&gt;'], ['<', '>'], $s));
    }

    public static function globalEval(string $code): string
    {
        self::prepareRuntime();
        $cp = Text::toCp1252($code);
        try {
            $out = \u5ng_global_eval($cp);
        } catch (\Throwable $e) {
            $out = getenv('U5NG_DEBUG') === '1' ? '<pre>' . htmlspecialchars((string)$e) . '</pre>' : '<!-- PHP error in page code -->';
        }
        return Text::fromCp1252($out);
    }

    /** Run a classic include (u5sys.*.php etc.) and capture its output as UTF-8. */
    public static function includeFile(string $file, array $vars = []): string
    {
        self::prepareRuntime();
        foreach ($vars as $k => $v) $GLOBALS[$k] = $v;
        return Text::fromCp1252(\u5ng_global_include($file));
    }

    /** Variables that classic page code relies on. */
    private static function prepareRuntime(): void
    {
        $site = App::get()->site();
        $_GET['c'] = $site->page;
        $_GET['l'] = $site->lang;
        if (self::loaded() && !isset($GLOBALS['result_b'])) {
            $GLOBALS['result_b'] = mysql_query("SELECT * FROM inserts WHERE source1 NOT like '[' AND source1 NOT like '[h:]' ORDER BY length(source1) DESC");
            $GLOBALS['num_b'] = $GLOBALS['result_b'] ? mysql_num_rows($GLOBALS['result_b']) : 0;
        }
        if (!function_exists('u5ng_global_eval')) require_once U5NG_ROOT . '/src/global-functions.php';
    }

    // ------------------------------------------------------------- SELF records

    public static function selfSql(string $table): string
    {
        if (!function_exists('u5onlymineSelfSql')) {
            if (is_file(U5NG_ROOT . '/onlymine.inc.php')) require_once U5NG_ROOT . '/onlymine.inc.php';
        }
        if (function_exists('u5onlymineSelfSql')) {
            return Text::fromCp1252((string)\u5onlymineSelfSql(Text::toCp1252($table)));
        }
        $user = (string)($_SERVER['PHP_AUTH_USER'] ?? '');
        if ($user === '') return ' AND 1=0';
        return " AND authuser='" . substr(App::get()->db()->quote(mb_strtolower($user)), 1, -1) . "'";
    }

    public static function usesDomainOwnership(): bool
    {
        return function_exists('u5onlymineUsesDomain') && \u5onlymineUsesDomain();
    }

    public static function domainHash(string $authuser): string
    {
        return function_exists('u5onlymineDomainHash') ? (string)\u5onlymineDomainHash($authuser) : '';
    }

    // ------------------------------------------------------------- sessions

    /**
     * Installation fingerprint hash of the classic session cookie "p".
     * NG frontend sessions use the same cookies (u, p), so visitors stay
     * signed in across the upgrade and classic modules see the same user.
     */
    public static function cookieHash(string $plainPassword): string
    {
        return self::cookieFromStored(self::shaHash($plainPassword));
    }

    public static function cookieFromStored(string $storedHash): string
    {
        $c = App::get()->config;
        $fp = $c->get('mymail') . $c->get('host') . $c->get('username') . $c->get('password') . $c->get('db');
        if ($c->is('sticksessiontoip')) $fp .= $_SERVER['REMOTE_ADDR'] ?? '';
        return sha1($c->get('sessioncookiehashsalt') . $fp . $storedHash);
    }

    /** Classic account hash "{SHA}base64(sha1)". */
    public static function shaHash(string $plain): string
    {
        return '{SHA}' . base64_encode(sha1(Text::legacySafe($plain), true));
    }
}
