<?php
namespace U5\Render;

/**
 * Responsive presentation (introduced in the V17 line): a template opts in
 * with <body ... data-u5-layout="responsive">. Configured media sizes then
 * become preferred maximum sizes. Templates without the attribute keep the
 * classic fixed-size output.
 */
final class Layout
{
    private static bool $responsive = false;

    public static function useTemplate(string $template): bool
    {
        $clean = preg_replace('~<!--.*?-->~s', '', $template);
        $clean = preg_replace('~<(script|style|textarea|template)\b.*?</\1>~is', '', $clean);
        self::$responsive = (bool)preg_match('~<body\b[^>]*\bdata-u5-layout\s*=\s*["\']?responsive["\'\s>]~i', $clean);
        return self::$responsive;
    }

    public static function responsive(): bool { return self::$responsive; }

    /** Media sizes as preferred maximum sizes (also used by the stylesheet-driven responsive mode). */
    public static function fluid(bool $on): void { self::$responsive = $on; }

    public static function mediaStyle($w, $h, string $kind): string
    {
        $legacy = 'width:' . $w . 'px;height:' . $h . 'px';
        if (!self::$responsive || !is_numeric($w) || !is_numeric($h) || $w <= 0 || $h <= 0) return $legacy;
        $style = 'width:min(100%,' . (float)$w . 'px);';
        return $kind === 'audio' ? $style . 'height:' . (float)$h . 'px' : $style . 'height:auto;aspect-ratio:' . (float)$w . '/' . (float)$h;
    }

    public static function frameAttributes($w, $h): string
    {
        if (!self::$responsive || !is_numeric($w) || !is_numeric($h) || $w <= 0 || $h <= 0) return '';
        return ' class="u5-video-frame" style="' . self::mediaStyle($w, $h, 'video') . '"';
    }

    public static function freeImageStyles($w, $h): array
    {
        $box = 'max-width:100%;' . (is_numeric($w) ? 'width:' . (float)$w . 'px;' : '');
        $img = 'max-width:100%;height:auto;' . (is_numeric($w) ? 'width:' . (float)$w . 'px;' : '');
        if (is_numeric($w) && is_numeric($h) && $w > 0 && $h > 0) $img .= 'aspect-ratio:' . (float)$w . '/' . (float)$h . ';';
        elseif (is_numeric($h)) $img = 'height:' . (float)$h . 'px;';
        return [$box, $img];
    }
}
