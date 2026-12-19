<?php
namespace U5\Admin;

use U5\App;
use U5\Text;

/**
 * The members of the intranet: the people who may read the pages whose names
 * begin with an exclamation mark.
 *
 * A member is an e-mail address in the one list of the site (table
 * "intranetmembers"); the password belongs to the address and is sent by the
 * site on request. The list is kept by hand, or - where the site has the form
 * "getaloginstep1" - it follows the records of that form, and then it is those
 * records that are edited.
 *
 * Saving is the classic transaction (u5admin/intranetmembers2.php): it keeps
 * the journal, and it renews the access rules of every intranet page and of
 * the files these pages use. NG prepares the list for it; what the browser
 * sends is exactly what this class made.
 */
final class Members
{
    private const NOBODY = '&#0;@&#0;';
    private const ENROLMENT = 'getaloginstep1';

    /** The stored addresses, as stored (the keys the site compares a sign-in with). */
    public static function keys(): array
    {
        $row = App::get()->db()->one('SELECT members FROM intranetmembers LIMIT 1');
        $out = [];
        foreach (explode(',', (string)($row['members'] ?? '')) as $m) {
            $m = trim($m);
            if ($m !== '' && $m !== self::NOBODY && !in_array($m, $out, true)) $out[] = $m;
        }
        return $out;
    }

    /** An address as people write it. */
    private static function shown(string $key): string
    {
        return html_entity_decode(Text::fromLegacySafe($key), ENT_QUOTES | ENT_HTML5, 'UTF-8');
    }

    private static function lower(string $address): string
    {
        return mb_strtolower(trim($address), 'UTF-8');
    }

    /** An address in the letters the classic transaction reads: ASCII, everything else as a numeric reference. */
    private static function posted(string $address): string
    {
        return preg_replace_callback('/[^\x00-\x7F]/u', static fn($m) => '&#' . mb_ord($m[0], 'UTF-8') . ';', $address);
    }

    public static function valid(string $address): bool
    {
        return (bool)preg_match('/^[^\s@<>()\[\]{}",;:\\\\\/|=%]+@[^\s@<>()\[\]{}"\',;:\\\\\/|=%]+\.[^\s@<>()\[\]{}"\',;:\\\\\/|=%.]{2,}$/u', $address)
            && !str_contains($address, '..') && $address[0] !== "'" && !str_contains($address, "'@") && mb_strlen($address, 'UTF-8') <= 254;
    }

    /** How many records of the enrolment form feed the list (0: the list is kept by hand). */
    public static function enrolled(): int
    {
        return (int)App::get()->db()->value('SELECT COUNT(*) FROM formdata WHERE formname=? AND status<5', [self::ENROLMENT]);
    }

    public static function overview(): array
    {
        $app = App::get(); $db = $app->db();
        $accounts = [];
        foreach ($db->all("SELECT email FROM accounts WHERE TRIM(email)!=''") as $a) $accounts[self::lower(self::shown((string)$a['email']))] = true;
        $members = [];
        foreach (self::keys() as $key) {
            $shown = self::shown($key);
            $members[] = ['address' => $shown, 'backend' => isset($accounts[self::lower($shown)])];
        }
        usort($members, static fn($a, $b) => strcmp($a['address'], $b['address']));
        $pages = [];
        foreach ($db->all("SELECT name FROM resources WHERE deleted!=1 AND typ='p' AND name LIKE '!%' ORDER BY name") as $r) $pages[] = (string)$r['name'];
        $order = [];
        $like = '%[in:]%';
        foreach ($db->all("SELECT name FROM resources WHERE deleted!=1 AND typ IN ('p','c') AND (content_1 LIKE ? OR content_2 LIKE ? OR content_3 LIKE ? OR content_4 LIKE ? OR content_5 LIKE ?) ORDER BY name LIMIT 5", [$like, $like, $like, $like, $like]) as $r) $order[] = (string)$r['name'];
        $history = [];
        $before = null;
        foreach (array_reverse($db->all('SELECT id, members, date, operator FROM intranetmembers_log ORDER BY id DESC LIMIT 13')) as $row) {
            $list = array_values(array_filter(array_map('trim', explode(',', (string)$row['members'])), static fn($m) => $m !== '' && $m !== self::NOBODY));
            $entry = ['id' => (int)$row['id'], 'date' => (string)$row['date'], 'by' => self::shown((string)$row['operator']), 'n' => count($list)];
            if ($before !== null) { $entry['added'] = count(array_diff($list, $before)); $entry['removed'] = count(array_diff($before, $list)); }
            $before = $list; $history[] = $entry;
        }
        $history = array_slice(array_reverse($history), 0, 12);
        $c = $app->config;
        return ['ok' => true, 'members' => $members, 'pages' => $pages, 'orderPages' => $order,
            'enrolled' => self::enrolled(), 'enrolment' => self::ENROLMENT,
            'ordering' => $c->get('orderingintranetpasswordsisforbidden') !== 'yes',
            'wait' => (int)$c->get('waitsecondsbetweenintranetpworders'),
            'sso' => (string)($GLOBALS['u5samlsalt'] ?? '') !== '',
            'history' => $history];
    }

    /** The list as it was after one of the journalled changes. */
    public static function version(int $id): array
    {
        $row = App::get()->db()->one('SELECT members FROM intranetmembers_log WHERE id=?', [$id]);
        if (!$row) throw new \InvalidArgumentException('No such entry in the journal.');
        $out = [];
        foreach (explode(',', (string)$row['members']) as $m) { $m = trim($m); if ($m !== '' && $m !== self::NOBODY) $out[] = self::shown($m); }
        sort($out);
        return $out;
    }

