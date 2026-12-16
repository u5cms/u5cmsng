<?php
namespace U5\Render;

use U5\App;
use U5\Text;

/**
 * Responsive pages by stylesheet.
 *
 * The classic line converted a page to a "web app" on small screens with a
 * script (code object jsmobilespecific, plus a helper loaded from another
 * server). NG needs neither: the code object "cssresponsive" holds the site's
 * rules for small screens, css/u5ng-responsive.css the general ones, and the
 * navigation opens from a bar that works without JavaScript.
 *
 * Modes:
 *   classic     no object cssresponsive, or it says "off": the page is sent as
 *               before, including the classic mobile script.
 *   responsive  cssresponsive says "on": stylesheets and navigation bar are
 *               added, the classic mobile script is replaced by a stub.
 *   template    the template declares data-u5-layout="responsive" and brings
 *               its own responsive design; NG adds nothing.
 *
 * A page that contains an element with id="nevermobile", and a visitor who
 * chose the desktop view (?mobile=off), get the page without the additions,
 * as before.
 */
final class Responsive
{
    public const DIRECTIVE = '~u5ng-responsive:\s*(on|off)(?:\s*;\s*breakpoint:\s*(\d{3,4})px)?~i';
    public const COOKIE = 'u5cmsfrcthsvw';

    private App $app;
    public string $mode = 'classic';
    public int $breakpoint = 999;
    public bool $desktopChosen = false;
    private string $navigation = '';
    private bool $hasSearch = false;

    public function __construct(App $app) { $this->app = $app; }

    /** Reads the directive of a cssresponsive source. */
    public static function directive(string $css): ?array
    {
        if (!preg_match(self::DIRECTIVE, substr($css, 0, 600), $m)) return null;
        return ['on' => strtolower($m[1]) === 'on', 'breakpoint' => isset($m[2]) && $m[2] !== '' ? (int)$m[2] : 999];
    }

    public function decide(string $template): string
    {
        $this->mode = 'classic';
        if (Layout::useTemplate($template)) return $this->mode = 'template';
        if ((string)$this->app->config->get('u5ng_layout', '') === 'classic') return $this->mode;
        $row = $this->app->site()->resource('cssresponsive');
        $d = $row && $row['typ'] === 'c' && (int)$row['deleted'] === 0 ? self::directive((string)$row['content_1']) : null;
        if (!$d || !$d['on']) return $this->mode;
        $this->breakpoint = $d['breakpoint'];
        $this->mode = 'responsive';
        $this->hasSearch = strpos($template, '{{{search}}}') !== false;

        // The visitor's choice of view, with the names the classic script used.
        $choice = $_GET['mobile'] ?? null;
        if ($choice === 'off' || $choice === 'on') {
            $this->desktopChosen = $choice === 'off';
            if (!headers_sent()) setcookie(self::COOKIE, $choice === 'off' ? 'desktop' : 'mobile', ['path' => rtrim(dirname((string)($_SERVER['SCRIPT_NAME'] ?? '/')), '/\\') . '/', 'samesite' => 'Lax']);
        } else {
            $this->desktopChosen = ($_COOKIE[self::COOKIE] ?? '') === 'desktop';
        }
        Layout::fluid(!$this->desktopChosen);
        return $this->mode;
    }

    /** The template without the classic mobile script. Pages that call u5mkmobile() keep working. */
    public function template(string $template): string
    {
        if ($this->mode !== 'responsive') return $template;
        $stub = '<script>/* u5CMS NG: small screens are laid out by r/cssresponsive.css */var u5cmsswitchtowebappifscreennarrowerthan=' . ($this->breakpoint + 1)
            . ',u5cmsswitchtowebapp=false;function u5mkmobile(){}</script>';
        return (string)preg_replace('~<script\b[^>]*\bsrc\s*=\s*["\'][^"\']*\bjsmobilespecific\b[^"\']*["\'][^>]*>\s*</script>~i', $stub, $template);
    }

    public function navigation(string $html): void
    {
        if ($this->navigation === '') $this->navigation = $html;
    }

    private const TEXT = [
        'de' => ['Navigation', 'Website durchsuchen', 'Desktop-Ansicht anzeigen', 'Mobile Ansicht anzeigen'],
        'fr' => ['Navigation', 'Rechercher sur le site', 'Afficher la version pour ordinateur', 'Afficher la version mobile'],
        'it' => ['Navigazione', 'Cerca nel sito', 'Mostra la versione desktop', 'Mostra la versione mobile'],
        'es' => ['Navegación', 'Buscar en el sitio', 'Mostrar la versión de escritorio', 'Mostrar la versión móvil'],
        'en' => ['Navigation', 'Search website', 'Show desktop view', 'Show mobile view'],
    ];

    private function text(): array
    {
        $l = strtolower(substr((string)$this->app->site()->lang, 0, 2));
        return self::TEXT[$l] ?? self::TEXT['en'];
    }

