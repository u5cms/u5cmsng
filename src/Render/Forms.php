<?php
namespace U5\Render;

use U5\Config;

/** Small form-related pieces the renderer adds to page output. */
final class Forms
{
    /** Daily token of the <script src="upload"> widgets (classic upload/ endpoints check it). */
    public static function uploadKey(Config $c): string
    {
        return sha1(date('Ymd') . $c->get('password') . $c->get('sessioncookiehashsalt'));
    }

    /** [mf]/[mfs] forms must not be submitted before their record has loaded. */
    public static function guardMonoMarkup(string $markup): string
    {
        if (!preg_match('~<iframe\b[^>]*\bname\s*=\s*["\x27]?ifrmonofill(?:shared)?(?:["\x27\s>])~i', $markup)) return $markup;
        if (!function_exists('u5FormDataPrefillGuardScript')) {
            $f = U5NG_ROOT . '/formdata-prefill.inc.php';
            if (is_file($f)) require_once $f;
        }
        return function_exists('u5FormDataPrefillGuardScript') ? \u5FormDataPrefillGuardScript('mono') . $markup : $markup;
    }
}
