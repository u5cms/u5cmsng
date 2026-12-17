<?php
namespace U5;

use U5\Render\Layout;
use U5\Render\Markup;
use U5\Render\Navigation;
use U5\Render\Responsive;

/**
 * Visitor-facing page assembly: template, {{{slots}}}, page content.
 *
 * pieces() yields the page in template order. A piece is either finished
 * HTML (UTF-8) or a task for the classic runtime:
 *
 *     ['eval', code]      rendered output that contains page PHP
 *     ['include', file]   a classic u5sys.<slot>.php file
 *
 * The entry script (index.php, via src/run-pieces.php) executes those tasks
 * at the top level of the request - the real global scope - exactly where
 * the classic index.php ran them, and converts their Windows-1252 output.
 * Because the generator advances slot by slot, state that classic code or an
 * earlier slot changes ($_GET['c'], global variables) is visible to the
 * slots that follow, in the same order as before.
 *
 * Native slots: meta, content, navigation, languages, right,
 * responsivecontrols and every {{{name}}} that names a page object. A slot
 * backed by a classic u5sys.<name>.php file without a native implementation
 * (search box, news, _login, _sitemap, _search, _searchsi, or a file a site
 * added itself) runs through the classic runtime, so custom slots keep
 * working after the upgrade.
 */
final class Front
{
    private const SPECIAL = ['_search', '_searchsi', '_sitemap', '_login'];

    private App $app;
    private Markup $markup;
    private ?array $override = null;
    public string $headInsert = '';
    private ?Responsive $responsive = null;

    public function __construct(App $app)
    {
        $this->app = $app;
        $this->markup = new Markup($app);
    }

    /** Backend preview: render this object with unsaved field values. */
    public function override(array $row): void
    {
        $this->override = $row;
        $this->app->site()->page = (string)$row['name'];
    }

    /** The requested object, or the homepage when it does not exist (no state change). */
    private function pageRow(?bool &$fellBack = null): ?array
    {
        $site = $this->app->site();
        $fellBack = false;
        if ($this->override !== null && $site->page === $this->override['name']) return $this->override;
        $row = $site->page !== '' ? $site->resource($site->page) : null;
        if (!$row || str_replace(' ', '', (string)$row['name']) === '') {
            $fellBack = true;
            return $site->homepage();
        }
        return $row;
    }

    /** A resource row as classic page code expects it in $row_a (Windows-1252). */
    private static function classicRow(?array $row): ?array
    {
        return $row === null ? null : array_map(static fn($v) => is_string($v) ? Text::toCp1252($v) : $v, $row);
    }

    // ------------------------------------------------------------------ page

    public function pieces(string $preamble = ''): \Generator
    {
        $site = $this->app->site();
        $template = $this->template();
        $this->responsive = new Responsive($this->app);
        $this->responsive->decide($template);
        $template = $this->responsive->template($template);

        $logoPath = 'r/logo/' . $site->file('logo');
        $template = str_replace('[_logo_]', $logoPath . '?t=' . @filemtime($this->app->path($logoPath)), $template);

        $c = Text::h(preg_replace('/[^A-Za-z0-9!]/', '', (string)($_GET['c'] ?? '')));
        $l = Text::h(preg_replace('/[^A-Za-z0-9!]/', '', $site->lang));
        $corner = $site->previewMode ? '' : '<div id="u5clkycrnr" style="width:30px;height:30px;position:fixed;top:0;left:0;z-index:999;cursor:pointer" '
            . 'onclick="if(typeof clickycorner===\'undefined\')clickycorner=0;clickycorner++;if(clickycorner>1){window.open(\'u5/?edit=' . $c . '&l=' . $l . '\');clickycorner=0}"></div>';
        $template = str_replace(['</html>', '</body>'], ['', $preamble . $corner], $template)
            . "</body>\n<!-- This site runs with u5CMS NG " . U5NG_VERSION . " from https://github.com/u5cms/u5cmsng -->\n</html>";

        foreach (explode('{{{', $template) as $item) {
            if (strpos($item, '}}}') > 1) {
                $part = explode('}}}', $item, 2);
                yield from $this->slot($part[0]);
                yield $part[1];
            } else {
                yield $item;
            }
        }
    }

