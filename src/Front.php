<?php
namespace U5;

use U5\Render\Layout;
use U5\Render\Markup;
use U5\Render\Navigation;

/**
 * Visitor-facing page assembly: template, {{{placeholders}}}, page content.
 *
 * Template slots handled natively: meta, content, navigation, languages,
 * right, responsivecontrols and every other {{{name}}} that names a page
 * object. A slot backed by a classic u5sys.<name>.php file without a native
 * implementation (search box, news, _login, _sitemap, _searchsi, or a file
 * a site added itself) runs through the classic bridge, so custom slots keep
 * working after the upgrade.
 */
final class Front
{
    private const NATIVE = ['meta', 'content', 'navigation', 'languages', 'right', 'responsivecontrols', '_search'];

    private App $app;
    private Markup $markup;
    private ?array $pageRow = null;
    private bool $fellBack = false;

    public function __construct(App $app)
    {
        $this->app = $app;
        $this->markup = new Markup($app);
    }

    /** Language and page of this request (after the classic aclan/chglang handling). */
    public function resolve(): void
    {
        $site = $this->app->site();
        $site->setLanguage((string)($_GET['l'] ?? ''));
        $c = (string)($_GET['c'] ?? '');
        if ($c === '' && isset($_GET['n'])) $c = (string)$_GET['n'];
        $site->page = $c;
        $row = $c !== '' ? $site->resource($c) : null;
        if (!$row || str_replace(' ', '', (string)$row['name']) === '') {
            $row = $site->homepage();
            $this->fellBack = true;
            if (!in_array($c, ['_search', '_searchsi', '_sitemap', '_login'], true)) $site->page = (string)($row['name'] ?? '');
        }
        $this->pageRow = $row;
    }

    public function row(): ?array { return $this->pageRow; }

    /** Backend preview: render the page with unsaved field values. */
    public function override(array $row): void
    {
        $this->pageRow = $row;
        $this->fellBack = false;
        $this->app->site()->page = (string)$row['name'];
    }

    // ------------------------------------------------------------------ page

    public function page(string $preamble = ''): string
    {
        $site = $this->app->site();
        $template = $this->template();
        Layout::useTemplate($template);

        $logo = $site->file('logo');
        $logoPath = 'r/logo/' . $logo;
        $template = str_replace('[_logo_]', $logoPath . '?t=' . @filemtime($this->app->path($logoPath)), $template);

        $c = Text::h(preg_replace('/[^A-Za-z0-9!]/', '', $site->page));
        $l = Text::h(preg_replace('/[^A-Za-z0-9!]/', '', $site->lang));
        $corner = '<div id="u5clkycrnr" style="width:30px;height:30px;position:fixed;top:0;left:0;z-index:999;cursor:pointer" '
            . 'onclick="if(typeof clickycorner===\'undefined\')clickycorner=0;clickycorner++;if(clickycorner>1){window.open(\'u5/?edit=' . $c . '&l=' . $l . '\');clickycorner=0}"></div>';
        $template = str_replace(['</html>', '</body>'], ['', $preamble . $corner], $template)
            . "</body>\n<!-- This site runs with u5CMS NG " . U5NG_VERSION . " from https://yuba.ch/u5cms -->\n</html>";

        $out = '';
        foreach (explode('{{{', $template) as $item) {
            if (strpos($item, '}}}') > 1) {
                $part = explode('}}}', $item, 2);
                $out .= $this->slot($part[0]) . $part[1];
            } else {
                $out .= $item;
            }
        }
        return $this->finish($out);
    }

