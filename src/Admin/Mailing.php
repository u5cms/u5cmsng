<?php
namespace U5\Admin;

use U5\App;
use U5\Render\Dat;
use U5\Text;

/**
 * A message to the people who sent a form: one e-mail per record, with the
 * answers of the record in it.
 *
 * The jobs are those of the classic mailing (table "mailing"), written with
 * the same placeholders ([field*], [field*|value|text], [?ID]) and rendered by
 * the same functions; the test and the dispatch are carried out by the classic
 * routine (u5admin/mailsend.php), so one job can be worked on from both
 * backends, and the pacing of a large dispatch ($serialmailmethod) is the
 * site's. What NG adds is the choice of records (status and the search of
 * Form data), a look at the addresses before anything is sent, and the
 * preview beside the text.
 */
final class Mailing
{
    private const URL_LIMIT = 6000;

    /** The records a message goes to, oldest first: status 1 to 4 unless one status is named; never deleted or imported ones by accident. */
    private static function selection(array $in): array
    {
        $form = (string)($in['form'] ?? '');
        if (!Text::isValidName($form)) throw new \InvalidArgumentException('No form selected.');
        $status = ($in['status'] ?? '') !== '' ? [(int)$in['status']] : [1, 2, 3, 4];
        $where = "formname='" . mysql_real_escape_string(Text::toCp1252($form)) . "' AND status IN (" . implode(',', $status) . ')';
        $rows = App::get()->db()->all('SELECT * FROM formdata WHERE formname=? AND status IN (' . implode(',', $status) . ') ORDER BY id', [$form]);
        $find = trim(htmlspecialchars_decode((string)($in['find'] ?? ''), ENT_COMPAT));
        if ($find !== '') {
            $words = preg_split('/\s+/u', mb_strtolower($find, 'UTF-8'), -1, PREG_SPLIT_NO_EMPTY);
            $rows = array_values(array_filter($rows, static function ($r) use ($words) {
                $hay = mb_strtolower($r['id'] . "\n" . Text::decode((string)$r['authuser']) . "\n" . str_replace(',.', ';', Text::decode((string)$r['notes'])) . "\n"
                    . implode("\n", array_map([Text::class, 'decode'], Dat::record($r))), 'UTF-8');
                foreach ($words as $w) if (mb_strpos($hay, $w, 0, 'UTF-8') === false) return false;
                return true;
            }));
            $where .= ' AND id IN (' . ($rows ? implode(',', array_map(static fn($r) => (int)$r['id'], $rows)) : '0') . ')';
        }
        return ['rows' => $rows, 'sql' => 'SELECT * FROM formdata WHERE ' . $where . ' ORDER BY id'];
    }

    /** The fields of a record as the placeholders name them: a mandatory field ends in a star. */
    private static function variables(array $rows): array
    {
        $names = [];
        foreach ($rows as $r) foreach (explode(';', (string)$r['headcsv']) as $h) {
            $h = Text::decode(preg_replace('/^\x{B7}/u', '', $h));
            if ($h !== '' && !in_array($h, ['in2my', 'em2cu', 'em2me'], true)) $names[preg_replace('/_mandatory$/', '*', $h)] = true;
        }
        return array_keys($names);
    }

    private static function classicRenderer(): void
    {
        if (!function_exists('subone')) {
            if (function_exists('render')) throw new \RuntimeException('The renderer of messages cannot be loaded here.');
            require_once App::get()->path('u5admin/mailrenderfunctions.inc.php');
        }
        require_once App::get()->path('mail/addresses.php');
    }

    private static function valid(string $address): bool
    {
        try { \u5mail_address_decoded($address); return true; } catch (\Throwable $e) { return false; }
    }

