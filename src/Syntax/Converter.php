<?php
namespace U5\Syntax;

use U5\App;
use U5\Text;

/**
 * Converts page text between the classic notation and the NG notation
 * (docs/ng/syntax-design.md) - first stage: spans, headings, object
 * references, placeholders, blocks closed by [-] and HTML sections.
 *
 * toNg() is total and exact: for every classic text c,
 * toClassic(toNg(c)) === c. It gets there by converting a text in segments
 * (groups of lines in which nothing is left open), checking each segment by
 * converting it back, and keeping a segment it cannot express inside a
 * ":::classic" block. toClassic() is total as well: it reads any text.
 *
 * Whether a name in brackets is a reference depends on the site, so both
 * directions ask $typeOf(name) for the type of an object (null: none).
 */
final class Converter
{
    private const SPANS = ['[b]' => 'bold', '[i]' => 'italic', '[u]' => 'underline', '[x]' => 'strike', '[h]' => 'highlight', '[m]' => 'mono',
        '[up]' => 'sup', '[dn]' => 'sub', '[hot]' => 'hot', '[<]' => 'larger', '[>]' => 'smaller', '[v]' => 'veil'];
    private const BLOCKS = ['[c]' => 'center', '[r]' => 'right', '[j]' => 'justify', '[n]' => 'note', '[!]' => 'mark', '[l]' => 'left',
        '[s]' => 'stayright', '[<:]' => 'largerblock', '[>:]' => 'smallerblock'];
    private const DELIMS = ['bold' => '**', 'italic' => '*', 'underline' => '__', 'strike' => '~~', 'highlight' => '==', 'sup' => '^', 'sub' => '~'];
    /** Pairs with a closing token of their own: name and whether the usual way to write them puts the tokens on lines of their own. */
    private const PAIRS = ['[fo:]' => ['form', true], '[fi:]' => ['fieldset', true], '[le:]' => ['legend', false], '[u:]' => ['ul', true], '[o:]' => ['ol', true],
        '[bq:]' => ['quote', false], '[pr:]' => ['pre', false], '[?:]' => ['tab', false], '[??:]' => ['details', false], '[go:]' => ['goto', false],
        '[s:]' => ['share', false], '[lo:]' => ['logo', false], '[au:]' => ['auth', false], '[in:]' => ['intranetlogin', false], '[l:]' => ['url', false],
        '[#a:]' => ['anchor', false], '[#:]' => ['anchorlink', false], '[ab]' => ['abbr', false], '[ac]' => ['acronym', false], '[ca:]' => ['caption', false]];
    /** The parts of a record command, [a|b|c|...:dat], in their order. */
    private const DAT = ['fields', 'form', 'id', 'where', 'status', 'before', 'after', 'between', 'sort', 'breaks', 'images', 'if', 'then', 'html', 'dates'];
    private const SINGLES = ['[mf]' => 'editable', '[mfs]' => 'editable-shared', '[_]' => 'separator'];
    private const HEADINGS = ['[[[[' => [1, ']]]]'], '[[[' => [2, ']]]'], '[[' => [3, ']]']];
    private const LAYOUTS = [1 => 'left large', 2 => 'left scroll', 3 => 'right small', 4 => 'centre small', 5 => 'centre scroll', 6 => 'right large', 7 => 'centre large'];
    private const PLACEHOLDERS = ['[_pagename_]' => '{{pagename}}', '[_language_]' => '{{language}}', '[_mymail_]' => '{{mymail}}', '[_myurl_]' => '{{myurl}}', '[_pagename!_]' => '{{pagename!}}'];
    private const EMBEDS = ['i', 'a', 'v', 'y', 'f'];
    /** A line that is HTML (or PHP) from its first to its last character. */
    private const HTML_LINE = '/\A<(?:[A-Za-z][A-Za-z0-9-]*(?=[\s>\/])|\/[A-Za-z]|!--|\?)[^\n]*>\z/';
    /** One HTML tag of those that may stand in running text. */
    private const HTML_TAG = '<\/?(?:a|abbr|b|big|br|center|code|div|em|font|h[1-6]|hr|i|img|kbd|li|mark|ol|p|s|small|span|strong|sub|sup|table|tbody|td|th|thead|tr|u|ul)(?:\s[^<>\n]*)?\/?>';
    private const PUNCT = '!"#$%&\'()*+,-./:;<=>?@[\\]^_`{|}~';

    /** @var array<string,string> classic opening token => name */
    private array $spans = [], $blocks = [];
    /** @var array<string,string> name => classic opening token */
    private array $spanOf = [], $blockOf = [];
    /** @var array<string,string> other pairs: opening => closing */
    private array $pairs = [];
    /** @var array<string,array{0:string,1:bool}> opening => [name, on lines of their own] */
    private array $pairName = [];
    /** @var array<string,array{0:string,1:string,2:bool}> name => [opening, closing, on lines of their own] */
    private array $pairOf = [];
    /** @var array<string,string> token without a partner => name, and back */
    private array $singles = [], $singleOf = [];
    /** @var array<string,bool> every token of the site's table */
    private array $tokens = [];
    private string $tokenRe;
    /** @var callable(string): ?string */
    private $typeOf;
    /** Figures of the last toNg(): segments, classic (segments kept classic), chars, classicChars. */
    public array $last = [];

    /** @param array<int,array{0:string,1:string}> $table pairs [opening, closing] as typed by an author */
    public function __construct(array $table, callable $typeOf)
    {
        $this->typeOf = $typeOf;
        foreach ($table as [$a, $b]) if ($a === '[fo:]') { $table[] = ['[fi:]', '[:fi]']; $table[] = ['[le:]', '[:le]']; break; }   // written inside forms
        $closers = [];
        foreach ($table as [$a, $b]) if ($b !== '' && $b[0] === '[') $closers[$b] = true;
        foreach ($table as [$a, $b]) {
            if ($a === '' || $a === '[' || $a === '[h:]' || ($a[0] !== '[' && $a !== '---')) continue;   // single characters with a meaning stay as they are
            $this->tokens[$a] = true;
            if ($b !== '' && $b !== ']' && $b[0] === '[') $this->tokens[$b] = true;
            if (isset(self::HEADINGS[$a])) continue;
            $inner = substr($a, 1, -1);
            if ($a[0] === '[' && $b === '[/]') $this->spans[$a] = self::SPANS[$a] ?? (preg_match('/^[a-z][a-z0-9]*$/', $inner) ? $inner : '');
            elseif ($a[0] === '[' && $b === '[-]') $this->blocks[$a] = self::BLOCKS[$a] ?? (preg_match('/^[a-z][a-z0-9]*$/', $inner) ? $inner : '');
            elseif ($a[0] === '[' && $b !== '' && $b[0] === '[' && $a !== '[:fi]') $this->pairs[$a] = $b;
            elseif ($a[0] === '[' && $b === '' && !isset($closers[$a]) && !in_array($a, ['[/]', '[-]'], true) && !str_starts_with($a, '[:')) {
                $name = self::SINGLES[$a] ?? (preg_match('/^[a-z][a-z0-9]*$/', $inner) ? $inner : '');
                if ($name !== '') $this->singles[$a] = $name;
            }
        }
        foreach ($this->pairs as $open => $closeTok) {
            $inner = rtrim(substr($open, 1, -1), ':');
            $def = self::PAIRS[$open] ?? ((preg_match('/^[a-z][a-z0-9]*$/', $inner) && $open !== '[t:]') ? [$inner, false] : null);
            if ($def !== null && $open !== '[t:]') $this->pairName[$open] = $def;
        }
        $this->spans = array_filter($this->spans); $this->blocks = array_filter($this->blocks);
        foreach ($this->blocks as $tok => $name) if (in_array($name, $this->spans, true) || in_array($name, ['html', 'classic', 'h1', 'h2', 'h3'], true)) unset($this->blocks[$tok]);
        $this->spanOf = array_flip($this->spans); $this->blockOf = array_flip($this->blocks);
        $taken = $this->spanOf + $this->blockOf + ['html' => 1, 'classic' => 1, 'h1' => 1, 'h2' => 1, 'h3' => 1];
        foreach ($this->pairName as $open => [$name, $lines]) { if (isset($taken[$name])) { unset($this->pairName[$open]); continue; } $taken[$name] = 1; $this->pairOf[$name] = [$open, $this->pairs[$open], $lines]; }
        foreach ($this->singles as $tok => $name) { if (isset($taken[$name])) { unset($this->singles[$tok]); continue; } $taken[$name] = 1; $this->singleOf[$name] = $tok; }
        unset($this->tokens['[h:]'], $this->tokens['[:h]']);
        $list = array_keys($this->tokens);
        usort($list, static fn($x, $y) => strlen($y) <=> strlen($x));
        $this->tokenRe = '/\[h:\]|\[:h\]|' . implode('|', array_map(static fn($t) => preg_quote($t, '/'), $list)) . '|\]\]\]\]|\]\]\]|\]\]|\[[^\[\]\n]*\]|\n/u';
    }

    public static function forSite(App $app): self
    {
        $dec = static fn($s) => html_entity_decode(Text::decode((string)$s), ENT_QUOTES | ENT_HTML5, 'UTF-8');
        $table = [];
        foreach ($app->db()->all('SELECT source1, source2 FROM inserts') as $r) $table[] = [$dec($r['source1']), $dec($r['source2'])];
        $types = [];
        foreach ($app->db()->all('SELECT name, typ FROM resources WHERE deleted!=1') as $r) $types[(string)$r['name']] = (string)$r['typ'];
        return new self($table, static fn(string $name) => $types[$name] ?? null);
    }

    // ================================================================ classic -> NG