    /** Output adjustments: UTF-8 declarations, forms posting to classic handlers. */
    private function finish(string $html): string
    {
        $html = preg_replace('/charset\s*=\s*["\']?(?:windows-1252|iso-8859-1)/i', 'charset=UTF-8', $html);
        // Classic form handlers expect Windows-1252 posts; browsers then send
        // other characters as &#NNN; - exactly as on the earlier pages.
        $html = preg_replace_callback('/<form\b(?![^>]*accept-charset)([^>]*)>/i', static fn($m) => '<form accept-charset="windows-1252"' . $m[1] . '>', $html);
        // Script exports of the CMS (r/...) are Windows-1252 files.
        $html = preg_replace_callback('/<script\b(?![^>]*\bcharset\s*=)([^>]*\bsrc\s*=\s*["\'](?:f\.php\?f=)?r\/[^>]*)>/i', static fn($m) => '<script charset="windows-1252"' . $m[1] . '>', $html);
        return $html;
    }

    private function template(): string
    {
        $root = $this->app->root;
        foreach (['r/htmltemplate.css', 'r/htmltemplate.html'] as $f) {
            if (is_file($root . '/' . $f)) return Text::fromCp1252((string)file_get_contents($root . '/' . $f));
        }
        $site = $this->app->site();
        $row = $site->resource('htmltemplate') ?? $site->resource('htmltemplate!html');
        if ($row) return (string)$row['content_1'];
        return "<!DOCTYPE html>\n{{{meta}}}\n</head><body>{{{navigation}}}<main>{{{content}}}</main></body></html>";
    }

    public function slot(string $name): string
    {
        $site = $this->app->site();
        if ($name === 'content' && in_array($site->page, ['_search', '_searchsi', '_sitemap', '_login'], true)) {
            $name = $site->page;
        }
        switch ($name) {
            case 'meta': return $this->meta();
            case 'content': return $this->content();
            case 'navigation': return (new Navigation($this->app))->render();
            case 'languages': return $this->languages();
            case 'right': return $this->right();
            case 'responsivecontrols': return $this->responsiveControls();
            case '_search': return (new Search($this->app))->page();
        }
        $file = $this->app->path('u5sys.' . $name . '.php');
        if (preg_match('/^[A-Za-z0-9_!.\-]+$/', $name) && is_file($file) && Legacy::loaded()) {
            return Legacy::includeFile($file);
        }
        return $this->any($name);
    }

    // ------------------------------------------------------------------ slots

    private function meta(): string
    {
        $site = $this->app->site();
        $cfg = $this->app->config;
        $row = $this->pageRow ?? [];
        $lang = $site->lang;
        $o = '<html lang="' . Text::h($lang) . "\">\n<head>\n<meta charset=\"UTF-8\" />\n"
           . '<meta http-equiv="content-language" content="' . Text::h($lang) . "\" />\n";
        $desc = Text::ehtml($site->field($row, 'desc'));
        if (str_replace(' ', '', $desc) !== '') $o .= '<meta name="description" content="' . $desc . '" />';
        $key = Text::ehtml($site->field($row, 'key'));
        if (str_replace(' ', '', $key) !== '') $o .= '<meta name="keywords" content="' . $key . '" />';
        if ((int)($row['hidden'] ?? 0) === -1) $o .= '<meta name="robots" content="noindex, nofollow" />';
        $o .= '<title>' . Text::ehtml($site->field($row, 'title')) . Text::ehtml($site->titleSuffix()) . "</title>\n";
        $o .= "<link rel=\"stylesheet\" href=\"fallback.css\" type=\"text/css\" />\n";
        $canon = (string)$cfg->get('canonicalprotocolanddomain');
        if (preg_match('~^https?://~', $canon)) {
            $isHome = ($this->fellBack || (int)($row['ishomepage'] ?? 0) === 1) && !in_array($site->page, ['_search', '_sitemap'], true);
            $url = $isHome ? $canon : $canon . str_replace('index.php', '', (string)($_SERVER['REQUEST_URI'] ?? ''));
            if (strpos($url, '?') < 1) $url .= '?';
            if (!preg_match('/(?:^|&)l=/', substr($url, strpos($url, '?') + 1))) $url .= '&l=' . $lang;
            $url = str_replace(['//?', '?&'], ['/?', '?'], $url);
            $o .= '<link rel="canonical" href="' . Text::h($url) . "\" />\n";
            [$path, $query] = explode('?', $url, 2) + ['', ''];
            foreach ($site->codes() as $slot => $code) {
                if (!in_array($slot, $site->activeSlots(), true)) continue;
                $alt = $path . '?' . preg_replace('/(^|&)l=[^&]*/', '${1}l=' . rawurlencode($code), $query);
                $o .= '<link rel="alternate" hreflang="' . Text::h($code) . '" href="' . Text::h($alt) . '" />';
            }
        }
        return $o;
    }

