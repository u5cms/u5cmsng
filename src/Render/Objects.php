<?php
namespace U5\Render;

use U5\Text;

/**
 * Renderers for the resource types referenced as [ ... ] in a source:
 * p page, i standard image, f free image, a album, d document, v video/audio,
 * y YouTube, e external link, s special command (dat).
 *
 * The number of colons after the opening bracket selects size and position,
 * exactly as before. The markup produced matches the legacy renderer so that
 * existing site stylesheets keep working.
 */
final class Objects
{
    /** Images: colons => [width size key, box classes, thumbnail width key]. */
    private const IMAGE = [
        5 => ['largeimg_w', 'imgBoxCenter dlCenterLarge'],
        4 => ['largeimg_w', 'imgBoxRight dlCenterLarge'],
        3 => ['smallimgC_w', 'imgBoxCenter dlCenterSmall'],
        2 => ['smallimgR_w', 'imgBoxRight dlRightSmall'],
        1 => ['largeimg_w', 'imgBoxLeft dlCenterLarge'],
        0 => ['smallimgL_w', 'imgBoxLeft dlLeftSmall'],
    ];

    /** YouTube: colons => [width key, height (null = 0.8 * width), classes]. */
    private const YOUTUBE = [
        5 => ['smallimgC_w', null, 'imgBoxCenter dlCenterSmall'],
        4 => ['smallimgR_w', null, 'imgBoxRight dlRightSmall'],
        3 => ['smallimgL_w', null, 'imgBoxLeft dlLeftSmall'],
        2 => ['youtube_w', 'youtube_h', 'imgBoxCenter dlYoutubeLarge'],
        1 => ['youtube_w', 'youtube_h', 'imgBoxRight dlYoutubeLarge'],
        0 => ['youtube_w', 'youtube_h', 'imgBoxLeft dlYoutubeLarge'],
    ];

    /** Albums: colons => [kind, width key, classes, padding]. */
    private const ALBUM = [
        8 => ['thumbs'],
        7 => ['slide', 'largeimg_w', 'imgBoxCenter dlCenterLarge', 7],
        6 => ['slide', 'largeimg_w', 'imgBoxRight dlCenterLarge', 7],
        5 => ['scroll', 'scrollingalbum_w', 'imgBoxCenter dlAlbumLarge'],
        4 => ['slide', 'smallimgC_w', 'imgBoxCenter dlCenterSmall', 5],
        3 => ['slide', 'smallimgR_w', 'imgBoxRight dlRightSmall', 5],
        2 => ['scroll', 'scrollingalbum_w', 'imgBoxLeft dlAlbumLarge'],
        1 => ['slide', 'largeimg_w', 'imgBoxLeft dlCenterLarge', 7],
        0 => ['slide', 'smallimgL_w', 'imgBoxLeft dlLeftSmall', 5],
    ];

    public static function colons(string $piece): int
    {
        return strspn($piece, ':', 1);
    }

    public static function render(Markup $m, array $row, string $piece, string $human, string $query, int $index): ?string
    {
        switch ($row['typ']) {
            case 's': return Dat::special($m, $row['name'], $human);
            case 'p': return self::page($m, $row, $piece, $human, $query);
            case 'i': return self::image($m, $row, $piece);
            case 'd': return self::document($m, $row, $piece, $human);
            case 'f': return self::freeImage($m, $row, $piece);
            case 'v': return self::video($m, $row, $piece, $human);
            case 'y': return self::youtube($m, $row, $piece);
            case 'a': return self::album($m, $row, $piece, $index);
            case 'e': return self::external($m, $row, $human);
        }
        return null;
    }

    private static function linkText(Markup $m, array $row, string $human): string
    {
        $site = $m->app()->site();
        if ($human === '' || $human === 'linktext') $human = Text::ehtml($site->field($row, 'title'));
        if ($human === '' || $human === 'linktext') $human = 'LINK';
        return $human;
    }

    private static function cut(string $human): string
    {
        return ($human !== '' && $human[0] === ':') ? substr($human, 1) : $human;
    }

    private static function mtime(Markup $m, string $rel): string
    {
        $t = @filemtime($m->app()->path($rel));
        return $t === false ? '' : (string)$t;
    }

    // ---------------------------------------------------------------- p