    public function toNg(string $classic): string
    {
        $src = str_replace("\r\n", "\n", $classic);
        $this->last = ['segments' => 0, 'classic' => 0, 'chars' => strlen($src), 'classicChars' => 0];
        if ($src === '') return '';
        $whole = function () use ($src) { $this->last = ['segments' => 1, 'classic' => 1, 'chars' => strlen($src), 'classicChars' => strlen($src)]; return $this->fence('classic', $src); };
        if (preg_match('/[\x{E000}\x{E001}]/u', $src) || !mb_check_encoding($src, 'UTF-8')) return $whole();
        $toks = $this->tokenize($src);
        if ($toks === null) return $whole();

        // Segments: groups of lines at whose ends nothing is open.
        $segments = []; $cur = []; $depth = [];
        foreach ($toks as $t) {
            if ($t[0] === 'nl' && !$depth) { $segments[] = $cur; $cur = []; continue; }
            $cur[] = $t;
            if ($t[0] !== 'tok') continue;
            $x = $t[1];
            if (isset($this->spans[$x]) || isset($this->blocks[$x]) || isset(self::HEADINGS[$x]) || isset($this->pairs[$x])) $depth[] = $x;
            elseif ($depth) {
                $top = end($depth);
                if (($x === '[/]' && isset($this->spans[$top])) || ($x === '[-]' && isset($this->blocks[$top])) || (isset(self::HEADINGS[$top]) && self::HEADINGS[$top][1] === $x)
                    || (($this->pairs[$top] ?? null) === $x)) array_pop($depth);
            }
        }
        $segments[] = $cur;

        $plains = []; $ngs = []; $general = [];
        foreach ($segments as $k => $seg) {
            $plain = implode('', array_map(static fn($t) => $t[1], $seg));
            $ng = null;
            foreach ([false, true] as $generic) {
                $try = $this->segment($seg, $generic);
                if ($try !== null && $this->toClassic($try) === $plain) { $ng = $try; if ($generic) $general[$k] = $try; break; }
            }
            $plains[] = $plain; $ngs[] = $ng;
        }
        $result = $this->join($plains, $ngs);
        if ($this->toClassic($result) !== $src) {
            // Two segments that are right alone can read differently side by side: keep the later one classic.
            // Two segments that are right alone can read differently side by side: the later one takes its general form, or stays classic.
            $fits = function (int $k) use (&$ngs, $plains) { return $this->toClassic($this->join(array_slice($plains, 0, $k + 1), array_slice($ngs, 0, $k + 1))) === implode("\n", array_slice($plains, 0, $k + 1)); };
            for ($k = 0; $k < count($ngs); $k++) {
                if ($fits($k)) continue;
                if (!isset($general[$k])) { $try = $this->segment($segments[$k], true); if ($try !== null && $this->toClassic($try) === $plains[$k]) $general[$k] = $try; }
                if (isset($general[$k]) && $general[$k] !== $ngs[$k]) { $ngs[$k] = $general[$k]; if ($fits($k)) continue; }
                $ngs[$k] = null;
            }
            $result = $this->join($plains, $ngs);
            if ($this->toClassic($result) !== $src) return $whole();
        }
        $this->last['segments'] = count($ngs);
        foreach ($ngs as $k => $ng) if ($ng === null) { $this->last['classic']++; $this->last['classicChars'] += strlen($plains[$k]); }
        return $result;
    }

    /** The converted segments in order; neighbours that stay classic share one block. */
    private function join(array $plains, array $ngs): string
    {
        $out = []; $pending = null;
        foreach ($ngs as $k => $ng) {
            if ($ng === null) { $pending[] = $plains[$k]; continue; }
            if ($pending !== null) { $out[] = $this->fence('classic', implode("\n", $pending)); $pending = null; }
            $out[] = $ng;
        }
        if ($pending !== null) $out[] = $this->fence('classic', implode("\n", $pending));
        return implode("\n", $out);
    }

    /** @return ?array<int,array{0:string,1:string}> null: an HTML section is not closed */
    private function tokenize(string $src): ?array
    {
        $toks = []; $at = 0; $n = strlen($src);
        $text = static function (string $s) use (&$toks) { if ($s !== '') $toks[] = ['text', $s]; };
        while ($at < $n) {
            if (!preg_match($this->tokenRe, $src, $m, PREG_OFFSET_CAPTURE, $at)) { $text(substr($src, $at)); break; }
            [$tok, $pos] = $m[0];
            $text(substr($src, $at, $pos - $at));
            $at = $pos + strlen($tok);
            if ($tok === '[h:]') {
                $end = strpos($src, '[:h]', $at);
                if ($end === false) return null;
                $toks[] = ['raw', '[h:]' . substr($src, $at, $end - $at) . '[:h]'];
                $at = $end + 4;
            } elseif ($tok === '[:h]') return null;
            elseif ($tok === "\n") $toks[] = ['nl', "\n"];
            elseif (isset($this->tokens[$tok]) || in_array($tok, [']]]]', ']]]', ']]'], true)) {
                $toks[] = ['tok', $tok];
                // "\¶" and a line end between two tabs joins them into one row; kept as one token so the tabs stay one segment
                if ($tok === '[:?]' && preg_match('/\G((?:\\\\¶\n){1,2})(?=\[\?:\])/u', $src, $g, 0, $at)) { $toks[] = ['glue', $g[1]]; $at += strlen($g[1]); }
            }
            else $toks[] = ['piece', $tok];
        }
        return $toks;
    }