    /**
     * The list after a change, ready for the classic transaction.
     * $in: add (addresses), remove (addresses), or list (the whole list, as from the journal).
     */
    public static function prepare(array $in): array
    {
        if (self::enrolled() > 0) throw new \InvalidArgumentException('The list follows the records of the form "' . self::ENROLMENT . '"; a member is added or removed there.');
        $now = [];
        foreach (self::keys() as $key) { $shown = self::shown($key); $now[self::lower($shown)] = $shown; }
        $count = count($now);
        $clean = static function ($list): array {
            $out = [];
            foreach (is_array($list) ? $list : [] as $a) {
                $a = self::lower((string)$a);
                if ($a === '') continue;
                if (!self::valid($a)) throw new \InvalidArgumentException('Not an e-mail address: ' . mb_substr($a, 0, 80, 'UTF-8'));
                $out[$a] = $a;
            }
            return $out;
        };
        if (isset($in['list'])) $next = $clean($in['list']);
        else {
            $next = $now;
            foreach ($clean($in['add'] ?? []) as $k => $a) if (!isset($next[$k])) $next[$k] = $a;
            foreach ($clean($in['remove'] ?? []) as $k => $a) unset($next[$k]);
        }
        if (count($next) > 20000) throw new \InvalidArgumentException('More than 20 000 members cannot be saved at once.');
        $added = count(array_diff_key($next, $now)); $removed = count(array_diff_key($now, $next));
        if (!$added && !$removed) throw new \InvalidArgumentException('Nothing changes: the list is this one already.');
        // The journal holds the list after each change. A list that was never journalled (it is older than the journal, or was
        // written by the enrolment) is entered as found, so that the change about to be made can be taken back.
        $db = App::get()->db();
        $stored = (string)($db->one('SELECT members FROM intranetmembers LIMIT 1')['members'] ?? '');
        $last = $db->one('SELECT members FROM intranetmembers_log ORDER BY id DESC LIMIT 1');
        if ($count && (!$last || (string)$last['members'] !== $stored))
            $db->exec('INSERT INTO intranetmembers_log (members, operator, date) VALUES (?,?,?)', [$stored, '', date('Y-m-d')]);
        $lines = [];
        foreach ($next as $a) $lines[] = self::posted($a);
        $token = sha1(($GLOBALS['username'] ?? '') . ($GLOBALS['password'] ?? '') . ($_SERVER['PHP_AUTH_USER'] ?? '') . ($_SERVER['PHP_AUTH_PW'] ?? '') . date('Ymd'));
        $expect = array_keys($next); sort($expect);
        return ['ok' => true, 'url' => '../u5admin/intranetmembers2.php',
            'body' => 'members=' . rawurlencode(implode("\r\n", $lines)) . '&u5scrtytknfrfrms=' . $token,
            'expect' => $expect, 'added' => $added, 'removed' => $removed, 'before' => $count];
    }

    /**
     * The sign-in of one member, sent to the member now: the address and the
     * password the intranet pages compare with. The site's own form for
     * ordering it ([in:]) answers one order per waiting time; an administrator
     * who has just added somebody need not wait.
     */
    public static function sendLogin(string $address): array
    {
        $app = App::get(); $db = $app->db();
        $wanted = self::lower($address); $key = null;
        foreach (self::keys() as $k) if (self::lower(self::shown($k)) === $wanted) { $key = $k; break; }
        if ($key === null) throw new \InvalidArgumentException('This address is not a member.');
        $shown = self::shown($key);
        foreach ($db->all("SELECT email FROM accounts WHERE TRIM(email)!=''") as $a)
            if (self::lower(self::shown((string)$a['email'])) === $wanted) throw new \InvalidArgumentException('This member is a backend user and signs in to the intranet with the backend password; it is renewed on the sign-in page of the backend.');
        if ((string)($GLOBALS['u5samlsalt'] ?? '') !== '') throw new \InvalidArgumentException('This site signs its members in through the identity provider; there is no password to send.');
        $password = null;
        $row = $db->one("SELECT logins FROM resources WHERE deleted!=1 AND name LIKE '!%' AND typ IN ('p','c','s') AND logins LIKE ? LIMIT 1", ['%?' . addcslashes($key, '%_\\') . ':%']);
        if ($row && preg_match('/\?' . preg_quote($key, '/') . ':([^;]+);/', (string)$row['logins'], $m)) $password = $m[1];
        if ($password === null) {
            $any = (int)$db->value("SELECT COUNT(*) FROM resources WHERE deleted!=1 AND name LIKE '!%' AND typ IN ('p','c','s')");
            throw new \InvalidArgumentException($any ? 'The access rules of the intranet pages do not know this member yet; they are renewed after a change of the list. Try again in a moment.'
                : 'There is no intranet page yet (a page whose name begins with !), so there is nothing to sign in to.');
        }
        $site = rtrim($app->baseUrl(), '/') . '/';
        $subject = 'Intranet Login ' . $site;
        $body = $subject . "\n\nUsername:\n" . $shown . "\n\nPassword:\n" . $password . "\n\n";
        $why = Post::send($key, $subject, $body, true);
        if ($why !== null) throw new \RuntimeException('The message could not be sent: ' . $why);
        $app->trxlog('intranet login sent to a member');
        return ['ok' => true, 'address' => $shown];
    }
}
