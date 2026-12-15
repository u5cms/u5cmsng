<?php
namespace U5;

/** Character handling shared by the renderer, the backend and the migrations. */
final class Text
{
    /** Unicode code points that Windows-1252 represents in 0x80..0x9F. */
    private const CP1252_HIGH = [
        0x20AC, 0x201A, 0x0192, 0x201E, 0x2026, 0x2020, 0x2021, 0x02C6, 0x2030, 0x0160, 0x2039, 0x0152,
        0x017D, 0x2018, 0x2019, 0x201C, 0x201D, 0x2022, 0x2013, 0x2014, 0x02DC, 0x2122, 0x0161, 0x203A,
        0x0153, 0x017E, 0x0178,
    ];

    /**
     * Escape like the legacy ehtml(): named HTML 4.01 entities, but an already
     * stored numeric reference (&#8364;) survives unescaped.
     */
    public static function ehtml(?string $s): string
    {
        return str_replace('&amp;#', '&#', htmlentities((string)$s, ENT_COMPAT | ENT_HTML401 | ENT_SUBSTITUTE, 'UTF-8'));
    }

    /** htmlspecialchars for attribute values and plain output. */
    public static function h(?string $s): string
    {
        return htmlspecialchars((string)$s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
    }

    public static function decode(?string $s): string
    {
        return html_entity_decode((string)$s, ENT_COMPAT | ENT_HTML401, 'UTF-8');
    }

    public static function inCp1252(int $cp): bool
    {
        if ($cp < 0x80) return true;
        if ($cp >= 0xA0 && $cp <= 0xFF) return true;
        return in_array($cp, self::CP1252_HIGH, true);
    }

    /**
     * Replace every character that Windows-1252 cannot represent with a
     * numeric character reference - exactly what browsers submitted to the
     * Windows-1252 pages of earlier releases. Invalid UTF-8 is treated as
     * Windows-1252 bytes.
     */
    public static function legacySafe(string $s): string
    {
        if ($s === '' || !preg_match('/[^\x00-\x7F]/', $s)) return $s;
        if (!mb_check_encoding($s, 'UTF-8')) $s = mb_convert_encoding($s, 'UTF-8', 'Windows-1252');
        return preg_replace_callback('/[^\x00-\x7F]/u', static function ($m) {
            $cp = mb_ord($m[0], 'UTF-8');
            return self::inCp1252($cp) ? $m[0] : '&#' . $cp . ';';
        }, $s);
    }

    /**
     * Inverse of legacySafe() for editing: show &#NNN; references of characters
     * that Windows-1252 lacks as the characters themselves. Only the canonical
     * decimal form that legacySafe() writes is decoded, so loading and saving
     * a text without changing it reproduces every stored byte. References to
     * characters Windows-1252 has (&#91; for a bracket, &#8364;) stay as typed.
     */
    public static function fromLegacySafe(string $s): string
    {
        if (!str_contains($s, '&#')) return $s;
        return preg_replace_callback('/&#([1-9][0-9]{2,6});/', static function ($m) {
            $cp = (int)$m[1];
            if ($cp < 0xA0 || $cp > 0x10FFFF || ($cp >= 0xD800 && $cp <= 0xDFFF) || self::inCp1252($cp)) return $m[0];
            return mb_chr($cp, 'UTF-8');
        }, $s);
    }

    /** UTF-8 -> Windows-1252 bytes (unrepresentable characters as &#NNN;). */
    public static function toCp1252(string $s): string
    {
        return mb_convert_encoding(self::legacySafe($s), 'Windows-1252', 'UTF-8');
    }

    public static function fromCp1252(string $s): string
    {
        if (mb_check_encoding($s, 'UTF-8') && !preg_match('/[\x80-\x9F]/', $s) && preg_match('/[\xC2-\xF4][\x80-\xBF]/', $s)) {
            return $s; // already UTF-8 (e.g. output produced by NG helpers inside page PHP)
        }
        return mb_convert_encoding($s, 'UTF-8', 'Windows-1252');
    }

    /** Legacy def(): the current language's value, otherwise the first non-blank one. */
    public static function pick(array $values, int $slot)
    {
        $values = array_values($values) + ['', '', '', '', ''];
        $cur = $values[$slot - 1] ?? '';
        if (trim((string)$cur) !== '') return $cur;
        foreach ($values as $v) if (trim((string)$v) !== '') return $v;
        return $values[0] ?? '';
    }

    /** Field values of a resource row for one of the five language slots. */
    public static function field(array $row, string $field, int $slot)
    {
        return self::pick([
            $row[$field . '_1'] ?? '', $row[$field . '_2'] ?? '', $row[$field . '_3'] ?? '',
            $row[$field . '_4'] ?? '', $row[$field . '_5'] ?? '',
        ], $slot);
    }

    /** Resource names: the legacy alphabet (letters, digits, ! and the special _ names). */
    public static function isValidName(string $name): bool
    {
        return (bool)preg_match('/^!?[A-Za-z0-9][A-Za-z0-9_!\-]{0,120}$/', $name);
    }
}
