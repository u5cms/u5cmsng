<?php
namespace U5\Admin;

use U5\App;
use U5\Render\Dat;
use U5\Syntax\Source;
use U5\Text;

/**
 * JSON API of the NG backend (u5/api.php).
 *
 * Reading uses the NG database layer (UTF-8). Every write goes through the
 * same primitives as the classic editors - activity lock, write markers,
 * digest-guarded update (u5SaveResource), access provisioning, text version,
 * transaction log, export - so the classic backend, the indexer and Rename
 * observe exactly the state they expect. Text crosses into the classic
 * functions as Windows-1252 (characters outside it as &#NNN;).
 */
final class Api
{
    private const TYPES = ['p', 'i', 'f', 'a', 'd', 'v', 'y', 'e', 'c', 's'];
    private const RESERVED = ['meta', 'search', 'languages', 'content', 'right', 'navigation_helper'];

    public static function json($data, int $status = 200): void
    {
        if (!headers_sent()) {
            http_response_code($status);
            header('Content-Type: application/json; charset=UTF-8');
            header('Cache-Control: no-store');
        }
        echo json_encode($data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_INVALID_UTF8_SUBSTITUTE | JSON_PARTIAL_OUTPUT_ON_ERROR);
        exit;
    }

    public static function fail(string $message, int $status = 400, array $extra = []): void
    {
        self::json(['ok' => false, 'error' => $message] + $extra, $status);
    }

    /** Before the classic environment loads: session and request forgery checks. */
    public static function guard(): void
    {
        $auth = App::get()->auth();
        if (!$auth->account()) self::fail('Not signed in.', 401);
        if (($_SERVER['REQUEST_METHOD'] ?? 'GET') !== 'GET') {
            if (!$auth->checkCsrf($_SERVER['HTTP_X_U5_TOKEN'] ?? null)) self::fail('Session token missing or expired. Reload the backend.', 403);
        }
    }

    public static function input(): array
    {
        $raw = file_get_contents('php://input');
        $data = json_decode((string)$raw, true);
        return is_array($data) ? $data : [];
    }

    public static function dispatch(string $action): void
    {
        $post = ($_SERVER['REQUEST_METHOD'] ?? 'GET') === 'POST';
        $map = [
            'boot' => [false, 'boot'], 'list' => [false, 'listObjects'], 'object' => [false, 'object'],
            'versions' => [false, 'versions'], 'version' => [false, 'version'], 'forms' => [false, 'forms'],
            'records' => [false, 'records'], 'report' => [false, 'report'], 'log' => [false, 'log'], 'check' => [false, 'check'], 'routes' => [false, 'routes'], 'routecheck' => [true, 'routeCheck'], 'directlink' => [true, 'directLink'], 'convert' => [true, 'convert'], 'notation' => [true, 'notation'],
            'save' => [true, 'save'], 'create' => [true, 'create'], 'delete' => [true, 'delete'],
            'archive' => [true, 'archive'], 'homepage' => [true, 'homepage'], 'carrysource' => [true, 'carrySource'], 'probedone' => [true, 'probeDone'], 'recordserase' => [true, 'recordsErase'], 'renames' => [false, 'renames'], 'site' => [false, 'site'], 'sitesave' => [true, 'siteSave'], 'settings' => [false, 'settings'], 'accounts' => [false, 'accounts'], 'members' => [false, 'members'], 'membersversion' => [false, 'membersVersion'], 'memberssave' => [true, 'membersSave'], 'memberslogin' => [true, 'membersLogin'], 'mailtest' => [true, 'mailTest'], 'backups' => [false, 'backups'], 'backupsclear' => [true, 'backupsClear'], 'accountrun' => [true, 'accountRun'], 'recordsimport' => [true, 'recordsImport'], 'recordsstatus' => [true, 'recordsStatus'],
            'mailing' => [false, 'mailing'], 'mailjob' => [false, 'mailJob'], 'mailsave' => [true, 'mailSave'], 'maildelete' => [true, 'mailDelete'],
            'mailpreview' => [true, 'mailPreview'], 'mailrun' => [true, 'mailRun'], 'record' => [true, 'record'], 'cleanurls' => [true, 'cleanUrls'], 'layout' => [true, 'layout'], 'retranslate' => [true, 'retranslate'],
        ];
        if (!isset($map[$action])) self::fail('Unknown action.', 404);
        if ($map[$action][0] !== $post) self::fail('Wrong request method.', 405);
        try {
            self::{$map[$action][1]}($post ? self::input() : $_GET);
        } catch (\Throwable $e) {
            error_log('u5CMS NG API ' . $action . ': ' . $e->getMessage());
            self::fail(Text::fromCp1252($e->getMessage()), 500);
        }
    }

    // ---------------------------------------------------------------- read

    private static function boot(array $in): void
    {
        $app = App::get();
        $site = $app->site();
        $db = $app->db();
        $inserts = [];
        foreach ($db->all("SELECT cat, human, source1, source2, insstring, isblockelement FROM inserts WHERE COALESCE(cat,'') NOT IN ('', 'X') ORDER BY cat, human") as $r) {
            $inserts[] = ['cat' => Text::decode($r['cat']), 'label' => trim(Text::decode(strip_tags((string)$r['human']))), 'open' => Text::decode($r['source1']),
                'close' => Text::decode($r['source2']), 'sample' => (string)$r['insstring'], 'block' => (int)$r['isblockelement']];
        }
        $ng = Source::on($app);
        if ($ng) {
            // What the syntax helpers insert, in the NG notation: the classic helper converted, split at the place of the text.
            $conv = Source::converter($app);
            foreach ($inserts as $k => $ins) {
                $mark = 'u5ngMARKu5ng';
                $whole = $conv->toNg(html_entity_decode($ins['open'], ENT_QUOTES | ENT_HTML5, 'UTF-8') . $mark . html_entity_decode($ins['close'], ENT_QUOTES | ENT_HTML5, 'UTF-8'));
                $parts = explode($mark, $whole);
                if (count($parts) === 2 && !preg_match('/^:{3,}classic$/m', $whole)) { $inserts[$k]['open'] = $parts[0]; $inserts[$k]['close'] = $parts[1]; }
                else { unset($inserts[$k]); continue; }
                if ($ins['sample'] !== '') {
                    $sample = $conv->toNg(str_replace("\r\n", "\n", html_entity_decode(Text::decode($ins['sample']), ENT_QUOTES | ENT_HTML5, 'UTF-8')));
                    $inserts[$k]['sample'] = preg_match('/^:{3,}classic$/m', $sample) ? '' : $sample;
                }
            }
            $inserts = array_values($inserts);
            // Forms the NG notation has beyond the classic helpers.
            $cat = $inserts[0]['cat'] ?? 'ELEMENTS';
            $inserts[] = ['cat' => $cat, 'label' => 'records', 'open' => '{{dat fields="', 'close' => '" form="" table=""}}', 'sample' => '{{dat fields="name*,town" form="formpage" table="Name,Town"}}', 'block' => 0];
            $inserts[] = ['cat' => $cat, 'label' => 'fields', 'open' => ":::fields\n", 'close' => "\n:::", 'sample' => ":::form\n:::fields\nthanks = thanks\nName*: text\nE-mail*: email as youremail\nMessage: textarea\nsend: submit\n:::\n:::", 'block' => 1];
            $inserts[] = ['cat' => $cat, 'label' => 'open all', 'open' => ':expandall[', 'close' => ']', 'sample' => ':expandall[]', 'block' => 0];
            $inserts[] = ['cat' => $cat, 'label' => 'link', 'open' => '[[', 'close' => ']]', 'sample' => '[[pagename|text]]', 'block' => 0];
            $inserts[] = ['cat' => $cat, 'label' => 'comment', 'open' => ":::comment\n", 'close' => "\n:::", 'sample' => ":::comment\nA note for editors; no visitor gets it.\n:::", 'block' => 1];
        }
        $langs = [];
        foreach ($site->codes() as $slot => $code) {
            $langs[] = ['slot' => $slot, 'code' => $code, 'name' => $site->names()[$slot], 'active' => in_array($slot, $site->activeSlots(), true)];
        }
        $pending = is_file($app->path('r/runonce.php'));
        $version = null;
        try { $version = $db->value("SELECT v FROM u5ng_meta WHERE k='version'"); } catch (\Throwable $e) {}
        self::json(['ok' => true, 'version' => U5NG_VERSION, 'installed' => $version, 'updatePending' => $pending,
            'user' => $app->auth()->backendUser(), 'admin' => $app->auth()->isSuperAdmin(),
            'notation' => $ng ? 'ng' : 'classic', 'languages' => $langs, 'inserts' => $inserts, 'sizes' => $site->sizes(),
            'homepage' => $site->homepage()['name'] ?? null, 'baseUrl' => $app->baseUrl(),
            'may' => ['css' => $app->auth()->may('css'), 'archive' => $app->auth()->may('archive'), 'formdata' => $app->auth()->may('formdata'), 'homepage' => $app->auth()->may('definehomepage'), 'erase' => $app->auth()->may('formdata') && $app->auth()->may('eraseformdata'), 'accounts' => $app->auth()->may('viewbackenduserlist'), 'backup' => $app->auth()->may('backup'), 'members' => $app->auth()->may('manageintranetmembers'), 'log' => $app->auth()->may('viewtrxlist'), 'site' => in_array(true, SiteSettings::may(), true)]]);
    }