    /** One record's message, made by the functions that make it when it is sent. */
    private static function render(array $job, array $row): array
    {
        self::classicRenderer();
        $cp = static fn($v) => Text::toCp1252((string)$v);
        $GLOBALS['row_a'] = array_map($cp, $row);
        $GLOBALS['notespart'] = explode('|||', $GLOBALS['row_a']['notes']);
        $GLOBALS['row_a']['notes'] = $GLOBALS['notespart'][0];
        $GLOBALS['headcsv'] = array_map(static fn($v) => (string)substr($v, 1), explode(';', $GLOBALS['row_a']['headcsv']));
        $GLOBALS['datacsv'] = array_map(static fn($v) => (string)substr($v, 1), explode(';', $GLOBALS['row_a']['datacsv']));
        $from = $cp($job['from'] ?? '');
        $address = $from; $name = '';
        if (strpos('x' . $from, '<') > 0) { [$name, $rest] = explode('<', $from, 2); $address = explode('>', $rest)[0]; }
        $trim = static fn($s) => trim((string)$s, ".,;:!? \t\n\r\0\x0B");
        // As the dispatch does it: addresses are picked out of the rendered text, name, subject and text become UTF-8.
        $utf = static fn($v) => (string)\u5toutf8($v);
        $adr = static fn($v) => Text::fromCp1252($trim(\xm(\render($v))));
        $out = [
            'name' => $trim($utf(\render($name))),
            'from' => $adr($address),
            'to' => $adr($cp($job['to'] ?? '')),
            'cc' => $adr($cp($job['cc'] ?? '')),
            'bcc' => $adr($cp($job['bcc'] ?? '')),
            'subject' => $trim($utf(\render($cp($job['subject'] ?? '')))),
        ];
        $GLOBALS['u5MailAnswersStayText'] = true;      // as the dispatch does: an answer stays text in the HTML of the message
        $out['body'] = $utf(\render($cp($job['message'] ?? '')));
        $GLOBALS['u5MailAnswersStayText'] = false;
        $problems = [];
        if (!self::valid($out['from'])) $problems[] = 'from';
        if (!self::valid($out['to'])) $problems[] = 'to';
        if (strlen($out['subject']) < 5) $problems[] = 'subject';
        if (strlen($out['body']) < 30) $problems[] = 'message';
        $out['id'] = (int)$row['id'];
        $out['problems'] = $problems;
        return $out;
    }

    private static function job(array $r): array
    {
        $t = static fn($v) => Text::fromLegacySafe((string)$v);
        return ['id' => (int)$r['id'], 'subject' => $t($r['mailsubject']), 'from' => $t($r['mailfrom']), 'to' => $t($r['mailto']), 'cc' => $t($r['mailcc']),
            'bcc' => $t($r['mailbcc']), 'message' => str_replace("\r\n", "\n", $t($r['mailtext'])), 'saved' => (int)$r['mailsaved'], 'savedBy' => explode(' ', (string)$r['mailsavedop'])[0],
            'tested' => (int)$r['mailtested'] === 1, 'sent' => (int)$r['mailsent'], 'sentBy' => explode(' ', (string)$r['mailsentop'])[0],
            'sentTo' => array_values(array_filter(explode(',', $t($r['mailsentto'])), 'strlen'))];
    }

    /** What the view needs: how many records, their fields and addresses, and the jobs. */
    public static function overview(array $in): array
    {
        $sel = self::selection($in);
        $vars = self::variables($sel['rows']);
        $mail = null;
        foreach (['youremail*', 'youremail', 'email*', 'email'] as $candidate) if (in_array($candidate, $vars, true)) { $mail = $candidate; break; }
        if ($mail === null) foreach ($vars as $v) if (stripos($v, 'mail') !== false) { $mail = $v; break; }
        $seen = []; $repeated = []; $empty = 0;
        if ($mail !== null) {
            $key = preg_replace('/\*$/', '_mandatory', $mail);
            foreach ($sel['rows'] as $r) {
                $a = mb_strtolower(trim(Text::decode((string)(Dat::record($r)[$key] ?? ''))), 'UTF-8');
                if ($a === '') { $empty++; continue; }
                if (isset($seen[$a])) $repeated[$a] = ($repeated[$a] ?? 1) + 1;
                $seen[$a] = true;
            }
        }
        $db = App::get()->db();
        $jobs = array_map([self::class, 'job'], $db->all('SELECT * FROM mailing WHERE maildeleted=0 ORDER BY id DESC LIMIT 200'));
        $queue = [];
        foreach ($db->all('SELECT mailingid, nextmail, numa, done FROM mailingcron') as $q) $queue[(int)$q['mailingid']] = ['sent' => (int)$q['nextmail'], 'of' => (int)$q['numa'], 'done' => (int)$q['done'] === 1];
        foreach ($jobs as &$j) { if (isset($queue[$j['id']])) $j['queue'] = $queue[$j['id']]; unset($j['message']); }
        return ['ok' => true, 'total' => count($sel['rows']), 'variables' => array_merge($vars, ['?ID', '?sent', '?status', '?notes', '?authuser']), 'mailField' => $mail,
            'addresses' => count($seen), 'repeated' => $repeated, 'withoutAddress' => $empty, 'jobs' => $jobs,
            'paced' => max(0, (int)($GLOBALS['serialmailmethod'] ?? 0)), 'atOnce' => (int)($GLOBALS['serialmailsmaxatoncealert'] ?? 0) ?: 99];
    }

    public static function read(array $in): array
    {
        $row = App::get()->db()->one('SELECT * FROM mailing WHERE id=? AND maildeleted=0', [(int)($in['id'] ?? 0)]);
        if (!$row) throw new \InvalidArgumentException('No such message.');
        return ['ok' => true, 'job' => self::job($row)];
    }

