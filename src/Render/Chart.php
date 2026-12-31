<?php
namespace U5\Render;

use U5\App;
use U5\Text;

/**
 * The chart on a page: {{chart form="…"}} in the NG notation.
 *
 * For every list and every group of radio buttons of a form it shows visitors
 * how often each choice was given: the question, the choices in the order and
 * the words of the form, each with its count, its share and a bar. It is
 * plain HTML, a table per question, without a script and without a frame, so
 * that it reads the same with a screen reader, in print and on a phone.
 *
 * A page can show the answers of a form only if the form allows it: its text
 * must carry the word ALLOW_CHART_PUBLICATION, the same word that opens the
 * inherited page chart.php to visitors. An editor of one page cannot publish
 * the answers of somebody else's form by naming it.
 *
 * Compiled form, kept in the stored text and replaced here when the page is
 * drawn (Markup): <!--u5ng-chart|FORM|fields=a,b;status=4;from=5-->. The name
 * of the form stands between two bars, where a rename finds and rewrites it.
 */
final class Chart
{
    public const MARK = '<!--u5ng-chart|';
    public const WORD = 'ALLOW_CHART_PUBLICATION';

    /** The options of a chart command, checked: null if one of them is not what it may be. */
    public static function options(string $form, ?string $fields, ?string $status, ?string $from): ?array
    {
        if (!preg_match('/^!?[a-z0-9_-]{1,64}$/i', $form)) return null;
        $out = ['form' => $form, 'fields' => [], 'status' => null, 'from' => 1];
        if ($fields !== null) {
            $out['fields'] = array_values(array_filter(array_map('trim', explode(',', $fields)), static fn($x) => $x !== ''));
            if (!$out['fields']) return null;
            foreach ($out['fields'] as $f) if (!preg_match('/^[A-Za-z0-9_]{1,64}$/', $f)) return null;
        }
        if ($status !== null) { if (!preg_match('/^[1-9]$/', $status)) return null; $out['status'] = (int)$status; }
        if ($from !== null) { if (!preg_match('/^[1-9][0-9]{0,5}$/', $from)) return null; $out['from'] = (int)$from; }
        return $out;
    }

    /** The compiled form of a chart command. */
    public static function mark(array $o): string
    {
        $rest = [];
        if ($o['fields']) $rest[] = 'fields=' . implode(',', $o['fields']);
        if ($o['status'] !== null) $rest[] = 'status=' . $o['status'];
        if ($o['from'] !== 1) $rest[] = 'from=' . $o['from'];
        return self::MARK . $o['form'] . '|' . implode(';', $rest) . '-->';
    }

    /** The options in a compiled chart command, or null if it is not one that mark() writes. */
    public static function read(string $mark): ?array
    {
        if (!preg_match('/\A' . preg_quote(self::MARK, '/') . '(!?[a-z0-9_-]{1,64})\|([a-z0-9_=,;]*)-->\z/i', $mark, $m)) return null;
        $given = ['fields' => null, 'status' => null, 'from' => null];
        foreach ($m[2] === '' ? [] : explode(';', $m[2]) as $pair) {
            [$k, $v] = explode('=', $pair, 2) + [1 => null];
            if (!array_key_exists($k, $given) || $given[$k] !== null || $v === null) return null;
            $given[$k] = $v;
        }
        $o = self::options($m[1], $given['fields'], $given['status'], $given['from']);
        return $o !== null && self::mark($o) === $mark ? $o : null;     // only the one way of writing it
    }

    /** Every chart command in a drawn page becomes its chart. */
    public static function draw(Markup $m, string $html): string
    {
        if (!str_contains($html, self::MARK)) return $html;
        return preg_replace_callback('/' . preg_quote(self::MARK, '/') . '[^<>]*-->/', static function ($x) use ($m) {
            $o = self::read($x[0]);
            return $o === null ? $x[0] : self::render($m->app(), $o);
        }, $html) ?? $html;
    }

    /** What an editor reads in the preview where visitors get nothing. */
    private static function note(App $app, string $form, string $why): string
    {
        if ($app->site()->previewMode < 1) return '<!-- chart of ' . Text::h($form) . ': ' . Text::h($why) . ' -->';
        return '<p class="u5chartnote"><em>Chart of “' . Text::h($form) . '”: ' . Text::h($why) . ' Visitors see nothing here.</em></p>';
    }