    private static function listObjects(array $in): void
    {
        $rows = App::get()->db()->all("SELECT name, typ, deleted, hidden, lastmut, operator, ishomepage, title_1, title_2, title_3, title_4, title_5,
              (TRIM(COALESCE(logins,''))!='') AS protected FROM resources WHERE deleted!=1 ORDER BY name");
        $out = [];
        foreach ($rows as $r) {
            $title = '';
            foreach ([1, 2, 3, 4, 5] as $i) if (trim((string)$r['title_' . $i]) !== '') { $title = Text::decode($r['title_' . $i]); break; }
            $out[] = ['name' => $r['name'], 'typ' => $r['typ'], 'archived' => (int)$r['deleted'] === 2, 'hidden' => (int)$r['hidden'],
                'lastmut' => (int)$r['lastmut'], 'operator' => (string)$r['operator'], 'home' => (int)$r['ishomepage'] === 1,
                'title' => $title, 'protected' => (bool)$r['protected']];
        }
        self::json(['ok' => true, 'objects' => $out]);
    }

    private static function row(string $name): array
    {
        $row = App::get()->db()->one('SELECT * FROM resources WHERE deleted!=1 AND name=?', [$name]);
        if (!$row) self::fail('The object does not exist (any more).', 404);
        return $row;
    }

    private static function object(array $in): void
    {
        $app = App::get();
        $row = self::row((string)($in['name'] ?? ''));
        self::requireRights($row);         // what an account may not save, it does not read here either: code can hold more than styles
        // The editor shows characters; storage keeps &#NNN; for those Windows-1252 lacks (raw=1: as stored).
        $show = empty($in['raw']) ? [Text::class, 'fromLegacySafe'] : static fn($v) => $v;
        $fields = [];
        foreach (['content', 'title', 'desc', 'key'] as $f) foreach ([1, 2, 3, 4, 5] as $i) $fields[$f . '_' . $i] = $show((string)($row[$f . '_' . $i] ?? ''));
        $ng = empty($in['raw']) && empty($in['classic']) && $row['typ'] !== 'c' && Source::on($app);
        if ($ng) foreach ([1, 2, 3, 4, 5] as $i) $fields['content_' . $i] = Source::read($app, (string)$row['name'], $i, (string)($row['content_' . $i] ?? ''));
        $files = [];
        $dir = $app->path('r/' . $row['name']);
        if ($row['typ'] !== 'p' && $row['typ'] !== 'c' && is_dir($dir)) {
            foreach (scandir($dir) ?: [] as $f) {
                if ($f === '' || $f[0] === '.') continue;
                $files[] = ['name' => $f, 'size' => (int)@filesize($dir . '/' . $f), 'mtime' => (int)@filemtime($dir . '/' . $f)];
            }
        }
        self::json(['ok' => true, 'object' => ['name' => $row['name'], 'typ' => $row['typ'], 'archived' => (int)$row['deleted'] === 2,
            'hidden' => (int)$row['hidden'], 'logins' => $show((string)$row['logins']), 'lastmut' => (int)$row['lastmut'],
            'operator' => (string)$row['operator'], 'home' => (int)$row['ishomepage'] === 1, 'fields' => $fields, 'files' => $files, 'notation' => $ng ? 'ng' : 'classic']]);
    }

    private static function versions(array $in): void
    {
        $rows = App::get()->db()->all('SELECT lastmut, operator, typ, deleted, CHAR_LENGTH(COALESCE(content_1,\'\'))+CHAR_LENGTH(COALESCE(content_2,\'\'))+CHAR_LENGTH(COALESCE(content_3,\'\'))+CHAR_LENGTH(COALESCE(content_4,\'\'))+CHAR_LENGTH(COALESCE(content_5,\'\')) AS size
            FROM resources_log WHERE name=? ORDER BY lastmut DESC LIMIT 200', [(string)($in['name'] ?? '')]);
        self::json(['ok' => true, 'versions' => array_map(static fn($r) => ['lastmut' => (int)$r['lastmut'], 'operator' => (string)$r['operator'], 'size' => (int)$r['size']], $rows)]);
    }

    private static function version(array $in): void
    {
        $row = App::get()->db()->one('SELECT * FROM resources_log WHERE name=? AND lastmut=? AND operator=? LIMIT 1',
            [(string)($in['name'] ?? ''), (int)($in['lastmut'] ?? 0), (string)($in['operator'] ?? '')]);
        if (!$row) self::fail('This text version no longer exists.', 404);
        if ($row['typ'] === 'c' && !App::get()->auth()->may('css')) self::fail('Code objects require higher admin rights.', 403);
        $fields = [];
        foreach (['content', 'title', 'desc', 'key'] as $f) foreach ([1, 2, 3, 4, 5] as $i) $fields[$f . '_' . $i] = Text::fromLegacySafe((string)($row[$f . '_' . $i] ?? ''));
        // Text versions are kept in the compiled form; the editor reads them in the notation it edits in.
        if ($row['typ'] !== 'c' && empty($in['classic']) && Source::on(App::get())) {
            foreach ([1, 2, 3, 4, 5] as $i) if ($fields['content_' . $i] !== '') $fields['content_' . $i] = Source::converter(App::get())->toNg(str_replace("\r\n", "\n", $fields['content_' . $i]));
        }
        self::json(['ok' => true, 'fields' => $fields, 'logins' => Text::fromLegacySafe((string)$row['logins']), 'hidden' => (int)$row['hidden']]);
    }

    private static function requireFormdata(): void
    {
        if (!App::get()->auth()->may('formdata')) self::fail('Form data requires higher admin rights.', 403);
    }

    private static function forms(array $in): void
    {
        self::requireFormdata();
        $rows = App::get()->db()->all('SELECT formname, status, COUNT(*) n, MAX(time) latest FROM formdata GROUP BY formname, status ORDER BY formname');
        $forms = [];
        foreach ($rows as $r) {
            $f = &$forms[$r['formname']];
            $f ??= ['name' => $r['formname'], 'total' => 0, 'byStatus' => [], 'latest' => 0];
            $f['total'] += (int)$r['n'];
            $f['byStatus'][(string)$r['status']] = (int)$r['n'];
            $f['latest'] = max($f['latest'], (int)$r['latest']);
            unset($f);
        }
        self::json(['ok' => true, 'forms' => array_values($forms)]);
    }

    private static function records(array $in): void
    {
        self::requireFormdata();
        $db = App::get()->db();
        $form = (string)($in['form'] ?? '');
        $where = 'formname=?';
        $args = [$form];
        if (($in['status'] ?? '') !== '') { $where .= ' AND status=?'; $args[] = (int)$in['status']; }
        // 'find', not 'q': the classic input filter rewrites q for the site search. It also escapes every parameter; undo that.
        $q = trim(htmlspecialchars_decode((string)($in['find'] ?? ''), ENT_COMPAT));
        $csv = ($in['format'] ?? '') === 'csv';
        $summary = !empty($in['summary']);
        $with = trim((string)($in['with'] ?? ''));
        $limit = min(500, max(1, (int)($in['limit'] ?? 100)));
        $offset = max(0, (int)($in['offset'] ?? 0));
        $joined = null;
        if ($q === '' && !$csv && !$summary && $with === '') {
            $total = (int)$db->value("SELECT COUNT(*) FROM formdata WHERE $where", $args);
            $rows = $db->all("SELECT * FROM formdata WHERE $where ORDER BY id DESC LIMIT $limit OFFSET $offset", $args);
        } else {
            // Answers are stored in a form the database cannot search as text: read, decode, then choose.
            $rows = $db->all("SELECT * FROM formdata WHERE $where ORDER BY id DESC", $args);
            if ($with !== '') { $joined = self::joinForm($rows, $with); $rows = $joined['rows']; }
            if ($q !== '') {
                $words = preg_split('/\s+/u', mb_strtolower($q, 'UTF-8'), -1, PREG_SPLIT_NO_EMPTY);
                $rows = array_values(array_filter($rows, static function ($r) use ($words) {
                    $hay = mb_strtolower($r['id'] . "\n" . Text::decode((string)$r['authuser']) . "\n" . str_replace(',.', ';', Text::decode((string)$r['notes'])) . "\n"
                        . implode("\n", array_map([Text::class, 'decode'], Dat::record($r))), 'UTF-8');
                    foreach ($words as $w) if (mb_strpos($hay, $w, 0, 'UTF-8') === false) return false;
                    return true;
                }));
            }
            if ($csv) self::recordsCsv($form, array_reverse($rows), (string)($in['status'] ?? ''));
            if ($summary) self::json(['ok' => true, 'total' => count($rows), 'summary' => self::summary($rows, $form), 'timeline' => self::timeline($rows)]);
            $total = count($rows);
            $rows = array_slice($rows, $offset, $limit);
        }
        $columns = [];
        $out = [];
        foreach ($rows as $r) {
            $rec = Dat::record($r);
            foreach (array_keys($rec) as $k) $columns[$k] = true;
            $out[] = ['id' => (int)$r['id'], 'status' => (int)$r['status'], 'time' => (int)$r['time'], 'humantime' => (string)$r['humantime'],
                'authuser' => (string)$r['authuser'], 'notes' => str_replace(',.', ';', (string)$r['notes']), 'lastmut' => (int)$r['lastmut'],
                'ip' => explode(' ', (string)$r['ip'])[0], 'fields' => array_map([Text::class, 'decode'], $rec)]
                + (!empty($in['raw']) ? ['raw' => bin2hex((string)$r['headcsv'] . "\n" . (string)$r['datacsv'])] : []);
        }
        self::json(['ok' => true, 'total' => $total, 'columns' => self::answersFirst(array_keys($columns)), 'records' => $out]
            + ($joined ? ['with' => $with, 'by' => $joined['by'], 'matched' => $joined['matched']] : []));
    }

    /**
     * The answers of another form beside the records of this one: for a survey
     * over several pages, each page a form of its own. A record gets the latest
     * live record of the other form that has the same value in the field the
     * two forms share (the e-mail address if both ask for it). The added
     * fields are named "form: field"; a record without a partner keeps them empty.
     */
    private static function joinForm(array $rows, string $with): array
    {
        $db = App::get()->db();
        $others = $db->all('SELECT * FROM formdata WHERE formname=? AND status BETWEEN 1 AND 4 ORDER BY id', [$with]);
        if (!$others) self::fail('The form "' . $with . '" has no records.', 404);
        $mine = []; foreach ($rows as $r) $mine += Dat::record($r);
        $theirs = []; foreach ($others as $r) $theirs += Dat::record($r);
        $common = array_values(array_filter(array_keys(array_intersect_key($mine, $theirs)), static fn($f) => !in_array($f, ['in2my', 'em2cu', 'em2me'], true)));
        $by = null;
        foreach (['youremail_mandatory', 'youremail'] as $f) if (in_array($f, $common, true)) { $by = $f; break; }
        $by ??= $common[0] ?? null;
        if ($by === null) self::fail('The two forms have no field in common by which their records could be matched.', 409);
        $key = static fn(array $rec): string => mb_strtolower(trim(Text::decode($rec[$by] ?? '')), 'UTF-8');
        $partner = [];
        foreach ($others as $r) { $rec = Dat::record($r); $k = $key($rec); if ($k !== '') $partner[$k] = $rec; }      // later records replace earlier ones
        $extra = array_values(array_filter(array_keys($theirs), static fn($f) => $f !== $by && !in_array($f, ['in2my', 'em2cu', 'em2me'], true)));
        $matched = 0;
        foreach ($rows as &$r) {
            $rec = Dat::record($r);
            $p = $partner[$key($rec)] ?? null;
            if ($p !== null) $matched++;
            $head = rtrim((string)$r['headcsv'], ';'); $data = rtrim((string)$r['datacsv'], ';');
            foreach ($extra as $f) {
                $head .= ';' . "\u{B7}" . $with . ': ' . $f;
                $data .= ';' . "\u{B7}" . str_replace(';', ',.', (string)($p[$f] ?? ''));
            }
            $r['headcsv'] = $head . ';'; $r['datacsv'] = $data . ';';
        }
        unset($r);
        return ['rows' => $rows, 'by' => $by, 'matched' => $matched];
    }

    /**
     * What the records say, field by field: how many answered; for a field with
     * few different answers how often each was given; for numbers the range,
     * mean, median and standard deviation.
     */
    /**
     * The choices a form offers for its fields, read from the text of the form
     * page: for a list or a group of radio buttons the values in the order in
     * which they are offered, each with the words the visitor read.
     */
    private static function choicesOf(string $form): array
    {
        static $cache = [];
        if (isset($cache[$form])) return $cache[$form];
        $row = App::get()->db()->one('SELECT content_1, content_2, content_3, content_4, content_5 FROM resources WHERE name=? AND deleted!=1 ORDER BY deleted LIMIT 1', [$form]);
        $html = '';
        foreach ($row ?: [] as $text) if (trim((string)$text) !== '') { $html = Text::decode((string)$text); break; }
        $out = [];
        if (preg_match_all('~<select\b[^>]*\bname="([^"]+)"[^>]*>(.*?)</select>~si', $html, $sel, PREG_SET_ORDER)) {
            foreach ($sel as $m) {
                preg_match_all('~<option\b([^>]*)>([^<]*)~i', $m[2], $opt, PREG_SET_ORDER);
                foreach ($opt as $o) {
                    $label = trim($o[2]);
                    $value = preg_match('~\bvalue="([^"]*)"~i', $o[1], $v) ? trim($v[1]) : $label;
                    if ($value !== '') $out[$m[1]][$value] = $label;
                }
            }
        }
        if (preg_match_all('~<input\b(?=[^>]*\btype="radio")(?=[^>]*\bname="([^"]+)")(?=[^>]*\bvalue="([^"]*)")[^>]*>\s*([^<]*)~i', $html, $rad, PREG_SET_ORDER)) {
            foreach ($rad as $m) if (trim($m[2]) !== '') $out[$m[1]][trim($m[2])] = trim($m[3]) !== '' ? trim($m[3]) : trim($m[2]);
        }
        return $cache[$form] = $out;
    }

    /**
     * The question a visitor read above each field of a form, by field name:
     * the label that names the field (for="…"), the label of a group of radio
     * buttons, or the label that encloses the field. Read from the form as
     * visitors get it; a field without such a label is left out.
     */
    private static function questionsOf(string $form): array
    {
        static $cache = [];
        if (isset($cache[$form])) return $cache[$form];
        $row = App::get()->db()->one('SELECT content_1, content_2, content_3, content_4, content_5 FROM resources WHERE name=? AND deleted!=1 ORDER BY deleted LIMIT 1', [$form]);
        $html = '';
        foreach ($row ?: [] as $text) if (trim((string)$text) !== '') { $html = Text::decode((string)$text); break; }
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
        return $cache[$form] = $out;
    }

    /**
     * When the records came in: one count per day, per week (from Monday), per
     * month or per year, whichever keeps the row of columns readable for the
     * span between the first and the last record. Periods without a record are
     * part of the row, with 0. Null without records.
     */
    private static function timeline(array $rows): ?array
    {
        $times = array_values(array_filter(array_map(static fn($r) => (int)($r['time'] ?? 0), $rows), static fn($t) => $t > 0));
        if (!$times) return null;
        sort($times);
        $day = static fn(int $t): \DateTimeImmutable => (new \DateTimeImmutable('@' . $t))->setTimezone(new \DateTimeZone(date_default_timezone_get()))->setTime(0, 0);
        $first = $day($times[0]); $last = $day($times[count($times) - 1]);
        $days = (int)$first->diff($last)->days + 1;
        $unit = $days <= 62 ? 'day' : ($days <= 62 * 7 ? 'week' : ($days <= 62 * 31 ? 'month' : 'year'));
        $start = static fn(\DateTimeImmutable $d): \DateTimeImmutable => match ($unit) {
            'week' => $d->modify('-' . ((int)$d->format('N') - 1) . ' days'),
            'month' => $d->modify('first day of this month'),
            'year' => $d->setDate((int)$d->format('Y'), 1, 1),
            default => $d,
        };
        $counts = [];
        for ($d = $start($first), $end = $start($last); $d <= $end; $d = $d->modify('+1 ' . $unit)) $counts[$d->format('Y-m-d')] = 0;
        foreach ($times as $t) $counts[$start($day($t))->format('Y-m-d')]++;
        $buckets = [];
        foreach ($counts as $from => $n) $buckets[] = ['from' => $from, 'n' => $n];
        return ['unit' => $unit, 'first' => $first->format('Y-m-d'), 'last' => $last->format('Y-m-d'), 'records' => count($times), 'max' => max($counts), 'buckets' => $buckets];
    }

    /**
     * What the records say, field by field: how many answered; for a field with
     * few different answers, or with choices the form offers, how often each
     * was given; for numbers the range, mean, median and standard deviation.
     * Choices whose values are whole numbers in equal steps are a scale; a
     * choice after the end of those steps ("I do not know" as 9 after 1 to 5)
     * counts among the answers and stays out of the figures.
     */
    private static function summary(array $rows, string $form = ''): array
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
            $question = $qForm !== '' ? (self::questionsOf($qForm)[$qName] ?? '') : '';
            // not when it only repeats the name of the field ("Town" above "town")
            $plain = static fn(string $x): string => preg_replace('/[^\p{L}\p{N}]+/u', '', mb_strtolower($x, 'UTF-8'));
            if ($question !== '' && $plain($question) !== $plain(str_replace('_mandatory', '', $qName))) $f['question'] = $question;
            $counts = array_count_values($v);
            $f['different'] = count($counts);
            // the choices of the form, also for a field added from a second form ("form: field")
            [$from, $name] = strpos($k, ': ') !== false ? explode(': ', $k, 2) : [$form, $k];
            $choices = $from !== '' ? (self::choicesOf($from)[$name] ?? []) : [];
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
    private static function answersFirst(array $fields): array
    {
        $switch = static fn($f) => in_array($f, ['in2my', 'em2cu', 'em2me'], true);
        return array_values(array_merge(array_filter($fields, static fn($f) => !$switch($f)), array_filter($fields, $switch)));
    }

    /**
     * The records of a form as one table for a spreadsheet: UTF-8 with a byte
     * order mark, semicolons, one column per field that any record has. A cell
     * a spreadsheet would run as a formula is written as text.
     */
    private static function recordsCsv(string $form, array $rows, string $status): void
    {
        $fields = [];
        $records = [];
        foreach ($rows as $r) {
            $rec = array_map([Text::class, 'decode'], Dat::record($r));
            foreach (array_keys($rec) as $k) $fields[$k] = true;
            $records[] = [$r, $rec];
        }
        $fields = self::answersFirst(array_keys($fields));
        $cell = static function ($v): string {
            $v = str_replace(["\r\n", "\r"], "\n", (string)$v);
            if ($v !== '' && strpbrk($v[0], "=+-@\t") !== false && !is_numeric($v)) $v = "'" . $v;
            return preg_match('/[";\n]/', $v) ? '"' . str_replace('"', '""', $v) . '"' : $v;
        };
        $line = static fn(array $cells): string => implode(';', array_map($cell, $cells)) . "\r\n";
        $out = "\xEF\xBB\xBF" . $line(array_merge(['ID', 'Status', 'Notes', 'User'], array_map(static fn($f) => str_replace('_mandatory', '*', $f), $fields), ['Sent', 'IP']));
        foreach ($records as [$r, $rec]) {
            $cells = [(int)$r['id'], (int)$r['status'], str_replace(',.', ';', Text::decode((string)$r['notes'])), Text::decode((string)$r['authuser'])];
            foreach ($fields as $f) $cells[] = $rec[$f] ?? '';
            $cells[] = date('Y-m-d H:i:s', (int)$r['time']);
            $cells[] = explode(' ', (string)$r['ip'])[0];
            $out .= $line($cells);
        }
        $file = preg_replace('/[^A-Za-z0-9_-]/', '', $form) . ($status !== '' ? '-status' . (int)$status : '') . '-' . date('Ymd-His') . '.csv';
        header('Content-Type: text/csv; charset=UTF-8');
        header('Content-Disposition: attachment; filename="' . $file . '"');
        header('Cache-Control: no-store');
        header('X-Content-Type-Options: nosniff');
        echo $out;
        exit;
    }

    /** How visitors get to a page, in each language, and whether it is marked "Direct link only" (see Routes). */
    private static function routes(array $in): void
    {
        $name = (string)($in['name'] ?? '');
        if (!Text::isValidName($name)) self::fail('Invalid name.');
        self::json(Routes::to(App::get(), $name));
    }

    /**
     * Before a save: the pages that this save would cut off from the homepage, the navigation and the template.
     * The request carries what the save would carry (fields in the notation of the editor, the publicity status).
     */
    private static function routeCheck(array $in): void
    {
        $app = App::get();
        $name = (string)($in['name'] ?? '');
        $row = $app->db()->one('SELECT typ FROM resources WHERE name=? AND deleted!=1', [$name]);
        if (!$row) self::fail('No such object.', 404);
        $ngOn = $row['typ'] !== 'c' && Source::on($app);
        $asClassic = array_flip(array_filter((array)($in['classic'] ?? []), 'is_string'));
        $o = [];
        foreach ((array)($in['fields'] ?? []) as $field => $value) {
            if (!preg_match('/^content_([1-5])$/D', (string)$field, $m) || !is_string($value)) continue;
            if ($ngOn && !isset($asClassic[$field])) $value = Source::converter($app)->toClassic($value);
            $o['content'][(int)$m[1]] = Text::toCp1252(preg_replace('/\r\n|\r|\n/', "\r\n", $value));
        }
        if (array_key_exists('hidden', $in)) $o['hidden'] = (int)$in['hidden'];
        if (!$o) self::json(['ok' => true, 'lost' => []]);
        $lost = Routes::cutOff($app, [$name => $o]);
        // the pages whose link this save removes: the ones a "Direct link only" mark is meant for
        $before = []; $after = [];
        foreach (Routes::links(\U5\Text::decode((string)$app->db()->value('SELECT CONCAT_WS(\'\n\', content_1, content_2, content_3, content_4, content_5) FROM resources WHERE name=?', [$name]))) as [$t, $inc]) if (!$inc) $before[$t] = true;
        foreach ($o['content'] ?? [] as $text) foreach (Routes::links(\U5\Text::decode($text)) as [$t, $inc]) if (!$inc) $after[$t] = true;
        foreach ($lost as $k => $l) $lost[$k]['unlinked'] = isset($before[$l['name']]) && !isset($after[$l['name']]);
        self::json(['ok' => true, 'lost' => $lost]);
    }

    /** Mark pages "Direct link only" (with a note), or take the mark away. */
    private static function directLink(array $in): void
    {
        $app = App::get();
        $names = array_values(array_filter((array)($in['names'] ?? [$in['name'] ?? '']), static fn($n) => is_string($n) && Text::isValidName($n)));
        if (!$names) self::fail('Invalid name.');
        $on = !empty($in['on']); $note = trim((string)($in['note'] ?? ''));
        foreach ($names as $n) {
            if ((int)$app->db()->value("SELECT COUNT(*) FROM resources WHERE name=? AND deleted!=1 AND typ='p'", [$n]) !== 1) self::fail('No such page: ' . $n, 404);
            Routes::setDirectOnly($app, $n, $on, $note);
            $app->trxlog(($on ? 'direct link only ' : 'not direct link only ') . $n);
        }
        self::json(['ok' => true, 'names' => $names, 'on' => $on]);
    }

    /** The site check: what visitors or editors would stumble over (see SiteCheck). */
    private static function check(array $in): void
    {
        self::json(SiteCheck::run(App::get()));
    }

    /** One text from one notation into the other (the visual editor works on the classic form). */
    private static function convert(array $in): void
    {
        $conv = Source::converter(App::get());
        $out = [];
        foreach ((array)($in['texts'] ?? []) as $k => $text) {
            if (!is_string($text)) continue;
            $text = str_replace("\r\n", "\n", $text);
            $out[$k] = ($in['to'] ?? '') === 'classic' ? $conv->toClassic($text) : $conv->toNg($text);
        }
        self::json(['ok' => true, 'texts' => $out]);
    }

    /** Edit in the NG notation or in the classic one. Texts are stored the same either way. */
    private static function notation(array $in): void
    {
        $app = App::get();
        if (!$app->auth()->isSuperAdmin()) self::fail('Only an administrator can change the notation.', 403);
        $to = ($in['to'] ?? '') === 'classic' ? 'classic' : 'ng';
        if ($to === 'ng') { Source::createTable($app); Source::forget(); Source::sync($app); }
        $app->db()->exec('REPLACE INTO u5ng_meta (k, v) VALUES (?,?)', ['notation', $to]);
        Source::forget();
        $app->trxlog('notation ' . $to, (string)$app->auth()->backendUser());
        self::json(['ok' => true, 'notation' => $to]);
    }

    /**
     * The backup files that lie on the server: the dumps of the database and the archive of the
     * site's files. They are made by the classic backup (u5admin/backupdb.php, backupfiles.php),
     * which the page calls one after the other, and are handed out by the download pages of the
     * CMS, which ask for the sign-in. A backup left on the server is a copy of everything in one
     * place: the page offers to remove it once it has been taken away.
     */
    private static function backupFiles(): array
    {
        $root = App::get()->root; $out = [];
        foreach (glob($root . '/fileversions/_dbbackup/*.sql*') ?: [] as $f)
            $out[] = ['name' => basename($f), 'kind' => str_contains(basename($f), 'structure') ? 'structure' : 'data', 'size' => filesize($f), 'time' => filemtime($f), 'url' => '../fff.php?f=' . rawurlencode(basename($f)) . '&t=' . filemtime($f), 'path' => $f];
        foreach (glob($root . '/fileversions/*_FilesExclCMSsys.zip') ?: [] as $f)
            $out[] = ['name' => basename($f), 'kind' => 'files', 'size' => filesize($f), 'time' => filemtime($f), 'url' => '../ff.php?f=' . rawurlencode(basename($f)) . '&t=' . filemtime($f), 'path' => $f];
        usort($out, static fn($a, $b) => $b['time'] <=> $a['time'] ?: strcmp($a['name'], $b['name']));
        return $out;
    }

    private static function backups(array $in): void
    {
        if (!App::get()->auth()->may('backup')) self::fail('Backups require higher admin rights.', 403);
        self::json(['ok' => true, 'files' => array_map(static function ($f) { unset($f['path']); return $f; }, self::backupFiles()),
            'writable' => is_writable(App::get()->root . '/fileversions'), 'mailed' => !empty($GLOBALS['backup_send_mail'])]);
    }

    private static function backupsClear(array $in): void
    {
        if (!App::get()->auth()->may('backup')) self::fail('Backups require higher admin rights.', 403);
        $n = 0;
        foreach (self::backupFiles() as $f) if (@unlink($f['path'])) $n++;
        App::get()->trxlog('backups removed from the server: ' . $n);
        self::json(['ok' => true, 'removed' => $n]);
    }

    /** The members of the intranet (see Members): the list, a change of it prepared for the classic transaction, the journal, a sign-in sent. */
    private static function membersGuard(): void
    {
        if (!App::get()->auth()->may('manageintranetmembers')) self::fail('Managing the intranet members requires higher admin rights.', 403);
    }

    private static function members(array $in): void
    {
        self::membersGuard();
        self::json(Members::overview());
    }

    private static function membersVersion(array $in): void
    {
        self::membersGuard();
        try { self::json(['ok' => true, 'members' => Members::version((int)($in['id'] ?? 0))]); }
        catch (\InvalidArgumentException $e) { self::fail($e->getMessage(), 404); }
    }

    private static function membersSave(array $in): void
    {
        self::membersGuard();
        try { self::json(Members::prepare($in)); }
        catch (\InvalidArgumentException $e) { self::fail($e->getMessage()); }
    }

    private static function membersLogin(array $in): void
    {
        self::membersGuard();
        try { self::json(Members::sendLogin((string)($in['address'] ?? ''))); }
        catch (\InvalidArgumentException | \RuntimeException $e) { self::fail($e->getMessage()); }
    }

    /** Languages with their phrases, sizes and the title suffix (see SiteSettings): read, and a change prepared for its classic transaction. */
    private static function site(array $in): void
    {
        if (!in_array(true, SiteSettings::may(), true)) self::fail('The languages, sizes and title of the site require higher admin rights.', 403);
        self::json(SiteSettings::overview());
    }

    private static function siteSave(array $in): void
    {
        $what = (string)($in['what'] ?? '');
        if (empty(SiteSettings::may()[$what])) self::fail('This setting of the site requires higher admin rights.', 403);
        try { self::json(SiteSettings::prepare($what, $in)); }
        catch (\InvalidArgumentException $e) { self::fail($e->getMessage()); }
    }

    /** The settings in force, without anything that opens a door (see Settings). */
    private static function settings(array $in): void
    {
        if (!App::get()->auth()->isSuperAdmin()) self::fail('The settings of the site require higher admin rights.', 403);
        self::json(Settings::overview());
    }

    /** A test message to the administrator who asks for it; the reason when it could not be handed over. */
    private static function mailTest(array $in): void
    {
        if (!App::get()->auth()->isSuperAdmin()) self::fail('Testing the e-mail route requires higher admin rights.', 403);
        self::json(Post::test());
    }

    /**
     * The backend accounts: who can sign in, who has higher admin rights, when an account was last used.
     * Inviting, granting, withdrawing and deleting are the classic transactions (they also renew the
     * access rules the web server reads); this hands out their addresses, signed as they expect.
     */
    private static function accounts(array $in): void
    {
        $auth = App::get()->auth();
        if (!$auth->may('viewbackenduserlist')) self::fail('The list of backend users requires higher admin rights.', 403);
        $me = (string)$auth->backendUser(); $out = [];
        foreach (App::get()->db()->all('SELECT id, email, lastused, accadmin FROM accounts ORDER BY email') as $r)
            $out[] = ['id' => (int)$r['id'], 'name' => Text::fromLegacySafe((string)$r['email']), 'lastUsed' => (int)$r['lastused'], 'admin' => (int)$r['accadmin'] === 1, 'me' => strcasecmp((string)$r['email'], $me) === 0];
        self::json(['ok' => true, 'accounts' => $out, 'may' => ['invite' => $auth->may('invitebackendusers'), 'upgrade' => $auth->may('upgradebackendusers'), 'delete' => $auth->may('deletebackendusers')],
            'sso' => (string)($GLOBALS['u5samlsalt'] ?? '') !== '']);
    }

    private static function accountRun(array $in): void
    {
        $auth = App::get()->auth(); $db = App::get()->db();
        $do = (string)($in['do'] ?? '');
        $h = sha1(date('Ymd') . ($GLOBALS['password'] ?? '') . ($GLOBALS['username'] ?? '') . ($_SERVER['PHP_AUTH_PW'] ?? '') . ($_SERVER['PHP_AUTH_USER'] ?? ''));
        if ($do === 'invite') {
            if (!$auth->may('invitebackendusers')) self::fail('Inviting backend users requires higher admin rights.', 403);
            $mail = trim((string)($in['mail'] ?? ''));
            if (!preg_match('/^[^\s@<>"\',;]+@[^\s@<>"\',;]+\.[^\s@<>"\',;]+$/u', $mail)) self::fail('That is not an e-mail address.');
            if ($db->one('SELECT id FROM accounts WHERE email=?', [\U5\Auth::normalise($mail)])) self::fail('This address has an account already. A forgotten password is renewed on the sign-in page.');
            self::json(['ok' => true, 'url' => '../u5admin/invite.php?e=' . rawurlencode($mail) . '&h=' . $h]);
        }
        $row = $db->one('SELECT id, email, accadmin FROM accounts WHERE id=?', [(int)($in['id'] ?? 0)]);
        if (!$row) self::fail('No such account.', 404);
        $own = strcasecmp((string)$row['email'], (string)$auth->backendUser()) === 0;
        if ($do === 'delete') {
            if (!$auth->may('deletebackendusers')) self::fail('Deleting backend users requires higher admin rights.', 403);
            if ($own) self::fail('You cannot delete the account you are signed in with.');
            $a = 2;
        } elseif ($do === 'grant' || $do === 'withdraw') {
            if (!$auth->may('upgradebackendusers')) self::fail('Changing admin rights requires higher admin rights.', 403);
            if ($own && $do === 'withdraw') self::fail('You cannot withdraw your own higher admin rights; another administrator can.');
            $a = $do === 'grant' ? 1 : 0;
        } else self::fail('Unknown action.');
        self::json(['ok' => true, 'url' => '../u5admin/accacc2.php?a=' . $a . '&id=' . (int)$row['id'] . '&y=' . rawurlencode((string)$row['email']) . '&h=' . $h]);
    }

    /**
     * Whether the private folder can be read from the web is a matter of the web server, and only a
     * request through the web can tell: a file with a random name and content is put there, the
     * backend page asks for it as a visitor would, and says what came back. Then the file goes.
     */
    private static function privateProbe(bool $make): ?string
    {
        $dir = App::get()->root . '/fileversions';
        foreach (glob($dir . '/u5ng-probe-*.txt') ?: [] as $old) @unlink($old);
        if (!$make || !is_writable($dir)) return null;
        $token = bin2hex(random_bytes(12));
        return @file_put_contents($dir . '/u5ng-probe-' . $token . '.txt', $token) === false ? null : 'u5ng-probe-' . $token . '.txt';
    }

    /**
     * The pictures and documents of a page that asks for a login lie in folders under r/, closed by
     * access rules the CMS writes for the web server (.htaccess). Whether the web server applies them
     * is asked the same way: a folder with such rules, with no user who could pass them, and a file in it.
     */
    private static function filesProbe(bool $make): ?array
    {
        $dir = App::get()->root . '/r';
        foreach (glob($dir . '/u5ng-probe-*', GLOB_ONLYDIR) ?: [] as $old) {
            foreach (['.htaccess', '.htpasswd', 'probe.txt'] as $f) @unlink($old . '/' . $f);
            @rmdir($old);
        }
        if (!$make || !is_writable($dir)) return null;
        $token = bin2hex(random_bytes(12)); $folder = $dir . '/u5ng-probe-' . $token;
        if (!@mkdir($folder, 0755)) return null;
        $realm = str_replace(['"', "\r", "\n"], '', (string)($GLOBALS['u5cmsrealm'] ?? 'LOGIN'));
        $made = @file_put_contents($folder . '/.htpasswd', '') !== false
            && @file_put_contents($folder . '/.htaccess', 'AuthName "' . $realm . "\"\nAuthType Basic\nAuthUserFile \"" . str_replace('\\', '/', $folder) . "/.htpasswd\"\nRequire valid-user\n") !== false
            && @file_put_contents($folder . '/probe.txt', $token) !== false;
        if (!$made) { self::filesProbe(false); return null; }
        $closed = 0;
        foreach (glob($dir . '/*/.htpasswd') ?: [] as $f) if (!str_contains($f, '/u5ng-probe-')) $closed++;
        return ['file' => 'u5ng-probe-' . $token . '/probe.txt', 'folders' => $closed];
    }

    private static function probeDone(array $in): void
    {
        self::privateProbe(false);
        self::filesProbe(false);
        self::json(['ok' => true]);
    }

    private static function report(array $in): void
    {
        $db = App::get()->db();
        $report = null;
        try { $report = json_decode((string)$db->value("SELECT v FROM u5ng_meta WHERE k='update_report'"), true); } catch (\Throwable $e) {}
        $tables = $db->all("SELECT TABLE_NAME name, ENGINE engine, TABLE_COLLATION collation, TABLE_ROWS n FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_SCHEMA=DATABASE() ORDER BY TABLE_NAME");
        $root = App::get()->root;
        $checks = [
            ['id' => 'c_r', 'ok' => is_writable($root . '/r')],
            ['id' => 'c_fv', 'ok' => is_writable($root . '/fileversions')],
            ['id' => 'c_runonce', 'ok' => !is_file($root . '/r/runonce.php')],
            ['id' => 'c_php', 'v' => PHP_VERSION, 'ok' => PHP_VERSION_ID >= 80200],
            ['id' => 'c_front', 'ok' => !is_file($root . '/fileversions/u5ng-off.txt')],
            ['id' => 'c_ext', 'ok' => extension_loaded('mbstring') && extension_loaded('gd')],
            ['id' => 'c_intl', 'ok' => extension_loaded('intl'), 'optional' => true],
            ['id' => 'c_short', 'ok' => CleanUrls::enabled($root), 'optional' => true, 'toggle' => true],
        ];
        self::json(['ok' => true, 'report' => $report, 'tables' => $tables, 'checks' => $checks, 'probe' => self::privateProbe(true), 'filesProbe' => self::filesProbe(true), 'renames' => self::unfinishedRenames(), 'mail' => App::get()->auth()->isSuperAdmin() ? Post::transport() : null, 'layout' => self::layoutState(), 'server' => $db->value('SELECT VERSION()')]);
    }

    /**
     * Who did what, and when: the transaction log, newest first, a hundred entries at a time.
     * Narrowed by words (in the action, the user or the address), by user, by days back; "before" continues
     * below an entry. An entry that names an object of the site carries its name, so that it can be opened.
     */
    private static function log(array $in): void
    {
        if (!App::get()->auth()->may('viewtrxlist')) self::fail('The transaction list requires higher admin rights.', 403);
        $db = App::get()->db();
        $where = []; $args = [];
        foreach (preg_split('/\s+/', trim((string)($in['q'] ?? '')), -1, PREG_SPLIT_NO_EMPTY) as $word) {
            $like = '%' . addcslashes(mb_substr($word, 0, 80, 'UTF-8'), '%_\\') . '%';
            $where[] = '(trx LIKE ? OR operator LIKE ? OR ip LIKE ?)'; array_push($args, $like, $like, $like);
        }
        if (($in['who'] ?? '') !== '') { $where[] = 'operator=?'; $args[] = (string)$in['who']; }
        $days = (int)($in['days'] ?? 0);
        if ($days > 0) { $where[] = 'ts>=?'; $args[] = time() - $days * 86400; }
        if (($in['resets'] ?? '1') === '0') $where[] = "(trx IS NULL OR NOT (BINARY trx REGEXP '^(expired|resetrq|reseted|notreseted) '))";
        $all = $where ? ' WHERE ' . implode(' AND ', $where) : '';
        $total = (int)$db->value('SELECT COUNT(*) FROM trxlog' . $all, $args);
        $before = (int)($in['before'] ?? 0);
        if ($before > 0) { $where[] = 'id<?'; $args[] = $before; }
        $rows = $db->all('SELECT id, operator, trx, ts, ip FROM trxlog' . ($where ? ' WHERE ' . implode(' AND ', $where) : '') . ' ORDER BY id DESC LIMIT 101', $args);
        $more = count($rows) > 100; $rows = array_slice($rows, 0, 100);
        $names = [];
        foreach ($rows as $r) if (preg_match('/^\S+ (!?[a-z0-9]{1,40})(?: |$)/', (string)$r['trx'], $m)) $names[$m[1]] = true;
        $known = [];
        if ($names) foreach ($db->all('SELECT name FROM resources WHERE deleted!=1 AND name IN (' . implode(',', array_fill(0, count($names), '?')) . ')', array_map('strval', array_keys($names))) as $o) $known[(string)$o['name']] = true;
        $out = [];
        foreach ($rows as $r) {
            $object = preg_match('/^\S+ (!?[a-z0-9]{1,40})(?: |$)/', (string)$r['trx'], $m) && isset($known[$m[1]]) ? $m[1] : null;
            $out[] = ['id' => (int)$r['id'], 'operator' => (string)$r['operator'], 'trx' => (string)$r['trx'], 'ts' => (int)$r['ts'], 'ip' => (string)$r['ip'], 'object' => $object];
        }
        $who = [];
        foreach ($db->all("SELECT operator, MAX(id) latest FROM trxlog WHERE operator IS NOT NULL AND operator!='' GROUP BY operator ORDER BY latest DESC LIMIT 60") as $o) $who[] = (string)$o['operator'];
        self::json(['ok' => true, 'log' => $out, 'total' => $total, 'more' => $more, 'operators' => $who]);
    }

    // ---------------------------------------------------------------- write

    /** Same gate as u5admin/resource-mutation.inc.php, answering in JSON. */
    private static function beginMutation(): void
    {
        $root = App::get()->root;
        require_once $root . '/resource-activity.inc.php';
        require_once $root . '/index-work.inc.php';
        require_once $root . '/u5admin/resource-save.inc.php';
        require_once $root . '/provision-changes.inc.php';
        try {
            $release = \u5ResourceActivityLock($root);
        } catch (\U5ResourceBusyException $e) {
            header('Retry-After: 2');
            self::fail('A Rename is in progress. Nothing was changed; try again in a moment.', 409);
        }
        $writeRelease = \u5ResourceWriteActivity($root);
        $dirty = static function () use ($root) {
            try { \u5IndexMarkDirty($root); } catch (\RuntimeException $e) { error_log('u5CMS search update marker: ' . $e->getMessage()); }
        };
        $dirty();
        register_shutdown_function(static function () use ($dirty, $writeRelease, $release) {
            try { $dirty(); } finally { $writeRelease(); $release(); }
        });
    }

    /**
     * Renames that began and did not finish. A rename keeps a record of its steps in fileversions/
     * before it changes anything and removes it at the end; a record still there is a rename that
     * stopped (a file could not be moved or written, the request was cut off). The classic
     * transaction continues from the record when it is started again with the same two names.
     * @return array{plans: array<int, array{old:string,new:string,links:bool}>, unreadable:int}
     */
    private static function unfinishedRenames(): array
    {
        $out = ['plans' => [], 'unreadable' => 0];
        $dir = App::get()->root . '/fileversions';
        foreach (array_merge(glob($dir . '/resource-rename-*.pending.php') ?: [], glob($dir . '/codeasset-rename-*.pending.php') ?: []) as $path) {
            $plan = null;
            $data = (string)@file_get_contents($path);
            foreach (["<?php exit; __halt_compiler();\n", "<?php exit; ?>\n"] as $guard) {
                if (!str_starts_with($data, $guard)) continue;
                $value = @unserialize(substr($data, strlen($guard)), ['allowed_classes' => false]);
                if (is_array($value)) $plan = $value;
                break;
            }
            $o = is_array($plan) ? ($plan['old'] ?? null) : null; $n = is_array($plan) ? ($plan['new'] ?? null) : null;
            if (!is_string($o) || !is_string($n) || !Text::isValidName($o) || !Text::isValidName($n)
                || basename($path) !== 'resource-rename-' . sha1($o . "\0" . $n) . '.pending.php') { $out['unreadable']++; continue; }
            $out['plans'][] = ['old' => $o, 'new' => $n, 'links' => !empty($plan['options']['links']), 'since' => (int)@filemtime($path)];
        }
        usort($out['plans'], static fn($a, $b) => $a['since'] <=> $b['since']);
        return $out;
    }

    private static function renames(array $in): void
    {
        self::json(['ok' => true] + self::unfinishedRenames());
    }

    /**
     * After Rename or Copy, which the classic transactions carry out: the NG texts of the object go
     * with it. A text is only used while its fingerprint matches what is stored, so a text that the
     * rename itself changed (the object names itself) is derived again from the stored form.
     * The texts of other objects that referred to the old name follow in their typed form (Source::follow).
     */
    private static function carrySource(array $in): void
    {
        $from = (string)($in['from'] ?? ''); $to = (string)($in['to'] ?? '');
        if (!Text::isValidName($from) || !Text::isValidName($to) || $from === $to) self::fail('Invalid names.');
        $app = App::get(); $db = $app->db(); $carried = 0;
        if (Source::on($app) && (int)$db->value('SELECT COUNT(*) FROM resources WHERE name=? AND deleted<>1', [$to]) > 0) {
            $carried = (int)$db->value('SELECT COUNT(*) FROM ' . Source::TABLE . ' WHERE name=?', [$from]);
            if ($carried > 0) {
                $db->exec('DELETE FROM ' . Source::TABLE . ' WHERE name=?', [$to]);
                if (!empty($in['copy'])) $db->exec('INSERT INTO ' . Source::TABLE . ' (name, slot, source, compiled) SELECT ?, slot, source, compiled FROM ' . Source::TABLE . ' WHERE name=?', [$to, $from]);
                else $db->exec('UPDATE ' . Source::TABLE . ' SET name=? WHERE name=?', [$to, $from]);
            }
        }
        $followed = empty($in['copy']) && Source::on($app) ? Source::follow($app, $from, $to) : 0;
        if (empty($in['copy']) && (int)$db->value('SELECT COUNT(*) FROM resources WHERE name=? AND deleted<>1', [$to]) > 0) Routes::renamed($app, $from, $to);
        self::json(['ok' => true, 'carried' => $carried, 'followed' => $followed]);
    }

    private static function operator(): string
    {
        return (string)\u5flatidnlower($_SERVER['PHP_AUTH_USER'] ?? '');
    }

    private static function requireRights(array $snapshot): void
    {
        $auth = App::get()->auth();
        if ((string)$snapshot['deleted'] === '2' && !$auth->may('archive')) self::fail('Archived objects require higher admin rights.', 403);
        if ($snapshot['typ'] === 'c' && !$auth->may('css')) self::fail('Code objects require higher admin rights.', 403);
    }

    private static function save(array $in): void
    {
        $name = (string)($in['name'] ?? '');
        if ($name === '' || !is_array($in['fields'] ?? null)) self::fail('Incomplete request.');
        self::beginMutation();
        $cpName = Text::toCp1252($name);
        try { $snap = \u5SaveSnapshot($cpName); } catch (\RuntimeException $e) { self::fail($e->getMessage(), 404); }
        self::requireRights($snap);

        $changes = ['typ' => $snap['typ'], 'operator' => self::operator(), 'ip' => (string)($_SERVER['REMOTE_ADDR'] ?? '')];
        // Texts arrive in the NG notation and are stored compiled; "classic" names the fields the editor sends in the classic notation.
        $ngOn = $snap['typ'] !== 'c' && Source::on(App::get());
        $asClassic = array_flip(array_filter((array)($in['classic'] ?? []), 'is_string'));
        $sources = [];
        foreach ($in['fields'] as $field => $value) {
            if (!preg_match('/^(content|title|desc|key)_[1-5]$/D', (string)$field) || !is_string($value)) self::fail('Invalid field: ' . $field);
            if ($ngOn && str_starts_with((string)$field, 'content_') && !isset($asClassic[$field])) {
                $sources[(int)substr((string)$field, 8)] = $value;
                $value = Source::converter(App::get())->toClassic($value);
            }
            // Browsers post textareas with CRLF line ends; keep the stored form identical.
            $changes[$field] = Text::toCp1252(preg_replace('/\r\n|\r|\n/', "\r\n", $value));
        }
        if (array_key_exists('logins', $in)) $changes['logins'] = Text::toCp1252(trim((string)$in['logins']));
        if (array_key_exists('hidden', $in)) {
            if (!in_array((int)$in['hidden'], [-1, 0, 1, 2], true)) self::fail('Invalid publicity status.');
            $changes['hidden'] = (string)(int)$in['hidden'];
        }
        if ($snap['typ'] === 'c' && in_array($name, ['htmltemplate', 'htmltemplate!html'], true) && isset($changes['content_1'])) {
            $t = strtolower(preg_replace('/\s+/', ' ', $changes['content_1']));
            if (strpos('xxx' . $t, '<body id="body"') < 1) self::fail('The template was not saved: its body tag must start with <body id="body" ...>.');
        }

        global $checksaveversionconflictinbackend;
        $policy = (string)$checksaveversionconflictinbackend;
        $coco = (int)($in['lastmut'] ?? 0);
        $foreign = trim((string)\u5flatidnlower($snap['operator'])) !== trim(self::operator());
        $stale = $coco < (int)$snap['lastmut'] && (($policy !== 'none' && $policy !== 'foreign') || ($policy === 'foreign' && $foreign));
        $revision = \u5SaveNextRevision($snap);
        // "force" is the editor's explicit overwrite after it showed the newer version.
        $conflict = ($stale && empty($in['force'])) ? true : !\u5SaveResource($snap, $changes, $revision);

        // Text version (as coding2.php): unedited columns are copied inside the database.
        $history = $changes;
        $history['operator'] = ($_SERVER['PHP_AUTH_USER'] ?? '') . ($conflict ? '(!)' : '');
        $history['lastmut'] = $conflict ? time() : $revision;
        $cols = $vals = [];
        foreach (\u5SaveFields() as $f) {
            $col = \u5RenameStorageIdentifier($f);
            $cols[] = $col;
            $vals[] = array_key_exists($f, $history) ? "'" . mysql_real_escape_string((string)$history[$f]) . "'" : $col;
        }
        $ok = mysql_query('INSERT INTO resources_log (' . implode(',', $cols) . ') SELECT ' . implode(',', $vals)
            . " FROM resources WHERE name='" . mysql_real_escape_string($cpName) . "' AND deleted=" . (int)$snap['deleted'] . ' LIMIT 1');
        if (!$ok) self::fail('The text version could not be recorded. Reopen the object to check the saved content.', 500);

        if ($conflict) {
            \trxlog('saved(!) ' . $cpName);
            $now = \u5SaveSnapshot($cpName);
            self::fail('Someone saved a newer version while you were editing.', 409, ['conflict' => true,
                'operator' => Text::fromCp1252((string)$now['operator']), 'lastmut' => (int)$now['lastmut']]);
        }
        if ($snap['typ'] === 'c') {
            ob_start();
            try { require App::get()->path('u5admin/putcss.inc.php'); } finally { ob_end_clean(); }
        }
        \trxlog(($snap['typ'] === 'c' ? 'code ' : 'saved ') . $cpName);
        if ($ngOn && !$conflict) {
            try {
                $now = App::get()->db()->one('SELECT content_1, content_2, content_3, content_4, content_5 FROM resources WHERE name=? AND deleted!=1', [$name]);
                foreach ($sources as $slot => $ngText) if ($now) Source::write(App::get(), $name, $slot, $ngText, (string)$now['content_' . $slot]);
            } catch (\Throwable $e) { error_log('u5CMS NG source store: ' . $e->getMessage()); }   // the text itself is saved; its NG form is derived again when read
        }
        self::json(['ok' => true, 'lastmut' => (int)$revision, 'index' => $snap['typ'] !== 'c']);
    }

    private static function create(array $in): void
    {
        $name = (string)($in['name'] ?? '');
        $typ = (string)($in['typ'] ?? 'p');
        if (!preg_match('/^[a-z0-9!]{4,20}$/D', $name)) self::fail('Names use a-z, 0-9 and ! and have 4 to 20 characters.');
        if (in_array($name, self::RESERVED, true)) self::fail('This name is reserved for the template.');
        if (!in_array($typ, self::TYPES, true) || $typ === 's') self::fail('Unknown object type.');
        if ($typ === 'c' && !App::get()->auth()->may('css')) self::fail('Code objects require higher admin rights.', 403);
        self::beginMutation();
        $db = App::get()->db();
        if ($db->one('SELECT name FROM resources WHERE deleted!=1 AND name=?', [$name])) self::fail('An object with this name already exists.', 409);
        \u5ProvisionPrepare(App::get()->root, $name, null, $name);
        $q = static fn(string $s) => "'" . mysql_real_escape_string($s) . "'";
        if ($db->one('SELECT name FROM resources WHERE deleted=1 AND name=?', [$name])) {
            $ok = mysql_query('UPDATE resources SET deleted=0, typ=' . $q($typ) . ' WHERE name=' . $q($name));
        } else {
            $vals = $q($name) . ',' . $q(self::operator()) . ',' . $q((string)($_SERVER['REMOTE_ADDR'] ?? '')) . ",'" . time() . "',0," . $q($typ);
            $ok = mysql_query('INSERT INTO resources (name,operator,ip,lastmut,deleted,typ) VALUES (' . $vals . ')')
               && mysql_query('INSERT INTO resources_log (name,operator,ip,lastmut,deleted,typ) VALUES (' . $vals . ')');
        }
        if (!$ok) self::fail('The object could not be created.', 500);
        \trxlog('new ' . $name);
        self::json(['ok' => true, 'name' => $name]);
    }

    private static function delete(array $in): void
    {
        $name = (string)($in['name'] ?? '');
        if (in_array($name, ['htmltemplate', 'htmltemplate!html'], true)) self::fail('The template cannot be deleted.', 403);
        self::beginMutation();
        $cp = Text::toCp1252($name);
        try { $snap = \u5SaveSnapshot($cp); } catch (\RuntimeException $e) { self::fail($e->getMessage(), 404); }
        self::requireRights($snap);
        if ((int)(App::get()->db()->value('SELECT ishomepage FROM resources WHERE deleted!=1 AND name=?', [$name]) ?? 0) === 1) {
            self::fail('This is the homepage. Define another homepage first.', 409);
        }
        \u5ProvisionPrepare(App::get()->root, $cp);
        // (name, deleted) is the key: an older deleted row of the same name gives way.
        mysql_query("DELETE FROM resources WHERE deleted=1 AND name='" . mysql_real_escape_string($cp) . "'");
        if (!mysql_query("UPDATE resources SET deleted=1 WHERE deleted!=1 AND name='" . mysql_real_escape_string($cp) . "'")) self::fail('The object could not be deleted.', 500);
        \trxlog('deleted ' . $cp);
        self::json(['ok' => true]);
    }

    /** Makes a page the homepage: the page at the address of the site, and the one shown in place of a page that cannot be shown. */
    private static function homepage(array $in): void
    {
        $name = (string)($in['name'] ?? '');
        if (!App::get()->auth()->may('definehomepage')) self::fail('Defining the homepage requires higher admin rights.', 403);
        self::beginMutation();
        $row = App::get()->db()->one('SELECT name, deleted, hidden, typ FROM resources WHERE name=? AND deleted!=1 ORDER BY deleted LIMIT 1', [$name]);
        if (!$row || $row['typ'] !== 'p' || in_array($row['name'], ['', '-'], true)) self::fail('Only a page can be the homepage.', 404);
        if ((int)$row['hidden'] !== 0) self::fail('The homepage must be public and open to indexing. Set that status first and save.', 409);
        $n = mysql_real_escape_string(Text::toCp1252($name)); $state = (int)$row['deleted'];
        // The same lock and the same single statement as the classic dialog: the page takes the mark and the former homepage loses it together.
        $lock = mysql_query("SELECT GET_LOCK(CONCAT('u5-homepage-', SHA1(DATABASE())), 2)");
        if (!$lock || (int)mysql_result($lock, 0) !== 1) self::fail('Another change of the homepage is under way. Try again.', 503);
        $ok = mysql_query("UPDATE resources AS page JOIN resources AS target
            ON target.name='$n' AND BINARY target.name=BINARY '$n' AND target.deleted=$state AND target.typ='p' AND target.hidden=0
            SET page.ishomepage=(page.name=target.name AND page.deleted=target.deleted)
            WHERE page.ishomepage=1 OR (page.name=target.name AND page.deleted=target.deleted)");
        mysql_query("SELECT RELEASE_LOCK(CONCAT('u5-homepage-', SHA1(DATABASE())))");
        if (!$ok) self::fail('The homepage could not be changed.', 500);
        if ((int)(App::get()->db()->value('SELECT COUNT(*) FROM resources WHERE ishomepage=1 AND deleted!=1 AND name=?', [$name]) ?? 0) !== 1) self::fail('The homepage could not be confirmed. Reload and try again.', 409);
        \trxlog('sethpto ' . Text::toCp1252($name));
        self::json(['ok' => true, 'name' => $name]);
    }

    private static function archive(array $in): void
    {
        $name = (string)($in['name'] ?? '');
        if (!App::get()->auth()->may('archive')) self::fail('Archiving requires higher admin rights.', 403);
        self::beginMutation();
        $cp = Text::toCp1252($name);
        try { $snap = \u5SaveSnapshot($cp); } catch (\RuntimeException $e) { self::fail($e->getMessage(), 404); }
        $to = (string)$snap['deleted'] === '2' ? 0 : 2;
        if (!mysql_query('UPDATE resources SET deleted=' . $to . " WHERE deleted!=1 AND name='" . mysql_real_escape_string($cp) . "'")) self::fail('The archive status could not be changed.', 500);
        \trxlog(($to === 2 ? '' : 'un') . 'archive ' . $cp);
        self::json(['ok' => true, 'archived' => $to === 2]);
    }

    /** Status and staff notes of a form record (classic statussave.php / notesave.php). */
    /** The words of a search of Form data, and whether a record contains them all. */
    private static function recordMatches(array $r, array $words): bool
    {
        $hay = mb_strtolower($r['id'] . "\n" . Text::decode((string)$r['authuser']) . "\n" . str_replace(',.', ';', Text::decode((string)$r['notes'])) . "\n"
            . implode("\n", array_map([Text::class, 'decode'], Dat::record($r))), 'UTF-8');
        foreach ($words as $w) if (mb_strpos($hay, $w, 0, 'UTF-8') === false) return false;
        return true;
    }

    /** The name under which a column of a table is stored as a field: letters, digits and _, a star as _mandatory. */
    public static function fieldName(string $column): string
    {
        $name = trim($column);
        $mandatory = str_ends_with($name, '*');
        $name = strtr($name, ['ä' => 'ae', 'ö' => 'oe', 'ü' => 'ue', 'Ä' => 'Ae', 'Ö' => 'Oe', 'Ü' => 'Ue', 'ß' => 'ss', '@' => 'AT', '&' => 'u']);
        if (function_exists('transliterator_transliterate')) $name = (string)transliterator_transliterate('Any-Latin; Latin-ASCII', $name);
        $name = preg_replace('/_mandatory$/', '', preg_replace('/[^A-Za-z0-9_]/', '', str_replace(' ', '', $name)));
        if ($name !== '' && ctype_digit($name[0])) $name = 'i' . $name;
        return $name === '' ? '' : $name . ($mandatory ? '_mandatory' : '');
    }

    /**
     * Records from a table: the rows of a spreadsheet or of a CSV file become records of a form,
     * stored like the records visitors send. The page reads the table; here the cells arrive as
     * text. Imported records get the status 7 unless another is asked for, so that they can be
     * looked at, written to and, if the import was a mistake, set aside together.
     */
    private static function recordsImport(array $in): void
    {
        self::requireFormdata();
        $form = (string)($in['form'] ?? '');
        if (!Text::isValidName($form) || strlen($form) < 4) self::fail('Give the records a form name: a–z, 0–9, 4 to 20 characters.');
        $columns = array_map(static fn($c) => self::fieldName((string)$c), (array)($in['columns'] ?? []));
        if (!$columns || in_array('', $columns, true)) self::fail('Every column needs a name of letters or digits.');
        if (count(array_unique($columns)) !== count($columns)) self::fail('Two columns have the same name: ' . implode(', ', array_keys(array_filter(array_count_values($columns), static fn($n) => $n > 1))) . '.');
        if (array_intersect($columns, ['in2my', 'em2cu', 'em2me', 'thanks'])) self::fail('A column cannot be named like a switch of a form (in2my, em2cu, em2me, thanks).');
        $rows = (array)($in['rows'] ?? []);
        if (!$rows) self::fail('The table has no rows.');
        if (count($rows) > 2000) self::fail('At most 2000 rows in one step.');
        $status = (int)($in['status'] ?? 7);
        if (!in_array($status, [1, 2, 3, 4, 7], true)) self::fail('Invalid status.');
        // A character Windows-1252 lacks is stored as a reference, which ends in a semicolon: the semicolons are written as ",." after that, as the forms do it.
        $cell = static fn($v) => "\xB7" . str_replace(';', ',.', Text::toCp1252(str_replace(["\r\n", "\r"], "\n", (string)$v)));
        $head = mysql_real_escape_string(implode('', array_map(static fn($c) => "\xB7" . $c . ';', $columns)));
        $name = mysql_real_escape_string(Text::toCp1252($form));
        $who = (string)($_SERVER['PHP_AUTH_USER'] ?? '');
        $notes = mysql_real_escape_string(Text::toCp1252(str_replace(';', ',.', trim((string)($in['notes'] ?? '')))));
        $now = time(); $human = date('Y.m.d H:i:s', $now);
        $ip = mysql_real_escape_string(($_SERVER['REMOTE_ADDR'] ?? '') . ' ' . $who . ' imprtd');
        $n = 0;
        foreach ($rows as $row) {
            if (!is_array($row)) self::fail('A row is not a list of cells.');
            $row = array_slice(array_pad(array_values($row), count($columns), ''), 0, count($columns));
            if (implode('', array_map('strval', $row)) === '') continue;             // an empty line of the table
            $data = mysql_real_escape_string(str_replace("\n", "\r\n", implode('', array_map(static fn($v) => $cell($v) . ';', $row))));
            if (!mysql_query("INSERT INTO formdata (formname,headcsv,datacsv,time,ip,status,notes,lastmut,authuser,humantime) VALUES ('$name','$head','$data','$now','$ip','$status','$notes','0','" . mysql_real_escape_string($who) . "','$human')"))
                self::fail('Row ' . ($n + 1) . ' could not be stored; ' . $n . ' rows before it are stored.', 500);
            $n++;
        }
        \trxlog('impcsv ' . $form . ': ' . $n);
        @file_put_contents(App::get()->path('fileversions/lastsave.txt'), (string)time());
        self::json(['ok' => true, 'imported' => $n, 'columns' => $columns]);
    }

    /** One status for all the records the list shows: the status chosen and the search say which. */
    private static function recordsStatus(array $in): void
    {
        self::requireFormdata();
        $db = App::get()->db();
        $form = (string)($in['form'] ?? ''); $to = (int)($in['to'] ?? 0);
        if ($form === '' || !in_array($to, [1, 2, 3, 4, 5, 7], true)) self::fail('Choose a status.');
        $where = 'formname=?'; $args = [$form];
        if (($in['status'] ?? '') !== '') { $where .= ' AND status=?'; $args[] = (int)$in['status']; } else $where .= ' AND status IN (1,2,3,4)';
        $rows = $db->all("SELECT * FROM formdata WHERE $where", $args);
        $q = trim((string)($in['find'] ?? ''));
        if ($q !== '') {
            $words = preg_split('/\s+/u', mb_strtolower($q, 'UTF-8'), -1, PREG_SPLIT_NO_EMPTY);
            $rows = array_values(array_filter($rows, static fn($r) => self::recordMatches($r, $words)));
        }
        $rows = array_values(array_filter($rows, static fn($r) => (int)$r['status'] !== 6));      // an earlier version is not a record of its own
        if (!$rows) self::fail('No record is chosen.');
        if ((int)($in['expect'] ?? -1) !== count($rows)) self::fail('The choice of records has changed: ' . count($rows) . ' now. Look at the list again.', 409);
        $ids = implode(',', array_map(static fn($r) => (int)$r['id'], $rows));
        if (!mysql_query("UPDATE formdata SET lastmut='" . time() . "', status='" . $to . "' WHERE id IN ($ids) AND formname='" . mysql_real_escape_string(Text::toCp1252($form)) . "' AND status<>6")) self::fail('The status could not be saved.', 500);
        \trxlog('status ' . $to . ': ' . count($rows) . ' of ' . $form);
        @file_put_contents(App::get()->path('fileversions/lastsave.txt'), (string)time());
        self::json(['ok' => true, 'changed' => count($rows)]);
    }

    /**
     * Erase records for good. Classic u5CMS never removes a record: "deleted" is a status, and an
     * edited record keeps every earlier version. A person's request to have their data removed
     * needs more. This removes the deleted records of a form that the search shows, with all
     * their earlier versions and with the files they uploaded, from the database and the disk.
     * Only records with the status "deleted" can be erased, so erasing always takes two steps.
     */
    private static function recordsErase(array $in): void
    {
        self::requireFormdata();
        if (!App::get()->auth()->may('eraseformdata')) self::fail('Erasing records requires higher admin rights.', 403);
        $db = App::get()->db();
        $form = (string)($in['form'] ?? '');
        if ($form === '') self::fail('No form selected.');
        $rows = $db->all('SELECT * FROM formdata WHERE formname=? AND status=5 ORDER BY id', [$form]);
        $q = trim((string)($in['find'] ?? ''));
        if ($q !== '') {
            $words = preg_split('/\s+/u', mb_strtolower($q, 'UTF-8'), -1, PREG_SPLIT_NO_EMPTY);
            $rows = array_values(array_filter($rows, static fn($r) => self::recordMatches($r, $words)));
        }
        if (!$rows) self::fail('No deleted record is chosen.');
        if ((int)($in['expect'] ?? -1) !== count($rows)) self::fail('The choice of records has changed: ' . count($rows) . ' now. Look at the list again.', 409);
        // Every earlier version: an edit gives the old row a new number and writes that number, in parentheses, into the new row.
        $ids = []; $queue = $rows; $versions = 0;
        while ($queue) {
            $r = array_shift($queue);
            if (isset($ids[(int)$r['id']])) continue;
            $ids[(int)$r['id']] = $r;
            if (preg_match('/\((\d+)\)/', (string)$r['ip'], $m) && !isset($ids[(int)$m[1]])) {
                $older = $db->one('SELECT * FROM formdata WHERE id=? AND formname=? AND status=6', [(int)$m[1], $form]);
                if ($older) { $queue[] = $older; $versions++; }
            }
        }
        $files = [];
        foreach ($ids as $r) foreach (Dat::record($r) as $v)
            if (preg_match('~(?:^|/)fileversions/useruploads/([^/?#\s]+)$~', Text::decode((string)$v), $m)) $files[$m[1]] = true;
        $list = implode(',', array_keys($ids));
        if (!mysql_query('DELETE FROM formdata WHERE id IN (' . $list . ") AND formname='" . mysql_real_escape_string(Text::toCp1252($form)) . "' AND status IN (5,6)")) self::fail('The records could not be erased.', 500);
        $removed = 0;
        if ($files) {
            // a file that a record which stays still names is kept
            $named = implode("\n", array_column($db->all("SELECT datacsv FROM formdata WHERE datacsv LIKE '%useruploads/%'"), 'datacsv'));
            foreach (array_keys($files) as $file) {
                if (str_contains($named, 'useruploads/' . $file)) continue;
                $path = App::get()->root . '/fileversions/useruploads/' . basename($file);
                if (is_file($path) && @unlink($path)) $removed++;
            }
        }
        App::get()->trxlog('erase formdata ' . $form . ': ' . count($rows) . ' records, ' . $versions . ' versions, ' . $removed . ' files');
        @file_put_contents(App::get()->path('fileversions/lastsave.txt'), (string)time());
        self::json(['ok' => true, 'erased' => count($rows), 'versions' => $versions, 'files' => $removed]);
    }

    /** A message to the senders of a form: see U5\Admin\Mailing. */
    private static function mail(string $what, array $in): void
    {
        self::requireFormdata();
        try { $out = Mailing::{$what}($in); } catch (\InvalidArgumentException $e) { self::fail($e->getMessage()); }
        self::json($out);
    }
    private static function mailing(array $in): void { self::mail('overview', $in); }
    private static function mailJob(array $in): void { self::mail('read', $in); }
    private static function mailSave(array $in): void { self::mail('save', $in); }
    private static function mailDelete(array $in): void { self::mail('delete', $in); }
    private static function mailPreview(array $in): void { self::mail('preview', $in); }
    private static function mailRun(array $in): void { self::mail('run', $in); }

    private static function record(array $in): void
    {
        self::requireFormdata();
        $id = (int)($in['id'] ?? 0);
        if ($id < 1) self::fail('No record selected.');
        if (array_key_exists('status', $in)) {
            $status = (int)$in['status'];
            if ($status < 0 || $status > 9) self::fail('Invalid status.');
            \trxlog('status ' . $status . ': ' . $id);
            if (!mysql_query("UPDATE formdata SET lastmut='" . time() . "', status='" . $status . "' WHERE id='" . $id . "'")) self::fail('The status could not be saved.', 500);
            @file_put_contents(App::get()->path('fileversions/lastsave.txt'), (string)time());
        }
        if (array_key_exists('notes', $in)) {
            $notes = Text::toCp1252(str_replace(';', ',.', (string)$in['notes']));
            if (!mysql_query("UPDATE formdata SET notes='" . mysql_real_escape_string($notes) . "' WHERE id='" . $id . "'")) self::fail('The note could not be saved.', 500);
        }
        self::json(['ok' => true]);
    }

    /** How small screens are served: see U5\Render\Responsive. */
    private static function layoutState(): array
    {
        $db = App::get()->db();
        $template = (string)$db->value("SELECT content_1 FROM resources WHERE name='htmltemplate' AND deleted!=1");
        if (\U5\Render\Layout::useTemplate($template)) return ['mode' => 'template'];
        $css = $db->value("SELECT content_1 FROM resources WHERE name='cssresponsive' AND typ='c' AND deleted=0");
        $d = $css === null ? null : \U5\Render\Responsive::directive((string)$css);
        $script = $db->value("SELECT content_1 FROM resources WHERE name='jsmobilespecific' AND typ='c' AND deleted=0");
        $analysis = null;
        if ($script !== null) {
            $t = \U5\Migrate\MobileScript::translate(Text::fromLegacySafe((string)$script));
            $analysis = ['threshold' => $t->threshold, 'rules' => count($t->rules), 'dropped' => $t->dropped, 'unknown' => $t->unknown, 'stock' => \U5\Migrate\Migrator::isStockMobile($t)];
        }
        if (!$d) return ['mode' => 'classic', 'object' => $css !== null, 'switchable' => false, 'script' => $analysis];
        $forced = (string)App::get()->config->get('u5ng_layout', '') === 'classic';
        return ['mode' => $d['on'] && !$forced ? 'responsive' : 'classic', 'object' => true, 'switchable' => !$forced, 'breakpoint' => $d['breakpoint'], 'script' => $analysis];
    }

    /** Switches the responsive layout on or off by rewriting the first line of cssresponsive (an ordinary, versioned save). */
    private static function layout(array $in): void
    {
        if (!App::get()->auth()->may('css')) self::fail('Code objects require higher admin rights.', 403);
        $row = App::get()->db()->one("SELECT content_1, lastmut FROM resources WHERE name='cssresponsive' AND typ='c' AND deleted=0");
        $css = Text::fromLegacySafe((string)($row['content_1'] ?? ''));
        if (!$row || !\U5\Render\Responsive::directive($css)) self::fail('The object cssresponsive with its first line "u5ng-responsive: on|off" is missing. Supply r/runonce.php and sign in to create it.', 404);
        $state = !empty($in['enable']) ? 'on' : 'off';
        $css = preg_replace('~(u5ng-responsive:\s*)(on|off)~i', '${1}' . $state, $css, 1);
        self::save(['name' => 'cssresponsive', 'fields' => ['content_1' => $css], 'lastmut' => (int)$row['lastmut'], 'force' => true]);
    }

    /** Replaces the rules in cssresponsive by a fresh translation of the mobile script (an ordinary, versioned save). */
    private static function retranslate(array $in): void
    {
        if (!App::get()->auth()->may('css')) self::fail('Code objects require higher admin rights.', 403);
        $row = App::get()->db()->one("SELECT lastmut FROM resources WHERE name='cssresponsive' AND typ='c' AND deleted=0");
        if (!$row) self::fail('The object cssresponsive is missing. Supply r/runonce.php and sign in to create it.', 404);
        $r = \U5\Migrate\Migrator::translateAgain();
        if ($r['css'] === null) self::fail($r['detail'] !== '' ? $r['detail'] : 'There is nothing to translate.', 409);
        self::save(['name' => 'cssresponsive', 'fields' => ['content_1' => $r['css']], 'lastmut' => (int)$row['lastmut'], 'force' => true]);
    }

    private static function cleanUrls(array $in): void
    {
        if (!App::get()->auth()->isSuperAdmin()) self::fail('Requires higher admin rights.', 403);
        $r = CleanUrls::set(App::get(), !empty($in['enable']));
        self::json(['ok' => $r['ok'], 'message' => $r['message'], 'enabled' => CleanUrls::enabled(App::get()->root)], $r['ok'] ? 200 : 409);
    }
}
