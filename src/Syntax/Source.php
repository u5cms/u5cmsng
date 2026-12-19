<?php
namespace U5\Syntax;

use U5\App;
use U5\Text;

/**
 * The texts of a site in the NG notation (table u5ng_source).
 *
 * A text is written in the NG notation. What the columns content_1..5 of
 * "resources" hold is its compiled form, the classic notation, which the
 * renderer, the classic components and the code of a site read as before.
 * Every save through NG writes both. If the compiled form was changed by
 * something else (the classic backend, Rename, a script), the fingerprint no
 * longer matches and the NG text is derived from the compiled form again.
 */
final class Source
{
    public const TABLE = 'u5ng_source';
    /** Raised when a form of the notation changes its meaning: stored NG texts are then derived again from the compiled texts. */
    public const VERSION = 2;
    private static ?Converter $converter = null;
    private static ?bool $on = null;

    /** Is the site written in the NG notation? */
    public static function on(App $app): bool
    {
        if (self::$on === null) {
            try {
                self::$on = $app->db()->tableExists(self::TABLE) && $app->db()->value("SELECT v FROM u5ng_meta WHERE k='notation'") === 'ng';
                // An update brought a newer notation and its step has not run yet: derive everything again now.
                if (self::$on && (string)$app->db()->value("SELECT v FROM u5ng_meta WHERE k='source_version'") !== (string)self::VERSION) self::sync($app);
            } catch (\Throwable $e) { self::$on = false; }
        }
        return self::$on;
    }

    public static function forget(): void { self::$on = null; self::$converter = null; }

    public static function converter(App $app): Converter
    {
        return self::$converter ??= Converter::forSite($app);
    }