    public static function render(App $app, array $o): string
    {
        $form = $o['form'];
        $text = Answers::wholeText($form);
        if ($text === null) return self::note($app, $form, 'there is no such form.');
        if (!str_contains($text, self::WORD)) return self::note($app, $form, 'the form does not allow it. Its text must carry the word ' . self::WORD . '.');

        $where = $o['status'] !== null ? 'status=?' : 'status<?';
        $rows = $app->db()->all("SELECT headcsv, datacsv FROM formdata WHERE formname=? AND $where ORDER BY id", [$form, $o['status'] ?? 5]);
        $slot = $app->site()->slot;
        $choices = Answers::choicesOf($form, $slot);
        $byName = [];
        foreach (Answers::summary($rows, $form, $slot) as $f) $byName[$f['field']] = $f;

        // the lists of the form, in the order of the form; or the fields asked for, in the order asked
        $wanted = [];
        if ($o['fields']) {
            foreach ($o['fields'] as $name) foreach ([$name, $name . '_mandatory'] as $k) if (isset($choices[$k])) { $wanted[] = $k; break; }
        } else {
            $wanted = array_keys($choices);
        }
        $wanted = array_values(array_filter(array_unique($wanted), static fn($k) => count($choices[$k]) >= 2 && !str_contains($text, 'ANONYMIZE_' . $k . '_VALUES')));
        if (!$wanted) return self::note($app, $form, $o['fields'] ? 'none of the fields named is a list or a group of radio buttons of the form.' : 'the form has no list and no group of radio buttons.');
        if (count($rows) < $o['from']) {     // also before the first answer: a chart of nothing says nothing
            $n = count($rows); $which = $o['status'] !== null ? ' with status ' . $o['status'] : '';
            return self::note($app, $form, ($o['from'] === 1 ? 'it appears with the first answer' : 'it appears from ' . $o['from'] . ' answers on') . $which . '; ' . ($n === 0 ? 'there is none yet.' : ($n === 1 ? 'there is 1.' : 'there are ' . $n . '.')));
        }

        $questions = Answers::questionsOf($form, $slot);
        $out = '<div class="u5chart" data-form="' . Text::h($form) . '" data-records="' . count($rows) . '">' . self::style();
        foreach ($wanted as $k) {
            $answered = $byName[$k]['answered'] ?? 0;
            $counts = [];
            foreach ($byName[$k]['values'] ?? [] as $item) $counts[$item['value']] = $item['n'];
            $title = $questions[$k] ?? ucfirst(str_replace('_', ' ', preg_replace('/_mandatory$/', '', $k)));
            $out .= '<table class="u5chartq" data-field="' . Text::h($k) . '"><caption>' . Text::h($title) . ' <small>n&nbsp;=&nbsp;' . $answered . '</small></caption><tbody>';
            foreach ($choices[$k] as $value => $label) {
                $n = $counts[(string)$value] ?? 0;
                $share = $answered > 0 ? (int)round(100 * $n / $answered) : 0;
                $out .= '<tr><th scope="row">' . Text::h($label) . '</th><td class="u5chartn">' . $n . '</td><td class="u5chartp">' . $share . '%</td>'
                    . '<td class="u5chartb" aria-hidden="true">' . ($n > 0 ? '<span style="--u5chart:' . $share . '%"></span>' : '') . '</td></tr>';
            }
            $out .= '</tbody></table>';
        }
        return $out . '</div>';
    }

    /**
     * The look of a chart, once per page. Every rule is written with :where(), which weighs nothing:
     * any rule of the site's own stylesheet for .u5chart wins over it without !important.
     */
    private static function style(): string
    {
        static $done = false;
        if ($done) return '';
        $done = true;
        return '<style>'
            . ':where(.u5chart){margin:1em 0;max-width:40em}'
            . ':where(.u5chart table){width:100%;border-collapse:collapse;margin:0 0 1.2em}'
            . ':where(.u5chart caption){text-align:left;font-weight:bold;padding:0 0 .3em}'
            . ':where(.u5chart caption small){font-weight:normal;opacity:.75;margin-left:.5em;white-space:nowrap}'
            . ':where(.u5chart th){text-align:left;font-weight:normal;padding:.15em .8em .15em 0;width:38%;vertical-align:baseline}'
            . ':where(.u5chart td){padding:.15em .6em .15em 0;vertical-align:baseline}'
            . ':where(.u5chart .u5chartn,.u5chart .u5chartp){text-align:right;white-space:nowrap;width:1%;font-variant-numeric:tabular-nums}'
            . ':where(.u5chart .u5chartb){padding-right:0}'
            . ':where(.u5chart .u5chartb span){display:block;height:.7em;min-width:1px;width:var(--u5chart,0);background:currentColor;opacity:.55;border-radius:0 4px 4px 0}'
            . '@media (max-width:30em){:where(.u5chart th){width:auto}:where(.u5chart .u5chartb){display:none}}'
            . '@media print{:where(.u5chart .u5chartb span){border:1px solid;background:none}}'
            . '</style>';
    }
}
