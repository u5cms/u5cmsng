<?php
namespace U5\Render;

use U5\App;
use U5\Text;

/**
 * What the records of a form say, read together with the form itself: the
 * choices it offers, the questions it asks and, field by field, how often each
 * answer was given. The backend's summary of Form data and the chart on a page
 * both read it here, so that an editor and a visitor are shown the same counts.
 */
final class Answers
{
    /**
     * The text of a form page as it is stored: that of the given language if it
     * has one, otherwise the first there is.
     */
    private static function text(?array $row, ?int $slot): string
    {
        if (!$row) return '';
        if ($slot !== null && trim((string)($row['content_' . $slot] ?? '')) !== '') return Text::decode((string)$row['content_' . $slot]);
        foreach ($row as $text) if (trim((string)$text) !== '') return Text::decode((string)$text);
        return '';
    }

    /** The whole stored text of a form page, all languages: where words such as ALLOW_CHART_PUBLICATION are looked for. */
    public static function wholeText(string $form): ?string
    {
        $row = App::get()->db()->one('SELECT content_1, content_2, content_3, content_4, content_5 FROM resources WHERE name=? AND deleted!=1 ORDER BY deleted LIMIT 1', [$form]);
        return $row ? Text::decode(implode("\n", array_map('strval', $row))) : null;
    }

    /**
     * The choices a form offers for its fields, read from the text of the form
     * page: for a list or a group of radio buttons the values in the order in
     * which they are offered, each with the words the visitor read.
     */
    public static function choicesOf(string $form, ?int $slot = null): array
    {
        static $cache = [];
        $key = $form . "\n" . (int)$slot;
        if (isset($cache[$key])) return $cache[$key];
        $row = App::get()->db()->one('SELECT content_1, content_2, content_3, content_4, content_5 FROM resources WHERE name=? AND deleted!=1 ORDER BY deleted LIMIT 1', [$form]);
        $html = self::text($row, $slot);
        $out = []; $at = [];                               // field => choices; field => where in the form it first stands
        if (preg_match_all('~<select\b[^>]*\bname="([^"]+)"[^>]*>(.*?)</select>~si', $html, $sel, PREG_SET_ORDER | PREG_OFFSET_CAPTURE)) {
            foreach ($sel as $m) {
                preg_match_all('~<option\b([^>]*)>([^<]*)~i', $m[2][0], $opt, PREG_SET_ORDER);
                foreach ($opt as $o) {
                    $label = trim($o[2]);
                    $value = preg_match('~\bvalue="([^"]*)"~i', $o[1], $v) ? trim($v[1]) : $label;
                    if ($value !== '') { $out[$m[1][0]][$value] = $label; $at[$m[1][0]] ??= $m[0][1]; }
                }
            }
        }
        if (preg_match_all('~<input\b(?=[^>]*\btype="radio")(?=[^>]*\bname="([^"]+)")(?=[^>]*\bvalue="([^"]*)")[^>]*>\s*([^<]*)~i', $html, $rad, PREG_SET_ORDER | PREG_OFFSET_CAPTURE)) {
            foreach ($rad as $m) if (trim($m[2][0]) !== '') { $out[$m[1][0]][trim($m[2][0])] = trim($m[3][0]) !== '' ? trim($m[3][0]) : trim($m[2][0]); $at[$m[1][0]] ??= $m[0][1]; }
        }
        uksort($out, static fn($a, $b) => $at[$a] <=> $at[$b]);     // in the order of the form, lists and radio buttons alike
        return $cache[$key] = $out;
    }

    /**
     * The question a visitor read above each field of a form, by field name:
     * the label that names the field (for="…"), the label of a group of radio
     * buttons, or the label that encloses the field. Read from the form as
     * visitors get it; a field without such a label is left out.
     */
    public static function questionsOf(string $form, ?int $slot = null): array
    {
        static $cache = [];
        $key = $form . "\n" . (int)$slot;
        if (isset($cache[$key])) return $cache[$key];
        $row = App::get()->db()->one('SELECT content_1, content_2, content_3, content_4, content_5 FROM resources WHERE name=? AND deleted!=1 ORDER BY deleted LIMIT 1', [$form]);
        $html = self::text($row, $slot);
        $words = static fn(string $x): string => trim(rtrim(trim(preg_replace('/\s+/u', ' ', html_entity_decode(strip_tags($x), ENT_QUOTES | ENT_HTML5, 'UTF-8'))), '*'));
        $out = [];
        // a label that encloses its field: <label>Question <select name="…">
        if (preg_match_all('~<label\b[^>]*>((?:(?!</label>|<select\b|<textarea\b|<input\b).)*)<(?:select|textarea|input)\b(?![^>]*\btype="(?:radio|checkbox|hidden|submit)")[^>]*\bname="([^"]+)"~si', $html, $m, PREG_SET_ORDER))
            foreach ($m as $x) if ($words($x[1]) !== '') $out[$x[2]] ??= $words($x[1]);
        // a label for a field: <label for="id">Question</label> … <select id="id" name="…">
        if (preg_match_all('~<label\b[^>]*\bfor="([^"]+)"[^>]*>(.*?)</label>~si', $html, $m, PREG_SET_ORDER))
            foreach ($m as $x) if ($words($x[2]) !== '' && preg_match('~<(?:select|textarea|input)\b(?=[^>]*\bid="' . preg_quote($x[1], '~') . '")[^>]*\bname="([^"]+)"~si', $html, $f)) $out[$f[1]] = $words($x[2]);
        // the label of a group: <label id="x">Question</label><span aria-labelledby="x"> … name="…"
        if (preg_match_all('~<label\b[^>]*\bid="([^"]+)"[^>]*>(.*?)</label>~si', $html, $m, PREG_SET_ORDER))
            foreach ($m as $x) if ($words($x[2]) !== '' && preg_match('~aria-labelledby="' . preg_quote($x[1], '~') . '"[^>]*>.*?\bname="([^"]+)"~si', $html, $f)) $out[$f[1]] = $words($x[2]);
        return $cache[$key] = $out;
    }

