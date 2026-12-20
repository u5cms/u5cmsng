<?php
namespace U5\Render;

use U5\App;
use U5\Legacy;
use U5\Text;

/**
 * The :dat command - [a|b|c|d|e|f|g|h|i|j|k|l|m|n:dat] - see https://yuba.ch/dat
 *
 * A native port of renderspecial('dat') of 12.10.x, with the same parameter
 * semantics, quirks included (first-row behaviour of "?", recursive
 * placeholders, notes LIKE filters, private notes after |||, output modes 0-5,
 * linkification with "!", upload links/thumbnails).
 *
 * NG extensions (they cannot clash with existing sources, which would have
 * produced SQL errors or no output before):
 *   i: "~field ASC, ~other* DESC LIMIT 0,10" sorts by submitted form fields.
 *   d: "~field*=Bern" (equals), "~field*~=ern" (contains), "~field*!=Bern",
 *      "~age>=18", "~day*<=2027-12-31" filter on a submitted field; several
 *      conditions joined with " && ". "today", "today+7", "today-30" stand
 *      for that day, so "~day*>=today" lists what is still to come.
 */
final class Dat
{
    private static string $nl2br = '';
    private static string $linkify = '';

    public static function special(Markup $m, string $name, string $human): ?string
    {
        if ($name !== 'dat') return null;
        return (new self($m))->run($human);
    }

    private Markup $m;
    private App $app;

    private function __construct(Markup $m) { $this->m = $m; $this->app = $m->app(); }

    private function php(?string $s): string { return Legacy::runSnippet((string)$s); }