    /** One segment in the NG notation, or null if it uses something this stage has no form for. */
    private function segment(array $seg, bool $generic): ?string
    {
        $out = ''; $stack = []; $n = count($seg);
        $lineStart = static function () use (&$out) { return $out === '' || $out[strlen($out) - 1] === "\n"; };
        $lineEnd = static fn(int $i) => $i + 1 >= $n || $seg[$i + 1][0] === 'nl';
        // The end of a line, or only spaces and tabs before it (they stay where they are, after the closing mark).
        $lineEndWs = static fn(int $i) => $lineEnd($i) || ($seg[$i + 1][0] === 'text' && trim($seg[$i + 1][1], " \t") === '' && $lineEnd($i + 1));
        $endsInSpace = static fn(array $t) => $t[0] === 'text' && $t[1] !== '' && strpos(" \t", substr($t[1], -1)) !== false;
        $onlyFences = static function () use (&$stack) { foreach ($stack as $s) if ($s[0] !== 'fence') return false; return true; };
        $guard = static function () use (&$out) {            // "word:" or "!" directly before a bracket would change its meaning
            if (preg_match('/:[a-z][a-z0-9-]*\z/', $out, $m)) $out = substr($out, 0, -strlen($m[0])) . '\\' . $m[0];
            elseif ($out !== '' && $out[strlen($out) - 1] === '!' && (strlen($out) < 2 || $out[strlen($out) - 2] !== '\\')) $out = substr($out, 0, -1) . '\\!';
        };
        $close = function (int $i, string $openTok, string $closeTok) use ($seg, $n): ?int {      // index of the token that closes $seg[$i]
            $depth = 0;
            for ($k = $i + 1; $k < $n; $k++) {
                if ($seg[$k][0] !== 'tok') continue;
                $x = $seg[$k][1];
                $opens = $closeTok === '[-]' ? isset($this->blocks[$x]) : ($closeTok === '[/]' ? isset($this->spans[$x]) : $x === $openTok);
                if ($opens) $depth++;
                elseif ($x === $closeTok) { if ($depth === 0) return $k; $depth--; }
            }
            return null;
        };
        for ($i = 0; $i < $n; $i++) {
            [$type, $s] = $seg[$i];
            if ($type === 'nl') { $out .= "\n"; continue; }
            if ($type === 'glue') {
                $last = $closedTab ?? -1;
                if (!$generic && $last === strlen($out)) { $out .= $s === "\\¶\n" ? "\n" : "\n\n"; $glued = strlen($out); continue; }
                foreach (preg_split('/(\n)/', $s, -1, PREG_SPLIT_DELIM_CAPTURE | PREG_SPLIT_NO_EMPTY) as $part) $out .= $part === "\n" ? "\n" : $this->escape($part, $lineStart(), null);
                continue;
            }
            // "¶" alone before an expandable item puts the item on its own row: part of the item's block
            if ($type === 'text' && $s === '¶' && !$generic && $lineStart() && $i + 1 < $n && $seg[$i + 1][1] === '[??:]' && isset($this->pairName['[??:]'])) { $pilcrow = $i + 1; continue; }
            if ($type === 'text') { $out .= $this->escape($s, $lineStart(), $i + 1 < $n ? $seg[$i + 1] : null); continue; }
            if ($type === 'raw') {
                $body = substr($s, 4, -4);
                // a note for editors: a block on lines of its own, or a span inside a line
                if (!$generic && ($note = self::commentOut($body)) !== null) {
                    if (preg_match('/\A\n(.*)\n\z/s', $note, $nm) && $lineStart() && $onlyFences() && !preg_match('/^:::[ \t]*$/m', $nm[1])) {
                        if ($lineEnd($i)) { $out .= ":::comment\n" . $nm[1] . "\n:::"; continue; }
                    } elseif (strpos($note, "\n") === false) {
                        $guard(); $out .= ':comment[' . preg_replace('/([\\\\\[\]])/', '\\\\$1', $note) . ']'; continue;
                    }
                }
                // the chart of a form's answers (NG only): the options in one fixed order
                if (!$generic && ($chart = \U5\Render\Chart::read($body)) !== null) {
                    $out .= '{{chart form="' . $chart['form'] . '"' . ($chart['fields'] ? ' fields="' . implode(',', $chart['fields']) . '"' : '')
                        . ($chart['status'] !== null ? ' status="' . $chart['status'] . '"' : '') . ($chart['from'] !== 1 ? ' from="' . $chart['from'] . '"' : '') . '}}';
                    continue;
                }
                // HTML written as it is: a whole line of it, or a single tag inside a line
                if ($lineStart() && $lineEnd($i) && preg_match(self::HTML_LINE, $body)) { $out .= $body; continue; }
                if (!$lineStart() && preg_match('/\A' . self::HTML_TAG . '\z/', $body)) { $out .= $body; continue; }
                if ($lineStart() && $lineEndWs($i) && $onlyFences() && preg_match('/\A([ \t]*)\n(.*)\n\z/s', $body, $bm)) {
                    $out .= $this->fence('html', $bm[2], $bm[1]);
                } else {
                    if ($body === '' || $body[0] === '`' || substr($body, -1) === '`') return null;
                    $ticks = str_repeat('`', 1 + (preg_match_all('/`+/', $body, $m) ? max(array_map('strlen', $m[0])) : 0));
                    $out .= $ticks . $body . $ticks . '{=html}';
                }
                continue;
            }
            if ($type === 'piece') {
                $ng = $this->piece($s);
                if ($ng === null) return null;
                $guard(); $out .= $ng;
                continue;
            }
            // ---- a token of the table
            if (isset(self::HEADINGS[$s])) {
                [$level, $closeTok] = self::HEADINGS[$s];
                $end = $close($i, $s, $closeTok);
                if ($end === null) return null;
                $oneLine = true; for ($k = $i + 1; $k < $end; $k++) if ($seg[$k][0] === 'nl') $oneLine = false;
                if ($lineStart() && $lineEndWs($end) && $oneLine && $onlyFences() && $end > $i + 1 && !$endsInSpace($seg[$end - 1])) { $out .= str_repeat('#', $level) . ' '; $stack[] = ['heading', $closeTok, '']; }
                else { $out .= ':h' . $level . '['; $stack[] = ['heading', $closeTok, ']']; }
                continue;
            }
            if (isset($this->spans[$s])) {
                $name = $this->spans[$s];
                $d = self::DELIMS[$name] ?? null;
                if ($d !== null && !$generic) {
                    // The Markdown form only where it reads back the same: not empty, within one paragraph,
                    // not inside a span of the same kind, not directly inside one written with the same character unless that one is longer.
                    $end = $close($i, $s, '[/]');
                    $ok = $end !== null && $end > $i + 1;
                    for ($k = $i + 1; $ok && $k < $end - 1; $k++) if ($seg[$k][0] === 'nl' && $seg[$k + 1][0] === 'nl') $ok = false;
                    foreach ($stack as $open) if ($open[0] === 'span' && $open[2] === $d) $ok = false;
                    $parent = $stack ? end($stack) : null;
                    if ($ok && $parent && $parent[0] === 'span' && $parent[2] !== ']' && $parent[2][0] === $d[0] && ($parent[3] ?? -1) === strlen($out) && strlen($parent[2]) <= strlen($d)) $ok = false;
                    if ($ok) { $out .= $d; $stack[] = ['span', '[/]', $d, strlen($out)]; continue; }
                }
                $out .= ':' . $name . '['; $stack[] = ['span', '[/]', ']'];
                continue;
            }
            if (isset($this->blocks[$s])) {
                $end = $close($i, $s, '[-]');
                if ($end === null) return null;
                if ($lineStart() && $lineEndWs($end) && $onlyFences()) { $out .= ':::' . $this->blocks[$s] . "\n"; $stack[] = ['fence', '[-]', "\n:::"]; }
                else { $out .= ':' . $this->blocks[$s] . '['; $stack[] = ['block', '[-]', ']']; }
                continue;
            }
            if ($s === '[_]' && $lineStart() && $lineEnd($i)) { $out .= '---'; continue; }
            if (isset($this->singles[$s])) { $out .= ':' . $this->singles[$s] . '[]'; continue; }
            $spaceThenEnd = static fn(int $k) => $lineEnd($k) || ($seg[$k + 1][0] === 'text' && trim($seg[$k + 1][1], " \t") === '' && $lineEnd($k + 1));
            if ($s === '[pr:]' && !$generic && isset($this->pairs[$s]) && ($end = $close($i, $s, $this->pairs[$s])) !== null && $lineStart() && $lineEndWs($end) && $onlyFences() && $end > $i + 1) {
                $body = ''; $plainText = true;
                for ($k = $i + 1; $k < $end; $k++) { if ($seg[$k][0] !== 'text' && $seg[$k][0] !== 'nl') $plainText = false; $body .= $seg[$k][1]; }
                if ($plainText && !preg_match('/[\[\]\x{E000}\x{E001}]|\(¨|¨\)|^```/mu', $body)) { $out .= "```\n" . $body . "\n```"; $i = $end; continue; }
            }
            // captions of the pictures of an album: one line per picture, "100: text"
            if ($s === '[ca:]' && !$generic && isset($this->pairs[$s]) && ($end = $close($i, $s, $this->pairs[$s])) !== null && $lineStart() && $lineEndWs($end) && $onlyFences() && $end > $i + 1) {
                $inner = ''; for ($k = $i + 1; $k < $end; $k++) $inner .= $seg[$k][1];
                $linesOut = [];
                foreach (explode("\n", $inner) as $line) {
                    if (!preg_match('/^([ \t]*)\[ca\]([^\[\]>\n:]+)>>>([^\[\]\n]*)\[\/\]$/', $line, $cm) || trim($cm[2]) !== $cm[2] || ($cm[3] !== '' && ($cm[3][0] === ' ' || substr($cm[3], -1) === ' '))) { $linesOut = null; break; }
                    $linesOut[] = $cm[1] . $cm[2] . ':' . ($cm[3] === '' ? '' : ' ' . $this->escape($cm[3], false, null));
                }
                if ($linesOut) { $out .= ":::captions\n" . implode("\n", $linesOut) . "\n:::"; $i = $end; continue; }
            }
            if ($s === '[t:]' && !$generic && isset($this->pairs[$s]) && ($end = $close($i, $s, $this->pairs[$s])) !== null && $lineStart() && $spaceThenEnd($end) && $onlyFences()
                && ($rows = $this->tableRows($seg, $i, $end)) !== null) { $out .= implode("\n", $rows); $i = $end; continue; }
            if (isset($this->pairName[$s])) {
                [$name, $lines] = $this->pairName[$s];
                $closeTok = $this->pairs[$s];
                $end = $close($i, $s, $closeTok);
                if ($end === null) return null;
                $own = $lineStart() && $lineEndWs($end) && $onlyFences();
                $strict = $own && $lineEnd($end);
                $multi = false; for ($k = $i + 1; $k < $end; $k++) if ($seg[$k][0] === 'nl') $multi = true;
                $inner = function (int $from, int $to) use ($seg, $generic) { return $this->segment(array_slice($seg, $from, $to - $from), $generic); };
                if (!$generic && $strict) {
                    // -- lists: one item per line, ---item---
                    if (($name === 'ul' || $name === 'ol') && ($items = $this->listItems($seg, $i, $end)) !== null) {
                        $linesOut = [];
                        foreach ($items as $k => [$from, $to]) { $it = $inner($from, $to); if ($it === null) return null; $linesOut[] = ($name === 'ul' ? '- ' : ($k + 1) . '. ') . $it; }
                        $out .= implode("\n", $linesOut); $i = $end; continue;
                    }
                    // -- quotation: every line marked
                    if ($name === 'quote' && ($q = $inner($i + 1, $end)) !== null) {
                        $out .= implode("\n", array_map(static fn($l) => $l === '' ? '>' : '> ' . $l, explode("\n", $q))); $i = $end; continue;
                    }
                }
                // -- tab and expandable item: the title on the opening line, the text on the lines after it
                $tabLike = !$generic && $lineStart() && $onlyFences() && (($name === 'tab' && ($lineEndWs($end) || ($end + 1 < $n && $seg[$end + 1][0] === 'glue')))
                    || ($name === 'details' && $lineEndWs($end) && ($pilcrow ?? -1) === $i));
                if ($name === 'details' && ($pilcrow ?? -1) === $i && !$tabLike) return null;      // the "¶" was left out for a block that is not written
                if ($tabLike) {
                    for ($t = $i + 1; $t < $end && $seg[$t][0] !== 'nl' && !($seg[$t][0] === 'text' && strpos($seg[$t][1], '???') !== false); $t++);
                    if ($t < $end && $seg[$t][0] === 'text') {
                        $cut = strpos($seg[$t][1], '???');
                        $title = array_slice($seg, $i + 1, $t - $i - 1);
                        if ($cut > 0) $title[] = ['text', substr($seg[$t][1], 0, $cut)];
                        // A title that ends with a question mark is written with a space before "???"; the space belongs to the notation.
                        $lastTitle = $title ? $title[count($title) - 1] : null;
                        if ($lastTitle && $lastTitle[0] === 'text' && preg_match('/\?\ \z/', $lastTitle[1])) $title[count($title) - 1][1] = substr($lastTitle[1], 0, -1);
                        elseif ($lastTitle && $lastTitle[0] === 'text' && substr($lastTitle[1], -1) === '?') $title = [];
                        $ti = $title ? $this->segment($title, false) : null;
                        if ($ti !== null && $ti !== '' && $ti[0] !== ' ' && strpos($ti, "\n") === false && substr($ti, -1) !== ' ') {
                            $out .= ':::' . $name . ' ' . $ti . "\n"; $stack[] = ['fence', $closeTok, "\n:::", $name];
                            $seg[$t][1] = substr($seg[$t][1], $cut + 3);
                            if ($seg[$t][1] === '') { $seg[$t] = ['text', '']; }
                            $i = $t - 1; continue;
                        }
                    }
                    if ($name === 'details') return null;
                }
                if (!$generic && $strict) {
                    // -- group of form fields with its legend
                    if ($name === 'fieldset' && $i + 2 < $end && $seg[$i + 1][0] === 'nl' && $seg[$i + 2][1] === '[le:]' && $seg[$end - 1][0] === 'nl') {
                        for ($t = $i + 3; $t < $end && $seg[$t][0] !== 'nl' && $seg[$t][1] !== '[:le]'; $t++);
                        if ($t < $end && $seg[$t][1] === '[:le]' && $t > $i + 3 && !$endsInSpace($seg[$t - 1]) && $lineEndWs($t) && ($ti = $inner($i + 3, $t)) !== null && $ti !== '' && $ti[0] !== ' ') {
                            $out .= ':::fieldset ' . $ti; $stack[] = ['fence', $closeTok, ':::']; $i = $t; continue;
                        }
                    }
                }
                // -- abbreviation: the short form in the text, the long form after it
                if (!$generic && ($name === 'abbr' || $name === 'acronym') && $end === $i + 2 && $seg[$i + 1][0] === 'text'
                    && preg_match('/^([^={}\\\\\n]+)=([^=\n]+)$/', $seg[$i + 1][1], $am)) {
                    $out .= ':' . $name . '[' . $this->escape($am[2], false, null) . ']{' . $am[1] . '}'; $i = $end; continue;
                }
                if ($own && $lines && $i + 1 < $end - 1 && $lineEndWs($i) && $seg[$end - 1][0] === 'nl') { $out .= ':::' . $name; $stack[] = ['fence', $closeTok, ':::']; }
                elseif ($own && !$lines && $multi) { $out .= ':::' . $name . "\n"; $stack[] = ['fence', $closeTok, "\n:::"]; }
                else { $out .= ':' . $name . '['; $stack[] = ['pair', $closeTok, ']']; }
                continue;
            }
            $top = $stack ? end($stack) : null;
            if ($top !== null && $top[1] === $s) { $out .= $top[2]; array_pop($stack); if (($top[3] ?? '') === 'tab') $closedTab = strlen($out); continue; }
            return null;                                        // a close that closes nothing, or a construct of a later stage
        }
        return $stack ? null : $out;
    }

