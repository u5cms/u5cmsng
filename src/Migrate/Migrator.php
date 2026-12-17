<?php
namespace U5\Migrate;

use U5\App;
use U5\Db;

/**
 * u5CMS NG migrations, run by r/runonce.php after the classic schema upgrade.
 *
 * Rules:
 *  - Every step inspects the actual state and is safe to repeat; supplying
 *    runonce.php again with a later package changes nothing that is current.
 *  - Stored business data is never rewritten. The utf8mb3 -> utf8mb4
 *    conversion keeps every stored byte (the encodings are identical for the
 *    characters utf8mb3 can hold); tables in an unexpected state are left
 *    alone and reported.
 *  - A step that fails is recorded and the remaining steps continue.
 *
 * The outcome is kept in u5ng_meta ("update_report") and shown in the backend.
 */
final class Migrator
{
    /** Tables of the classic schema that may be converted. */
    public const CORE_TABLES = [
        'accounts', 'formdata', 'inserts', 'intranetmembers', 'intranetmembers_log', 'intranetsalt', 'languages',
        'loginattempts', 'loginglobals', 'mailing', 'mailingcron', 'resources', 'resources_log', 'sizes',
        'titlefixum', 'trxlog',
    ];

    private App $app;
    private Db $db;
    private array $steps = [];

    private function __construct(App $app)
    {
        $this->app = $app;
        $this->db = $app->db();
    }

    /** Before the classic upgrade: all syntax rows as they are now. */
    public static function snapshotInserts(): array
    {
        $db = App::get()->db();
        return $db->tableExists('inserts') ? $db->all('SELECT * FROM inserts ORDER BY id') : [];
    }

    public static function run(array $state = []): array
    {
        @set_time_limit(0);
        @ignore_user_abort(true);
        $m = new self(App::get());
        $lock = 'u5ng_migrate_' . $m->app->config->get('db');
        if (!(int)$m->db->value('SELECT GET_LOCK(?, 0)', [$lock])) {
            return ['version' => U5NG_VERSION, 'time' => time(), 'steps' => [['id' => 'lock', 'status' => 'skipped', 'detail' => 'Another update is running.']]];
        }
        try {
            $m->step('journal', fn() => $m->journal());
            $m->step('base-line', fn() => $m->baseLine());
            $m->step('custom-syntax', fn() => $m->restoreInserts($state['custom_inserts'] ?? []));
            $m->step('database-utf8mb4-innodb', fn() => $m->convertDatabase());
            $m->step('code-exports', fn() => $m->repairExports());
            $m->step('responsive-layout', fn() => $m->responsiveLayout());
            $m->step('syntax', fn() => $m->syntax());
            $m->step('inventory', fn() => $m->inventory());
            foreach ($state['errors'] ?? [] as $e) $m->steps[] = ['id' => 'pre', 'status' => 'error', 'detail' => $e];
            $report = ['version' => U5NG_VERSION, 'time' => time(), 'steps' => $m->steps];
            $m->step('version', function () use ($m, &$report) {
                $previous = $m->meta('version');
                $m->setMeta('version', U5NG_VERSION);
                if ($previous === null) $m->setMeta('installed', (string)time());
                $m->app->trxlog('update to u5CMS NG ' . U5NG_VERSION, (string)($_SERVER['PHP_AUTH_USER'] ?? ''));
                return $previous === null ? 'First u5CMS NG update of this installation.' : 'Previous version: ' . $previous;
            });
            $report['steps'] = $m->steps;
            try { $m->setMeta('update_report', json_encode($report, JSON_UNESCAPED_UNICODE | JSON_INVALID_UTF8_SUBSTITUTE)); } catch (\Throwable $e) {}
            return $report;
        } finally {
            try { $m->db->value('SELECT RELEASE_LOCK(?)', [$lock]); } catch (\Throwable $e) {}
        }
    }

