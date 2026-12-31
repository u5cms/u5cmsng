<?php
namespace U5\Render;

use U5\App;
use U5\Text;

/**
 * The u5CMS source renderer.
 *
 * This is a faithful, restructured port of render() from render.inc.php
 * (12.10.x). Stored pages depend on its exact string semantics - including
 * its quirks - so the algorithm is kept step by step:
 *
 *  1. [h:] ... [:h] sections stay raw HTML; everything else is escaped,
 *     nl2br'ed and run through the syntax definitions of the `inserts` table.
 *  2. Line-break clean-up and automatic paragraphs.
 *  3. Every remaining [ ... ] token that names a resource is replaced by that
 *     object (page link/include, image, album, document, video, YouTube,
 *     external link, special command such as :dat).
 *  4. Site placeholders ([_pagename_], [_language_], ...) and URL rewrites.
 *
 * Differences to the legacy output are deliberate and documented in
 * docs/compatibility.md (UTF-8 output, no Flash <embed> fallback).
 */
final class Markup
{
    private const M = "\x01";   // internal split marker (legacy used the literal "!_-q-_!")

    private App $app;
    private int $depth = 0;

    public function __construct(App $app) { $this->app = $app; }

    public function render(?string $source): string
    {
        if ($source === null) return '';
        if (++$this->depth > 40) { $this->depth--; return '<!-- u5CMS: inclusion depth exceeded -->'; }
        try {
            return $this->doRender($source);
        } finally {
            $this->depth--;
        }
    }

    private function doRender(string $s): string
    {
        $cfg = $this->app->config;
        $site = $this->app->site();
        $ids = 1;

        // Notes for editors reach no visitor: a block is taken out with its line, a span out of its line.
        if (str_contains($s, \U5\Syntax\Converter::COMMENT)) {
            $s = preg_replace('/(^|\n)\[h:\]<!--u5ng-comment:\r?\n[^<>\[\]]*-->\[:h\](?:\r?\n|$)/', '$1', $s) ?? $s;
            $s = preg_replace('/\[h:\]<!--u5ng-comment:[^<>\[\]]*-->\[:h\]/', '', $s) ?? $s;
        }
        $s = trim($s);
        $s = str_replace('[h:]', self::M . '<!--[h:]-->', $s);
        $s = str_replace('[:h]', '<!--[:h]-->' . self::M, $s);
        $parts = explode(self::M, $s);

        foreach ($parts as $k => $part) {
            if (str_contains($part, '[h:]')) continue;      // raw HTML section
            $parts[$k] = $this->formatText($part, $ids);
        }

        // ---------------------------------------------------------- objects
        $s = implode('', $parts);
        $s = str_replace('[', self::M . '[', $s);
        $s = str_replace(']', ']' . self::M, $s);
        $s = str_replace(']' . self::M . ']' . self::M, ']]', $s);
        $pieces = explode(self::M, $s);

        foreach ($pieces as $i => $piece) {
            if (!str_starts_with($piece, '[') || $piece === '[h:]' || $piece === '[:h]') continue;
            $tokens = explode(':', $piece);
            $name = str_replace([']', '[', ':'], '', $tokens[count($tokens) - 1]);
            $nq = explode('?', $name, 2);
            $name = $nq[0];
            $query = isset($nq[1]) && $nq[1] !== '' ? '&' . $nq[1] : '';
            $human = str_replace([']', '['], '', implode(':', explode(':', $piece, -1)));
            if ($name === '') continue;
            $row = $site->resource($name);
            // An object renamed away from this name is found by its old address: when nothing has the name, and also while a new
            // page under it is still offline, as for a bookmark. An offline page that is included (not linked) is the normal case
            // and always its own.
            if (!$row || ($human !== '$$$' && ($row['typ'] ?? '') === 'p' && (int)($row['hidden'] ?? 0) >= 1)) $row = \U5\Redirects::moved($this->app, $name) ?? $row;
            if (!$row) continue;
            $out = Objects::render($this, $row, $piece, $human, $query, $i);
            if ($out !== null) $pieces[$i] = $out;
        }
        $s = implode('', $pieces);

        // ---------------------------------------------------------- finishing
        $firstp = str_contains(substr($s, 1), '<!--u5p-->') ? '<p>' : '';
        if ($site->previewMode > 0) {
            $s = str_replace(['<form', '</form'], ['<xform', '</xform'], $s);
            // Without a form there is nothing to validate: the validator frame would only report a script error.
            $s = str_replace('name="fvifr" src="fv.php"', 'name="fvifr" src="about:blank"', $s);
        }
        if ($site->page === 'navigation' && strpos('x' . $s, '#<a href="index.php?c=') > 0) {
            $s = 'Semantic navigation preview (without layout, e. g. for checking links):<br><br>' . $s;
        }
        $s = $this->placeholders($s);
        $s = Chart::draw($this, $s);     // {{chart form="…"}}: the answers of a form, counted where the command stands
        $s = str_replace('\\<p class="clearing"></p><br />', '', $s);
        $s = str_replace(['</tr><br />', '</table><br />'], ['</tr>', '</table>'], $s);
        $s = str_replace('[/]', '</span>', $s);
        $s = str_replace(['<!--[h:]-->', '<!--[:h]-->', '<!--u5p-->', '<!--nobr-->'], '', $s);
        if ($cfg->notNo('usesessioninsteadofbasicauth')) {
            $s = str_replace('src="r/', 'src="f.php?f=r/', $s);
        }
        $hash = Forms::uploadKey($cfg);
        $s = preg_replace('/<script\s*src\s*=\s*"(P?upload(?:_mandatory)?)"\s*>/', '<script src="$1?k=' . $hash . '">', $s);
        return Forms::guardMonoMarkup($firstp . $s);
    }

