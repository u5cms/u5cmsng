<?php
namespace U5\Admin;

use U5\App;
use U5\Text;

/**
 * Routes: how a visitor gets to a page.
 *
 * A page is reachable when a visitor can follow links to it, one click after
 * another, starting at the homepage, at an entry of the navigation or at a link
 * the template puts on every page. That is a different question from "does
 * anything mention this page": two pages that link to one another are mentioned,
 * but nobody gets into the pair if no route leads there (an island).
 *
 * Only what a visitor can click counts: links in public pages ([Text:name], and
 * href="…c=name…" in HTML), per language, with the text of the first language
 * where a page has none in another, as visitors see it. An inclusion
 * ([$$$:name]) passes on the links of the text it includes; it is not itself a
 * route to the included object. Pages whose names begin with ! ask for a login
 * and are left out, as the classic orphan rule did.
 *
 * A page marked "Direct link only" is meant to be reached from outside (a
 * newsletter, a poster). It is never reported, and it is a secondary entry: a
 * page that only it leads to is reported as reachable by direct link, not as
 * an island.
 *
 * The same computation is run on the stored site and on the site as it would be
 * after a save; the difference is what this save cuts off.
 */
final class Routes
{
    public const TABLE = 'u5ng_directlink';
    private const DEPTH = 4;

