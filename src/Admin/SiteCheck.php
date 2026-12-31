<?php
namespace U5\Admin;

use U5\App;
use U5\Text;

/**
 * Site check: reads every object once and reports what a visitor or an editor
 * would stumble over - references to objects that are gone, navigation entries
 * without a page, media without a file, pictures without alternative text,
 * languages that fall back to another language, pages nobody can reach and
 * media nobody uses.
 *
 * The check only reads. It never renders a page, so page PHP is not executed,
 * and it reports conservatively: an object counts as used as soon as its name
 * appears anywhere in another object, also inside HTML or PHP sections and in
 * code objects.
 */
final class SiteCheck
{
    /** Kinds in the order of the report; the level is fixed per kind. */
    public const KINDS = [
        'nohome' => 'error', 'gone' => 'error', 'missing' => 'error', 'navgone' => 'error', 'nofile' => 'error', 'formgone' => 'error',
        'offline' => 'warning', 'navoffline' => 'warning', 'noalt' => 'warning', 'formold' => 'warning', 'formtaken' => 'warning',
        'fallback' => 'info', 'notitle' => 'info', 'orphan' => 'info', 'unused' => 'info', 'classicpart' => 'info',
    ];

    /** Kinds for charts on pages: the form of a chart is missing, or does not allow it. A list of its own; kinds() joins the two. */
    public const CHART_KINDS = ['chartgone' => 'error', 'chartshut' => 'warning'];

    /** Every kind with its level. */
    public static function kinds(): array { return self::KINDS + self::CHART_KINDS + self::ADDRESS_KINDS; }

    /**
     * Kinds for references that work by an old address (src/Redirects.php): the object was renamed and the text still says the
     * old name. refwaits: a new page under that name is offline, and will take the reference when it is made public.
     */
    public const ADDRESS_KINDS = ['refwaits' => 'warning', 'refold' => 'info'];