    /** Final adjustments to the complete page (output-buffer callback of the entry script). */
    public function finish(string $html): string
    {
        $html = preg_replace('/charset\s*=\s*["\']?(?:windows-1252|iso-8859-1)/i', 'charset=UTF-8', $html);
        // Classic form handlers expect Windows-1252 posts; browsers then send
        // other characters as &#NNN; - exactly as on the earlier pages.
        $html = preg_replace_callback('/<form\b(?![^>]*accept-charset)([^>]*)>/i', static fn($m) => '<form accept-charset="windows-1252"' . $m[1] . '>', $html);
        // Local script files keep the encoding they were always read with
        // (the page used to be Windows-1252). Files with a byte order mark,
        // such as the CMS's own exports, are unaffected by the attribute.
        $html = preg_replace_callback('/<script\b(?![^>]*\bcharset\s*=)([^>]*\bsrc\s*=\s*["\'](?!(?:https?:)?\/\/|data:)[^>]*)>/i', static fn($m) => '<script charset="windows-1252"' . $m[1] . '>', $html);
        // Forms that page scripts create or submit later follow the same rule.
        $html = preg_replace('~</head\s*>~i', self::FORM_SHIM . '</head>', $html, 1);
        if ($this->responsive) $html = $this->responsive->apply($html);
        if ($this->headInsert !== '') $html = preg_replace('/<head([^>]*)>/i', '<head$1>' . $this->headInsert, $html, 1);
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
        return "<!DOCTYPE html>\n{{{meta}}}\n</head><body id=\"body\">{{{navigation}}}<main id=\"content\">{{{content}}}</main></body></html>";
    }

    private function slot(string $name): \Generator
    {
        $site = $this->app->site();
        if ($name === 'content' && in_array($site->page, self::SPECIAL, true)) $name = $site->page;
        switch ($name) {
            case 'meta': yield $this->meta(); return;
            case 'content': yield from $this->content(); return;
            case 'navigation':
                $html = (new Navigation($this->app))->render();
                if ($this->responsive) $this->responsive->navigation($html);
                yield $html;
                return;
            case 'languages':
                $html = $this->languages();
                if ($this->responsive) $this->responsive->languages($html);
                yield $html;
                return;
            case 'right': yield from $this->right(); return;
            case 'responsivecontrols': yield $this->responsiveControls(); return;
            case '_search':
                // The classic search (with spelling suggestions) stays the default.
                // $u5ng_search='phrase' selects the NG phrase search instead.
                if ((string)$this->app->config->get('u5ng_search', 'classic') === 'phrase') { yield (new Search($this->app))->page(); return; }
                break;
        }
        $file = $this->app->path('u5sys.' . $name . '.php');
        if (preg_match('/^[A-Za-z0-9_!.\-]+$/', $name) && is_file($file) && Legacy::loaded()) {
            Legacy::prepare();
            yield ['include', $file];
            return;
        }
        yield from $this->any($name);
    }

    /** Rendered output; when it contains page PHP and PHP is allowed, a task for the classic runtime. */
    private function output(string $html, ?array $row): \Generator
    {
        if (Legacy::hasPhp($html) && Legacy::phpAllowed($row)) {
            Legacy::prepare();
            $GLOBALS['row_a'] = self::classicRow($row);
            yield ['eval', '?>' . Text::toCp1252($html)];
        } else {
            yield $html;
        }
    }

    // ------------------------------------------------------------------ slots

