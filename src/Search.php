<?php
namespace U5;

use U5\Render\Markup;

/**
 * Site search (index.php?c=_search&q=...), rewritten for NG.
 *
 * Query language (as introduced in the V15 line):
 *   red blue                both terms, any order, title or text
 *   "exact phrase"          contiguous phrase within one field
 *   login "security key"    mixed
 * Matching is literal and accent-insensitive; nothing is treated as SQL
 * LIKE pattern or regular expression. Complete matches come first; when
 * there are none, partial matches are listed under their own heading.
 *
 * Eligibility follows the classic settings: hidden pages and pages marked
 * "no indexing" are excluded, $excludedobjecttypesinsearchresults applies,
 * intranet (!) pages are hidden from the public when
 * $doeshideintranetcontenttopublic='yes', and protected content shows no
 * excerpt unless $doesshowpreviewofsuchcontent='yes'.
 */
final class Search
{
    private App $app;
    public function __construct(App $app) { $this->app = $app; }

    /** Decode the query: classic escape() sends %uXXXX and Windows-1252 bytes. */
    public static function queryFromRequest(): string
    {
        $q = (string)($_GET['q'] ?? '');
        $q = preg_replace_callback('/%u([0-9A-Fa-f]{4})/', static fn($m) => mb_chr(hexdec($m[1]), 'UTF-8'), $q);
        $q = Text::fromCp1252($q);
        $q = Text::decode($q);
        $q = str_replace(',', ' ', $q);
        return trim(preg_replace('/\s+/u', ' ', $q));
    }

    /** @return array{terms: string[], phrases: string[]} */
    public static function parse(string $q): array
    {
        $terms = [];
        $phrases = [];
        $q = str_replace(['“', '”', '„', '«', '»'], '"', $q);
        if (preg_match_all('/"((?:\\\\.|[^"\\\\])*)"|(\S+)/u', $q, $mm, PREG_SET_ORDER)) {
            foreach ($mm as $m) {
                if (isset($m[2]) && $m[2] !== '') $terms[] = $m[2];
                elseif (trim($m[1]) !== '') $phrases[] = trim(stripcslashes($m[1]));
            }
        }
        return ['terms' => array_slice(array_unique($terms), 0, 16), 'phrases' => array_slice(array_unique($phrases), 0, 16)];
    }

    public static function fold(string $s): string
    {
        $s = mb_strtolower(Text::decode(strip_tags($s)), 'UTF-8');
        if (class_exists('Normalizer')) {
            $s = \Normalizer::normalize($s, \Normalizer::FORM_D);
            $s = preg_replace('/\p{Mn}+/u', '', $s);
        }
        return preg_replace('/\s+/u', ' ', $s);
    }

    /** Candidates with their searchable text. */
    private function documents(): array
    {
        $cfg = $this->app->config;
        $site = $this->app->site();
        $excluded = str_split((string)$cfg->get('excludedobjecttypesinsearchresults'));
        $rows = $this->app->db()->all("SELECT * FROM resources WHERE deleted=0 AND hidden=0 AND typ NOT IN ('c','s') AND name NOT IN ('navigation','htmltemplate')");
        $user = (string)($_SERVER['PHP_AUTH_USER'] ?? '');
        $docs = [];
        foreach ($rows as $r) {
            if (in_array($r['typ'], $excluded, true)) continue;
            $intranet = str_starts_with($r['name'], '!');
            $protected = trim((string)$r['logins']) !== '';
            if ($intranet && $cfg->is('doeshideintranetcontenttopublic') && $user === '') continue;
            if ($protected && !$intranet && !$cfg->notNo('doesfindpasswordprotectedcontent')) continue;
            $title = $site->field($r, 'title');
            $body = $site->field($r, 'search');
            if (trim($body) === '') $body = self::plain($site->field($r, 'content'));
            if (trim($title) === '' && trim($body) === '') continue;
            $docs[] = ['row' => $r, 'title' => $title, 'body' => $body, 'protected' => $protected || $intranet];
        }
        return $docs;
    }

    /** Rough plain text of a source (markup removed) for pages not yet indexed. */
    public static function plain(string $source): string
    {
        $s = preg_replace('/\[h:\].*?\[:h\]/s', ' ', $source);
        $s = preg_replace('/\[[^\]]*\]/', ' ', $s);
        $s = preg_replace('/---/', ' ', $s);
        return trim(preg_replace('/\s+/u', ' ', strip_tags($s)));
    }