    /**
     * What the records say, field by field: how many answered; for a field with
     * few different answers, or with choices the form offers, how often each
     * was given; for numbers the range, mean, median and standard deviation.
     * Choices whose values are whole numbers in equal steps are a scale; a
     * choice after the end of those steps ("I do not know" as 9 after 1 to 5)
     * counts among the answers and stays out of the figures.
     */
    public static function summary(array $rows, string $form = '', ?int $slot = null): array
    {
        $values = [];
        foreach ($rows as $r) foreach (array_map([Text::class, 'decode'], Dat::record($r)) as $k => $v) {
            $values[$k] ??= [];
            if (trim($v) !== '') $values[$k][] = trim($v);
        }
        $out = [];
        foreach (self::answersFirst(array_keys($values)) as $k) {
            if (in_array($k, ['in2my', 'em2cu', 'em2me'], true)) continue;
            $v = $values[$k];
            $f = ['field' => $k, 'answered' => count($v), 'records' => count($rows)];
            [$qForm, $qName] = strpos($k, ': ') !== false ? explode(': ', $k, 2) : [$form, $k];
            $question = $qForm !== '' ? (self::questionsOf($qForm, $slot)[$qName] ?? '') : '';
            // not when it only repeats the name of the field ("Town" above "town")
            $plain = static fn(string $x): string => preg_replace('/[^\p{L}\p{N}]+/u', '', mb_strtolower($x, 'UTF-8'));
            if ($question !== '' && $plain($question) !== $plain(str_replace('_mandatory', '', $qName))) $f['question'] = $question;
            $counts = array_count_values($v);
            $f['different'] = count($counts);
            // the choices of the form, also for a field added from a second form ("form: field")
            [$from, $name] = strpos($k, ': ') !== false ? explode(': ', $k, 2) : [$form, $k];
            $choices = $from !== '' ? (self::choicesOf($from, $slot)[$name] ?? []) : [];
            $numeric = $v && count(array_filter($v, 'is_numeric')) === count($v);
            $scale = null;
            if (count($choices) >= 2) {
                $offered = array_map('strval', array_keys($choices));
                if (count(array_filter($offered, static fn($x) => preg_match('/^[+-]?\d+$/', $x))) === count($offered)) {
                    $step = (int)$offered[1] - (int)$offered[0]; $scale = [$offered[0], $offered[1]];
                    for ($i = 2; $i < count($offered) && $step !== 0 && (int)$offered[$i] - (int)$offered[$i - 1] === $step; $i++) $scale[] = $offered[$i];
                    if ($step === 0) $scale = null;
                }
                $items = [];
                foreach ($choices as $value => $label) $items[] = ['value' => (string)$value, 'label' => $label, 'n' => $counts[$value] ?? 0] + ($scale && !in_array((string)$value, $scale, true) ? ['outside' => true] : []);
                foreach ($counts as $value => $n) if (!isset($choices[$value])) $items[] = ['value' => (string)$value, 'n' => $n] + ($scale ? ['outside' => true] : []);
                $f['values'] = $items;
                if ($scale) $f['scale'] = count($scale);
            } elseif ($v && count($counts) <= 12 && (count($counts) < count($v) || count($v) <= 3)) {
                // a scale reads in its own order, words by how often they were given
                if ($numeric) uksort($counts, static fn($a, $b) => (float)$a <=> (float)$b); else arsort($counts);
                $f['values'] = array_map(static fn($value, $n) => ['value' => (string)$value, 'n' => $n], array_keys($counts), array_values($counts));
            }
            $n = $scale ? array_values(array_filter($v, static fn($x) => in_array((string)$x, $scale, true))) : ($numeric && !$choices ? $v : []);
            if ($n) {
                $n = array_map('floatval', $n); sort($n); $c = count($n); $mean = array_sum($n) / $c;
                $f['numbers'] = ['n' => $c, 'min' => $n[0], 'max' => $n[$c - 1], 'mean' => round($mean, 2),
                    'median' => $c % 2 ? $n[intdiv($c, 2)] : round(($n[$c / 2 - 1] + $n[$c / 2]) / 2, 2),
                    'deviation' => $c > 1 ? round(sqrt(array_sum(array_map(static fn($x) => ($x - $mean) ** 2, $n)) / ($c - 1)), 2) : 0];
            }
            $out[] = $f;
        }
        return $out;
    }

    /** What visitors answered comes first; the switches a form sends along (who gets which e-mail) come last. */
    public static function answersFirst(array $fields): array
    {
        $switch = static fn($f) => in_array($f, ['in2my', 'em2cu', 'em2me'], true);
        return array_values(array_merge(array_filter($fields, static fn($f) => !$switch($f)), array_filter($fields, $switch)));
    }
}