    /** Save a message; a new one when no id comes. A message that was sent is a record of what went out and cannot be changed. */
    public static function save(array $in): array
    {
        $db = App::get()->db();
        $id = (int)($in['id'] ?? 0);
        $subject = trim((string)($in['subject'] ?? ''));
        if ($subject === '') throw new \InvalidArgumentException('A message needs a subject.');
        $who = mysql_real_escape_string(($_SERVER['PHP_AUTH_USER'] ?? '') . ' ' . ($_SERVER['REMOTE_ADDR'] ?? ''));
        if ($id < 1) {
            if (!mysql_query("INSERT INTO mailing (mailsubject,mailsavedop,mailfrom,mailto,mailcc,mailbcc,mailtext,mailsaved,mailsent,mailsentop,maildeleted,mailsentto,mailsentts,mailtested) VALUES ('','$who','','','','','',0,0,'',0,'','',0)")) throw new \RuntimeException('The message could not be created.');
            $id = (int)mysql_insert_id();
            \trxlog('new mj ' . $id);
        }
        $row = $db->one('SELECT * FROM mailing WHERE id=?', [$id]);
        if (!$row || (int)$row['maildeleted'] === 1) throw new \InvalidArgumentException('No such message.');
        if ((int)$row['mailsent'] > 0) throw new \InvalidArgumentException('This message was sent on ' . date('Y-m-d H:i', (int)$row['mailsent']) . ' and cannot be changed. Copy it to a new one.');
        if (isset($in['saved']) && (int)$in['saved'] < (int)$row['mailsaved']) throw new \InvalidArgumentException('Somebody else saved this message at ' . date('H:i', (int)$row['mailsaved']) . '. Reload it before you save.');
        $f = static fn($k) => mysql_real_escape_string(Text::toCp1252(str_replace("\n", "\r\n", str_replace("\r\n", "\n", (string)($in[$k] ?? '')))));
        $now = time();
        if (!mysql_query("UPDATE mailing SET mailfrom='" . $f('from') . "', mailto='" . $f('to') . "', mailcc='" . $f('cc') . "', mailbcc='" . $f('bcc') . "', mailsubject='"
            . mysql_real_escape_string(Text::toCp1252($subject)) . "', mailtext='" . $f('message') . "', mailsaved='$now', mailsavedop='$who', maildeleted=0, mailtested=0 WHERE mailsent=0 AND id=$id")) throw new \RuntimeException('The message could not be saved.');
        \trxlog('save mj ' . $id);
        return self::read(['id' => $id]);
    }

    public static function delete(array $in): array
    {
        $id = (int)($in['id'] ?? 0);
        if ($id < 1 || !mysql_query('UPDATE mailing SET maildeleted=1 WHERE id=' . $id)) throw new \InvalidArgumentException('No such message.');
        \trxlog('delete mj ' . $id);
        return ['ok' => true];
    }

    /** The message of the n-th record as it would go out, from the text in the editor, saved or not. */
    public static function preview(array $in): array
    {
        $sel = self::selection($in);
        $total = count($sel['rows']);
        if ($total === 0) return ['ok' => true, 'total' => 0];
        $n = min($total, max(1, (int)($in['n'] ?? 1)));
        return ['ok' => true, 'total' => $total, 'n' => $n, 'mail' => self::render((array)($in['job'] ?? []), $sel['rows'][$n - 1])];
    }

    /**
     * The address of the classic routine that tests or sends a saved message to the chosen records,
     * signed as that routine expects. Sending needs a message that was tested since it was last saved.
     */
    public static function run(array $in): array
    {
        $row = App::get()->db()->one('SELECT * FROM mailing WHERE id=? AND maildeleted=0', [(int)($in['id'] ?? 0)]);
        if (!$row) throw new \InvalidArgumentException('No such message.');
        if ((int)$row['mailsent'] > 0) throw new \InvalidArgumentException('This message was sent already.');
        $hot = !empty($in['send']);
        if ($hot && (int)$row['mailtested'] !== 1) throw new \InvalidArgumentException('Test the message first.');
        $sel = self::selection($in);
        if (!$sel['rows']) throw new \InvalidArgumentException('No record is chosen.');
        if ($hot && isset($in['expect']) && (int)$in['expect'] !== count($sel['rows'])) throw new \InvalidArgumentException('The choice of records has changed since the test: ' . count($sel['rows']) . ' now. Test again.');
        $t = base64_encode($sel['sql']);
        if (strlen($t) > self::URL_LIMIT) throw new \InvalidArgumentException('Too many records are chosen by the search. Choose them by their status, or set a status for the records found and send to that status.');
        $h = sha1(($GLOBALS['username'] ?? '') . ($GLOBALS['password'] ?? '') . ($_SERVER['PHP_AUTH_USER'] ?? '') . ($_SERVER['PHP_AUTH_PW'] ?? '') . $t);
        return ['ok' => true, 'total' => count($sel['rows']), 'url' => '../u5admin/mailsend.php?id=' . (int)$row['id'] . '&t=' . rawurlencode($t) . '&h=' . $h . ($hot ? '&hot=hot' : '')];
    }
}