    private function run(string $human): string
    {
        $cfg = $this->app->config;
        $db = $this->app->db();
        $dat = explode('|', $human) + array_fill(0, 15, '');

        $field = trim(strip_tags(str_replace('*', '_mandatory', $this->php($dat[0]))));
        $table = trim(strip_tags($this->php($dat[1])));
        $id = trim(strip_tags($this->php($dat[2])));
        $notes = $this->php($dat[3]);
        $notes = str_replace(['%&middot;', '%&#183;', '%&#xb7;', ' &middot;', ' &#183;', ' &#xb7;'], ['%·', '%·', '%·', ' ·', ' ·', ' ·'], $notes);
        $status = strip_tags(trim($this->php($dat[4])));
        $before = Text::decode($dat[5]);
        $after = Text::decode($dat[6]);
        $between = Text::decode($dat[7]);
        if (strpos('x' . $between, '@@') > 0) $between = explode('@@', $between);
        $order = $this->php(trim($dat[8]));
        self::$nl2br = $this->php($dat[9]);
        $renderimg = strip_tags(trim($this->php(trim($dat[10]))));
        $cond = $this->php($dat[11]) ?? '';
        $output = Text::decode($this->php($dat[12]));
        $mode = $this->php(trim($dat[13]));
        $rhtml = $mode[0] ?? '';
        self::$linkify = $mode;
        $dates = trim(strip_tags($this->php($dat[14])));        // NG: how answers written year-month-day are shown

        // ---- NG: form-field sorting and filtering
        $fieldSort = [];
        $limit = '';
        if (str_starts_with(ltrim($order), '~')) {
            if (preg_match('/\s+LIMIT\s+(\d+)\s*(?:,\s*(\d+))?\s*$/i', $order, $lm)) {
                $limit = isset($lm[2]) && $lm[2] !== '' ? [(int)$lm[1], (int)$lm[2]] : [0, (int)$lm[1]];
                $order = substr($order, 0, -strlen($lm[0]));
            }
            foreach (explode(',', $order) as $term) {
                if (preg_match('/^\s*~\s*([^\s]+)\s*(ASC|DESC)?\s*$/i', $term, $tm)) {
                    $fieldSort[] = [str_replace('*', '_mandatory', $tm[1]), strtoupper($tm[2] ?? 'ASC') === 'DESC'];
                }
            }
            $order = '';
        }
        $fieldFilter = [];
        if (str_starts_with(ltrim($notes), '~')) {
            // Outside [h:] sections the source has been entity-escaped ("&amp;&amp;").
            foreach (explode('&&', Text::decode($notes)) as $c) {
                if (preg_match('/^\s*~\s*([^=~\s<>!]+)\s*(~=|>=|<=|!=|=|>|<)\s*(.*?)\s*$/s', $c, $cm)) {
                    $fieldFilter[] = [str_replace('*', '_mandatory', $cm[1]), $cm[2], self::dayWord($cm[3])];
                }
            }
            $notes = '';
        }

        // ---- ORDER BY / LIMIT (legacy semantics)
        $orderby = '';
        $sortGet = (string)($_GET['sort'] ?? '');
        if (trim($order[0] ?? '') === '?' && strpos($sortGet, 'ORDER BY') === 0) $orderby .= $this->esc($sortGet);
        if (trim($order) !== '' && strpos(trim(str_replace(' ', '', str_replace('?', '', $order))), 'LIMIT') !== 0) {
            $orderby .= 'ORDER BY ' . $this->esc($order);
        } else {
            $orderby .= ' ' . $this->esc(str_replace('?', '', $order));
        }

        $riw = $rih = '-';
        $isorigweight = true;
        if (strpos($renderimg, 'x') > 0 || strpos($renderimg, '+') > 0) {
            $isorigweight = !(strpos($renderimg, '!') > 0);
            $dims = explode('x', str_replace('+', 'x', str_replace('!', '', $renderimg)));
            $riw = $dims[0];
            $rih = $dims[1] ?? '';
        }

        $getId = $_GET['id'] ?? '';
        if ($id === '?' && is_scalar($getId) && $getId > 0) $id = (string)$getId;
        if ($notes === '?') $notes = self::notesFromQuery();
        $authUser = (string)($_SERVER['PHP_AUTH_USER'] ?? '');
        if ($notes === '(authuser)') $notes = '(' . $authUser . ')';

        $where = " formname='" . $this->esc($table) . "' ";
        if (0 < (int)$id) $where .= " AND id='" . $this->esc($id) . "'";
        if ($status !== '') $where .= " AND status='" . $this->esc($status) . "'";
        if (strpos('x' . trim($dat[3]), 'WHERE') === 1) {
            if (!$cfg->is('allowfullwhereasdatparameterd')) {
                return 'FATAL ERROR: You have to set $allowfullwhereasdatparameterd=\'yes\'; in config.php if you want to use full WHERE clauses in parameter d of the dat-command!';
            }
            $where .= ' AND (' . substr(trim($dat[3]), 5) . ')';
        } elseif (strpos($notes, ' LIKE ') < 1) {
            if ($notes !== '' && $notes !== 'SELF') $where .= " AND notes LIKE '%" . $this->esc($notes) . "%'";
            if ($notes === 'SELF') $where .= Legacy::selfSql($table);
        } else {
            $nl = explode(' LIKE ', $notes);
            $col = $this->esc($nl[0]);
            $pat = $this->esc($nl[1] ?? '');
            if (strpos($pat, '||') > 0 || strpos($pat, '&&') > 0) {
                $pat = str_replace(['||', '&&'], ["' OR " . $col . " LIKE '", "' AND " . $col . " LIKE '"], $pat);
            }
            $where .= ' AND (' . $col . " LIKE '" . $pat . "')";
        }

        $return = '';
        try {
            $rows = $db->all('SELECT * FROM formdata WHERE ' . $where . ' ' . $orderby);
        } catch (\Throwable $e) {
            return $cfg->is('showdatcommandsqlerrors', 'no') ? '' : Text::ehtml($e->getMessage());
        }

        if ($fieldFilter || $fieldSort) $rows = self::ngSelect($rows, $fieldFilter, $fieldSort, $limit);
        if ($id === '?' && $rows) $rows = [$rows[0]];

        $fields = explode(',', $field);
        foreach ($rows as $row) {
            $row['notes'] = explode('|||', (string)$row['notes'])[0];
            $head = self::cells($row['headcsv']);
            $data = self::cells($row['datacsv']);
            $return .= $before;
            foreach ($fields as $f => $fname) {
                $fname = trim($fname);
                $pos = array_search($fname, $head, true);
                $wrong = $pos === false;
                $value = $wrong ? ($data[0] ?? '') : ($data[$pos] ?? '');
                $sysKey = str_replace('sent', 'humantime', strtolower(substr($fname, 1)));
                $system = (string)($row[$sysKey] ?? '');
                $isSystem = ($fname[0] ?? '') === '?' || $wrong;

                $isupload = false;
                if ($renderimg !== '!' && strpos('x' . $fname, 'userupload') === 1
                    && (strpos($value, '/fileversions/') > 0 || strpos($value, '/r/P/') > 0)) {
                    $isupload = true;
                    $value = $this->upload($value, $renderimg, $riw, $rih, $isorigweight);
                }

                if ($isupload) {
                    $return .= self::nl2br(str_replace(',.', ';', $isSystem ? $system : $value));
                } else {
                    $hasCond = trim($cond) !== '' || trim($output) !== '';
                    if ($hasCond) {
                        // Legacy compared loosely and without trimming the stored value
                        // (trim() wrapped the comparison): '+9' == '9' matches.
                        $value = ($value == trim($cond)) ? $output : '';
                        $system = ($system == trim($cond)) ? $output : '';
                        $v = str_replace('&amp;#', '&#', str_replace(['&lt;', '&gt;'], ['<', '>'], str_replace(',.', ';', $isSystem ? $system : $value)));
                        if ($isSystem) $v = str_replace('&amp;#', '&#', str_replace(',.', ';', $system));
                        $return .= self::lf(self::nl2br($v));
                    } else {
                        if ($dates !== '' && !$isSystem) $value = $this->dateText($value, $dates);
                        $return .= $this->mode($rhtml, $isSystem, $value, $system);
                    }
                }
                if (count($fields) > 1 && $f < count($fields) - 1) {
                    $return .= is_array($between) ? ($between[$f] ?? '') : $between;
                }
            }
            $return .= $after;
            $return = self::placeholders($return, $row);
        }
        return str_replace(
            ['<br /><tr>', '<tr><br />', '<br /></tr>', '</tr><br />', '<br /><td>', '</td><br />'],
            ['<tr>', '<tr>', '</tr>', '</tr>', '<td>', '</td>'],
            $return
        );
    }