    private static function page(Markup $m, array $row, string $piece, string $human, string $query): string
    {
        $site = $m->app()->site();
        $human = self::linkText($m, $row, $human);
        if ($human === '$$$') return $m->render($site->field($row, 'content'));
        if (!str_contains($piece, '[:')) {
            return '<a href="index.php?c=' . $row['name'] . '&amp;l=' . $site->lang . $query . '">' . $human . '</a>';
        }
        return '<div class="buttonDiv" onclick="location.href=\'index.php?c=' . $row['name'] . '&amp;l=' . $site->lang . '\'" type="button">' . self::cut($human) . '</div>';
    }

    // ---------------------------------------------------------------- i

    private static function image(Markup $m, array $row, string $piece): string
    {
        $app = $m->app();
        $site = $app->site();
        $name = $row['name'];
        $content = $site->field($row, 'content');
        $title = $content !== '' ? 'data-caption="' . rawurlencode($m->render($content)) . '"' : '';
        $alt = $site->field($row, 'title') !== '' ? 'alt="' . Text::ehtml($site->field($row, 'title')) . '"' : '';
        $file = $site->file($name);
        $path = 'r/' . $name . '/' . $file;
        $t = self::mtime($m, $path);
        $c = min(5, self::colons($piece));
        [$wKey, $cls] = self::IMAGE[$c];
        $w = $site->size($wKey);
        $jpgsrc = $app->config->is('recalculateonpagejpgs')
            ? 'thumb.php?w=' . ($w * self::sharp($m)) . '&t=' . $t . '&f=' . $path
            : $path . '?t=' . $t;
        return '<dl style="width:' . $w . 'px" class="' . $cls . '">
                            <dt ' . $title . ' data-fancybox href="thumb.php?h=' . $site->size('zoomedimg_h') . '&w=' . $site->size('zoomedimg_w') . '&t=' . $t . '&f=' . $path . '">
                            <img title="' . Text::ehtml($site->phrase('czoom')) . '" width="' . $w . '" src="' . $jpgsrc . '" ' . $alt . ' />
                            </dt>
                            <dd>' . $m->render($site->field($row, 'desc')) . '</dd>
                            </dl>
';
    }

    private static function sharp(Markup $m): int
    {
        $s = (int)$m->app()->config->get('sharptillnfoldmanualzoom');
        return $s < 1 ? 3 : $s;
    }

    // ---------------------------------------------------------------- d

    private static function document(Markup $m, array $row, string $piece, string $human): string
    {
        $app = $m->app();
        $site = $app->site();
        $desc = $site->field($row, 'desc');
        $title = $desc !== '' ? 'title="' . Text::ehtml($desc) . '"' : '';
        $path = 'r/' . $row['name'] . '/' . $site->file($row['name']);
        $t = self::mtime($m, $path);
        $human = self::linkText($m, $row, $human);
        if (!str_contains($piece, '[:')) {
            $href = ($app->config->notNo('usesessioninsteadofbasicauth') ? 'f.php?f=' : '') . $path . '?t=' . $t;
            return '<a target="_blank" ' . $title . ' href="' . $href . '">' . $human . '</a>';
        }
        return '<div class="buttonDiv" ' . $title . ' onclick="window.open(\'' . $path . '?t=' . $t . '\')">' . self::cut($human) . '</div>';
    }

    // ---------------------------------------------------------------- f

    private static function freeImage(Markup $m, array $row, string $piece): string
    {
        $site = $m->app()->site();
        $style = '';
        if (is_numeric($row['key_1'] ?? null)) $style .= 'width:' . $row['key_1'] . 'px;';
        if (is_numeric($row['key_2'] ?? null)) $style .= 'height:' . $row['key_2'] . 'px;';
        $boxStyle = $imgStyle = $style;
        if (Layout::responsive() && $style !== '') {
            [$boxStyle, $imgStyle] = Layout::freeImageStyles($row['key_1'] ?? null, $row['key_2'] ?? null);
        }
        $t0 = $site->field($row, 'title');
        $title = $t0 !== '' ? 'title="' . Text::ehtml($t0) . '"' : '';
        $alt = $t0 !== '' ? 'alt="' . Text::ehtml($t0) . '"' : '';
        $path = 'r/' . $row['name'] . '/' . $site->file($row['name']);
        $target = $site->field($row, 'content');
        $start = $end = '';
        if ($target !== '') {
            $end = '</a>';
            $start = strpos('x' . $target, '/') > 0
                ? '<a href="' . $target . '" target="_blank">'
                : '<a href="index.php?c=' . $target . '&amp;l=' . $site->lang . '">';
        }
        $c = self::colons($piece);
        $cls = $c >= 2 ? 'freeImgCenter' : ($c === 1 ? 'freeImgRight' : 'freeImgLeft');
        return '<dl class="' . $cls . '" style="' . $boxStyle . '"><dt>' . $start . '<img style="' . $imgStyle . '" ' . $title . ' ' . $alt
            . ' src="' . $path . '?t=' . self::mtime($m, $path) . '" />' . $end . '</dt><dd>'
            . $m->render($site->field($row, 'desc')) . '</dd></dl>';
    }