    private function content(): string
    {
        $site = $this->app->site();
        $row = $this->pageRow;
        if (!$row) return Text::ehtml($site->phrase('notpub'));
        if ((int)$row['hidden'] < 1) {
            $html = $row['typ'] !== 'p'
                ? $this->markup->render('[' . $row['name'] . ']')
                : $this->markup->render($site->field($row, 'content'));
            $html = Legacy::evalOutput($html, $row);
        } else {
            $html = Text::ehtml($site->phrase('notpub'));
        }
        $q = trim((string)($_GET['q'] ?? ''));
        if ($q !== '') $html .= Search::highlightScript();
        return $html;
    }

    private function right(): string
    {
        $site = $this->app->site();
        $row = $site->resource($site->page . 'r') ?? $site->resource('news');
        if (!$row) return '';
        $prefix = $row['typ'] !== 'p' ? '[' . $row['name'] . ']' : '';
        if ((int)$row['hidden'] < 1) {
            $html = $this->markup->render($prefix . ' ' . $site->field($row, 'content'));
        } else {
            $html = Text::ehtml($site->phrase('notpub'));
        }
        return Legacy::evalOutput(str_replace('[]', '', $html), $row);
    }

    private function any(string $name): string
    {
        $row = $this->app->site()->resource($name);
        if (!$row) return '';
        $html = $this->markup->render($this->app->site()->field($row, 'content'));
        return Legacy::evalOutput($html, $row);
    }

    private function responsiveControls(): string
    {
        if (!Layout::responsive()) return '';
        return '<button type="button" id="u5-navigation-toggle" aria-controls="navigation" aria-expanded="true" hidden>Navigation</button>';
    }

    /** Language switch; order and separators as in u5sys.languages.php. */
    private function languages(): string
    {
        $site = $this->app->site();
        if ($site->previewMode === 2) return '';
        $codes = $site->codes();
        $names = array_map([Text::class, 'ehtml'], $site->names());
        $cur = $site->slot;
        $showActive = $this->app->config->is('u5showlinkofactivelanguageinmetanavi');
        $order = match ($cur) { 1 => [3, 2, 4, 5], 2 => [1, 3, 4, 5], 3 => [1, 2, 4, 5], 4 => [1, 2, 3, 5], default => [1, 2, 3, 4] };
        if ($showActive) $order = [1, 2, 3, 4, 5];
        $others = array_diff([1, 2, 3, 4, 5], [$cur]);
        $nbsp = '';
        foreach ($others as $o) if ($names[$o] !== '') { $nbsp = '&nbsp;&nbsp;&nbsp;'; break; }
        $links = [];
        foreach ($order as $s) $links[] = '<a href="' . self::chglang($codes[$s], $codes) . '">' . $names[$s] . '</a>';
        return implode($nbsp, $links);
    }

    /** Current query string with another language (classic chglang()). */
    public static function chglang(string $l, array $codes): string
    {
        $u = '?' . ($_SERVER['QUERY_STRING'] ?? '');
        foreach ($codes as $c) $u = str_replace('l=' . $c, '', $u);
        $u = str_replace('l=', '', $u);
        $u .= '&l=' . $l;
        return str_replace(['&&', '?&'], ['&', '?'], $u);
    }
}