    /**
     * An answer written year-month-day (as a date field stores it), shown as people read dates in the
     * language of the page: "numeric" 18.02.2027 or 18/02/2027, "long" 18 February 2027, "full" with
     * the weekday, or a pattern of letters such as "EEE d MMM". Anything else stays as it was stored.
     */
    private function dateText(string $value, string $style): string
    {
        if (!preg_match('/^\s*(\d{4})-(\d{2})-(\d{2})\s*$/', $value, $m) || !checkdate((int)$m[2], (int)$m[3], (int)$m[1])) return $value;
        $site = $this->app->site();
        $lang = strtolower((string)($site->codes()[$site->slot] ?? ''));
        $locale = ['en' => 'en_GB', 'de' => 'de_CH', 'fr' => 'fr_CH', 'it' => 'it_CH', 'rm' => 'rm_CH'][$lang] ?? ($lang !== '' ? $lang : 'en_GB');
        $day = new \DateTimeImmutable($m[1] . '-' . $m[2] . '-' . $m[3] . ' 12:00:00', new \DateTimeZone('UTC'));
        if (!class_exists('IntlDateFormatter')) return $style === 'numeric' || $style === 'long' || $style === 'full' ? $day->format($lang === 'en' ? 'd/m/Y' : 'd.m.Y') : $value;
        $styles = ['long' => \IntlDateFormatter::LONG, 'full' => \IntlDateFormatter::FULL];
        if ($style === 'numeric') {
            $f = new \IntlDateFormatter($locale, \IntlDateFormatter::SHORT, \IntlDateFormatter::NONE, 'UTC');
            $f->setPattern(preg_replace('/(?<!y)yy(?!y)/', 'yyyy', preg_replace('/\bd\b/', 'dd', preg_replace('/\bM\b/', 'MM', $f->getPattern()))));
        } elseif (isset($styles[$style])) {
            $f = new \IntlDateFormatter($locale, $styles[$style], \IntlDateFormatter::NONE, 'UTC');
        } elseif (preg_match("/^[A-Za-z .,:\/'-]{1,40}$/", $style)) {
            $f = new \IntlDateFormatter($locale, \IntlDateFormatter::NONE, \IntlDateFormatter::NONE, 'UTC', null, $style);
        } else return $value;
        $text = $f->format($day);
        return is_string($text) && $text !== '' ? $text : $value;
    }