    // ---------------------------------------------------------------- v

    private static function video(Markup $m, array $row, string $piece, string $human): string
    {
        $app = $m->app();
        $site = $app->site();
        $name = $row['name'];
        $desc = $site->field($row, 'desc');
        $title = $desc !== '' ? 'title="' . Text::ehtml($desc) . '"' : '';
        $files = $site->files($name)['slots'];
        $file = (string)Text::pick($files, $site->slot);
        $session = $app->config->notNo('usesessioninsteadofbasicauth');
        $autoplay = substr($file, 0, 1) === '!' ? 'autoplay' : '';

        if (str_contains($piece, '[:') && !str_contains($piece, '::')) {
            $human = self::linkText($m, $row, $human);
            $path = 'r/' . $name . '/' . $file;
            $href = ($session ? 'f.php?f=' : '') . $path . '?t=' . self::mtime($m, $path);
            return '<a target="_blank" ' . $title . ' href="' . $href . '">' . self::cut($human) . '</a>';
        }

        $ext = strtolower(pathinfo($file, PATHINFO_EXTENSION));
        $c = self::colons($piece);
        $isAudio = ($ext === 'mp3' || $ext === 'ogg');
        $w = $isAudio ? $site->size('audioplayer_w') : $site->size('videoplayer_w');
        $h = $isAudio ? $site->size('audioplayer_h') : $site->size('videoplayer_h');
        $small = [6 => ['smallimgC_w', 'imgBoxCenter dlCenterSmall'], 5 => ['smallimgR_w', 'imgBoxRight dlRightSmall'], 4 => ['smallimgL_w', 'imgBoxLeft dlLeftSmall']];
        $kind = $isAudio ? 'dlAudioLarge' : 'dlVideoLarge';
        $large = [3 => 'imgBoxCenter ' . $kind, 2 => 'imgBoxRight ' . $kind];
        if ($c >= 4) {
            [$k, $cls] = $small[min($c, 6)];
            $w = $site->size($k);
            if (!$isAudio) $h = (int)ceil($w * .8);
        } elseif (isset($large[$c])) {
            $cls = $large[$c];
        } else {
            $cls = 'imgBoxLeft ' . $kind;
        }
        $box = ' style="width:' . $w . 'px" class="' . $cls . '" ';
        $out = '<dl ' . $title . $box . '><dt>';

        $base = (string)Text::pick(array_map(static fn($f) => explode('.', $f)[0], $files), $site->slot);
        $poster = '';
        $posterRel = 'r/v' . $name . '/v' . $base . '.jpg';
        if (is_file($app->path($posterRel))) {
            $poster = 'poster="' . ($session ? 'f.php?f=' : '') . $posterRel . '?t=' . self::mtime($m, $posterRel) . '"';
        }
        if (substr($file, strlen($name) - 1, 1) !== '!') {
            $tag = $isAudio ? 'audio' : 'video';
            $preload = (string)$app->config->get('audiovideopreload') ?: 'none';
            $out .= '<' . $tag . ' preload="' . $preload . '" style="' . Layout::mediaStyle($w, $h, $isAudio ? 'audio' : 'video') . '" ' . $poster . ' controls ' . $autoplay . '>';
            if ($file !== '' && is_file($app->path('r/' . $name . '/' . $file))) {
                $out .= '<source src="r/' . $name . '/' . $file . '" type="' . ($isAudio ? 'audio/mpeg' : 'video/mp4') . '">';
            }
            $ogg = (string)Text::pick(array_map(static fn($f) => str_replace('_', 'o_', str_replace(['.mp3o', '.mp4o'], ['.ogg', '.ogv'], $f . 'o')), $files), $site->slot);
            if ($ogg !== '' && is_file($app->path('r/' . $name . 'o/' . $ogg))) {
                $out .= '<source src="r/' . $name . 'o/' . $ogg . '" type="' . ($isAudio ? 'audio/ogg' : 'video/ogg') . '">';
            }
            $out .= '</' . $tag . '>';
        }
        // The Flash <embed> fallback of earlier releases is intentionally not emitted.
        return $out . '</dt><dd>' . $m->render($site->field($row, 'content')) . '</dd></dl>';
    }

