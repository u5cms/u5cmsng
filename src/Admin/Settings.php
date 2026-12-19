<?php
namespace U5\Admin;

use U5\App;

/**
 * The settings of the site as they are in force, for the System view.
 *
 * A site is configured in config.php: plain assignments, each below a comment
 * that says what it does. An administrator who wants to know why the site
 * behaves as it does should not have to open that file on the server. This
 * class reads the names and their comments from config.php.sample (what a
 * setting means, and its value as supplied) and from config.php (which
 * settings this site states), and gives each its value in the running program.
 *
 * Nothing that opens a door is ever handed out: passwords, salts, keys,
 * secrets, user names and hosts are left out by name, and so is every value
 * that is not a plain number or word.
 */
final class Settings
{
    private const HIDDEN = '/^(password|username|host|db|fbappid)$|salt|secret|token|nonce|sitekey|sourcekey|apikey|credential|mockauth|configdir/i';

    /** The plain assignments of a settings file: name => [value as written, comment]. */
    private static function read(string $file): array
    {
        $out = []; $comment = '';
        foreach (preg_split('/\r\n|\n|\r/', (string)@file_get_contents($file)) as $line) {
            $t = trim($line);
            if ($t === '') { $comment = ''; continue; }
            if (str_starts_with($t, '//')) { if (!preg_match('/^\/\/\s*\$[A-Za-z_]/', $t)) $comment = trim($comment . ' ' . trim(substr($t, 2))); continue; }
            // what follows // on the line of an assignment explains it, and may itself name settings: it is not read as assignments
            $code = $t; $after = '';
            if (preg_match('/^((?:[^\'"\/]|\'(?:[^\'\\\\]|\\\\.)*\'|"(?:[^"\\\\]|\\\\.)*"|\/(?!\/))*)\/\/(.*)$/', $t, $cut)) { $code = $cut[1]; $after = trim($cut[2]); }
            if (!preg_match_all('/\$([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(\'(?:[^\'\\\\]|\\\\.)*\'|"(?:[^"\\\\$]|\\\\.)*"|-?[0-9]+(?:\.[0-9]+)?|true|false)\s*;/i', $code, $all, PREG_SET_ORDER)) continue;
            foreach ($all as $m) {
                $v = $m[2];
                if ($v[0] === "'" || $v[0] === '"') $v = stripcslashes(substr($v, 1, -1));
                $out[$m[1]] = ['value' => $v, 'comment' => trim($comment . ($after !== '' ? ($comment !== '' ? ' — ' : '') . $after : ''))];
            }
        }
        return $out;
    }

    private static function shown($value): ?string
    {
        if (is_bool($value)) return $value ? 'true' : 'false';
        if (is_int($value) || is_float($value)) return (string)$value;
        if (is_string($value) && strlen($value) <= 200 && !preg_match('/[\x00-\x08\x0B-\x1F]/', $value)) return $value;
        return null;
    }

    public static function overview(): array
    {
        $app = App::get();
        $supplied = self::read($app->path('config.php.sample'));
        $file = getenv('U5NG_CONFIG') ?: $app->path('config.php');
        $stated = self::read($file);
        if (is_file($app->path('config.ng.php'))) $stated += self::read($app->path('config.ng.php'));
        $out = []; $differ = 0;
        foreach (array_keys($supplied + $stated) as $name) {
            if (preg_match(self::HIDDEN, $name)) continue;
            $here = array_key_exists($name, $GLOBALS) ? self::shown($GLOBALS[$name]) : null;
            $asSupplied = isset($supplied[$name]) ? $supplied[$name]['value'] : null;
            if ($here === null && !array_key_exists($name, $GLOBALS) && $asSupplied !== null) $here = $asSupplied;      // not stated here: the program's own default applies
            if ($here === null) continue;
            $changed = $asSupplied === null || (string)$asSupplied !== $here;
            if ($name === 'mymail') $changed = stripos($here, 'YOURPROVIDER.TLD') === false;
            if ($changed) $differ++;
            $out[] = ['name' => $name, 'value' => $here, 'supplied' => $asSupplied, 'changed' => $changed,
                'stated' => isset($stated[$name]), 'about' => mb_substr((string)($supplied[$name]['comment'] ?? ''), 0, 400, 'UTF-8')];
        }
        usort($out, static fn($a, $b) => strcasecmp($a['name'], $b['name']));
        return ['ok' => true, 'settings' => $out, 'differ' => $differ, 'sample' => (bool)$supplied];
    }
}