    /** Output modes 0-5 of position n. */
    private function mode(string $rhtml, bool $isSystem, string $value, string $system): string
    {
        $ent = static fn($s) => str_replace('&amp;#', '&#', htmlentities($s, ENT_COMPAT | ENT_HTML401 | ENT_SUBSTITUTE, 'UTF-8'));
        $tags = static fn($s) => str_replace(['&lt;', '&gt;'], ['<', '>'], $s);
        $semi = static fn($s) => str_replace(',.', ';', $s);
        $fix = static fn($s) => str_replace('&amp;#', '&#', $s);
        $mode = is_numeric($rhtml) ? (int)$rhtml : 0;
        if ($isSystem) {
            return match (true) {
                $mode === 1, $mode === 3, $mode === 5 => self::lf(self::nl2br($fix($semi($system)))),
                default => self::lf(self::nl2br($ent($semi($system)))),
            };
        }
        return match ($mode) {
            2, 3 => self::lf(self::nl2br($fix($tags($semi($value))))),
            4 => $this->m->render(self::lf(self::nl2br($fix($semi($value))))),
            5 => self::lf($fix($tags(str_replace('&quot;', '"', $this->m->render($semi($value)))))),
            default => self::lf(self::nl2br($ent($semi($value)))),
        };
    }

    private function upload(string $value, string $renderimg, $riw, $rih, bool $orig): string
    {
        $cfg = $this->app->config;
        $public = strpos($value, '/r/P/') > 0;
        $file = basename($value);
        $ext = strtolower(pathinfo($value, PATHINFO_EXTENSION));
        $hash = sha1($cfg->get('mymail') . $cfg->get('host') . $cfg->get('username') . $cfg->get('password') . $cfg->get('db')
            . ($_COOKIE['u'] ?? '') . ($_COOKIE['p'] ?? '') . $file . date('Ymd')) . '_URL_NON_TRANSFERABLE_AND_TIME_LIMITED';
        $pmt = $public ? @filemtime($this->app->path('r/P/' . $file)) : '';
        $images = ['jpg', 'jpeg', 'jpe', 'jfif', 'pjpeg', 'pjp', 'gif', 'png', 'svg', 'webp', 'avif', 'bmp'];
        if ($riw !== '-' && in_array($ext, $images, true)) {
            $max = strpos($renderimg, 'x') > 0 ? 'max-' : '';
            $sharp = (int)$cfg->get('sharptillnfoldmanualzoom') ?: 3;
            $style = $grid = '';
            if ($riw > 0 && $rih < 1) { $style = 'style="' . $max . 'width:' . $riw . 'px"'; $grid = 'w=' . ($riw * $sharp); }
            if ($riw < 1 && $rih > 0) { $style = 'style="' . $max . 'height:' . $rih . 'px"'; $grid = 'h=' . ($rih * $sharp); }
            if ($riw > 0 && $rih > 0) { $style = 'style="' . $max . 'width:' . $riw . 'px;' . $max . 'height:' . $rih . 'px"'; $grid = 'w=' . ($riw * $sharp) . '&h=' . ($rih * $sharp); }
            if ($public) {
                return $orig ? '<img class="formdataimg" src="r/P/' . $file . '?t=' . $pmt . '" ' . $style . ' />'
                             : '<img class="formdataimg" src="thumb.php?' . $grid . '&f=r/P/' . $file . '&t=' . $pmt . '" ' . $style . ' />';
            }
            return $orig ? '<img class="formdataimg" src="df.php?f=' . $hash . '" ' . $style . ' />'
                         : '<img class="formdataimg" src="df.php?' . $grid . '&f=' . $hash . '" ' . $style . ' />';
        }
        return $public ? '<a target="_blank" href="r/P/' . $file . '?t=' . $pmt . '">' . $ext . '</a>'
                       : '<a target="_blank" href="df.php?f=' . $hash . '">' . $ext . '</a>';
    }