    // ---------------------------------------------------------------- y

    private static function youtube(Markup $m, array $row, string $piece): string
    {
        $app = $m->app();
        $site = $app->site();
        $c = min(5, self::colons($piece));
        [$wKey, $hKey, $cls] = self::YOUTUBE[$c];
        $w = $site->size($wKey);
        $h = $hKey === null ? (int)ceil($w * 0.8) : $site->size($hKey);
        $embed = (string)$app->config->get('videoportalegyoutubeembedurl') ?: '//www.youtube-nocookie.com/embed/';
        return '<dl  style="width:' . $w . 'px" class="' . $cls . '"><dt>
                            <iframe title="YouTube video player" width="' . $w . '" height="' . $h . '" src="' . $embed . $site->field($row, 'desc') . '" frameborder="0" allowfullscreen' . Layout::frameAttributes($w, $h) . '></iframe>
                            </dt>
                            <dd>' . $m->render($site->field($row, 'content')) . '</dd>
                            </dl>
';
    }

    // ---------------------------------------------------------------- a

    private static function albumFiles(Markup $m, string $name): array
    {
        $dir = $m->app()->path('r/' . $name);
        $files = [];
        if (is_dir($dir)) {
            foreach (scandir($dir) ?: [] as $f) {
                if ($f === '' || $f[0] === '.' || str_replace('.', '', $f) === '') continue;
                $files[] = $f;
            }
        }
        sort($files);
        return $files;
    }

    private static function album(Markup $m, array $row, string $piece, int $index): string
    {
        $app = $m->app();
        $site = $app->site();
        $name = $row['name'];
        $t0 = $site->field($row, 'title');
        $alt = $t0 !== '' ? 'alt="' . Text::ehtml($t0) . '"' : '';
        $files = self::albumFiles($m, $name);
        $total = count($files);
        $caption = $site->field($row, 'content');
        $zoom = 'thumb.php?h=' . $site->size('zoomedimg_h') . '&w=' . $site->size('zoomedimg_w');
        $sharp = self::sharp($m);
        $recalc = $app->config->is('recalculateonpagejpgs');
        $lm = $row['lastmut'];
        $desc = $m->render($site->field($row, 'desc'));
        $c = min(8, self::colons($piece));
        $spec = self::ALBUM[$c];
        $link = static function (string $f, int $ia) use ($m, $name, $zoom, $lm, $caption, $files, $index) {
            $t = self::mtime($m, 'r/' . $name . '/' . $f);
            return 'href="' . $zoom . '&t=' . $t . '&s=' . $lm . '&f=r/' . $name . '/' . $f . '" data-caption="'
                . self::caption($m, $caption, $files, $ia) . '" data-fancybox="' . $name . '_' . $index . '"';
        };

        if ($spec[0] === 'thumbs') {
            $out = '<dl class="albumthumbnails"><dt>';
            foreach ($files as $k => $f) {
                $t = self::mtime($m, 'r/' . $name . '/' . $f);
                $src = 'thumb.php?h=' . ($site->size('smallimgL_h') * $sharp) . '&t=' . $t . '&s=' . $lm . '&f=r/' . $name . '/' . $f
                    . '&sq=' . $site->size('tosquare') . '&ed=' . $site->size('cropedge');
                $out .= '<a ' . $link($f, $k + 1) . '><img height="' . $site->size('smallimgL_h') . '" title="' . Text::ehtml($site->phrase('czoom')) . '"  src="' . $src . '" ' . $alt . ' /></a>';
            }
            return $out . '</dt><dd>' . $desc . '</dd></dl>';
        }

        if ($spec[0] === 'scroll') {
            $w = $site->size('scrollingalbum_w');
            $h = $site->size('scrollingalbum_h');
            $out = '<dl style="width:' . $w . 'px" class="' . $spec[2] . '"><dt><div style="height:' . $h . 'px;width:' . $w
                . 'px;overflow-y:hidden;overflow-x:auto;margin-bottom:10px"><table class="albumhorizontal"><tr>';
            foreach ($files as $k => $f) {
                $t = self::mtime($m, 'r/' . $name . '/' . $f);
                $src = $recalc ? 'thumb.php?h=' . ($h * $sharp) . '&t=' . $t . '&s=' . $lm . '&f=r/' . $name . '/' . $f
                               : 'r/' . $name . '/' . $f . '?t=' . $t . '&s=' . $lm;
                $out .= '<td><a ' . $link($f, $k + 1) . '><img height="' . $h . '" title="' . Text::ehtml($site->phrase('czoom')) . '"  src="' . $src . '" ' . $alt . ' /></a></td>';
            }
            return $out . '</tr></table></div></dt><dd>' . $desc . '</dd></dl>';
        }

        [, $wKey, $cls, $pad] = $spec;
        $w = $site->size($wKey);
        $out = '<dl style="width:' . $w . 'px" class="' . $cls . '"><dt>';
        foreach ($files as $k => $f) {
            $first = $k === 0;
            $t = self::mtime($m, 'r/' . $name . '/' . $f);
            $src = $recalc ? 'thumb.php?w=' . ($w * $sharp) . '&t=' . $t . '&s=' . $lm . '&f=r/' . $name . '/' . $f
                           : 'r/' . $name . '/' . $f . '?t=' . $t . '&s=' . $lm;
            $out .= '<a ' . ($first ? '' : 'style="display:none"') . ' ' . $link($f, $k + 1) . '><img title="' . Text::ehtml($site->phrase('morepics'))
                . '"  width="' . $w . '" ' . ($first ? 'src' : 'for') . '="' . $src . '" ' . $alt . ' /></a>';
        }
        return $out . '</dt><dd>Total ' . $total . ' ' . Text::ehtml($site->phrase('picsfound')) . '<div style="padding-top:' . $pad . 'px">' . $desc . '</div></dd></dl>';
    }