    /** The items of a list written one per line as ---item---: [[from, to], ...] token ranges, or null. */
    private function listItems(array $seg, int $i, int $end): ?array
    {
        $items = []; $k = $i + 1;
        if ($k >= $end || $seg[$k][0] !== 'nl') return null;
        $k++;
        while ($k < $end) {
            if ($seg[$k][1] !== '---') return null;
            for ($t = $k + 1; $t < $end && $seg[$t][0] !== 'nl' && $seg[$t][1] !== '---'; $t++);
            if ($t >= $end || $seg[$t][1] !== '---' || $t === $k + 1 || $seg[$t + 1][0] !== 'nl') return null;
            $items[] = [$k + 1, $t];
            $k = $t + 2;
        }
        return ($items && $k === $end) ? $items : null;
    }

    /** A table written one row per line as ||cell|*header cell*|cell||; : the rows in the NG notation, or null. */
    private function tableRows(array $seg, int $i, int $end): ?array
    {
        if ($i + 1 >= $end - 1 || $seg[$i + 1][0] !== 'nl' || $seg[$end - 1][0] !== 'nl') return null;
        $rows = []; $row = [];
        for ($k = $i + 2; $k <= $end - 1; $k++) {
            if ($seg[$k][0] !== 'nl') { $row[] = $seg[$k]; continue; }
            // cells: the text between single bars
            $cells = [[]];
            foreach ($row as $t) {
                if ($t[0] !== 'text') { $cells[count($cells) - 1][] = $t; continue; }
                foreach (explode('|', $t[1]) as $n => $part) { if ($n > 0) $cells[] = []; if ($part !== '') $cells[count($cells) - 1][] = ['text', $part]; }
            }
            $c = count($cells);
            if ($c < 5 || $cells[0] || $cells[1] || $cells[$c - 2] || $cells[$c - 1] !== [['text', ';']]) return null;
            $line = '|';
            foreach (array_slice($cells, 2, $c - 4) as $cell) {
                if (!$cell) return null;
                $first = $cell[0]; $last = $cell[count($cell) - 1];
                $th = $first[0] === 'text' && $first[1][0] === '*' && $last[0] === 'text' && substr($last[1], -1) === '*' && (count($cell) > 1 || strlen($first[1]) >= 2);
                if ($th) {
                    $cell[0][1] = substr($cell[0][1], 1);
                    $cell[count($cell) - 1][1] = substr($cell[count($cell) - 1][1], 0, -1);
                    $cell = array_values(array_filter($cell, static fn($x) => $x[1] !== ''));
                } elseif (($first[0] === 'text' && $first[1][0] === '*') || ($last[0] === 'text' && substr($last[1], -1) === '*')) return null;
                $ng = $cell ? $this->segment($cell, false) : '';
                if ($ng === null || strpos($ng, "\n") !== false) return null;
                $ng = preg_replace('/\\\\.(*SKIP)(*F)|!?\[\[[^\[\]\n]*\]\](*SKIP)(*F)|\|/', '\\\\|', $ng);
                $line .= ($th ? '#' : ($ng !== '' && $ng[0] === '#' ? '\\' : '')) . $ng . '|';
            }
            $rows[] = $line; $row = [];
        }
        return $rows ?: null;
    }

    /** A piece in brackets that is not a token: reference, placeholder or plain text. */
    private function piece(string $piece): ?string
    {
        if (isset(self::PLACEHOLDERS[$piece])) return self::PLACEHOLDERS[$piece];
        $inner = substr($piece, 1, -1);
        $pos = strrpos($inner, ':');
        if ($pos !== false && substr($inner, $pos + 1) === 'dat' && ($this->typeOf)('dat') === 's') {
            $parts = explode('|', substr($inner, 0, $pos));
            if (count($parts) <= count(self::DAT) && substr($inner, 0, $pos) !== '') {
                $ng = '{{dat';
                foreach ($parts as $k => $v) if ($v !== '' || $k === count($parts) - 1) $ng .= ' ' . self::DAT[$k] . '="' . str_replace(['\\', '"'], ['\\\\', '\\"'], $v) . '"';
                return $ng . '}}';
            }
        }
        $target = $pos === false ? $inner : substr($inner, $pos + 1);
        $name = explode('?', $target, 2)[0];
        $type = $name === '' ? null : ($this->typeOf)($name);
        if ($type === null) return $piece;                      // plain text in brackets
        if (strpbrk($target, '|\\') !== false) return null;
        $bang = in_array($type, self::EMBEDS, true) ? '!' : '';
        if ($pos === false) return $bang . '[[' . $target . ']]';
        $human = substr($inner, 0, $pos);
        if ($human === '$$$' && $type === 'p') return '![[' . $target . ']]';
        if ($human === '' || trim($human, ':') === '') {
            $colons = strlen($human) + 1;
            return isset(self::LAYOUTS[$colons]) ? $bang . '[[' . $target . '|' . self::LAYOUTS[$colons] . ']]' : null;
        }
        if ($human[0] === ':') {
            $rest = substr($human, 1);
            return ($rest !== '' && $rest[0] !== ':') ? $bang . '[[' . $target . '|' . $this->escapeText($rest) . '|button]]' : null;
        }
        if (in_array($human, self::LAYOUTS, true)) return null;
        return $bang . '[[' . $target . '|' . $this->escapeText($human) . ']]';
    }

    private function escapeText(string $s): string { return str_replace(['\\', '|'], ['\\\\', '\\|'], $s); }

    /** Plain classic text as NG text: characters that would be notation get a backslash. */
    private function escape(string $s, bool $lineStart, ?array $next): string
    {
        $s = str_replace(['(¨', '¨)'], ["\u{E000}", "\u{E001}"], $s);
        $s = preg_replace('/[\\\\*`^~]|_(?=_)|(?<=_)_|=(?==)|(?<==)=|\{(?=\{)|:(?=[a-z][a-z0-9-]*\[)/', '\\\\$0', $s);
        $s = preg_replace('/(?<=\n)(?=#{1,3} |:::|---(?:\n|$))/', '\\\\', $s);
        $s = preg_replace('/(?=' . self::HTML_TAG . ')/', '\\\\', $s);
        if ($lineStart && preg_match('/^<(?=[A-Za-z\/!?])/', $s)) $s = '\\' . $s;
        elseif ($lineStart && preg_match('/^(#{1,3} |:::|- |>( |$)|\|)/', $s)) $s = '\\' . $s;
        elseif ($lineStart && preg_match('/^\d+(?=\. )/', $s, $dm)) $s = $dm[0] . '\\' . substr($s, strlen($dm[0]));
        if ($lineStart && preg_match('/^---(\n|$)/', $s) && ($next === null || $next[0] === 'nl' || strlen($s) > 3)) $s = '\\' . $s;
        return str_replace(["\u{E000}", "\u{E001}"], ['\\[', '\\]'], $s);
    }

    /** A block ":::name" around lines kept as they are; more colons if a line inside looks like a closing line. */
    private function fence(string $name, string $body, string $after = ''): string
    {
        $colons = 3;
        if (preg_match_all('/^(:{3,})(?:html|classic)?[ \t]*$/m', $body, $m)) $colons = 1 + max(array_map('strlen', $m[1]));
        $c = str_repeat(':', $colons);
        return $c . $name . $after . "\n" . $body . "\n" . $c;
    }

    // ================================================================ NG -> classic