    public static function createTable(App $app): void
    {
        $app->db()->exec('CREATE TABLE IF NOT EXISTS ' . self::TABLE . ' (
            name VARCHAR(190) NOT NULL, slot TINYINT NOT NULL, source LONGTEXT NOT NULL, compiled CHAR(40) NOT NULL,
            PRIMARY KEY (name, slot)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin');
    }

    /** The classic text as an editor shows it: characters, line ends as \n. */
    public static function classic(?string $stored): string
    {
        return str_replace("\r\n", "\n", Text::fromLegacySafe((string)$stored));
    }

    /** The NG text of one field of an object, given what is stored in its content column. */
    public static function read(App $app, string $name, int $slot, ?string $stored): string
    {
        $classic = self::classic($stored);
        if ($classic === '') return '';
        $row = $app->db()->one('SELECT source, compiled FROM ' . self::TABLE . ' WHERE name=? AND slot=?', [$name, $slot]);
        if ($row && $row['compiled'] === sha1($classic)) return (string)$row['source'];
        return self::converter($app)->toNg($classic);
    }

    /** Remember the NG text that was compiled into what is now stored. */
    public static function write(App $app, string $name, int $slot, string $ng, ?string $stored): void
    {
        $classic = self::classic($stored);
        if ($classic === '') { $app->db()->exec('DELETE FROM ' . self::TABLE . ' WHERE name=? AND slot=?', [$name, $slot]); return; }
        $app->db()->exec('REPLACE INTO ' . self::TABLE . ' (name, slot, source, compiled) VALUES (?,?,?,?)', [$name, $slot, str_replace("\r\n", "\n", $ng), sha1($classic)]);
    }

    /**
     * After a rename: the texts of other objects that referred to the old name. The rename has
     * changed their stored form, so their typed texts no longer match it and would be derived anew -
     * which keeps every reference right but loses what cannot be derived (a form written as field
     * lines comes back as HTML). Instead the name is changed in the typed text, and the result is
     * kept only if it compiles to exactly what the rename stored. Three readings of "a reference"
     * are tried, the widest first; a text none of them explains is left to be derived, as before.
     * @return int the number of typed texts that followed
     */
    public static function follow(App $app, string $from, string $to): int
    {
        if ($from === '' || $from === $to) return 0;
        $db = $app->db(); $conv = self::converter($app); $followed = 0;
        $name = preg_quote($from, '/');
        $word = '/(?<![A-Za-z0-9!])' . $name . '(?![A-Za-z0-9])/';
        $readings = [
            $word,                                                                                              // every occurrence as a word
            '/[\[|:=\/({"\']\s?\K' . $name . '(?![A-Za-z0-9])|(?<![A-Za-z0-9!])' . $name . '(?=[\]|&"\'\/_})?#])/',     // beside the signs of a reference or an address
            '/(?<=\[\[|\[|\||= )' . $name . '(?=[\]|?#\n]|$)/m',                                               // in the notation only
        ];
        foreach ($db->all('SELECT name, slot, source, compiled FROM ' . self::TABLE . ' WHERE source LIKE ?', ['%' . addcslashes($from, '%_\\') . '%']) as $row) {
            $slot = (int)$row['slot'];
            if ($slot < 1 || $slot > 5) continue;
            $stored = $db->one('SELECT content_' . $slot . ' AS c FROM resources WHERE name=? AND deleted!=1', [(string)$row['name']]);
            if (!$stored) continue;
            $classic = self::classic($stored['c']);
            if ($classic === '' || $row['compiled'] === sha1($classic)) continue;        // untouched by the rename
            foreach ($readings as $reading) {
                $candidate = preg_replace($reading, $to, (string)$row['source']);
                if (!is_string($candidate) || $candidate === $row['source']) continue;
                try { $compiled = str_replace("\r\n", "\n", $conv->toClassic($candidate)); } catch (\Throwable $e) { continue; }
                if ($compiled !== $classic) continue;
                $db->exec('UPDATE ' . self::TABLE . ' SET source=?, compiled=? WHERE name=? AND slot=?', [$candidate, sha1($classic), (string)$row['name'], $slot]);
                $followed++;
                break;
            }
        }
        return $followed;
    }

    /**
     * Bring the store in line with the compiled texts: derive what is missing or
     * out of date, drop what no longer has an object.
     * @return array{texts:int, derived:int, kept:int, remainder:array<int,string>}
     */
    public static function sync(App $app): array
    {
        $db = $app->db(); $conv = self::converter($app);
        $version = null;
        try { $version = $db->value("SELECT v FROM u5ng_meta WHERE k='source_version'"); } catch (\Throwable $e) {}
        if ((string)$version !== (string)self::VERSION) {
            $db->exec('DELETE FROM ' . self::TABLE);
            try { $db->exec('REPLACE INTO u5ng_meta (k, v) VALUES (?,?)', ['source_version', (string)self::VERSION]); } catch (\Throwable $e) {}
        }
        $have = [];
        foreach ($db->all('SELECT name, slot, source, compiled FROM ' . self::TABLE) as $r) $have[$r['name'] . "\n" . $r['slot']] = $r;
        $out = ['texts' => 0, 'derived' => 0, 'kept' => 0, 'remainder' => []];
        $seen = [];
        foreach ($db->all("SELECT name, typ, content_1, content_2, content_3, content_4, content_5 FROM resources WHERE deleted!=1 AND typ!='c' ORDER BY name") as $r) {
            $name = (string)$r['name'];
            for ($i = 1; $i <= 5; $i++) {
                $classic = self::classic($r['content_' . $i]);
                if ($classic === '') continue;
                $out['texts']++; $key = $name . "\n" . $i; $seen[$key] = true;
                if (isset($have[$key]) && $have[$key]['compiled'] === sha1($classic)) { $ng = (string)$have[$key]['source']; $out['kept']++; }
                else {
                    $ng = $conv->toNg($classic);
                    $db->exec('REPLACE INTO ' . self::TABLE . ' (name, slot, source, compiled) VALUES (?,?,?,?)', [$name, $i, $ng, sha1($classic)]);
                    $out['derived']++;
                }
                if (preg_match('/^:{3,}classic$/m', $ng)) $out['remainder'][] = $name . ($i > 1 ? ' (' . $i . ')' : '');
            }
        }
        foreach ($have as $key => $r) if (!isset($seen[$key])) $db->exec('DELETE FROM ' . self::TABLE . ' WHERE name=? AND slot=?', [$r['name'], $r['slot']]);
        return $out;
    }
}