    /** Split a headcsv/datacsv column; every cell starts with a middle dot. */
    public static function cells(?string $csv): array
    {
        $cells = explode(';', (string)$csv);
        return array_map(static fn($c) => mb_substr($c, 1, null, 'UTF-8'), $cells);
    }

    /** Field => value of a formdata row. */
    public static function record(array $row): array
    {
        $h = self::cells($row['headcsv'] ?? '');
        $d = self::cells($row['datacsv'] ?? '');
        $out = [];
        foreach ($h as $i => $k) if ($k !== '') $out[$k] = str_replace(',.', ';', $d[$i] ?? '');
        return $out;
    }

    /** "today", "today+7", "today-30" in a condition stand for that day, written year-month-day. */
    private static function dayWord(string $value): string
    {
        if (!preg_match('/^today(?:\s*([+-])\s*([0-9]{1,4}))?$/i', trim($value), $m)) return $value;
        $days = isset($m[2]) ? (int)$m[2] * ($m[1] === '-' ? -1 : 1) : 0;
        return date('Y-m-d', strtotime(($days >= 0 ? '+' : '') . $days . ' days'));
    }

    private static function ngSelect(array $rows, array $filters, array $sort, $limit): array
    {
        $rows = array_values(array_filter($rows, static function ($r) use ($filters) {
            $rec = self::record($r);
            foreach ($filters as [$f, $op, $v]) {
                $val = $rec[$f] ?? null;
                if ($val === null) return false;
                if ($op === '=' && trim($val) !== trim($v)) return false;
                if ($op === '!=' && trim($val) === trim($v)) return false;
                if ($op === '~=' && mb_stripos($val, $v, 0, 'UTF-8') === false) return false;
                if ($op === '>=' || $op === '<=' || $op === '>' || $op === '<') {
                    // numbers as numbers, everything else as written: a date written year-month-day is in order that way
                    $x = trim($val); $y = trim($v);
                    if ($x === '') return false;
                    $c = (is_numeric($x) && is_numeric($y)) ? ($x <=> $y) : strcmp($x, $y);
                    if (($op === '>=' && $c < 0) || ($op === '<=' && $c > 0) || ($op === '>' && $c <= 0) || ($op === '<' && $c >= 0)) return false;
                }
            }
            return true;
        }));
        if ($sort) {
            $coll = class_exists('Collator') ? new \Collator('de_CH') : null;
            usort($rows, static function ($a, $b) use ($sort, $coll) {
                $ra = self::record($a); $rb = self::record($b);
                foreach ($sort as [$f, $desc]) {
                    $x = $ra[$f] ?? ''; $y = $rb[$f] ?? '';
                    $c = (is_numeric($x) && is_numeric($y)) ? ($x <=> $y) : ($coll ? $coll->compare($x, $y) : strnatcasecmp($x, $y));
                    if ($c !== 0) return $desc ? -$c : $c;
                }
                return (int)$a['id'] <=> (int)$b['id'];
            });
        }
        if ($limit) $rows = array_slice($rows, $limit[0], $limit[1]);
        return $rows;
    }