    public function toClassic(string $ng): string
    {
        $s = str_replace("\r\n", "\n", $ng);
        // 1. Blocks whose lines are kept as they are.
        $kept = [];
        $lines = explode("\n", $s); $outLines = []; $count = count($lines);
        for ($i = 0; $i < $count; $i++) {
            if ($lines[$i] === '```' && isset($this->pairs['[pr:]'])) {
                for ($k = $i + 1; $k < $count && rtrim($lines[$k], " \t") !== '```'; $k++);
                if ($k < $count && $k > $i + 1) {
                    $kept[] = '[pr:]' . str_replace(['[', ']'], ['(¨', '¨)'], implode("\n", array_slice($lines, $i + 1, $k - $i - 1))) . '[:pr]';
                    $outLines[] = "\u{E000}" . (count($kept) - 1) . "\u{E001}" . substr($lines[$k], 3);
                    $i = $k; continue;
                }
            }
            // :::fields - form fields written one per line, compiled to their HTML (NG only)
            if ($lines[$i] === ':::fields') {
                for ($k = $i + 1; $k < $count && rtrim($lines[$k], " \t") !== ':::'; $k++);
                $compiled = $k < $count ? $this->fields(array_slice($lines, $i + 1, $k - $i - 1)) : null;
                if ($compiled !== null) {
                    $kept[] = "[h:]\n" . $compiled . "\n[:h]";
                    $outLines[] = "\u{E000}" . (count($kept) - 1) . "\u{E001}" . substr($lines[$k], 3);
                    $i = $k; continue;
                }
            }
            // :::comment - a note for editors that reaches no visitor (NG only). The renderer takes it out with its line.
            if ($lines[$i] === ':::comment') {
                for ($k = $i + 1; $k < $count && $lines[$k] !== ':::'; $k++);
                if ($k < $count) {
                    $kept[] = self::commentIn("\n" . implode("\n", array_slice($lines, $i + 1, $k - $i - 1)) . "\n");
                    $outLines[] = "\u{E000}" . (count($kept) - 1) . "\u{E001}";
                    $i = $k; continue;
                }
            }
            if (preg_match('/^(:{3,})(html[ \t]*|classic)$/', $lines[$i], $m)) {
                $html = $m[2] !== 'classic';
                for ($k = $i + 1; $k < $count && !($lines[$k] === $m[1] || ($html && str_starts_with($lines[$k], $m[1]) && trim(substr($lines[$k], strlen($m[1])), " \t") === '')); $k++);
                if ($k < $count) {
                    $body = implode("\n", array_slice($lines, $i + 1, $k - $i - 1));
                    $kept[] = $html ? '[h:]' . substr($m[2], 4) . "\n" . $body . "\n[:h]" : $body;
                    $outLines[] = "\u{E000}" . (count($kept) - 1) . "\u{E001}" . substr($lines[$k], strlen($m[1]));
                    $i = $k; continue;
                }
            }
            $outLines[] = $lines[$i];
        }
        $s = implode("\n", $outLines);

        // 2. Everything else, left to right.
        $out = ''; $stack = []; $n = strlen($s); $i = 0;
        $top = static function () use (&$stack) { return $stack ? $stack[count($stack) - 1] : null; };
        $delims = ['**', '__', '~~', '==', '*', '~', '^'];
        $closeHeading = static function (string $out, array $t): string {      // spaces at the end of the line stay after the title
            $title = substr($out, $t[3]); $kept = rtrim($title, " \t");
            return substr($out, 0, $t[3]) . $kept . $t[1] . substr($title, strlen($kept));
        };
        $nameOfDelim = array_flip(self::DELIMS);
        while ($i < $n) {
            $ch = $s[$i];
            $start = $i === 0 || $s[$i - 1] === "\n";
            if ($ch === '\\' && $i + 1 < $n && strpos(self::PUNCT, $s[$i + 1]) !== false) {
                $out .= $s[$i + 1] === '[' ? '(¨' : ($s[$i + 1] === ']' ? '¨)' : $s[$i + 1]);
                $i += 2; continue;
            }
            if ($ch === "\u{E000}"[0] && preg_match('/\G\x{E000}(\d+)\x{E001}/u', $s, $m, 0, $i) && isset($kept[(int)$m[1]])) { $out .= $kept[(int)$m[1]]; $i += strlen($m[0]); continue; }
            if ($start) {
                if (preg_match('/\G(#{1,3}) /', $s, $m, 0, $i)) {
                    $open = array_search(strlen($m[1]), array_map(static fn($h) => $h[0], self::HEADINGS), true);
                    $out .= $open; $stack[] = ['heading', self::HEADINGS[$open][1], '', strlen($out)]; $i += strlen($m[0]); continue;
                }
                if (preg_match('/\G:::([a-z][a-z0-9-]*)\n/', $s, $m, 0, $i) && isset($this->blockOf[$m[1]])) { $out .= $this->blockOf[$m[1]]; $stack[] = ['fence', '[-]']; $i += strlen($m[0]); continue; }
                if (isset($this->pairs['[ca:]']) && preg_match('/\G:::captions\n((?:[ \t]*[^\n:\[\]>]+:(?: [^\n]*)?\n)+):::(?=[ \t]*(?:\n|$))/', $s, $m, 0, $i)) {
                    $entries = [];
                    foreach (explode("\n", rtrim($m[1], "\n")) as $line) {
                        preg_match('/^([ \t]*)([^\n:\[\]>]+):(?: ([^\n]*))?$/', $line, $cm);
                        $entries[] = $cm[1] . '[ca]' . $cm[2] . '>>>' . $this->toClassic($cm[3] ?? '') . '[/]';
                    }
                    $out .= '[ca:]' . implode("\n", $entries) . '[:ca]'; $i += strlen($m[0]); continue;
                }
                if (preg_match('/\G:::(tab|details) ([^\n]*[^\n \t])\n/', $s, $m, 0, $i) && isset($this->pairOf[$m[1]])) {
                    $title = $this->toClassic($m[2]);
                    $out .= ($m[1] === 'details' ? '¶' : '') . $this->pairOf[$m[1]][0] . $title . (substr($title, -1) === '?' ? ' ' : '') . '???'; $stack[] = ['fence', $this->pairOf[$m[1]][1], $m[1]]; $i += strlen($m[0]); continue;
                }
                if (preg_match('/\G:::fieldset ([^\n]*[^\n \t])(?=[ \t]*(?:\n|$))/', $s, $m, 0, $i) && isset($this->pairOf['fieldset'], $this->pairOf['legend'])) {
                    $out .= "[fi:]\n[le:]" . $this->toClassic($m[1]) . '[:le]'; $stack[] = ['lines', '[:fi]']; $i += strlen($m[0]); continue;
                }
                if (preg_match('/\G:::([a-z][a-z0-9-]*)(?=[ \t]*(?:\n|$))/', $s, $m, 0, $i) && isset($this->pairOf[$m[1]])) {
                    [$open, $closeTok, $lines] = $this->pairOf[$m[1]];
                    if ($lines) { $out .= $open; $stack[] = ['lines', $closeTok]; $i += strlen($m[0]); continue; }
                    if (substr($s, $i + strlen($m[0]), 1) === "\n") { $out .= $open; $stack[] = ['fence', $closeTok]; $i += strlen($m[0]) + 1; continue; }
                }
                $t = $top();
                if ($t && $t[0] === 'lines' && preg_match('/\G:::(?=[ \t]*(?:\n|$))/', $s, $m, 0, $i)) { $out .= $t[1]; array_pop($stack); $i += 3; continue; }
                if (preg_match('/\G(?:- [^\n]*(?:\n|$))+/', $s, $m, 0, $i) && isset($this->pairOf['ul'])) {
                    $items = array_map(fn($l) => '---' . $this->toClassic(substr($l, 2)) . '---', explode("\n", rtrim($m[0], "\n")));
                    $out .= "[u:]\n" . implode("\n", $items) . "\n[:u]"; $i += strlen(rtrim($m[0], "\n")); continue;
                }
                if (preg_match('/\G(?:\d+\. [^\n]*(?:\n|$))+/', $s, $m, 0, $i) && isset($this->pairOf['ol'])) {
                    $items = array_map(fn($l) => '---' . $this->toClassic(preg_replace('/^\d+\. /', '', $l)) . '---', explode("\n", rtrim($m[0], "\n")));
                    $out .= "[o:]\n" . implode("\n", $items) . "\n[:o]"; $i += strlen(rtrim($m[0], "\n")); continue;
                }
                if (preg_match('/\G(?:\|[^\n]*\|\n)*\|[^\n]*\|(?=[ \t]*(?:\n|$))/', $s, $m, 0, $i) && isset($this->pairs['[t:]'])) {
                    $rows = [];
                    foreach (explode("\n", rtrim($m[0], "\n")) as $line) {
                        preg_match_all('/((?:\\\\.|!?\[\[[^\[\]\n]*\]\]|[^|\\\\]|\\\\$)*)\|/', substr($line, 1), $cm);
                        $row = '';
                        foreach ($cm[1] as $ci => $cell) {
                            $th = $cell !== '' && $cell[0] === '#';
                            $body = $this->toClassic($th ? substr($cell, 1) : $cell);
                            $row .= ($ci ? '|' : '') . ($th ? '*' . $body . '*' : $body);
                        }
                        $rows[] = '||' . $row . '||;';
                    }
                    $out .= "[t:]\n" . implode("\n", $rows) . "\n[:t]"; $i += strlen(rtrim($m[0], "\n")); continue;
                }
                if (preg_match('/\G(?:>(?: [^\n]*)?(?:\n|$))+/', $s, $m, 0, $i) && isset($this->pairOf['quote'])) {
                    $body = implode("\n", array_map(static fn($l) => (string)substr($l, 2), explode("\n", rtrim($m[0], "\n"))));
                    $out .= $this->pairOf['quote'][0] . $this->toClassic($body) . $this->pairOf['quote'][1]; $i += strlen(rtrim($m[0], "\n")); continue;
                }
            }
            if ($ch === '<') {
                if ($start && preg_match('/\G<[^\n]*>(?=\n|$)/', $s, $m, 0, $i) && preg_match(self::HTML_LINE, $m[0])) { $out .= '[h:]' . $m[0] . '[:h]'; $i += strlen($m[0]); continue; }
                if (preg_match('/\G' . self::HTML_TAG . '/', $s, $m, 0, $i)) { $out .= '[h:]' . $m[0] . '[:h]'; $i += strlen($m[0]); continue; }
            }
            if ($ch === "\n") {
                $t = $top();
                if ($t && $t[0] === 'heading') { $out = $closeHeading($out, $t); array_pop($stack); $t = $top(); }
                if ($t && $t[0] === 'fence' && preg_match('/\G\n:::(?=[ \t]*(?:\n|$))/', $s, $m, 0, $i)) { $out .= $t[1]; array_pop($stack); $i += 4; if (($t[2] ?? '') === 'tab') $tabClosed = strlen($out); continue; }
                // tabs that follow each other directly, or after one empty line, form one row
                if (($tabClosed ?? -1) === strlen($out) && preg_match('/\G(\n\n?)(?=:::tab [^\n]*[^\n \t]\n)/', $s, $m, 0, $i)) { $out .= $m[1] === "\n" ? "\\¶\n" : "\\¶\n\\¶\n"; $i += strlen($m[1]); continue; }
                $out .= "\n"; $i++; continue;
            }
            if ($ch === '`') {
                $run = strspn($s, '`', $i);
                $from = $i + $run; $end = false;
                while (($p = strpos($s, str_repeat('`', $run), $from)) !== false) {
                    $len = strspn($s, '`', $p);
                    if ($len === $run) { $end = $p; break; }
                    $from = $p + $len;
                }
                if ($end !== false) {
                    $body = substr($s, $i + $run, $end - $i - $run);
                    if (substr($s, $end + $run, 7) === '{=html}') { $out .= '[h:]' . $body . '[:h]'; $i = $end + $run + 7; continue; }
                    if (isset($this->spanOf['mono']) && strpos($body, "\n") === false) { $out .= $this->spanOf['mono'] . str_replace(['[', ']'], ['(¨', '¨)'], $body) . '[/]'; $i = $end + $run; continue; }
                }
                $out .= str_repeat('`', $run); $i += $run; continue;
            }
            if (($ch === '!' || $ch === '[') && preg_match('/\G(!?)\[\[([^\[\]\n|]+)((?:\|(?:\\\\.|[^\[\]\n\\\\|])*)*)\]\]/', $s, $m, 0, $i)) {
                $out .= $this->reference($m[1] === '!', $m[2], $m[3]); $i += strlen($m[0]); continue;
            }
            if ($ch === '{' && preg_match('/\G\{\{dat((?: [a-z]+="(?:\\\\.|[^"\\\\\n\[\]])*")+)\}\}/', $s, $m, 0, $i) && preg_match_all('/ ([a-z]+)="((?:\\\\.|[^"\\\\])*)"/', $m[1], $dm, PREG_SET_ORDER)) {
                $parts = []; $known = true; $table = null; $actions = null; $list = null; $link = null;
                foreach ($dm as $pair) {
                    $value = preg_replace('/\\\\(.)/', '$1', $pair[2]);
                    if ($pair[1] === 'table' && $table === null) { $table = $value; continue; }
                    if ($pair[1] === 'actions' && $actions === null) { $actions = $value; continue; }
                    if ($pair[1] === 'list' && $list === null) { $list = $value; continue; }
                    if ($pair[1] === 'link' && $link === null) { $link = trim($value); continue; }
                    $k = array_search($pair[1], self::DAT, true);
                    if ($k === false || isset($parts[$k])) $known = false; else $parts[$k] = $value;
                }
                // table="Name,Town": the records as a table with these column titles - written out as the HTML and the three separators it stands for.
                if ($table !== null && (isset($parts[5]) || isset($parts[6]) || isset($parts[7]) || !$parts)) $known = false;
                // list=", ": the records as a list, the fields of a record joined by this text.
                if ($list !== null && ($table !== null || isset($parts[5]) || isset($parts[6]) || isset($parts[7]) || !$parts || strpos($list, '|') !== false || strpos($list, '@@') !== false)) $known = false;
                // link="page": the first field of each record leads to this page, which gets the number of the record (id="?" there).
                $count = count(array_filter(array_map('trim', explode(',', $parts[0] ?? '')), static fn($x) => $x !== ''));
                if ($link !== null && (($table === null && $list === null) || !preg_match('/^!?[a-z0-9_-]+$/i', $link) || $count < 1)) $known = false;
                $anchor = $link !== null ? '<a class="u5recordlink" href="index.php?c=' . $link . '&id=$id">' : '';
                $gaps = static function (string $sep) use ($anchor, $count): array {      // [before the first gap or the end, the separators]
                    if ($anchor === '') return ['', $sep];
                    if ($count < 2) return ['</a>', $sep];
                    return ['', '</a>' . $sep . ($count > 2 ? str_repeat('@@' . $sep, $count - 2) : '')];
                };
                // actions="edit,delete" (or "edit=Change,delete=Remove"): a last column with the links to edit and to delete the record.
                $links = '';
                if ($actions !== null) {
                    if ($table === null || trim($parts[1] ?? '') === '') $known = false;
                    foreach (array_filter(array_map('trim', explode(',', $actions)), static fn($x) => $x !== '') as $a) {
                        [$what, $label] = array_map('trim', explode('=', $a, 2)) + [1 => ''];
                        if ($what !== 'edit' && $what !== 'delete') { $known = false; break; }
                        $links .= ($links === '' ? '' : ' ') . '<a class="u5record' . $what . '" href="' . $what[0] . '?n=' . htmlspecialchars(trim($parts[1] ?? ''), ENT_COMPAT, 'UTF-8') . '&id=$id">'
                            . htmlspecialchars($label !== '' ? $label : $what, ENT_NOQUOTES, 'UTF-8') . '</a>';
                    }
                }
                if ($known) {
                    if ($table !== null) { [$end, $sep] = $gaps('</td><td>'); $parts[5] = '<tr><td>' . $anchor; $parts[6] = $end . ($links !== '' ? '</td><td>' . $links : '') . '</td></tr>'; $parts[7] = $sep; }
                    if ($list !== null) { [$end, $sep] = $gaps($list); $parts[5] = '<li>' . $anchor; $parts[6] = $end . '</li>'; $parts[7] = $sep; }
                    for ($k = 0, $max = max(array_keys($parts)); $k <= $max; $k++) $parts[$k] ??= '';
                    ksort($parts);
                    $cmd = '[' . implode('|', $parts) . ':dat]';
                    if ($table !== null) {
                        $titles = array_filter(array_map('trim', explode(',', $table)), static fn($x) => $x !== '');
                        $head = $titles ? '<tr><th>' . implode('</th><th>', array_map(static fn($x) => htmlspecialchars($x, ENT_NOQUOTES, 'UTF-8'), $titles)) . '</th>' . ($links !== '' ? '<th></th>' : '') . '</tr>' : '';
                        $cmd = '[h:]<table class="table">' . $head . '[:h]' . $cmd . '[h:]</table>[:h]';
                    }
                    if ($list !== null) $cmd = '[h:]<ul class="u5records">[:h]' . $cmd . '[h:]</ul>[:h]';
                    $out .= $cmd; $i += strlen($m[0]); continue;
                }
                $out .= $m[0]; $i += strlen($m[0]); continue;      // a command with a part it does not know stays text, all of it
            }
            if ($ch === '{' && preg_match('/\G\{\{[a-z!]+\}\}/', $s, $m, 0, $i) && ($ph = array_search($m[0], self::PLACEHOLDERS, true)) !== false) { $out .= $ph; $i += strlen($m[0]); continue; }
            if ($ch === ':' && preg_match('/\G:(abbr|acronym)\[((?:\\\\.|[^\[\]\\\\\n])+)\]\{([^={}\\\\\n]+)\}/', $s, $m, 0, $i) && isset($this->pairOf[$m[1]])) {
                $out .= $this->pairOf[$m[1]][0] . $m[3] . '=' . $this->toClassic($m[2]) . $this->pairOf[$m[1]][1]; $i += strlen($m[0]); continue;
            }
            // {{chart form="…"}} - how often each choice of a form was given, drawn where it stands (NG only). Options: fields, status, from.
            if ($ch === '{' && preg_match('/\G\{\{chart((?: [a-z]+="[^"\\\\\n\[\]{}]*")+)\}\}/', $s, $m, 0, $i) && preg_match_all('/ ([a-z]+)="([^"]*)"/', $m[1], $cm, PREG_SET_ORDER)) {
                $given = ['form' => null, 'fields' => null, 'status' => null, 'from' => null]; $known = true;
                foreach ($cm as $pair) { if (!array_key_exists($pair[1], $given) || $given[$pair[1]] !== null) $known = false; else $given[$pair[1]] = trim($pair[2]); }
                $chart = $known && $given['form'] !== null ? \U5\Render\Chart::options($given['form'], $given['fields'], $given['status'], $given['from']) : null;
                if ($chart !== null) { $out .= '[h:]' . \U5\Render\Chart::mark($chart) . '[:h]'; $i += strlen($m[0]); continue; }
            }
            // :comment[text] - a note for editors inside a line (NG only)
            if ($ch === ':' && preg_match('/\G:comment\[((?:\\\\.|[^\[\]\\\\\n])*)\]/', $s, $m, 0, $i)) {
                $out .= self::commentIn(preg_replace('/\\\\(.)/', '$1', $m[1])); $i += strlen($m[0]); continue;
            }
            // :expandall[] - a button that opens and closes all expandable items of the page (NG only)
            if ($ch === ':' && isset($this->pairOf['details']) && preg_match('/\G:expandall\[([^\[\]\n|<>"]*)(?:\|([^\[\]\n|<>"]*))?\]/', $s, $m, 0, $i)) {
                $open = trim($m[1]) !== '' ? trim($m[1]) : '▼'; $shut = trim($m[2] ?? '') !== '' ? trim($m[2]) : (trim($m[1]) !== '' ? trim($m[1]) : '△');
                $out .= '[h:]<button type="button" class="u5expandall" aria-expanded="false" data-open="' . htmlspecialchars($open, ENT_COMPAT, 'UTF-8') . '" data-shut="' . htmlspecialchars($shut, ENT_COMPAT, 'UTF-8') . '" '
                    . 'onclick="var o=this.getAttribute(\'aria-expanded\')!==\'true\';this.setAttribute(\'aria-expanded\',o);this.textContent=this.getAttribute(o?\'data-shut\':\'data-open\');'
                    . 'Array.prototype.forEach.call(document.querySelectorAll(\'.showblock2divinner\'),function(d){d.style.display=o?\'block\':\'none\'});'
                    . 'Array.prototype.forEach.call(document.querySelectorAll(\'.showblock2activetab,.showblock2inactivetab\'),function(a){a.className=o?\'showblock2activetab\':\'showblock2inactivetab\'})">'
                    . htmlspecialchars($open, ENT_NOQUOTES, 'UTF-8') . '</button>[:h]';
                $i += strlen($m[0]); continue;
            }
            if ($ch === ':' && preg_match('/\G:([a-z][a-z0-9-]*)\[\]/', $s, $m, 0, $i) && isset($this->singleOf[$m[1]])) { $out .= $this->singleOf[$m[1]]; $i += strlen($m[0]); continue; }
            if ($ch === ':' && preg_match('/\G:([a-z][a-z0-9-]*)\[/', $s, $m, 0, $i)) {
                $name = $m[1]; $open = null; $closeTok = null;
                if (isset($this->pairOf[$name])) { $open = $this->pairOf[$name][0]; $closeTok = $this->pairOf[$name][1]; }
                elseif (isset($this->spanOf[$name])) { $open = $this->spanOf[$name]; $closeTok = '[/]'; }
                elseif (isset($this->blockOf[$name])) { $open = $this->blockOf[$name]; $closeTok = '[-]'; }
                elseif (preg_match('/^h([123])$/', $name, $hm)) { $open = str_repeat('[', 5 - (int)$hm[1]); $closeTok = self::HEADINGS[$open][1]; }
                if ($open !== null) { $out .= $open; $stack[] = ['dir', $closeTok, ']']; $i += strlen($m[0]); continue; }
            }
            if ($ch === '[' && preg_match('/\G\[[^\[\]\n]*\]/', $s, $m, 0, $i)) {
                $out .= $this->isClassicMeaning($m[0]) ? '(¨' . substr($m[0], 1, -1) . '¨)' : $m[0];
                $i += strlen($m[0]); continue;
            }
            if ($ch === ']') {
                $t = $top();
                if ($t && $t[0] === 'dir') { $out .= $t[1]; array_pop($stack); $i++; continue; }
                $out .= ']'; $i++; continue;
            }
            if (strpos('*_~=^', $ch) !== false) {
                $t = $top();
                if ($t && $t[0] === 'delim' && substr($s, $i, strlen($t[2])) === $t[2]) { $out .= '[/]'; array_pop($stack); $i += strlen($t[2]); continue; }
                foreach ($delims as $d) {
                    if (substr($s, $i, strlen($d)) !== $d || !isset($this->spanOf[$nameOfDelim[$d]])) continue;
                    $rest = strpos($s, "\n\n", $i); $rest = substr($s, $i + strlen($d), ($rest === false ? $n : $rest) - $i - strlen($d));
                    if (strpos($rest, $d) === false) continue;
                    $out .= $this->spanOf[$nameOfDelim[$d]]; $stack[] = ['delim', '[/]', $d]; $i += strlen($d); continue 2;
                }
            }
            if ($start && preg_match('/\G---(?=\n|$)/', $s, $m, 0, $i) && isset($this->tokens['[_]'])) { $out .= '[_]'; $i += 3; continue; }
            $out .= $ch; $i++;
        }
        $t = $top();
        if ($t && $t[0] === 'heading') $out = $closeHeading($out, $t);
        return $out;
    }