    private function step(string $id, callable $fn): void
    {
        $t = microtime(true);
        try {
            $detail = $fn();
            $status = is_array($detail) ? ($detail['status'] ?? 'ok') : 'ok';
            $entry = ['id' => $id, 'status' => $status, 'detail' => is_array($detail) ? ($detail['detail'] ?? '') : (string)$detail];
            if (is_array($detail) && isset($detail['data'])) $entry['data'] = $detail['data'];
        } catch (\Throwable $e) {
            $entry = ['id' => $id, 'status' => 'error', 'detail' => $e->getMessage()];
            error_log('u5CMS NG migration ' . $id . ': ' . $e->getMessage());
        }
        $entry['seconds'] = round(microtime(true) - $t, 3);
        $this->steps[] = $entry;
        try {
            if ($this->db->tableExists('u5ng_migrations')) {
                $this->db->exec('REPLACE INTO u5ng_migrations (id, applied_at, status, detail) VALUES (?,?,?,?)',
                    [$id, time(), $entry['status'], mb_substr((string)$entry['detail'], 0, 60000, 'UTF-8')]);
            }
        } catch (\Throwable $e) { /* the journal is informational */ }
    }

    // ------------------------------------------------------------ steps

    private function journal(): string
    {
        $this->db->exec('CREATE TABLE IF NOT EXISTS u5ng_migrations (
            id VARCHAR(80) NOT NULL PRIMARY KEY, applied_at INT NOT NULL, status VARCHAR(20) NOT NULL, detail MEDIUMTEXT
          ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci');
        $this->db->exec('CREATE TABLE IF NOT EXISTS u5ng_meta (
            k VARCHAR(80) NOT NULL PRIMARY KEY, v MEDIUMTEXT
          ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci');
        return 'Journal tables are present.';
    }

    /**
     * NG builds on the stable classic 12.10 line. The development lines V14-V17
     * rename code objects (base!css, htmltemplate!html) and add modules that
     * this tree does not contain; such an installation is reported.
     */
    private function baseLine(): array
    {
        $typed = (int)$this->db->value("SELECT COUNT(*) FROM resources WHERE typ='c' AND deleted!=1 AND name REGEXP '![a-z]+$'");
        $files = array_filter(['codeassets.inc.php', 'search-core.inc.php', 'oidc.inc.php', 'render/markup.inc.php'], fn($f) => is_file($this->app->path($f)));
        if (!$typed && !$files) return ['status' => 'ok', 'detail' => 'Installation of the stable line.'];
        return ['status' => 'warning', 'detail' => 'This installation carries features of a development line (V14-V17): '
            . ($typed ? $typed . ' typed code objects' : '') . ($typed && $files ? ', ' : '') . implode(', ', $files)
            . '. u5CMS NG is built on classic u5CMS 12.10.48 and does not include those modules; check the backend for code objects and restore the matching release if they are needed.'];
    }

    public function meta(string $k): ?string
    {
        try { $v = $this->db->value('SELECT v FROM u5ng_meta WHERE k=?', [$k]); } catch (\Throwable $e) { return null; }
        return $v === null ? null : (string)$v;
    }

    public function setMeta(string $k, string $v): void
    {
        $this->db->exec('REPLACE INTO u5ng_meta (k, v) VALUES (?,?)', [$k, $v]);
    }

    /**
     * The texts of the site in the NG notation. Each text is converted and checked by converting it back; the
     * columns of "resources" keep the classic form the renderer and the classic components read, unchanged.
     * A site an administrator has set back to the classic notation stays there.
     */
    private function syntax(): array
    {
        \U5\Syntax\Source::createTable($this->app);
        \U5\Syntax\Source::forget();
        $r = \U5\Syntax\Source::sync($this->app);
        $notation = $this->meta('notation');
        if ($notation === null) { $this->setMeta('notation', 'ng'); $notation = 'ng'; }
        \U5\Syntax\Source::forget();
        $n = count($r['remainder']);
        $detail = $r['texts'] . ' texts are in the NG notation (' . $r['derived'] . ' converted now, ' . $r['kept'] . ' as written before); each converts back to its stored form exactly. '
            . ($n === 0 ? 'No text keeps a part in the classic notation.' : $n . ' keep a part in a :::classic block: ' . implode(', ', array_slice($r['remainder'], 0, 40)) . ($n > 40 ? ' ...' : '') . '.')
            . ($notation === 'ng' ? '' : ' The backend is set to edit in the classic notation.');
        return ['status' => 'ok', 'detail' => $detail, 'data' => ['texts' => $r['texts'], 'remainder' => $r['remainder'], 'notation' => $notation]];
    }

    /** Re-add syntax rows the site defined itself (opening token unknown to the canonical set). */
    private function restoreInserts(array $before): array
    {
        if (!$before) return ['status' => 'ok', 'detail' => 'No earlier syntax rows to compare.'];
        $now = $this->db->all('SELECT source1, source2 FROM inserts');
        $known = [];
        foreach ($now as $r) $known[(string)$r['source1'] . "\x00" . (string)$r['source2']] = true;
        $restored = [];
        foreach ($before as $r) {
            $key = (string)$r['source1'] . "\x00" . (string)$r['source2'];
            if (isset($known[$key]) || trim((string)$r['source1']) === '') continue;
            $this->db->exec('INSERT INTO inserts (cat, human, source1, target1, source2, target2, betweensources, betweentargets, insstring, ischaracter, isblockelement) VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                [$r['cat'], $r['human'], $r['source1'], $r['target1'], $r['source2'], $r['target2'], $r['betweensources'], $r['betweentargets'], $r['insstring'], $r['ischaracter'], $r['isblockelement']]);
            $known[$key] = true;
            $restored[] = (string)$r['source1'];
        }
        return ['status' => 'ok', 'detail' => $restored ? 'Kept site-specific syntax definitions: ' . implode(' ', $restored) : 'No site-specific syntax definitions.', 'data' => $restored];
    }

    /**
     * MyISAM/utf8mb3 -> InnoDB/utf8mb4_general_ci for the classic tables.
     * Only tables in the expected classic state are touched, after a backup.
     */
    private function convertDatabase(): array
    {
        $cfg = $this->app->config;
        if ((string)$cfg->get('u5ng_convert_database', 'yes') === 'no') {
            return ['status' => 'skipped', 'detail' => "Disabled by \$u5ng_convert_database='no'."];
        }
        if (!(int)$this->db->value("SELECT COUNT(*) FROM INFORMATION_SCHEMA.ENGINES WHERE ENGINE='InnoDB' AND SUPPORT IN ('YES','DEFAULT')")) {
            return ['status' => 'skipped', 'detail' => 'InnoDB is not available on this database server.'];
        }
        $todo = [];
        $notes = [];
        $bytes = 0;
        foreach (self::CORE_TABLES as $t) {
            $info = $this->db->one('SELECT ENGINE, TABLE_COLLATION, DATA_LENGTH + INDEX_LENGTH AS size FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=?', [$t]);
            if (!$info) continue;
            $collations = array_column($this->db->all('SELECT DISTINCT COLLATION_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=? AND COLLATION_NAME IS NOT NULL', [$t]), 'COLLATION_NAME');
            $collations[] = $info['TABLE_COLLATION'];
            $unexpected = array_diff(array_unique($collations), ['utf8mb3_general_ci', 'utf8_general_ci', 'utf8mb4_general_ci']);
            if ($unexpected) {
                $notes[] = $t . ' left unchanged (collation ' . implode(', ', $unexpected) . ')';
                continue;
            }
            $needEngine = strcasecmp((string)$info['ENGINE'], 'InnoDB') !== 0;
            $needCharset = (bool)array_diff(array_unique($collations), ['utf8mb4_general_ci']);
            if ($needEngine || $needCharset) {
                $todo[$t] = [$needEngine, $needCharset];
                $bytes += (int)$info['size'];
            }
        }
        if (!$todo) return ['status' => 'ok', 'detail' => 'All classic tables already use InnoDB and utf8mb4.' . ($notes ? ' ' . implode('; ', $notes) . '.' : '')];

        $maxMb = (int)$cfg->get('u5ng_convert_database_max_mb', 2048);
        if ($bytes > $maxMb * 1048576) {
            return ['status' => 'skipped', 'detail' => 'The tables hold ' . round($bytes / 1048576) . " MB (limit $maxMb MB, \$u5ng_convert_database_max_mb). Run the conversion from the backend in a quiet window."];
        }
        $backup = $this->backup(array_keys($todo));
        $done = [];
        foreach ($todo as $t => [$needEngine, $needCharset]) {
            try {
                if ($needEngine) $this->db->exec("ALTER TABLE `$t` ENGINE=InnoDB ROW_FORMAT=DYNAMIC");
                if ($needCharset) $this->db->exec("ALTER TABLE `$t` CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci");
                $done[] = $t;
            } catch (\Throwable $e) {
                $notes[] = $t . ' not converted: ' . $e->getMessage();
            }
        }
        return [
            'status' => count($done) === count($todo) ? 'ok' : 'partial',
            'detail' => 'Converted ' . count($done) . ' of ' . count($todo) . ' tables to InnoDB/utf8mb4. Backup: ' . $backup . '.'
                . ($notes ? ' ' . implode('; ', $notes) . '.' : ''),
            'data' => ['converted' => $done, 'backup' => $backup],
        ];
    }

    /** SQL dump of the given tables into the protected fileversions/ directory. */
    public function backup(array $tables): string
    {
        $dir = $this->app->path('fileversions');
        if (!is_dir($dir) || !is_writable($dir)) throw new \RuntimeException('fileversions/ is not writable; no backup, no conversion.');
        $gz = function_exists('gzopen');
        $name = 'u5ng-backup-' . date('Ymd-His') . '-' . bin2hex(random_bytes(4)) . '.sql' . ($gz ? '.gz' : '');
        $path = $dir . '/' . $name;
        $h = $gz ? gzopen($path, 'wb6') : fopen($path, 'wb');
        if (!$h) throw new \RuntimeException('Cannot create the backup file; no conversion.');
        $w = static function (string $s) use ($h, $gz) {
            $n = $gz ? gzwrite($h, $s) : fwrite($h, $s);
            if ($n === false || $n < strlen($s)) throw new \RuntimeException('Cannot write the backup file; no conversion.');
        };
        try {
            $w("-- u5CMS NG backup before the utf8mb4/InnoDB conversion, " . date('c') . "\nSET NAMES utf8mb4;\nSET FOREIGN_KEY_CHECKS=0;\n\n");
            foreach ($tables as $t) {
                $create = $this->db->one("SHOW CREATE TABLE `$t`");
                $w("DROP TABLE IF EXISTS `$t`;\n" . ($create['Create Table'] ?? array_values($create)[1]) . ";\n");
                $st = $this->db->pdo()->query("SELECT * FROM `$t`", \PDO::FETCH_NUM);
                $batch = [];
                $size = 0;
                $flush = function () use (&$batch, &$size, $w, $t) {
                    if ($batch) $w("INSERT INTO `$t` VALUES\n" . implode(",\n", $batch) . ";\n");
                    $batch = [];
                    $size = 0;
                };
                while (($row = $st->fetch()) !== false) {
                    $vals = array_map(fn($v) => $v === null ? 'NULL' : $this->db->quote((string)$v), $row);
                    $line = '(' . implode(',', $vals) . ')';
                    $batch[] = $line;
                    $size += strlen($line);
                    if ($size > 512000) $flush();
                }
                $flush();
                $w("\n");
            }
        } catch (\Throwable $e) {
            $gz ? gzclose($h) : fclose($h);
            @unlink($path);
            throw $e;
        }
        $gz ? gzclose($h) : fclose($h);
        @chmod($path, 0600);
        return 'fileversions/' . $name;
    }

    /**
     * Code exports (r/<name>.css) are written in Windows-1252 by the classic
     * exporter, but visitor pages are UTF-8 now. Exports with non-ASCII
     * characters become UTF-8 with a byte order mark, which browsers honour
     * on UTF-8 and Windows-1252 pages alike (see u5StylesheetBytes()).
     */
    private function repairExports(): string
    {
        require_once $this->app->path('u5admin/stylesheet-query.inc.php');
        $fixed = [];
        foreach ($this->db->all("SELECT name FROM resources WHERE typ='c' AND deleted!=1") as $r) {
            $file = $this->app->path('r/' . $r['name'] . '.css');
            if (!is_file($file) || !is_writable($file)) continue;
            $bytes = (string)file_get_contents($file);
            if (stripos($bytes, '@charset "windows-1252";') === 0) $bytes = ltrim(substr($bytes, 24), "\n");   // alpha builds
            $new = \u5StylesheetBytes($r['name'], $bytes);
            if ($new !== (string)file_get_contents($file) && file_put_contents($file, $new) !== false) $fixed[] = basename($file);
        }
        return $fixed ? 'Re-encoded as UTF-8 with byte order mark: ' . implode(', ', $fixed) : 'Code exports need no change.';
    }

    /** Result of translating the stock mobile script of every release since 12.9.5 (MobileScript::signature()). */
    private const STOCK_MOBILE = '3a5c819dcf1b7e631e42162860c344e2';

    private bool $capture = false;
    private ?string $captured = null;

    /**
     * What the step "responsive-layout" would write for the site as it is now,
     * without writing it: the backend offers this as "Translate again".
     * @return array{status:string,detail:string,css:?string}
     */
    public static function translateAgain(): array
    {
        $m = new self(App::get());
        $m->capture = true;
        $r = $m->responsiveLayout();
        return ['status' => (string)($r['status'] ?? 'ok'), 'detail' => (string)($r['detail'] ?? ''), 'css' => $m->captured];
    }

    public static function isStockMobile(MobileScript $t): bool
    {
        return $t->complete() && $t->signature() === self::STOCK_MOBILE;
    }

    /**
     * Small screens by stylesheet: writes the code object "cssresponsive"
     * from the site's mobile script (see MobileScript). An existing object is
     * never changed. The object's first line switches the layout on or off.
     */
    private function responsiveLayout(): array
    {
        $have = $this->capture ? null : $this->db->one("SELECT content_1, deleted FROM resources WHERE name='cssresponsive' AND deleted!=1");
        if ($have) {
            $d = \U5\Render\Responsive::directive((string)$have['content_1']);
            return ['status' => 'ok', 'detail' => 'The object cssresponsive exists and was not changed (' . ($d && $d['on'] && (int)$have['deleted'] === 0 ? 'responsive layout on' : 'responsive layout off') . ').'];
        }
        $template = (string)$this->db->value("SELECT content_1 FROM resources WHERE name='htmltemplate' AND deleted!=1");
        if (\U5\Render\Layout::useTemplate($template)) return ['status' => 'ok', 'detail' => 'The template declares its own responsive layout; nothing to add.'];
        $script = $this->db->value("SELECT content_1 FROM resources WHERE name='jsmobilespecific' AND typ='c' AND deleted=0");
        $loads = (bool)preg_match('~<script\b[^>]*\bjsmobilespecific\b~i', (string)preg_replace('~<!--.*?-->~s', '', $template));

        $date = date('Y-m-d');
        $head = static fn(string $state, int $bp, string $note) => "/* u5ng-responsive: $state; breakpoint: {$bp}px\n"
            . "   u5CMS NG lays out small screens with this stylesheet and css/u5ng-responsive.css,\n"
            . "   without the script jsmobilespecific. Change \"$state\" to \"" . ($state === 'on' ? 'off' : 'on') . "\" in the line above to "
            . ($state === 'on' ? 'return to the classic mobile script' : 'switch the responsive layout on') . ".\n"
            . "   $note */\n";

        if ($script === null || !$loads) {
            $css = $head('off', 999, "Written by the update on $date. The template does not load the classic mobile script,\n   so the update left small screens as they were.");
            $this->writeCodeObject('cssresponsive', $css . "@media (max-width: 999px) {\n  /* rules of this site for small screens */\n}\n");
            return ['status' => 'ok', 'detail' => 'This site did not use the classic mobile script. The object cssresponsive was created switched off; small screens are unchanged.'];
        }
        $t = MobileScript::translate((string)$script);
        $bp = max(320, $t->threshold - 1);
        if ($t->threshold < 320) {
            $css = $head('off', 999, "Written by the update on $date. jsmobilespecific had the mobile view disabled\n   (u5cmsswitchtowebappifscreennarrowerthan = {$t->threshold}).");
            $this->writeCodeObject('cssresponsive', $css . "@media (max-width: 999px) {\n" . $t->css() . "}\n");
            return ['status' => 'ok', 'detail' => 'The mobile view was disabled in jsmobilespecific. The object cssresponsive was created switched off; small screens are unchanged.'];
        }
        $notes = '';
        if ($t->dropped) $notes .= "\n/* Not carried over, because the navigation bar replaces the former web-app menu:\n   " . implode("\n   ", array_map(static fn($d) => str_replace('*/', '* /', $d), $t->dropped)) . " */\n";
        if (!$t->complete()) {
            $notes .= "\n/* Statements of jsmobilespecific that are not styles and were not translated:\n   " . implode("\n   ", array_map(static fn($d) => str_replace('*/', '* /', $d), $t->unknown)) . " */\n";
            $css = $head('off', $bp, "Written by the update on $date from jsmobilespecific. The script does more than set styles\n   (see the end of this object), so the classic mobile script stays in charge until you switch.");
            $this->writeCodeObject('cssresponsive', $css . "@media (max-width: {$bp}px) {\n" . $t->css() . "}\n" . $notes);
            return ['status' => 'warning', 'detail' => 'jsmobilespecific contains ' . count($t->unknown) . ' statement(s) that are not styles; ' . count($t->rules)
                . ' style rules were translated into the object cssresponsive, which is switched off. The classic mobile script stays active. Review the object and change "off" to "on" in its first line.',
                'data' => $t->unknown];
        }
        if ($t->signature() === self::STOCK_MOBILE && $bp === 999 && is_file($stock = $this->app->path('src/Migrate/stock-cssresponsive.css'))) {
            $css = $head('on', 999, "Written by the update on $date: the stock design of u5CMS.") . file_get_contents($stock);
            $this->writeCodeObject('cssresponsive', $css);
            return ['status' => 'ok', 'detail' => 'Stock mobile script recognised. Small screens are now laid out by the object cssresponsive (responsive layout on, breakpoint 999px); jsmobilespecific is no longer loaded by NG pages.'];
        }
        $css = $head('on', $bp, "Written by the update on $date from the " . count($t->rules) . " style settings of jsmobilespecific.");
        $this->writeCodeObject('cssresponsive', $css . "@media (max-width: {$bp}px) {\n" . $t->css() . "}\n" . $notes);
        return ['status' => 'ok', 'detail' => count($t->rules) . ' style settings of jsmobilespecific were translated into the object cssresponsive (responsive layout on, breakpoint ' . $bp
            . 'px). jsmobilespecific is no longer loaded by NG pages.', 'data' => $t->dropped];
    }

    /** A new code object with its text version and its export in r/. */
    private function writeCodeObject(string $name, string $content): void
    {
        $content = str_replace(["\r\n", "\n"], ["\n", "\r\n"], $content);                 // stored like a browser posts it
        if ($this->capture) { $this->captured = $content; return; }
        $now = time();
        $this->db->exec("DELETE FROM resources WHERE name=? AND deleted=1", [$name]);
        foreach (['resources', 'resources_log'] as $table) {
            $this->db->exec("INSERT INTO $table (name, content_1, logins, hidden, operator, ip, lastmut, deleted, typ) VALUES (?,?,'',0,'u5cms-ng','',?,0,'c')", [$name, $content, $now]);
        }
        require_once $this->app->path('u5admin/stylesheet-query.inc.php');
        $file = $this->app->path('r/' . $name . '.css');
        @file_put_contents($file, \u5StylesheetBytes($name, \u5StylesheetExport($content . ' ', $now, [], [])));
    }

    /** What this installation uses: helps to plan the next steps after an update. */
    private function inventory(): array
    {
        $types = [];
        foreach ($this->db->all('SELECT typ, deleted, COUNT(*) n FROM resources GROUP BY typ, deleted') as $r) {
            $types[$r['typ'] . ($r['deleted'] == 2 ? ' (archived)' : ($r['deleted'] == 1 ? ' (deleted)' : ''))] = (int)$r['n'];
        }
        $like = static fn(string $needle) => "(content_1 LIKE '%$needle%' OR content_2 LIKE '%$needle%' OR content_3 LIKE '%$needle%' OR content_4 LIKE '%$needle%' OR content_5 LIKE '%$needle%')";
        $count = fn(string $needle, string $extra = '') => (int)$this->db->value('SELECT COUNT(*) FROM resources WHERE deleted!=1 ' . $extra . ' AND ' . $like($needle));
        $usage = [
            'pages with PHP ([h:]<?php)' => $count('<?php'),
            'pages with :dat commands' => $count(':dat]'),
            'pages with forms ([fo:])' => $count('[fo:]'),
            'pages with editable records ([mf]/[mfs])' => $count('[mf'),
            'pages with file uploads' => $count('upload"></script>'),
            'pages with HTML sections ([h:])' => $count('[h:]'),
            'intranet objects (!name)' => (int)$this->db->value("SELECT COUNT(*) FROM resources WHERE deleted!=1 AND name LIKE '!%'"),
            'objects with logins' => (int)$this->db->value("SELECT COUNT(*) FROM resources WHERE deleted!=1 AND TRIM(COALESCE(logins,''))!=''"),
            'form records' => (int)$this->db->value('SELECT COUNT(*) FROM formdata'),
            'forms with records' => (int)$this->db->value('SELECT COUNT(DISTINCT formname) FROM formdata'),
        ];
        $langs = $this->db->one('SELECT lan1na, lan2na, lan3na, lan4na, lan5na FROM languages') ?? [];
        return ['status' => 'ok', 'detail' => 'Inventory recorded.', 'data' => ['objects' => $types, 'usage' => $usage, 'languages' => array_values(array_filter($langs, static fn($v) => trim((string)$v) !== ''))]];
    }
}
