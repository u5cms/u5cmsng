<?php
namespace U5\Admin;

use U5\App;
use U5\Text;

/**
 * What a site keeps about itself in its database rather than in config.php:
 * its languages and the phrases it shows in each (the words of the search,
 * of pictures, of a page that is not published), the sizes of pictures and
 * players, and the words that follow every page title.
 *
 * Saving is the classic transaction of each (definelanguages2.php,
 * definesizes2.php, titlefixum2.php, defineloginglobals2.php): one list of fields, written as a whole.
 * This class reads the three, checks a change, and prepares the complete list
 * of fields the transaction expects, in the letters it reads.
 */
final class SiteSettings
{
    public const PHRASES = ['recherche', 'term', 'andhit', 'andhits', 'orhit', 'orhits', 'nohit', 'notpub', 'czoom', 'picsfound', 'morepics'];
    /** The sizes the classic dialog sends; the heights it does not offer are stored as 0 by its transaction. */
    private const SIZES = ['videoplayer_h', 'videoplayer_w', 'audioplayer_h', 'audioplayer_w', 'youtube_h', 'youtube_w', 'smallimgL_h', 'smallimgL_w',
        'smallimgC_w', 'smallimgR_w', 'largeimg_w', 'zoomedimg_h', 'zoomedimg_w', 'scrollingalbum_h', 'scrollingalbum_w'];
    /** What the sign-in page says in each language; the two texts around the form are written in the notation of the site. */
    public const LOGIN = ['logintitle', 'loginintro', 'username', 'password', 'loginbutton', 'loginoutro', 'logout', 'wait'];
    private const LOGIN_TEXTS = ['loginintro', 'loginoutro'];
    private const MAY = ['languages' => 'definelanguages', 'sizes' => 'definesizes', 'title' => 'definetitelfixum', 'login' => 'definelanguages'];

    private static function shown($stored): string
    {
        return Text::fromLegacySafe((string)$stored);
    }

    /** A stored text of the sign-in page as an editor writes it: in the NG notation where the site is written in it. */
    private static function typed(string $stored): string
    {
        $classic = \U5\Syntax\Source::classic($stored);
        return $classic !== '' && \U5\Syntax\Source::on(App::get()) ? \U5\Syntax\Source::converter(App::get())->toNg($classic) : $classic;
    }

    private static function stored(string $typed): string
    {
        $typed = str_replace("\r\n", "\n", $typed);
        return $typed !== '' && \U5\Syntax\Source::on(App::get()) ? \U5\Syntax\Source::converter(App::get())->toClassic($typed) : $typed;
    }

    public static function may(): array
    {
        $auth = App::get()->auth(); $out = [];
        foreach (self::MAY as $what => $area) $out[$what] = $auth->may($area);
        return $out;
    }

    public static function overview(): array
    {
        $db = App::get()->db();
        $l = $db->one('SELECT * FROM languages') ?? []; $s = $db->one('SELECT * FROM sizes') ?? []; $t = $db->one('SELECT * FROM titlefixum') ?? [];
        $languages = ['codes' => [], 'names' => [], 'phrases' => []];
        for ($i = 1; $i <= 5; $i++) { $languages['codes'][] = (string)($l['lan' . $i . 'na'] ?? ''); $languages['names'][] = self::shown($l['lan' . $i . 'name'] ?? ''); }
        foreach (self::PHRASES as $p) for ($i = 1; $i <= 5; $i++) $languages['phrases'][$p][] = self::shown($l[$p . '_' . $i] ?? '');
        $sizes = [];
        foreach (array_merge(self::SIZES, ['tosquare', 'cropedge']) as $k) $sizes[$k] = (int)($s[$k] ?? 0);
        $title = [];
        for ($i = 1; $i <= 5; $i++) $title[] = self::shown($t[(string)$i] ?? '');
        $g = $db->one('SELECT * FROM loginglobals') ?? []; $login = [];
        foreach (self::LOGIN as $f) for ($i = 1; $i <= 5; $i++) $login[$f][] = in_array($f, self::LOGIN_TEXTS, true) ? self::typed((string)($g[$f . '_' . $i] ?? '')) : self::shown($g[$f . '_' . $i] ?? '');
        return ['ok' => true, 'languages' => $languages, 'sizes' => $sizes, 'title' => $title, 'login' => $login, 'may' => self::may()];
    }

    private static function text($value, string $what): string
    {
        $v = is_scalar($value) ? (string)$value : '';
        if (preg_match('/[\x00-\x1F\x7F]/', $v)) throw new \InvalidArgumentException('A line break or control sign in: ' . $what);
        if (mb_strlen($v, 'UTF-8') > 255) throw new \InvalidArgumentException('Longer than 255 signs: ' . $what);
        return $v;
    }

    private static function field(string $name, string $value): string
    {
        return rawurlencode($name) . '=' . rawurlencode(Text::toCp1252($value));
    }