    /** Step 1 and 2: escaped text, syntax definitions, line breaks and paragraphs. */
    private function formatText(string $text, int &$ids): string
    {
        $string = nl2br(Text::ehtml($text));
        foreach ($this->app->site()->inserts() as $row) {
            $s1 = (string)($row['source1'] ?? '');
            $s2 = (string)($row['source2'] ?? '');
            if ($s1 !== '') $string = str_replace($s1, self::M . $s1, $string);
            if ($s2 !== '') $string = str_replace($s2, $s2 . self::M, $string);
            $chunks = explode(self::M, $string);
            foreach ($chunks as $c => $chunk) {
                if ($s1 === '' || !str_contains($chunk, $s1)) continue;
                $bs = explode(',', (string)($row['betweensources'] ?? ''));
                $bt = explode(',', (string)($row['betweentargets'] ?? ''));
                $chunk = self::replaceArrays($bs, $bt, $chunk);
                if (str_contains($chunk, $s1)) {
                    $nobr = ((int)$row['isblockelement'] === 1) ? '<!--nobr-->' : '';
                    $chunk = str_replace($s1, $nobr . $row['target1'], $chunk);
                    if ($s2 !== '') $chunk = str_replace($s2, $row['target2'] . $nobr, $chunk);
                    if (str_contains($chunk, 'id$$')) $chunk = str_replace('id$$', 'id' . $ids++, $chunk);
                }
                $chunks[$c] = $chunk;
            }
            $string = implode('', $chunks);
        }

        $string = strtr_sequence($string, [
            ['<!--nobr--><br />', '<!--nobr-->'],
            ['</tr><br />', '</tr><!--nobr-->'],
            ['<li><br />', '</li><!--nobr-->'],
            ['</ul><br />', '</ul><!--nobr-->'],
            ['</ol><br />', '</ol><!--nobr-->'],
            ['<ul><br />', '<ul><!--nobr-->'],
            ['<ol><br />', '<ol><!--nobr-->'],
            ['</legend><br />', '</legend><!--nobr-->'],
            ['<fieldset class="ksl"><br />', '<fieldset class="ksl"><!--nobr-->'],
            ['<table><br />', '<!--nobr--><table><!--nobr-->'],
            ["\r\n", ''],
            ["\n", ''],
        ]);
        if (!$this->app->config->is('autocreateparagraphs', 'no')) {
            $string = str_replace('<br /><br />', '<!--u5p--></p><!--nobr--><!--nobr--><p>', $string);
        }
        $string = str_replace('<p><br />', '<p>', $string);
        return str_replace('<!--nobr-->', '', $string);
    }

    /** str_replace(array, array) with the legacy handling of empty search strings. */
    private static function replaceArrays(array $search, array $replace, string $subject): string
    {
        foreach ($search as $k => $needle) {
            if ($needle === '') continue;
            $subject = str_replace($needle, $replace[$k] ?? '', $subject);
        }
        return $subject;
    }

    /** [_pagename_], [_language_], [_mymail_], [_myurl_], [_pagename!_] */
    public function placeholders(string $s): string
    {
        $site = $this->app->site();
        if (preg_match('/\[\_.*_\]/', $s)) {
            $s = str_replace('[_pagename_]', $site->page, $s);
            $s = str_replace('[_language_]', $site->lang, $s);
            $s = str_replace('[_mymail_]', (string)$this->app->config->get('mymail'), $s);
            $s = str_replace('[_myurl_]', $this->app->baseUrl(), $s);
        }
        if (preg_match('/\[\_.*!_\]/', $s)) {
            $t = explode('!', $site->page);
            array_pop($t);
            $s = str_replace('[_pagename!_]', implode('!', $t), $s);
        }
        // A form says when it was drawn (the number of the last rename), so that its answer
        // follows its page if the page is renamed while a visitor has it open (formsave.php).
        if (strpos($s, 'formsave.php?') !== false)
            $s = preg_replace('~(<form\b[^>]*\baction=")(formsave\.php\?(?![^"]*[?&;]g=)[^"]*)(")~i', '$1$2&amp;g=' . \U5\Redirects::generation($this->app) . '$3', $s) ?? $s;
        return $s;
    }

    public function app(): App { return $this->app; }
}

/** Sequential str_replace, keeping the order of the legacy clean-up list. */
function strtr_sequence(string $s, array $pairs): string
{
    foreach ($pairs as [$a, $b]) $s = str_replace($a, $b, $s);
    return $s;
}