    private static function placeholders(string $s, array $row): string
    {
        $lastmut = ((int)$row['lastmut'] < 1) ? '&mdash;' : date('Y-m-d H:i:s', (int)$row['lastmut']);
        $s = str_replace('$id', (string)$row['id'], $s);
        $s = str_replace('$st', (string)$row['status'], $s);
        $s = str_replace('$se', (string)$row['time'], $s);
        $s = str_replace('$la', $lastmut, $s);
        $s = str_replace('$ip', explode(' ', (string)$row['ip'])[0], $s);
        $s = str_replace('$hu', (string)$row['humantime'], $s);
        $s = str_replace('$au', (string)$row['authuser'], $s);
        $s = str_replace('$ah', md5(strtolower((string)$row['authuser'])), $s);
        if (Legacy::usesDomainOwnership()) $s = str_replace('$rh', Legacy::domainHash((string)($row['authuser'] ?? '')), $s);
        return $s;
    }

    /** notes=? : the raw notes parameter of the query string, %uXXXX kept as stored references. */
    private static function notesFromQuery(): string
    {
        $q = str_replace('?', '&', (string)($_SERVER['QUERY_STRING'] ?? ''));
        $n = explode('&notes=', $q);
        $n = explode('&', $n[1] ?? '')[0];
        $n = preg_replace_callback('/%u(.{4})/', static fn($mm) => '&#' . hexdec($mm[1]) . ',.', $n);
        return Text::fromCp1252(rawurldecode($n));
    }

    private function esc(string $s): string
    {
        return substr($this->app->db()->quote($s), 1, -1);
    }

    public static function nl2br(string $s): string
    {
        $r = trim(self::$nl2br) === '' ? ' | ' : Text::decode(self::$nl2br);
        return str_replace('<br />', $r, nl2br($s));
    }

    private static function lf(string $s): string
    {
        return (self::$linkify[1] ?? '') === '!' ? self::linkify($s) : $s;
    }

    /** Turn bare URLs into links (outside of tags), shortened to 40 characters. */
    public static function linkify(string $input): string
    {
        $re = '!(<\w++(?:\s++|[^"\'<>]++|"[^"]*+"|\'[^\']*+\')*+>)|(\bhttps?://[^\s"\'<>]++)|(\bwww\d*+\.\w++[^\s"\'<>]++)!xi';
        $mode0 = self::$linkify[0] ?? '';
        return preg_replace_callback($re, static function ($mm) use ($mode0) {
            if (!empty($mm[1])) return $mm[1];
            $text = ($mm[2] ?? '') . ($mm[3] ?? '');
            $url = !empty($mm[2]) ? $mm[2] : 'http://' . $mm[3];
            $url = trim($url, " \t\n\r\0\x0B()[]{}.?;:,");
            $short = strlen($text) > 40 ? substr($text, 0, 35) . '&hellip;' : $text;
            $end = '';
            if ($short !== $text) {
                $l = strlen($text);
                if (in_array($text[$l - 3] ?? '', [')', ']', '}'], true)) $end = substr($text, -3);
                elseif (in_array($text[$l - 2] ?? '', [')', ']', '}'], true)) $end = substr($text, -2);
                elseif (in_array($text[$l - 1] ?? '', [')', ']', '}'], true)) $end = substr($text, -1);
            }
            $a = ['.</a>', '?</a>', ':</a>', ',</a>', ')</a>', ']</a>', '}</a>', '&amp;gt;</a>', "&amp;gt;'>"];
            $b = ['</a>.', '</a>?', '</a>:', '</a>,', '</a>)', '</a>]', '</a>}', '</a>&gt;', "'>"];
            $html = "<a target='_blank' href='$url'>" . $short . "</a>$end";
            $html = str_replace($a, $b, str_replace($a, $b, str_replace($a, $b, $html)));
            return $mode0 === '4' ? '[h:]' . $html . '[:h]' : $html;
        }, $input);
    }
}
