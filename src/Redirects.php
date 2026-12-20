<?php
namespace U5;

/**
 * Old addresses after a rename, for visitors (the table is kept by
 * u5admin/redirects.inc.php).
 *
 * A request for ?c=OLD, where OLD is not a public page and the table says
 * that OLD was renamed, is answered with one redirect to the same address
 * with the current name: every other parameter, the language included,
 * stays. The redirect is permanent (301) for search engines, but marked
 * "no-cache" so browsers ask again: an old address can be taken over by a
 * new page later, and a bookmark must then reach that page.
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
            $target = $db->value('SELECT target FROM u5ng_redirect WHERE old=?', [$name]);
        } catch (\Throwable $e) {
            return null;   // no table yet: no rename since the update
        }
        if (!is_string($target) || $target === '') return null;
        $here = $db->one('SELECT hidden FROM resources WHERE deleted!=1 AND name=? LIMIT 1', [$name]);
        if ($here && (int)$here['hidden'] < 1) return null;   // a public page under that name wins
        if (!$db->one('SELECT name FROM resources WHERE deleted!=1 AND name=? LIMIT 1', [$target])) return null;
        return $target;
    }

    /** Called by index.php after the bootstrap; ends the request when it redirects. */
    public static function visit(App $app, ?array $cleanQuery): void
    {
        $method = strtoupper((string)($_SERVER['REQUEST_METHOD'] ?? 'GET'));
        // The address as the visitor sent it: index.php has adjusted $_GET for classic code by now.
        if ($cleanQuery === null) parse_str((string)($_SERVER['QUERY_STRING'] ?? ''), $query); else $query = $cleanQuery;
        $name = is_string($query['c'] ?? null) ? $query['c'] : '';
        $target = ($method === 'GET' || $method === 'HEAD') && $name !== '' ? self::targetFor($app, $name) : null;
        if ($target === null && $cleanQuery === null) return;
        if ($target !== null) $query = ['c' => $target] + $query;
        $dir = rtrim(str_replace('\\', '/', dirname((string)($_SERVER['SCRIPT_NAME'] ?? '/index.php'))), '/');
        if ($target !== null) header('Cache-Control: no-cache');
        header('Location: ' . $dir . '/index.php?' . http_build_query($query, '', '&', PHP_QUERY_RFC3986), true, $target !== null ? 301 : 302);
        exit;
    }
}