    public static function run(App $app): array
    {
        $t0 = microtime(true);
        $db = $app->db();
        $site = $app->site();
        $codes = $site->codes();
        $slots = $site->activeSlots();

        $rows = $db->all('SELECT * FROM resources WHERE deleted!=1 ORDER BY name');
        $by = [];
        foreach ($rows as $r) $by[(string)$r['name']] = $r;

        // Names that existed once: in the wastebasket or only in the history.
        $gone = [];
        foreach ($db->all('SELECT DISTINCT name FROM resources WHERE deleted=1') as $r) $gone[(string)$r['name']] = true;
        if ($db->tableExists('resources_log')) {
            foreach ($db->all('SELECT DISTINCT name FROM resources_log') as $r) $gone[(string)$r['name']] = true;
        }
        foreach ($by as $name => $_) unset($gone[$name]);

        // Syntax tokens are not references.
        $syntax = [];
        foreach ($db->all('SELECT source1, source2 FROM inserts') as $r) {
            foreach ([$r['source1'], $r['source2']] as $tok) {
                $tok = html_entity_decode(Text::decode((string)$tok), ENT_QUOTES | ENT_HTML5, 'UTF-8');
                if ($tok !== '' && $tok[0] === '[') $syntax[$tok] = true;
            }
        }

        $find = [];
        $written = [];     // findings whose place was read from a text in the NG notation, by the key of the finding
        $add = static function (string $kind, string $object, string $lang = '', string $ref = '', string $target = '') use (&$find, $by) {
            $key = $kind . '|' . $object . '|' . $lang . '|' . $ref;
            if (isset($find[$key])) return;
            $find[$key] = ['level' => self::kinds()[$kind], 'kind' => $kind, 'object' => $object, 'typ' => (string)($by[$object]['typ'] ?? ''),
                'lang' => $lang, 'ref' => $ref, 'target' => $target];
        };

        $live = static fn(array $r): bool => (int)$r['deleted'] === 0;
        $public = static fn(array $r): bool => (int)$r['deleted'] === 0 && (int)$r['hidden'] <= 0;
        $text = static fn(array $r, int $i): string => str_replace(["\r\n", "\r"], "\n", Text::decode((string)($r['content_' . $i] ?? '')));

        // ---- who mentions whom (any appearance of a name counts)
        $mentions = [];                                    // name => [object that mentions it => true]
        foreach ($rows as $r) {
            if (!$live($r)) continue;
            $all = '';
            for ($i = 1; $i <= 5; $i++) $all .= "\n" . Text::decode((string)($r['content_' . $i] ?? ''));
            if (preg_match_all('/!?[A-Za-z0-9][A-Za-z0-9_!\-]*/', $all, $m)) {
                foreach (array_unique($m[0]) as $word) {
                    foreach ([$word, ltrim($word, '!')] as $w) {
                        if ($w !== (string)$r['name'] && isset($by[$w])) $mentions[$w][(string)$r['name']] = true;
                        // named by its old address: while nothing has that name, or a new page under it is still offline
                        if ((!isset($by[$w]) || (int)$by[$w]['hidden'] >= 1) && isset($by[$to = \U5\Redirects::map($app)[$w] ?? '']) && $to !== (string)$r['name']) $mentions[$to][(string)$r['name']] = true;
                    }
                }
            }
        }

        // ---- references written in the NG notation: [[name]] is a reference whether or not the object exists
        $ngOn = \U5\Syntax\Source::on($app);
        $told = [];                                        // object|language|target already reported from the NG text
        if ($ngOn) {
            $conv = \U5\Syntax\Source::converter($app);
            $stored = [];
            foreach ($db->all('SELECT name, slot, source, compiled FROM ' . \U5\Syntax\Source::TABLE) as $sr) $stored[$sr['name'] . "\n" . $sr['slot']] = $sr;
            foreach ($rows as $r) {
                if ($r['typ'] === 'c' || !$live($r) || $r['name'] === 'navigation') continue;
                $name = (string)$r['name'];
                foreach ($slots as $i) {
                    $classic = \U5\Syntax\Source::classic($r['content_' . $i] ?? '');
                    if ($classic === '') continue;
                    $have = $stored[$name . "\n" . $i] ?? null;
                    $ng = ($have && $have['compiled'] === sha1($classic)) ? (string)$have['source'] : $conv->toNg($classic);
                    // not inside blocks kept as they are, nor inside literal text
                    $ng = preg_replace('/^(:{3,})(?:html[ \t]*|classic)\n.*?\n\1[ \t]*$/ms', '', $ng);
                    $ng = preg_replace('/^:::comment\n.*?\n:::$/ms', '', (string)$ng);          // notes for editors are not content
                    $ng = preg_replace('/:comment\[(?:\\\\.|[^\[\]\\\\\n])*\]/', '', (string)$ng);
                    $ng = preg_replace('/^```\n.*?\n```[ \t]*$/ms', '', (string)$ng);
                    $ng = preg_replace('/(`+)[^\n]*?\1(?:\{=html\})?/', '', (string)$ng);
                    if (!preg_match_all('/(?<!\\\\)!?\[\[([^\[\]\n|]+)(?:\|[^\[\]\n]*)?\]\]/', (string)$ng, $wm)) continue;
                    foreach ($wm[0] as $k => $ref) {
                        $target = explode('?', trim($wm[1][$k]), 2)[0];
                        if ($target === '' || isset($by[$target])) continue;
                        if (isset($by[$was = \U5\Redirects::map($app)[$target] ?? ''])) {     // found by its old address: nothing lost, the reference draws the object where it is now
                            $add('refold', $name, $codes[$i], $ref, $was); $told[$name . '|' . $codes[$i] . '|' . $target] = true;
                            $written['refold|' . $name . '|' . $codes[$i] . '|' . $ref] = true;     // already in the editor's words
                            continue;
                        }
                        $add(isset($gone[$target]) ? 'gone' : 'missing', $name, $codes[$i], $ref, $target);
                        $told[$name . '|' . $codes[$i] . '|' . $target] = true;
                    }
                }
            }
        }

        // ---- charts on pages: {{chart form="…"}} shows visitors nothing if the form is missing or does not allow it
        foreach ($rows as $r) {
            if ($r['typ'] === 'c' || !$live($r)) continue;
            foreach ($slots as $i) {
                $src = $text($r, $i);
                if (!str_contains($src, \U5\Render\Chart::MARK) || !preg_match_all('/' . preg_quote(\U5\Render\Chart::MARK, '/') . '[^<>]*-->/', $src, $cm)) continue;
                foreach (array_unique($cm[0]) as $mark) {
                    $chart = \U5\Render\Chart::read($mark);
                    if ($chart === null) continue;                                   // not a chart command: HTML as any other
                    $form = $by[$chart['form']] ?? null;
                    $ref = $ngOn ? trim(\U5\Syntax\Source::converter($app)->toNg('[h:]' . $mark . '[:h]')) : $mark;
                    if (!$form || !$live($form)) { $add('chartgone', (string)$r['name'], $codes[$i], $ref, $chart['form']); continue; }
                    $all = '';
                    for ($k = 1; $k <= 5; $k++) $all .= "\n" . (string)($form['content_' . $k] ?? '');
                    if (!str_contains($all, \U5\Render\Chart::WORD)) $add('chartshut', (string)$r['name'], $codes[$i], $ref, $chart['form']);
                }
            }
        }

        // ---- references in page text
        $imagesOnPages = [];                               // image name => [slot => first page]
        foreach ($rows as $r) {
            if ($r['typ'] !== 'p' || !$live($r)) continue;
            $name = (string)$r['name'];
            foreach ($slots as $i) {
                $src = $text($r, $i);
                if (trim($src) === '') continue;
                $plain = preg_replace('/\[h:\].*?(\[:h\]|$)/s', '', $src);     // HTML and PHP sections are not u5 syntax
                if ($name === 'navigation') { self::navigation($plain, $by, $gone, $codes[$i], $add, $live, $public); continue; }
                if (!preg_match_all('/\[([^\[\]\n]*)\]/u', (string)$plain, $m)) continue;
                foreach ($m[0] as $k => $piece) {
                    if (isset($syntax[$piece])) continue;
                    $inner = $m[1][$k];
                    $pos = strrpos($inner, ':');
                    $target = explode('?', $pos === false ? $inner : substr($inner, $pos + 1), 2)[0];
                    $human = $pos === false ? '' : trim(substr($inner, 0, $pos), ':');
                    if ($target === '' || !Text::isValidName($target)) continue;
                    if (isset($by[$target])) {
                        $to = $by[$target];
                        // A link to a page visitors may not open; inclusions ([$$$:name]) of offline pages are the normal case.
                        $was = \U5\Redirects::map($app)[$target] ?? '';     // the object that left this name, if its old address is in force
                        if ($to['typ'] === 'p' && $human !== '$$$' && (int)$to['hidden'] >= 1 && isset($by[$was])) $add('refwaits', $name, $codes[$i], $piece, $was);
                        elseif ($to['typ'] === 'p' && $human !== '$$$' && $public($r) && ((int)$to['hidden'] === 1 || !$live($to))) $add('offline', $name, $codes[$i], $piece, $target);
                        if ($to['typ'] === 'i' && !isset($imagesOnPages[$target][$i])) $imagesOnPages[$target][$i] = $name;
                    } elseif (isset($by[$was = \U5\Redirects::map($app)[$target] ?? ''])) {
                        if (!isset($told[$name . '|' . $codes[$i] . '|' . $target])) $add('refold', $name, $codes[$i], $piece, $was);     // nothing lost: the reference draws the object where it is now
                    } elseif (isset($gone[$target]) && !isset($told[$name . '|' . $codes[$i] . '|' . $target])) {
                        $add('gone', $name, $codes[$i], $piece, $target);
                    }
                }
            }
        }

        // ---- media
        foreach ($rows as $r) {
            if (!$live($r)) continue;
            $name = (string)$r['name'];
            if (in_array($r['typ'], ['i', 'f', 'd', 'v'], true)) {
                $files = $site->files($name);
                if ($files['fallback'] === '' && !($r['typ'] === 'v' && trim((string)$r['content_1']) !== '')) $add('nofile', $name);
            }
            if ($r['typ'] === 'i') {
                foreach ($imagesOnPages[$name] ?? [] as $i => $page) {
                    if (trim((string)Text::field($r, 'title', $i)) === '') { $add('noalt', $name, $codes[$i], '', $page); break; }
                }
            }
        }

        // ---- pages: languages, titles, reachability
        $home = false;
        $inNavigation = self::navigationNames($by);
        foreach ($rows as $r) {
            if (!$live($r)) continue;
            $name = (string)$r['name'];
            if ((int)$r['ishomepage'] === 1) $home = true;
            if ($r['typ'] === 'p') {
                $filled = [];
                foreach ($slots as $i) if (trim((string)($r['content_' . $i] ?? '')) !== '') $filled[] = $i;
                if ($filled && count($filled) < count($slots) && isset($mentions[$name]) && $public($r)) {
                    $missing = [];
                    foreach ($slots as $i) if (!in_array($i, $filled, true)) $missing[] = $codes[$i];
                    $add('fallback', $name, implode(', ', $missing), '', $codes[$filled[0]]);
                }
                if ((int)$r['hidden'] === 0 && $filled && ((int)$r['ishomepage'] === 1 || isset($inNavigation[$name]))) {
                    foreach ($filled as $i) if (trim((string)Text::field($r, 'title', $i)) === '') { $add('notitle', $name, $codes[$i]); break; }
                }
                if ($public($r) && $filled && (int)$r['ishomepage'] !== 1 && !isset($mentions[$name]) && $name[0] !== '!') $add('orphan', $name);
            } elseif (in_array($r['typ'], ['i', 'f', 'a', 'd', 'v', 'y', 'e'], true) && !isset($mentions[$name])) {
                $add('unused', $name);
            }
        }
        if (!$home) $add('nohome', '');

        // ---- forms that send their answers to another page, by an address written by hand (formsave.php?n=name).
        // The name can have moved on: the list of renames (u5admin/redirects.inc.php) says where its page went.
        $moved = [];                                       // old name => [the name its object has now, the old address still leads there]
        try {
            foreach ($db->all('SELECT old, target, retired FROM u5ng_redirect ORDER BY id') as $rr) {
                if ($rr['old'] !== $rr['target']) $moved[(string)$rr['old']] = [(string)$rr['target'], (int)$rr['retired'] === 0];
            }
        } catch (\Throwable $e) { /* no table yet: no rename since the update */ }
        foreach ($rows as $r) {
            if ($r['typ'] === 'c' || !$live($r)) continue;
            $name = (string)$r['name'];
            foreach ($slots as $i) {
                if (!preg_match_all('~formsave\.php\?n=(!?[a-z0-9]+)~i', $text($r, $i), $fm)) continue;
                foreach (array_unique($fm[1]) as $to) {
                    if ($to === $name) continue;
                    $ref = 'formsave.php?n=' . $to;
                    $now = $moved[$to] ?? null;                 // where the object that had this name is today
                    if (!isset($by[$to])) {
                        if ($now && $now[1] && isset($by[$now[0]])) $add('formold', $name, $codes[$i], $ref, $now[0]);
                        else $add('formgone', $name, $codes[$i], $ref, $to);
                    } elseif ($now && isset($by[$now[0]])) $add('formtaken', $name, $codes[$i], $ref, $now[0]);
                }
            }
        }

        // ---- texts that keep a part in the classic notation
        if (\U5\Syntax\Source::on($app)) {
            foreach ($db->all('SELECT name, slot FROM ' . \U5\Syntax\Source::TABLE . " WHERE source REGEXP '(^|\n):{3,}classic(\n|$)' ORDER BY name, slot") as $r) {
                if (isset($by[$r['name']]) && $live($by[$r['name']])) $add('classicpart', (string)$r['name'], $codes[(int)$r['slot']] ?? '', ':::classic');
            }
        }

        // In the NG notation, a place found in the compiled text is shown as the editor shows it.
        if ($ngOn) {
            foreach ($find as $key => $f) {
                if ($f['ref'] !== '' && in_array($f['kind'], ['offline', 'navgone', 'navoffline', 'refwaits', 'refold'], true) && !isset($written[$key])) $find[$key]['ref'] = $conv->toNg($f['ref']);
                elseif ($f['kind'] === 'gone' && $f['ref'] !== '' && !str_contains($f['ref'], '[[')) $find[$key]['ref'] = $conv->toNg($f['ref']);
            }
        }
        $order = array_flip(array_keys(self::kinds()));
        $list = array_values($find);
        $rank = ['error' => 0, 'warning' => 1, 'info' => 2];     // errors first, whatever line of KINDS a kind stands on
        usort($list, static fn($a, $b) => [$rank[$a['level']], $order[$a['kind']], $a['object'], $a['lang']] <=> [$rank[$b['level']], $order[$b['kind']], $b['object'], $b['lang']]);
        $summary = array_fill_keys(array_keys(self::kinds()), 0);
        $levels = ['error' => 0, 'warning' => 0, 'info' => 0];
        foreach ($list as $f) { $summary[$f['kind']]++; $levels[$f['level']]++; }

        return ['ok' => true, 'findings' => $list, 'summary' => $summary, 'levels' => $levels,
            'objects' => count(array_filter($rows, $live)), 'languages' => array_values(array_map(static fn($i) => $codes[$i], $slots)),
            'ms' => (int)round((microtime(true) - $t0) * 1000)];
    }