    /**
     * Form fields, one per line:
     *   Label*: type options as name     a field; * makes it mandatory; "as name" sets the field name (default: the label in small letters)
     *   name = value                     a hidden field
     * Types: text, email, number 1..10, date 2026-01-01..2026-12-31, textarea 500..2500 (counted, with a counter),
     * select a | b, radio a | b (a choice as "words => value" stores the value), checkbox, upload, upload public, captcha (answer 99; captcha 98 asks for 98), submit.
     * Returns the HTML, or null if a line is not a field (the block then stays text, so the mistake shows).
     */
    /**
     * A note for editors, in its compiled form: an HTML comment with a mark by
     * which the renderer removes it, so that it reaches no visitor. Brackets,
     * angle brackets and the backslash are written as codes: nothing in a note
     * is read as an object, as HTML or as PHP, and nothing in it ends the comment.
     */
    public const COMMENT = '<!--u5ng-comment:';
    private static function commentIn(string $text): string
    {
        return '[h:]' . self::COMMENT . strtr($text, ['%' => '%25', '<' => '%3C', '>' => '%3E', '[' => '%5B', ']' => '%5D', '\\' => '%5C']) . '-->[:h]';
    }
    private static function commentOut(string $body): ?string
    {
        if (!preg_match('/\A' . preg_quote(self::COMMENT, '/') . '([^<>\[\]\\\\]*)-->\z/', $body, $m) || preg_match('/%(?!25|3C|3E|5B|5D|5C)/', $m[1])) return null;
        return strtr($m[1], ['%25' => '%', '%3C' => '<', '%3E' => '>', '%5B' => '[', '%5D' => ']', '%5C' => '\\']);
    }