    /**
     * Per-image caption (legacy u5xcap): "[ca:][ca]100>>>text[/] ...[:ca]",
     * matched by the number after the underscore of the image file name.
     * A leading # adds an "n/total" counter.
     */
    public static function caption(Markup $m, string $text, array $files, int $ia): string
    {
        $img = $files[$ia - 1] ?? '';
        $parts = explode('_', $img);
        $key = explode('.', $parts[1] ?? '')[0] . '>>>';
        $intro = strpos($text, '[ca:]') > 0 ? explode('[ca:]', $text)[0] : '';
        $outro = strpos($text, '[:ca]') > 0 ? (explode('[:ca]', $text)[1] ?? '') : '';
        $middle = '';
        if (strpos($text, $key) > 0) {
            $middle = explode($key, $text)[1] ?? '';
            if (strpos($middle, '[ca]') > 0) $middle = explode('[ca]', $middle)[0];
            $mp = explode('[/]', $middle);
            array_pop($mp);
            $middle = implode('[/]', $mp);
        }
        $string = $intro . $middle . $outro;
        $counter = '';
        if ($string !== '' && $string[0] === '#') {
            $string = substr($string, 1);
            $counter = $ia . '/' . count($files) . ' ';
        }
        return rawurlencode($m->render($counter . $string));
    }

    // ---------------------------------------------------------------- e

    private static function external(Markup $m, array $row, string $human): string
    {
        $site = $m->app()->site();
        $raw = $site->field($row, 'desc');
        $url = Text::decode($raw);
        $url = preg_replace('/&(?:amp;)+#(x[0-9a-f]+|[0-9]+);/i', '&#$1;', $url);
        $title = $url !== '' ? 'title="' . Text::ehtml($url) . '"' : '';
        $human = self::linkText($m, $row, $human);
        $extern = $blank = '';
        if (!str_contains($raw, '@') && !str_contains($raw, 'javascript:')) {
            $extern = '<span style="font-size:80%;text-decoration:none"><img src="images/extern.svg" style="height:0.9em;vertical-align:baseline;margin-left:3px" /></span>';
            $blank = 'target="_blank"';
        }
        $label = substr($human, 0, -1) . '<nobr>' . substr($human, -1);
        return '<a ' . $blank . ' ' . $title . ' href="' . Text::ehtml($url) . '">' . str_replace('<nobr>;', ';<nobr>&#8288;', $label) . $extern . '</nobr></a>';
    }
}