    public function find(string $q): array
    {
        $p = self::parse($q);
        $needles = array_map([self::class, 'fold'], $p['terms']);
        $phr = array_map([self::class, 'fold'], $p['phrases']);
        $full = $partial = [];
        foreach ($this->documents() as $d) {
            $t = self::fold($d['title']);
            $b = self::fold($d['body']);
            $hits = 0; $total = count($needles) + count($phr);
            foreach ($needles as $n) if ($n !== '' && (str_contains($t, $n) || str_contains($b, $n))) $hits++;
            foreach ($phr as $n) if ($n !== '' && (str_contains($t, $n) || str_contains($b, $n))) $hits++;
            if ($total === 0 || $hits === 0) continue;
            $score = $hits * 10;
            foreach (array_merge($needles, $phr) as $n) if ($n !== '' && str_contains($t, $n)) $score += 5;
            $d['score'] = $score;
            if ($hits === $total) $full[] = $d; else $partial[] = $d;
        }
        $cmp = static fn($a, $b) => $b['score'] <=> $a['score'] ?: strcmp($a['row']['name'], $b['row']['name']);
        usort($full, $cmp);
        usort($partial, $cmp);
        return ['full' => $full, 'partial' => $partial, 'needles' => array_merge($p['terms'], $p['phrases'])];
    }

    public function page(): string
    {
        $site = $this->app->site();
        $cfg = $this->app->config;
        $q = self::queryFromRequest();
        $o = '<div class="u5-search">';
        $o .= '<form class="u5-search-form" method="get" action="index.php"><input type="hidden" name="c" value="_search" />'
            . '<input type="hidden" name="l" value="' . Text::h($site->lang) . '" />'
            . '<input type="search" name="q" value="' . Text::h($q) . '" aria-label="' . Text::h($site->phrase('recherche')) . '" style="width:min(100%,450px)" /> '
            . '<input type="submit" class="btnSubmit" value="' . Text::h($site->phrase('recherche')) . '" /></form>';
        if ($q === '') return $o . '<p>' . Text::ehtml($site->phrase('term')) . '</p></div>';
        $r = $this->find($q);
        $max = max(10, (int)$cfg->get('resulttitlemaxlength'));
        $item = function (array $d) use ($site, $cfg, $r, $max, $q) {
            $row = $d['row'];
            $title = $d['title'] !== '' ? $d['title'] : $row['name'];
            if (mb_strlen($title, 'UTF-8') > $max) $title = mb_substr($title, 0, $max - 1, 'UTF-8') . '…';
            $href = 'index.php?c=' . rawurlencode($row['name']) . '&amp;l=' . rawurlencode($site->lang) . '&amp;q=' . rawurlencode($q);
            $x = '<li><a href="' . $href . '">' . Text::h(Text::decode($title)) . '</a>';
            if (!$d['protected'] || $cfg->is('doesshowpreviewofsuchcontent')) {
                $x .= '<br /><span class="u5-search-excerpt">' . self::excerpt($d['body'], $r['needles']) . '</span>';
            }
            return $x . '</li>';
        };
        $nf = count($r['full']);
        if ($nf > 0) {
            $o .= '<p class="u5-search-count">' . $nf . ' ' . Text::ehtml($site->phrase($nf === 1 ? 'andhit' : 'andhits')) . '</p><ol>';
            foreach ($r['full'] as $d) $o .= $item($d);
            $o .= '</ol>';
        }
        $np = count($r['partial']);
        if ($np > 0) {
            $o .= '<p class="u5-search-count">' . $np . ' ' . Text::ehtml($site->phrase($np === 1 ? 'orhit' : 'orhits')) . '</p><ol>';
            foreach ($r['partial'] as $d) $o .= $item($d);
            $o .= '</ol>';
        }
        if ($nf + $np === 0) $o .= '<p>' . Text::ehtml($site->phrase('nohit')) . '</p>';
        return $o . '</div>';
    }

    public static function excerpt(string $text, array $needles): string
    {
        $plain = Text::decode(strip_tags($text));
        $fold = self::fold($plain);
        $pos = 0;
        foreach ($needles as $n) {
            $p = mb_strpos($fold, self::fold($n), 0, 'UTF-8');
            if ($p !== false) { $pos = $p; break; }
        }
        $start = max(0, $pos - 80);
        $snip = mb_substr($plain, $start, 240, 'UTF-8');
        $h = Text::h(($start > 0 ? '… ' : '') . $snip . (mb_strlen($plain, 'UTF-8') > $start + 240 ? ' …' : ''));
        foreach ($needles as $n) {
            if ($n === '') continue;
            $h = preg_replace('/(' . preg_quote(Text::h($n), '/') . ')/iu', '<mark>$1</mark>', $h);
        }
        return $h;
    }

    /** Highlights search terms on the target page (q=...), as before. */
    public static function highlightScript(): string
    {
        return '<script src="js/jquery-highlight1.js"></script><script>jQuery(function(){var q=' . json_encode(self::queryFromRequest(), JSON_HEX_TAG | JSON_HEX_APOS | JSON_HEX_QUOT | JSON_HEX_AMP)
            . ';var p=q.match(/"[^"]+"|\S+/g)||[];for(var i=0;i<p.length;i++){var t=p[i].replace(/^"|"$/g,"");if(t)jQuery("#content, main, body").first().highlight(t,true);}});</script>';
    }
}