    /** Navigation lines: #[Title:page], ##[Title:page], ... */
    private static function navigation(string $src, array $by, array $gone, string $lang, callable $add, callable $live, callable $public): void
    {
        foreach (explode("\n", $src) as $line) {
            if (!preg_match('/^\s*#+\s*\[(.*):\s*([^:\]]*?)\s*\]/u', $line, $m)) continue;
            $target = explode('?', $m[2], 2)[0];
            if ($target === '' || preg_match('~^(https?:)?//|^mailto:~i', $m[2]) || !Text::isValidName($target)) continue;
            $ref = trim($line);
            $here = isset($by[$target]) && $live($by[$target]) ? $by[$target] : null;
            $was = \U5\Redirects::map(App::get())[$target] ?? '';     // an entry by an old address arrives, as a bookmark does
            if ((!$here || !$public($here)) && isset($by[$was]) && $live($by[$was])) { $add($here ? 'refwaits' : 'refold', 'navigation', $lang, $ref, $was); continue; }
            if (!isset($by[$target]) || !$live($by[$target])) $add('navgone', 'navigation', $lang, $ref, $target);
            elseif (!$public($by[$target])) $add('navoffline', 'navigation', $lang, $ref, $target);
        }
    }

    /** Names of the pages the navigation lists, in any language. */
    private static function navigationNames(array $by): array
    {
        $names = [];
        $nav = $by['navigation'] ?? null;
        for ($i = 1; $nav && $i <= 5; $i++) {
            if (preg_match_all('/:\s*([^:\]\n?]*?)\s*(\?[^\]\n]*)?\]/u', Text::decode((string)$nav['content_' . $i]), $m)) foreach ($m[1] as $n) $names[$n] = true;
        }
        return $names;
    }
}