    public static function createTable(App $app): void
    {
        $app->db()->exec('CREATE TABLE IF NOT EXISTS ' . self::TABLE . ' (
            name VARCHAR(190) NOT NULL, note TEXT NOT NULL, operator VARCHAR(190) NOT NULL DEFAULT \'\', ts INT NOT NULL DEFAULT 0,
            PRIMARY KEY (name)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin');
    }

    /** name => note, for the pages marked "Direct link only". */
    public static function directOnly(App $app): array
    {
        if (!$app->db()->tableExists(self::TABLE)) return [];
        $out = [];
        foreach ($app->db()->all('SELECT name, note FROM ' . self::TABLE) as $r) $out[(string)$r['name']] = (string)$r['note'];
        return $out;
    }

    public static function setDirectOnly(App $app, string $name, bool $on, string $note = ''): void
    {
        self::createTable($app);
        if ($on) $app->db()->exec('REPLACE INTO ' . self::TABLE . ' (name, note, operator, ts) VALUES (?,?,?,?)', [$name, mb_substr($note, 0, 500, 'UTF-8'), (string)$app->auth()->backendUser(), time()]);
        else $app->db()->exec('DELETE FROM ' . self::TABLE . ' WHERE name=?', [$name]);
    }

    /** After a rename the mark goes with the page; after a copy the copy is not marked. */
    public static function renamed(App $app, string $from, string $to): void
    {
        if ($app->db()->tableExists(self::TABLE)) $app->db()->exec('UPDATE ' . self::TABLE . ' SET name=? WHERE name=?', [$to, $from]);
    }

    /**
     * The routes of the site, per language.
     * $override: name => ['content' => [slot => classic text], 'hidden' => int] - the site as it would be after a save.
     * Returns [code => [name => ['via' => 'home'|'menu'|'template'|'direct', 'route' => [names], 'from' => entry]]],
     * plus the pages that count, per language.
     */
    public static function compute(App $app, array $override = [], ?array $direct = null): array
    {
        $db = $app->db(); $site = $app->site();
        $codes = $site->codes(); $slots = $site->activeSlots();
        $direct ??= self::directOnly($app);
        $by = [];
        foreach ($db->all('SELECT * FROM resources WHERE deleted!=1') as $r) $by[(string)$r['name']] = $r;
        foreach ($override as $name => $o) {
            if (!isset($by[$name])) continue;
            foreach ($o['content'] ?? [] as $i => $text) $by[$name]['content_' . $i] = $text;
            if (isset($o['hidden'])) $by[$name]['hidden'] = $o['hidden'];
        }
        $syntax = [];
        foreach ($db->all('SELECT source1, source2 FROM inserts') as $r) {
            foreach ([$r['source1'], $r['source2']] as $tok) {
                $tok = html_entity_decode(Text::decode((string)$tok), ENT_QUOTES | ENT_HTML5, 'UTF-8');
                if ($tok !== '' && $tok[0] === '[') $syntax[$tok] = true;
            }
        }
        $public = static fn(array $r): bool => (int)$r['deleted'] === 0 && (int)$r['hidden'] <= 0;
        $isPage = static fn(string $n): bool => isset($by[$n]) && $by[$n]['typ'] === 'p' && $n !== 'navigation' && $n[0] !== '!' && $public($by[$n]);
        // the text visitors read in a language: its own, or that of the first language that has one
        $textOf = static function (string $name, int $slot) use (&$by, $slots): string {
            $r = $by[$name] ?? null;
            if (!$r) return '';
            $t = (string)($r['content_' . $slot] ?? '');
            if (trim($t) === '') foreach ($slots as $i) if (trim((string)($r['content_' . $i] ?? '')) !== '') { $t = (string)$r['content_' . $i]; break; }
            return str_replace(["\r\n", "\r"], "\n", Text::decode($t));
        };

        $out = ['routes' => [], 'pages' => [], 'direct' => $direct];
        foreach ($slots as $slot) {
            $code = $codes[$slot];
            // ---- the links of every public page, inclusions expanded
            $linksOf = [];
            $collect = function (string $name, int $depth, array &$seen) use (&$collect, $textOf, $slot, $syntax, $by, $isPage): array {
                if (isset($seen[$name]) || $depth > self::DEPTH) return [];
                $seen[$name] = true;
                $found = [];
                foreach (self::links($textOf($name, $slot), $syntax) as [$target, $include]) {
                    if ($include) { if (isset($by[$target])) foreach ($collect($target, $depth + 1, $seen) as $t) $found[] = $t; }
                    elseif ($isPage($target)) $found[] = $target;
                }
                return $found;
            };
            $pages = [];
            foreach ($by as $name => $r) {
                if (!$isPage($name)) continue;
                $pages[$name] = true;
                $seen = [];
                $linksOf[$name] = array_values(array_unique($collect($name, 0, $seen)));
            }
            $out['pages'][$code] = array_keys($pages);
            // ---- entries
            $entries = [];
            foreach ($by as $name => $r) if ((int)$r['ishomepage'] === 1 && isset($pages[$name])) $entries[] = [$name, 'home'];
            $nav = $textOf('navigation', $slot);
            foreach (explode("\n", $nav) as $line) {
                if (!preg_match('/^\s*#+\s*\[(.*):\s*([^:\]]*?)\s*\]/u', $line, $m)) continue;
                $target = explode('?', $m[2], 2)[0];
                if (isset($pages[$target])) $entries[] = [$target, 'menu'];
            }
            foreach ($by as $name => $r) {
                if ($r['typ'] !== 'c' || !preg_match('/^htmltemplate/', $name)) continue;
                foreach (self::links($textOf($name, $slot), $syntax) as [$target, $include]) if (!$include && isset($pages[$target])) $entries[] = [$target, 'template'];
            }
            // ---- breadth first: the shortest route from the homepage, the navigation or the template; then from the pages for direct links
            $reach = [];
            $walk = static function (array $starts) use (&$reach, $linksOf): void {
                $queue = [];
                foreach ($starts as [$name, $via, $from]) {
                    if (isset($reach[$name])) continue;
                    $reach[$name] = ['via' => $via, 'route' => [$name], 'from' => $from];
                    $queue[] = $name;
                }
                for ($k = 0; $k < count($queue); $k++) {
                    $at = $queue[$k];
                    foreach ($linksOf[$at] ?? [] as $next) {
                        if (isset($reach[$next])) continue;
                        $reach[$next] = ['via' => $reach[$at]['via'], 'route' => array_merge($reach[$at]['route'], [$next]), 'from' => $reach[$at]['from']];
                        $queue[] = $next;
                    }
                }
            };
            $walk(array_map(static fn($e) => [$e[0], $e[1], $e[1]], $entries));
            $more = [];
            foreach ($direct as $name => $note) if (isset($pages[$name]) && !isset($reach[$name])) $more[] = [$name, 'direct', $name];
            $walk($more);
            $out['routes'][$code] = $reach;
        }
        return $out;
    }

    /**
     * What a visitor can click in a text: [[target, is inclusion]].
     * [Text:name] outside HTML sections, [$$$:name] (an inclusion), and href="…c=name…" or href="name" anywhere.
     */
    public static function links(string $text, array $syntax = []): array
    {
        $out = [];
        $plain = preg_replace('/\[h:\].*?(\[:h\]|$)/s', '', $text);
        if (preg_match_all('/\[([^\[\]\n]*)\]/u', (string)$plain, $m)) {
            foreach ($m[0] as $k => $piece) {
                if (isset($syntax[$piece])) continue;
                $inner = $m[1][$k];
                $pos = strrpos($inner, ':');
                if ($pos === false) continue;
                $target = trim(explode('?', substr($inner, $pos + 1), 2)[0]);
                $human = trim(substr($inner, 0, $pos));
                if ($target === '' || !Text::isValidName($target)) continue;
                $out[] = [$target, $human === '$$$'];
            }
        }
        if (preg_match_all('/\bhref\s*=\s*(["\'])(.*?)\1/is', $text, $h)) {
            foreach ($h[2] as $href) {
                $href = html_entity_decode($href, ENT_QUOTES | ENT_HTML5, 'UTF-8');
                if (preg_match('~^(?:[a-z][a-z0-9+.-]*:|//|#)~i', $href) && !preg_match('~^https?://[^/]*/?(?:index\.php)?\?~i', $href)) continue;
                if (preg_match('/[?&]c=([^&#]+)/', $href, $c)) $target = rawurldecode($c[1]);
                elseif (preg_match('~^(?:\./|/)?([!A-Za-z0-9_-]+)/?(?:[?#].*)?$~', $href, $c)) $target = $c[1];
                else continue;
                if (Text::isValidName($target)) $out[] = [$target, false];
            }
        }
        return $out;
    }

    /** "home → walks → maps", with the menu or the template named as the start. */
    public static function describe(array $reach): string
    {
        $start = ['home' => '', 'menu' => 'menu → ', 'template' => 'every page → ', 'direct' => 'direct link → '][$reach['via']] ?? '';
        return $start . implode(' → ', $reach['route']);
    }

    /**
     * What a save would cut off: the pages reachable before (from the homepage, the navigation or the template)
     * that would not be after, per language, with the route they had.
     */
    public static function cutOff(App $app, array $override, ?array $direct = null): array
    {
        $before = self::compute($app, [], $direct);
        $after = self::compute($app, $override, $direct);
        $lost = [];
        foreach ($before['routes'] as $code => $reach) {
            foreach ($reach as $name => $r) {
                if ($r['via'] === 'direct' || isset($before['direct'][$name])) continue;
                if (!in_array($name, $after['pages'][$code] ?? [], true)) continue;        // unpublished or deleted on purpose: not a lost route
                $now = $after['routes'][$code][$name] ?? null;
                if ($now && $now['via'] !== 'direct') continue;
                $lost[$name]['langs'][] = $code;
                $lost[$name]['route'] ??= self::describe($r);
                if ($now) $lost[$name]['onlyDirect'] = $now['from'];
            }
        }
        ksort($lost);
        $out = [];
        foreach ($lost as $name => $l) $out[] = ['name' => $name, 'langs' => $l['langs'], 'route' => $l['route'], 'onlyDirect' => $l['onlyDirect'] ?? null];
        return $out;
    }

    /** The findings for the site check: islands, and pages reachable only by a direct link. */
    public static function findings(App $app): array
    {
        $all = self::compute($app);
        $out = [];
        $languages = count($all['routes']);
        foreach ($all['routes'] as $code => $reach) {
            foreach ($all['pages'][$code] as $name) {
                if (isset($all['direct'][$name])) continue;
                $r = $reach[$name] ?? null;
                if ($r && $r['via'] !== 'direct') continue;
                $kind = $r ? 'directonly' : 'orphan';
                $key = $kind . '|' . $name;
                $out[$key] ??= ['kind' => $kind, 'object' => $name, 'langs' => [], 'route' => $r ? self::describe($r) : '', 'target' => $r ? $r['from'] : ''];
                $out[$key]['langs'][] = $code;
            }
        }
        foreach ($out as $k => $f) if (count($f['langs']) === $languages) $out[$k]['langs'] = [];
        return array_values($out);
    }

    /** The route to one page in each language, for the editor. */
    public static function to(App $app, string $name): array
    {
        $all = self::compute($app);
        $out = [];
        foreach ($all['routes'] as $code => $reach) {
            $in = in_array($name, $all['pages'][$code] ?? [], true);
            $out[] = ['lang' => $code, 'counts' => $in, 'route' => isset($reach[$name]) ? self::describe($reach[$name]) : null, 'via' => $reach[$name]['via'] ?? null];
        }
        return ['ok' => true, 'routes' => $out, 'direct' => isset($all['direct'][$name]), 'note' => $all['direct'][$name] ?? ''];
    }
}
