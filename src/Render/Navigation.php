<?php
namespace U5\Render;

use U5\App;

/**
 * {{{navigation}}} from the page object "navigation":
 *   #[Label:page]   level 1
 *   ##[Label:page]  level 2 ... up to ####
 * Port of u5sys.navigation.php: nested <ul>, "active"/"inactive" classes,
 * "activeItem" on the current page, collapsed branches with display:none.
 */
final class Navigation
{
    private App $app;
    private bool $wasActive = true;

    public function __construct(App $app) { $this->app = $app; }

    public function render(): string
    {
        $site = $this->app->site();
        if ($site->page === '') $site->page = (string)($site->homepage()['name'] ?? '');   // as u5sys.navigation.php
        $row = $site->resource('navigation');
        $source = $site->field($row, 'content');
        preg_match_all('/#*\[.*:.*\]/', $source, $mm);
        $items = $mm[0];
        $current = $site->page;

        $z1 = $z2 = $z3 = $z4 = 0;
        $p1 = $p2 = $p3 = $p4 = [];
        foreach ($items as $it) {
            $lv = self::level($it);
            $id = self::pageId($it);
            if ($lv == 1) { $z1++; $z2 = $z3 = $z4 = 0; $p1[$z1] = ',' . $id . ','; }
            elseif ($lv == 2) { $z2++; $z3 = $z4 = 0; $p1[$z1] = ($p1[$z1] ?? '') . ',' . $id . ','; $p2[$z1 . $z2] = ',' . $id . ','; }
            elseif ($lv == 3) { $z3++; $z4 = 0; $p1[$z1] = ($p1[$z1] ?? '') . ',' . $id . ','; $p2[$z1 . $z2] = ($p2[$z1 . $z2] ?? '') . ',' . $id . ','; $p3[$z1 . $z2 . $z3] = ',' . $id . ','; }
            else {
                $z4++;
                $p1[$z1] = ($p1[$z1] ?? '') . ',' . $id . ',';
                $p2[$z1 . $z2] = ($p2[$z1 . $z2] ?? '') . ',' . $id . ',';
                $p3[$z1 . $z2 . $z3] = ($p3[$z1 . $z2 . $z3] ?? '') . ',' . $id . ',';
                $p4[$z1 . $z2 . $z3 . $z4] = ',' . $id . ',';
            }
        }

        $active = static fn($ctx) => strpos((string)$ctx, ',' . $current . ',') !== false;
        $vis = function ($ctx, $activeUl = null) use ($active) {
            if (empty($ctx)) return '';
            if ($activeUl !== null && !$activeUl) return ' style="display:none"';
            return $active($ctx) ? '' : ' style="display:none"';
        };

        $z1 = $z2 = $z3 = $z4 = 0;
        $old = 0;
        $ctx = '';
        $this->wasActive = true;
        $out = '';
        foreach ($items as $it) {
            $lv = self::level($it);
            $id = self::pageId($it);
            $title = self::title($it);
            if ($lv > $old) {
                for ($i = $lv - $old; $i > 0; $i--) $out .= "\n<ul" . $vis($ctx, $this->wasActive) . ">\n";
            } elseif ($lv < $old) {
                for ($i = $old - $lv; $i > 0; $i--) $out .= "</li>\n</ul>\n</li>\n";
            } else {
                $out .= "</li>\n";
            }
            if ($lv == 1) {
                $z1++; $z2 = $z3 = $z4 = 0;
                $ctx = $p1[$z1] ?? '';
                $isA = $active($ctx);
                $out .= '<li' . ($isA ? ' class="active"' : ' class="inactive"') . '>' . $this->link($id, $title, $isA);
            } elseif ($lv == 2) {
                $z2++; $z3 = $z4 = 0;
                $ctx = $p1[$z1] ?? '';
                $out .= '<li' . $vis($ctx) . '>' . $this->link($id, $title, $active($p2[$z1 . $z2] ?? ''));
            } elseif ($lv == 3) {
                $z3++; $z4 = 0;
                $ctx = $p2[$z1 . $z2] ?? '';
                $out .= '<li' . $vis($ctx) . '>' . $this->link($id, $title, $active($p3[$z1 . $z2 . $z3] ?? ''));
            } elseif ($lv == 4) {
                $z4++;
                $ctx = $p3[$z1 . $z2 . $z3] ?? '';
                $out .= '<li' . $vis($ctx) . '>' . $this->link($id, $title, $active($p4[$z1 . $z2 . $z3 . $z4] ?? ''));
            }
            $old = $lv;
        }
        $out .= "</li>\n</ul>\n";
        $out = preg_replace('/<li>.*<a .*><\/a><\/li>/', '', $out);
        return preg_replace('/<ul>[\n\r\s]+<\/ul>/', '', $out);
    }

    private function link(string $id, string $title, bool $isActive): string
    {
        $site = $this->app->site();
        $cls = ($site->page === $id || $isActive) ? ' class="activeItem"' : '';
        $this->wasActive = $cls !== '';
        return '<a' . $cls . ' href="index.php?c=' . $id . '&l=' . $site->lang . '">' . (new Markup($this->app))->render($title) . '</a>';
    }

    private static function level(string $s): int { return preg_match('/(#+)\[/', $s, $m) ? strlen($m[1]) : 0; }
    private static function pageId(string $s): string { return preg_match('/:\s*([^:]*)\s*]/', $s, $m) ? $m[1] : ''; }
    private static function title(string $s): string { return preg_match('/\[\s*(.*)\s*:/', $s, $m) ? $m[1] : ''; }
}