    private function fields(array $lines): ?string
    {
        $h = static fn(string $x) => htmlspecialchars($x, ENT_COMPAT, 'UTF-8');
        $out = []; $used = []; $stock = false; $keeps = false;
        foreach ($lines as $line) {
            $line = trim($line);
            if ($line === '') { $out[] = ''; continue; }
            if (strpbrk($line, '[]') !== false) return null;
            if (preg_match('/^([A-Za-z][A-Za-z0-9_]*)\s*=\s*(.*)$/', $line, $m)) { $out[] = '<input type="hidden" name="' . $m[1] . '" value="' . $h($m[2]) . '" />'; continue; }
            // "mail: visitor, organiser" - who gets a message when the form is sent; the others are switched off. "mail: none" switches all off.
            if (preg_match('/^mail\s*:\s*(none|(?:owner|visitor|organi[sz]er)(?:\s*,\s*(?:owner|visitor|organi[sz]er))*)$/i', $line, $m)) {
                $to = array_map('trim', explode(',', str_replace('organizer', 'organiser', strtolower($m[1]))));
                foreach (['in2my' => 'owner', 'em2cu' => 'visitor', 'em2me' => 'organiser'] as $switch => $who) {
                    if (!in_array($who, $to, true)) $out[] = '<input type="hidden" name="' . $switch . '" value="off" />';
                }
                continue;
            }
            // "chart: public" - visitors may be shown how often each choice was given: where a page says {{chart form="…"}}, and on chart.php
            if (preg_match('/^chart\s*:\s*public$/i', $line)) { $out[] = '<!-- ' . \U5\Render\Chart::WORD . ' -->'; continue; }
            $as = '';
            if (preg_match('/\s+as\s+([A-Za-z][A-Za-z0-9_]*)$/', $line, $am)) { $as = $am[1]; $line = substr($line, 0, -strlen($am[0])); }
            // "remember" at the end: the browser keeps the answer and fills it in the next time, in this form and in others with a field of the same name
            $keep = '';
            if (preg_match('/\s+remember$/', $line)) { $keep = ' data-keep="1" onchange="u5fkeep(this)"'; $line = substr($line, 0, -9); $line = rtrim($line); }
            if (!preg_match('/^(.*?)(\*?)\s*:\s*(text|email|number|date|textarea|select|scale|radio|checkbox|upload|captcha|submit|stock)\b\s*(.*)$/', $line, $m)) return null;
            [, $label, $star, $type, $options] = $m; $label = trim($label); $options = trim($options);
            if ($label === '') return null;
            if ($keep !== '' && !in_array($type, ['text', 'email', 'number', 'date', 'select', 'scale', 'textarea'], true)) return null;
            // "Apples: stock 82" - a number of pieces of which only 82 can be ordered in all; "each 10": by one user; "all 40": by one user over all such fields
            if ($type === 'stock') {
                if ($star || !preg_match('/^([1-9]\d*)(?:\s+each\s+([1-9]\d*)(?:\s+all\s+([1-9]\d*))?)?$/', $options, $sm)) return null;
                $base = $as !== '' ? $as : preg_replace('/[^a-z0-9]+/', '', strtolower(iconv('UTF-8', 'ASCII//TRANSLIT//IGNORE', $label) ?: $label));
                if ($base === '' || !preg_match('/^[A-Za-z]/', $base) || strpos($base, '_MAX') !== false) return null;
                $name = $base . '_MAX_1234_' . $sm[1] . (isset($sm[2]) ? '_' . $sm[2] . (isset($sm[3]) ? '_' . $sm[3] : '') : '');
                if (isset($used[$base . '_MAX'])) return null;
                $used[$base . '_MAX'] = true; $stock = true;
                $out[] = '<label for="u5f-' . $base . '">' . $h($label) . '</label><input type="text" inputmode="numeric" size="5" id="u5f-' . $base . '" name="' . $name . '" onchange="MAX(this.name)" /><span></span>';
                continue;
            }
            if ($type === 'submit') {
                // "save: submit ctrl+s" - the form is also sent by Ctrl+S (Cmd+S), through the same checks as by the button
                if ($options !== '' && strtolower($options) !== 'ctrl+s') return null;
                $out[] = '<input type="submit" value="' . $h($label) . '"' . ($options !== '' ? ' title="Ctrl+S"' : '') . ' />'
                    . ($options !== '' ? '<script>document.addEventListener("keydown",function(e){if((e.ctrlKey||e.metaKey)&&!e.altKey&&!e.shiftKey&&(e.key==="s"||e.key==="S")){var f=document.forms.u5form;'
                        . 'if(f){e.preventDefault();if(f.requestSubmit)f.requestSubmit();else f.submit()}}})</script>' : '');
                continue;
            }
            if ($type === 'upload') {
                if ($options !== '' && $options !== 'public') return null;
                $out[] = '<label>' . $h($label) . ($star ? '*' : '') . '</label><script src="' . ($options === 'public' ? 'P' : '') . 'upload' . ($star ? '_mandatory' : '') . '"></script>'; continue;
            }
            // a range "from..to" after number, date and textarea
            $from = $to = '';
            if (in_array($type, ['number', 'date', 'textarea'], true) && $options !== '') {
                if (!preg_match($type === 'date' ? '/^(\d{4}-\d\d-\d\d)?\.\.(\d{4}-\d\d-\d\d)?$/' : '/^(-?\d+)?\.\.(-?\d+)?$/', $options, $rm)) return null;
                $from = $rm[1] ?? ''; $to = $rm[2] ?? '';
            } elseif (in_array($type, ['text', 'email'], true) && $options !== '') return null;
            $name = $as;
            if ($type === 'captcha') {
                // the answer is the number of the first letter of the field name: c is 99
                $answer = $options === '' ? 99 : (int)$options;
                if ($answer < 97 || $answer > 122 || ($options !== '' && (string)$answer !== $options)) return null;
                $name = chr($answer) . 'living';
            }
            if ($name === '') $name = preg_replace('/[^a-z0-9]+/', '', strtolower(iconv('UTF-8', 'ASCII//TRANSLIT//IGNORE', $label) ?: $label));
            if ($name === '' || !preg_match('/^[A-Za-z]/', $name)) $name = 'field' . (count($used) + 1);
            if ($star || $type === 'captcha') $name .= '_mandatory';
            if (isset($used[$name])) return null;
            $used[$name] = true;
            $id = 'u5f-' . $name;
            $lab = '<label for="' . $id . '">' . $h($label) . ($star ? '*' : '') . '</label>';
            $choices = array_values(array_filter(array_map('trim', explode('|', $options)), static fn($x) => $x !== ''));
            // "Morning => am": the words a visitor reads, and the value that is stored. The value is the same in every language of
            // the form, so answers given in different languages count as one choice.
            $worded = static function (string $c): array {
                return preg_match('/^(.*\S)\s*=>\s*([A-Za-z0-9][A-Za-z0-9_-]{0,39})$/', $c, $v) ? [$v[1], $v[2]] : [$c, null];
            };
            switch ($type) {
                case 'textarea':
                    if ($from === '' && $to === '') { $out[] = $lab . '<textarea id="' . $id . '" name="' . $name . '" rows="5"' . $keep . '></textarea>'; break; }
                    if ($keep !== '') return null;
                    if ($from === '' || (int)$from <= 0) { $out[] = $lab . '<textarea id="' . $id . '" name="' . $name . '" rows="8" maxlength="' . (int)$to . '"></textarea>'; break; }
                    // counted text: a counter beside the field and a hidden mandatory value that is only set while the length is in range
                    $flag = preg_replace('/_mandatory$/', '', $name) . 'length_mandatory';
                    $out[] = $lab . '<textarea id="' . $id . '" name="' . $name . '" rows="8" data-min="' . (int)$from . '" data-max="' . ($to === '' ? 0 : (int)$to) . '" oninput="u5fcount(this)" onfocus="u5fcount(this)"></textarea>'
                        . '<span class="u5fcount" id="' . $id . '-count" aria-live="polite"></span><input type="hidden" name="' . $flag . '" id="' . $id . '-ok" />'
                        . '<script>window.u5fcount=window.u5fcount||function(t){var n=t.value.replace(/\s+/g," ").replace(/^ | $/g,"").length,a=+t.getAttribute("data-min"),b=+t.getAttribute("data-max"),o=n>=a&&(!b||n<=b);'
                        . 'document.getElementById(t.id+"-count").textContent=n+" / "+a+(b?"\u2013"+b:"+");document.getElementById(t.id+"-ok").value=o?"ok":"";t.setAttribute("aria-invalid",o?"false":"true")};'
                        . 'setTimeout(function(){u5fcount(document.getElementById("' . $id . '"))},1);setTimeout(function(){u5fcount(document.getElementById("' . $id . '"))},1500)</script>';
                    break;
                case 'scale':
                    // the choices in their order get the values +1, +2 …; a choice in parentheses at the end is no answer on the scale and gets 9 (or two more than the last step)
                    if (count($choices) < 2) return null;
                    $steps = []; $none = [];
                    foreach ($choices as $c) {
                        if (preg_match('/^\((.+)\)$/', $c, $pm)) $none[] = trim($pm[1]);
                        elseif ($none) return null;
                        else $steps[] = $c;
                    }
                    if (count($steps) < 2) return null;
                    $html = '';
                    foreach ($steps as $i => $c) $html .= '<option value="+' . ($i + 1) . '">' . $h($c) . '</option>';
                    $beyond = max(9, count($steps) + 2);
                    foreach ($none as $i => $c) $html .= '<option value="+' . ($beyond + $i) . '">' . $h($c) . '</option>';
                    $out[] = $lab . '<select id="' . $id . '" name="' . $name . '"' . $keep . '><option value=""></option>' . $html . '</select>';
                    break;
                case 'select':
                    if (!$choices) return null;
                    $out[] = $lab . '<select id="' . $id . '" name="' . $name . '"' . $keep . '><option value=""></option>' . implode('', array_map(static function ($c) use ($h, $worded) { [$words, $value] = $worded($c); return '<option' . ($value !== null ? ' value="' . $value . '"' : '') . '>' . $h($words) . '</option>'; }, $choices)) . '</select>';
                    break;
                case 'radio':
                    if (!$choices) return null;
                    $out[] = '<label id="' . $id . '-label">' . $h($label) . ($star ? '*' : '') . '</label><span class="u5choices" role="radiogroup" aria-labelledby="' . $id . '-label">'
                        . implode(' ', array_map(static function ($c) use ($h, $worded, $name) { [$words, $value] = $worded($c); return '<label><input type="radio" name="' . $name . '" value="' . ($value ?? $h($c)) . '" /> ' . $h($words) . '</label>'; }, $choices)) . '</span>';
                    break;
                case 'checkbox':
                    $value = $h($options !== '' ? $options : 'yes');
                    if (!$star) { $out[] = '<label><input type="checkbox" name="' . $name . '" value="' . $value . '" /> ' . $h($label) . '</label>'; break; }
                    // A box that must be ticked: the form checks mandatory values, not boxes, so the box sets a hidden mandatory value.
                    $out[] = '<input type="hidden" name="' . $name . '" id="' . $id . '" /><label><input type="checkbox" id="' . $id . '-box" onchange="document.getElementById(&quot;' . $id . '&quot;).value=this.checked?&quot;' . $value . '&quot;:&quot;&quot;" /> '
                        . $h($label) . '*</label><script>setTimeout(function(){document.getElementById("' . $id . '-box").checked=document.getElementById("' . $id . '").value!==""},1500)</script>';
                    break;
                case 'captcha': $out[] = $lab . '<input type="text" id="' . $id . '" name="' . $name . '" />'; break;
                default: $out[] = $lab . '<input type="' . $type . '" id="' . $id . '" name="' . $name . '"' . ($from !== '' ? ' min="' . $from . '"' : '') . ($to !== '' ? ' max="' . $to . '"' : '') . $keep . ' />';
            }
            if ($keep !== '') $keeps = true;
        }
        // The cookie is the one classic forms write by hand, so both kinds of form on a site fill each other's fields.
        if ($keeps) $out[] = '<script>window.u5fkeep=function(f){document.cookie=f.name+"="+escape(f.value)+"; expires=Thu, 31 Dec 2037 12:00:00 GMT"};'
            . 'setTimeout(function(){if(/chart\.php|formdataedit\.php/.test(location.href))return;var c="; "+document.cookie,e=document.querySelectorAll("[data-keep]"),i,p;'
            . 'for(i=0;i<e.length;i++){p=c.split("; "+e[i].name+"=");if(e[i].value===""&&p.length>1)e[i].value=unescape(p.pop().split(";")[0])}},1)</script>';
        if ($stock) $out[] = '<script src="MAX"></script>';
        return implode("\n", $out);
    }

