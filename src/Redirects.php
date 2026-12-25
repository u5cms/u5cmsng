<?php
namespace U5;

/**
 * Old addresses after a rename, for visitors (the table is kept by
 * u5admin/redirects.inc.php).
 *
 * A request for ?c=OLD, where OLD is not a public page and the table says
 * that OLD was renamed, is answered with one redirect to the same address
 * with the current name: every other parameter, the language included,
 * stays as it was sent, repeated parameters in their order. The redirect
 * is permanent (301) for search engines, but marked "no-cache" so browsers
 * ask again: an old address can be taken over by a new page later, and a
 * bookmark must then reach that page.
 *
 * Short addresses (/de/walks on servers that pass "u5path") are resolved
 * here as well, so they too arrive in one step.
 */
final class Redirects
{
    /** Where a visitor asking for $name should go instead, or null. */
    public static function targetFor(App $app, string $name): ?string
    {
        if (!preg_match('/^!?[a-z0-9]{1,60}$/D', $name)) return null;
        $db = $app->db();
        try {
            $target = $db->value('SELECT target FROM u5ng_redirect WHERE old=? AND retired=0 ORDER BY id DESC LIMIT 1', [$name]);
        } catch (\Throwable $e) {
            return null;   // no table yet: no rename since the update
        }
        if (!is_string($target) || $target === '') return null;
        $here = $db->one('SELECT hidden FROM resources WHERE deleted!=1 AND name=? LIMIT 1', [$name]);
        if ($here && (int)$here['hidden'] < 1) return null;   // a public page under that name wins
        if (!$db->one('SELECT name FROM resources WHERE deleted!=1 AND name=? LIMIT 1', [$target])) return null;
        return $target;
    }

    /**
     * The number of the last rename. A form is drawn with it (g= in its
     * address, src/Render/Markup.php), so that the form handler can tell
     * which page a visitor answered when the name has moved on since.
     */
    public static function generation(App $app): int
    {
        static $n = null;
        if ($n !== null) return $n;
        try { return $n = (int)$app->db()->value('SELECT MAX(id) FROM u5ng_redirect'); }
        catch (\Throwable $e) { return $n = 0; }   // no table yet: no rename since the update
    }

    /**
     * Called by index.php after the bootstrap; ends the request when it redirects.
     *
     * $path holds what a short address gave (['c' => …, 'l' => …], src/clean-urls.php) or is null.
     * The query is never parsed and built again: PHP's own reading keeps only the last of
     * `tag=red&tag=blue` and renumbers `f[]=`, and a script in the visitor's browser would then
     * filter by less than the bookmark said. Every pair is passed on as it was sent, in its
     * order; only the name of the page changes. A fragment (#hill) is never sent to the server:
     * as the redirect names none, the browser keeps the visitor's own.
     */
    public static function visit(App $app, ?array $path): void
    {
        $method = strtoupper((string)($_SERVER['REQUEST_METHOD'] ?? 'GET'));
        $raw = (string)($_SERVER['QUERY_STRING'] ?? '');
        $pairs = $raw === '' ? [] : explode('&', $raw);
        $key = static fn(string $pair): string => urldecode(explode('=', $pair, 2)[0]);
        if ($path !== null) {
            // What the path says wins over the same parameter in the query, as before.
            $pairs = array_values(array_filter($pairs, static fn($p) => $key($p) !== 'u5path' && !array_key_exists($key($p), $path)));
            $lead = [];
            foreach (['c', 'l'] as $k) if (isset($path[$k])) $lead[] = $k . '=' . rawurlencode((string)$path[$k]);
            $pairs = array_merge($lead, $pairs);
        }
        parse_str(implode('&', $pairs), $seen);   // only to learn which page PHP would serve
        $name = is_string($seen['c'] ?? null) ? $seen['c'] : '';
        $target = ($method === 'GET' || $method === 'HEAD') && $name !== '' ? self::targetFor($app, $name) : null;
        if ($target === null && $path === null) return;
        if ($target !== null) {
            foreach ($pairs as $i => $pair) {
                $kv = explode('=', $pair, 2);
                if (urldecode($kv[0]) === 'c' && urldecode($kv[1] ?? '') === $name) $pairs[$i] = 'c=' . rawurlencode($target);
            }
            header('Cache-Control: no-cache');
        }
        $dir = rtrim(str_replace('\\', '/', dirname((string)($_SERVER['SCRIPT_NAME'] ?? '/index.php'))), '/');
        header('Location: ' . $dir . '/index.php?' . implode('&', $pairs), true, $target !== null ? 301 : 302);
        exit;
    }
}