    /** Address of the current page (or of $page) in the current language. */
    private function href(array $extra = [], ?string $page = null): string
    {
        $q = ['c' => $page ?? preg_replace('/[^A-Za-z0-9!_]/', '', (string)($_GET['c'] ?? '')), 'l' => preg_replace('/[^A-Za-z0-9]/', '', (string)$this->app->site()->lang)];
        return 'index.php?' . Text::h(http_build_query(array_filter($q, 'strlen') + $extra));
    }

    /** Adds stylesheets and the navigation bar to the finished page. */
    public function apply(string $html): string
    {
        if ($this->mode !== 'responsive') return $html;
        if (preg_match('~\bid\s*=\s*(["\']?)nevermobile\1[\s>/]~i', $html)) return $html;
        [$tNav, $tSearch, $tDesktop, $tMobile] = array_map([Text::class, 'h'], $this->text());

        if ($this->desktopChosen) {
            $back = '<a id="u5r-mobile" href="' . $this->href(['mobile' => 'on']) . '" rel="nofollow" style="position:fixed;left:0;bottom:1rem;z-index:99999;padding:.7rem 1rem;'
                . 'border-radius:0 .4rem .4rem 0;background:#222;color:#fff;font:600 1rem/1.2 system-ui,sans-serif;text-decoration:none">' . $tMobile . '</a>';
            return (string)preg_replace('~</body\s*>~i', $back . '</body>', $html, 1);
        }

        $root = $this->app->root;
        $stamp = static fn(string $f) => (string)@filemtime($root . '/' . $f);
        $head = '';
        if (!preg_match('~<meta\b[^>]*\bname\s*=\s*["\']?viewport\b~i', $html)) $head .= '<meta name="viewport" content="width=device-width, initial-scale=1">';
        $head .= '<link rel="stylesheet" href="css/u5ng-responsive.css?' . $stamp('css/u5ng-responsive.css') . '" media="(max-width: ' . $this->breakpoint . 'px)">';
        if (is_file($root . '/r/cssresponsive.css')) {
            $head .= '<link rel="stylesheet" href="r/cssresponsive.css?' . $stamp('r/cssresponsive.css') . '">';
        } else {                                                                        // r/ not writable: the rules travel with the page
            $row = $this->app->site()->resource('cssresponsive');
            $head .= '<style>' . str_ireplace('</style', '<\/style', (string)($row['content_1'] ?? '')) . '</style>';
        }

        // The three elements are hidden by their own style, whatever a site's stylesheet says
        // about nav, div or input; only css/u5ng-responsive.css shows them.
        $bar = '';
        if (trim($this->navigation) !== '') {
            $bar = '<input type="checkbox" id="u5r-toggle" hidden style="display:none" autocomplete="off" aria-label="' . $tNav . '" aria-controls="u5r-nav">'
                . '<div id="u5r-bar" hidden style="display:none"><label for="u5r-toggle"><span id="u5r-burger" aria-hidden="true"><i></i></span><span>' . $tNav . '</span></label>'
                . ($this->hasSearch ? '<a id="u5r-search" href="' . $this->href([], '_search') . '" aria-label="' . $tSearch . '" title="' . $tSearch . '">'
                    . '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M15.5 15.5 21 21" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></a>' : '')
                . '</div>'
                . '<nav id="u5r-nav" hidden style="display:none" aria-label="' . $tNav . '">' . $this->navigation
                . '<p id="u5r-tools"><a href="' . $this->href(['mobile' => 'off']) . '" rel="nofollow">' . $tDesktop . '</a></p></nav>';
            // Keyboard and assistive technology: the bar announces its state, Escape closes it,
            // and a page restored from the browser's cache starts closed. The bar works without this.
            $bar .= '<script>(function(){var t=document.getElementById("u5r-toggle");if(!t)return;function s(){t.setAttribute("aria-expanded",t.checked?"true":"false")}'
                . 't.setAttribute("role","button");s();t.addEventListener("change",s);'
                . 't.addEventListener("keydown",function(e){if(e.key==="Enter"){t.checked=!t.checked;s();e.preventDefault()}});'
                . 'document.addEventListener("keydown",function(e){if(e.key==="Escape"&&t.checked){t.checked=false;s();t.focus()}});'
                . 'window.addEventListener("pageshow",function(){t.checked=false;s()})})()</script>';
        }

        $html = (string)preg_replace_callback('~<html\b([^>]*)>~i', static function ($m) {
            if (preg_match('~\bclass\s*=\s*(["\'])~i', $m[1])) return '<html' . preg_replace('~\bclass\s*=\s*(["\'])~i', 'class=$1u5r ', $m[1], 1) . '>';
            return '<html class="u5r"' . $m[1] . '>';
        }, $html, 1);
        $html = (string)preg_replace('~</head\s*>~i', $head . '</head>', $html, 1);
        if ($bar !== '') $html = (string)preg_replace('~<body\b[^>]*>~i', '$0' . str_replace(['\\', '$'], ['\\\\', '\\$'], $bar), $html, 1);
        return $html;
    }
}
