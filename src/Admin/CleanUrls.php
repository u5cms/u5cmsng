<?php
namespace U5\Admin;

use U5\App;

/**
 * Short addresses: /de/workshop redirects to index.php?c=workshop&l=de.
 *
 * They are an opt-in block in the root .htaccess (Apache mod_rewrite). The
 * block is written only on request and verified with a real request; if the
 * server does not answer as expected the previous .htaccess is restored, so
 * enabling the feature can never take a site offline.
 */
final class CleanUrls
{
    private const BEGIN = '# BEGIN u5CMS NG short addresses';
    private const END = '# END u5CMS NG short addresses';

    public static function enabled(string $root): bool
    {
        $f = $root . '/.htaccess';
        return is_file($f) && str_contains((string)file_get_contents($f), self::BEGIN);
    }

    public static function block(array $codes): string
    {
        $alts = implode('|', array_map(static fn($c) => preg_quote($c, '/'), $codes));
        return self::BEGIN . "\n<IfModule mod_rewrite.c>\nRewriteEngine On\nRewriteCond %{REQUEST_FILENAME} !-f\nRewriteCond %{REQUEST_FILENAME} !-d\n"
            . 'RewriteRule ^(' . $alts . ')/([A-Za-z0-9!_-]+)/?$ index.php?c=$2&l=$1 [R=302,L,QSA]' . "\n"
            . 'RewriteRule ^(' . $alts . ')/?$ index.php?l=$1 [R=302,L,QSA]' . "\n</IfModule>\n" . self::END . "\n";
    }

    private static function strip(string $htaccess): string
    {
        return (string)preg_replace('/' . preg_quote(self::BEGIN, '/') . '.*?' . preg_quote(self::END, '/') . '\n?/s', '', $htaccess);
    }

    public static function set(App $app, bool $enable): array
    {
        $file = $app->root . '/.htaccess';
        $before = is_file($file) ? (string)file_get_contents($file) : null;
        $clean = $before === null ? '' : self::strip($before);
        if (!$enable) {
            if ($before !== null && $clean !== $before) {
                if (trim($clean) === '') @unlink($file); else file_put_contents($file, $clean);
            }
            return ['ok' => true, 'message' => 'Short addresses are switched off.'];
        }
        $site = $app->site();
        $codes = [];
        foreach ($site->activeSlots() as $slot) $codes[] = $site->codes()[$slot];
        $codes = array_values(array_filter($codes, static fn($c) => preg_match('/^[A-Za-z0-9]{1,10}$/', $c)));
        if (!$codes) return ['ok' => false, 'message' => 'No language codes are configured.'];
        if (!is_writable($app->root) && !($before !== null && is_writable($file))) return ['ok' => false, 'message' => 'The installation directory is not writable.'];
        $restore = static function () use ($file, $before) {
            if ($before === null) @unlink($file); else file_put_contents($file, $before);
        };
        if (file_put_contents($file, rtrim($clean) . ($clean === '' ? '' : "\n\n") . self::block($codes)) === false) {
            return ['ok' => false, 'message' => 'Cannot write .htaccess.'];
        }
        // Verify with real requests: the site must still answer and the short address must redirect.
        $base = $app->baseUrl();
        $home = self::probe($base . 'index.php?l=' . $codes[0]);
        $short = self::probe($base . $codes[0] . '/');
        if ($home['status'] !== 200 || !in_array($short['status'], [301, 302], true) || !str_contains($short['location'], 'index.php?l=' . $codes[0])) {
            $restore();
            return ['ok' => false, 'message' => 'The server did not apply the rule (site ' . $home['status'] . ', short address ' . $short['status']
                . '). The previous .htaccess was restored. Apache with mod_rewrite and AllowOverride FileInfo is required.'];
        }
        return ['ok' => true, 'message' => 'Short addresses are active, e.g. ' . $base . $codes[0] . '/…'];
    }

    private static function probe(string $url): array
    {
        $ctx = stream_context_create(['http' => ['method' => 'GET', 'timeout' => 8, 'follow_location' => 0, 'ignore_errors' => true,
            'header' => "Accept-Language: en\r\nUser-Agent: u5CMS-NG-selftest\r\n"], 'ssl' => ['verify_peer' => false, 'verify_peer_name' => false]]);
        $body = @file_get_contents($url, false, $ctx);
        $status = 0;
        $location = '';
        foreach ($http_response_header ?? [] as $h) {
            if (preg_match('~^HTTP/\S+\s+(\d{3})~', $h, $m)) $status = (int)$m[1];
            if (stripos($h, 'Location:') === 0) $location = trim(substr($h, 9));
        }
        return ['status' => $body === false && $status === 0 ? 0 : $status, 'location' => $location];
    }
}