    private function meta(): string
    {
        $site = $this->app->site();
        $cfg = $this->app->config;
        $row = $this->pageRow($fellBack) ?? [];
        $lang = $site->codes()[$site->slot];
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
            $isHome = ($fellBack || (int)($row['ishomepage'] ?? 0) === 1) && !in_array($site->page, ['_search', '_sitemap'], true);
            $url = $isHome ? $canon : $canon . str_replace('index.php', '', (string)($_SERVER['REQUEST_URI'] ?? ''));
            if (strpos($url, '?') < 1) $url .= '?';
            if (!preg_match('/(?:^|&)l=/', substr($url, strpos($url, '?') + 1))) $url .= '&l=' . $lang;
            $url = str_replace(['//?', '?&'], ['/?', '?'], $url);
            $o .= '<link rel="canonical" href="' . $url . "\" />\n";
            [$path, $query] = explode('?', $url, 2) + ['', ''];
            foreach ($site->codes() as $slot => $code) {
                if (!in_array($slot, $site->activeSlots(), true)) continue;
                $o .= '<link rel="alternate" hreflang="' . $code . '" href="' . $path . '?' . preg_replace('/(^|&)l=[^&]*/', '${1}l=' . rawurlencode($code), $query) . '" />';
            }
        }
        return $o;
    }

    /** {{{content}}} - as u5sys.content.php, including the persistent homepage fallback. */
    private function content(): \Generator
    {
        $site = $this->app->site();
        $row = $this->pageRow();
        if ($row) $site->page = (string)$row['name'];
        if (!$row) {
            yield Text::ehtml($site->phrase('notpub'));
        } elseif ((int)$row['hidden'] < 1) {
            $html = $row['typ'] !== 'p'
                ? $this->markup->render('[' . $row['name'] . ']')
                : $this->markup->render($site->field($row, 'content'));
            yield from $this->output($html, $row);
        } else {
            yield Text::ehtml($site->phrase('notpub'));
        }
        if (trim((string)($_GET['q'] ?? '')) !== '') yield self::HIGHLIGHT;
    }

    /** {{{right}}}: the object "<page>r" when it exists, otherwise "news". */
    private function right(): \Generator
    {
        $site = $this->app->site();
        if ($site->page === '') $site->page = (string)($site->homepage()['name'] ?? '');
        $row = $site->resource($site->page . 'r') ?? $site->resource('news');
        if (!$row) return;
        $prefix = $row['typ'] !== 'p' ? '[' . $row['name'] . ']' : '';
        $html = (int)$row['hidden'] < 1
            ? $this->markup->render($prefix . ' ' . $site->field($row, 'content'))
            : Text::ehtml($site->phrase('notpub'));
        yield from $this->output(str_replace('[]', '', $html), $row);
    }

    private function any(string $name): \Generator
    {
        $row = $this->app->site()->resource($name);
        if (!$row) return;
        yield from $this->output($this->markup->render($this->app->site()->field($row, 'content')), $row);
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
        $order = match ($cur) { 1 => [3, 2, 4, 5], 2 => [1, 3, 4, 5], 3 => [1, 2, 4, 5], 4 => [1, 2, 3, 5], default => [1, 2, 3, 4] };
        if ($this->app->config->is('u5showlinkofactivelanguageinmetanavi')) $order = [1, 2, 3, 4, 5];
        $nbsp = '';
        foreach (array_diff([1, 2, 3, 4, 5], [$cur]) as $o) if ($names[$o] !== '') { $nbsp = '&nbsp;&nbsp;&nbsp;'; break; }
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

    private const FORM_SHIM = '<script>/* u5CMS NG: forms post Windows-1252 to the classic handlers */(function(){function f(x){if(x&&x.tagName==="FORM"&&!x.getAttribute("accept-charset"))x.setAttribute("accept-charset","windows-1252")}document.addEventListener("submit",function(e){f(e.target)},true);var s=HTMLFormElement.prototype.submit;HTMLFormElement.prototype.submit=function(){f(this);return s.apply(this,arguments)}})();</script>';

    /** Highlights the search terms on a result's target page (unchanged from u5sys.content.php). */
    private const HIGHLIGHT = <<<'HTML'
<script type="text/javascript" src="js/jquery-highlight1.js"></script>
<script type="text/javascript">
function hglgtsrts() {
sela=document.getElementById('search_Input').value.split('"');
tem='';
for(i=0;i<sela.length;i++) {
if(Math.abs(i % 2) == 1) {
tem+=' '+sela[i].replace(/ /g,'_')+' ';	
}
else tem+=tem+=' '+sela[i]+' ';
}	
tem=tem.replace(/  /,' ').replace(/  /,' ').replace(/  /,' ');	
	
for(i=0;i<tem.split(' ').length;i++) {
if(tem.split(' ')[i].replace(/ /g,'')!='')jQuery("body").highlight(tem.split(' ')[i].replace(/_/g,' '), true);
}
}
jQuery(document).ready(function() {
if(document.getElementById('search_Input'))hglgtsrts();
});
</script>

HTML;
}