    /** A change, checked, as the complete list of fields of its classic transaction. */
    public static function prepare(string $what, array $in): array
    {
        if (!isset(self::MAY[$what])) throw new \InvalidArgumentException('Unknown settings.');
        $now = self::overview(); $fields = []; $expect = null;
        if ($what === 'languages') {
            $codes = []; $names = [];
            for ($i = 0; $i < 5; $i++) {
                $code = strtolower(trim((string)($in['codes'][$i] ?? $now['languages']['codes'][$i])));
                if ($code !== '' && !preg_match('/^[a-z]{2}$/', $code)) throw new \InvalidArgumentException('A language code is two letters, as in "fr": ' . mb_substr($code, 0, 12, 'UTF-8'));
                if ($code !== '' && in_array($code, $codes, true)) throw new \InvalidArgumentException('The code "' . $code . '" is given twice.');
                $codes[] = $code;
                $names[] = self::text($in['names'][$i] ?? $now['languages']['names'][$i], 'name of language ' . ($i + 1));
            }
            if ($codes[0] === '') throw new \InvalidArgumentException('The first language needs its code: it is the one a visitor gets when a text is missing in another.');
            for ($i = 1; $i < 5; $i++) if ($codes[$i] !== '' && $codes[$i - 1] === '') throw new \InvalidArgumentException('Languages are given one after the other, without a gap before language ' . ($i + 1) . '.');
            for ($i = 0; $i < 5; $i++) if ($codes[$i] !== '' && trim($names[$i]) === '') throw new \InvalidArgumentException('Language "' . $codes[$i] . '" needs the name visitors choose it by.');
            $phrases = [];
            foreach (self::PHRASES as $p) for ($i = 0; $i < 5; $i++) $phrases[$p][$i] = self::text($in['phrases'][$p][$i] ?? $now['languages']['phrases'][$p][$i], $p . ' ' . ($i + 1));
            for ($i = 0; $i < 5; $i++) { $fields[] = self::field('lan' . ($i + 1) . 'na', $codes[$i]); $fields[] = self::field('lan' . ($i + 1) . 'name', $names[$i]); }
            foreach ($phrases as $p => $five) foreach ($five as $i => $v) $fields[] = self::field($p . '_' . ($i + 1), $v);
            $expect = ['codes' => $codes, 'names' => $names, 'phrases' => $phrases];
            $url = 'definelanguages2.php';
        } elseif ($what === 'sizes') {
            $expect = $now['sizes'];
            foreach (self::SIZES as $k) {
                $v = $in[$k] ?? $now['sizes'][$k];
                if (!is_scalar($v) || !preg_match('/^[0-9]{1,5}$/', (string)$v)) throw new \InvalidArgumentException('A size is a whole number of pixels: ' . $k);
                if ((int)$v < 1 && $k !== 'smallimgL_h') throw new \InvalidArgumentException('A size of at least 1 pixel is needed: ' . $k);
                $expect[$k] = (int)$v; $fields[] = self::field($k, (string)(int)$v);
            }
            $square = (int)($in['tosquare'] ?? $now['sizes']['tosquare']) === 1 ? 1 : 0;
            $crop = $in['cropedge'] ?? $now['sizes']['cropedge'];
            if (!is_scalar($crop) || !preg_match('/^[0-9]{1,4}$/', (string)$crop)) throw new \InvalidArgumentException('The crop is a whole number of pixels.');
            $expect['tosquare'] = $square; $expect['cropedge'] = (int)$crop;
            $fields[] = self::field('tosquare', (string)$square); $fields[] = self::field('cropedge', (string)(int)$crop);
            foreach (['smallimgC_h', 'smallimgR_h', 'largeimg_h'] as $k) $expect[$k] = 0;
            $expect = array_intersect_key($expect, $now['sizes']);
            $url = 'definesizes2.php';
        } elseif ($what === 'login') {
            $expect = [];
            foreach (self::LOGIN as $f) for ($i = 0; $i < 5; $i++) {
                $v = $in['login'][$f][$i] ?? $now['login'][$f][$i];
                if (in_array($f, self::LOGIN_TEXTS, true)) {
                    $v = is_scalar($v) ? str_replace("\r\n", "\n", (string)$v) : '';
                    if (preg_match('/[\x00-\x08\x0B\x0C\x0E-\x1F]/', $v) || mb_strlen($v, 'UTF-8') > 20000) throw new \InvalidArgumentException('A text of the sign-in page is too long or holds control signs.');
                    $classic = self::stored($v);
                    $expect[$f][$i] = self::typed(Text::legacySafe($classic));
                    $fields[] = self::field($f . '_' . ($i + 1), str_replace("\n", "\r\n", $classic));
                } else {
                    $expect[$f][$i] = self::text($v, $f . ' ' . ($i + 1)); $fields[] = self::field($f . '_' . ($i + 1), $expect[$f][$i]);
                }
            }
            $url = 'defineloginglobals2.php';
        } else {
            $expect = [];
            for ($i = 0; $i < 5; $i++) { $expect[] = self::text($in['title'][$i] ?? $now['title'][$i], 'title of language ' . ($i + 1)); $fields[] = self::field((string)($i + 1), $expect[$i]); }
            $url = 'titlefixum2.php';
        }
        if (json_encode($expect) === json_encode($what === 'title' ? $now['title'] : $now[$what])) throw new \InvalidArgumentException('Nothing changes.');
        $fields[] = 'u5scrtytknfrfrms=' . sha1(($GLOBALS['username'] ?? '') . ($GLOBALS['password'] ?? '') . ($_SERVER['PHP_AUTH_USER'] ?? '') . ($_SERVER['PHP_AUTH_PW'] ?? '') . date('Ymd'));
        return ['ok' => true, 'url' => '../u5admin/' . $url, 'body' => implode('&', $fields), 'expect' => $expect];
    }
}