    private function reference(bool $bang, string $target, string $rest): string
    {
        $parts = $rest === '' ? [] : array_map(static fn($p) => preg_replace('/\\\\(.)/', '$1', $p), preg_split('/(?<!\\\\)\|/', substr($rest, 1)));
        if (!$parts) {
            $name = explode('?', $target, 2)[0];
            return ($bang && ($this->typeOf)($name) === 'p') ? '[$$$:' . $target . ']' : '[' . $target . ']';
        }
        if (count($parts) === 1 && ($colons = array_search($parts[0], self::LAYOUTS, true)) !== false) return '[' . str_repeat(':', $colons) . $target . ']';
        if (count($parts) === 2 && $parts[1] === 'button') return '[:' . $parts[0] . ':' . $target . ']';
        return '[' . implode('|', $parts) . ':' . $target . ']';
    }

    /** Would this piece in brackets mean something in the classic notation (a token, a placeholder, a reference)? */
    private function isClassicMeaning(string $piece): bool
    {
        if (isset($this->tokens[$piece]) || isset(self::PLACEHOLDERS[$piece]) || in_array($piece, ['[h:]', '[:h]', '[/]', '[-]'], true)) return true;
        $inner = substr($piece, 1, -1);
        $pos = strrpos($inner, ':');
        $name = explode('?', $pos === false ? $inner : substr($inner, $pos + 1), 2)[0];
        return $name !== '' && ($this->typeOf)($name) !== null;
    }
}
