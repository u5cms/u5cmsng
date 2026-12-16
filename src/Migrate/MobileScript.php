<?php
namespace U5\Migrate;

/**
 * Translates a site's code object "jsmobilespecific" into a stylesheet.
 *
 * The classic line turned a page into a "web app" on small screens with
 * JavaScript: jsmobilespecific loaded a general helper from another server
 * and then set inline styles element by element. NG lays pages out with CSS.
 * So that a site keeps the mobile appearance its owner defined, the update
 * reads those style assignments and writes them as CSS rules.
 *
 * The reader understands the subset of JavaScript such a script consists of:
 *
 *   document.getElementById('header').style.height = '90px';
 *   if (document.getElementById('news')) { ... }
 *   var content = document.getElementById('content'); content.style.padding = 0;
 *   e = document.getElementById('header').getElementsByTagName('img');
 *   for (i = 0; i < e.length; i++) e[i].style.width = '40%';
 *
 * together with the fixed skeleton of the stock script (threshold, view
 * switch, loading of the helper, wrapper elements). Every statement that is
 * neither is listed in $unknown: such a script may do more than styling, and
 * the update then leaves the classic mobile script in charge.
 */
final class MobileScript
{
    /** Screen width below which the classic script switched to the web app. */
    public int $threshold = 1000;
    /** @var array<int, array{0:string,1:string,2:string,3:string[]}> selector, property, value, selectors of elements that must exist */
    public array $rules = [];
    /** Statements that were not understood. */
    public array $unknown = [];
    /** Styles of the former web-app menu that have no counterpart. */
    public array $dropped = [];
    /** Custom properties for the NG navigation bar derived from the web-app menu. */
    public array $vars = [];
    public bool $usesHelper = false;

    private array $bound = [];

    public static function translate(string $js): self
    {
        $t = new self();
        try {
            $tokens = self::tokens($js);
            $pos = 0;
            $t->walk(self::statements($tokens, $pos), true);
        } catch (\Throwable $e) {
            $t->unknown[] = 'The script could not be read: ' . $e->getMessage();
        }
        return $t;
    }

    public function complete(): bool { return !$this->unknown; }

    /** A comparable form of the result (rules and settings, no comments). */
    public function signature(): string
    {
        return md5(json_encode([$this->threshold, $this->rules, $this->vars]));
    }

    // ------------------------------------------------------------- lexer

    /** @return array<int, array{t:string,v:string,nl:bool}> */
    private static function tokens(string $s): array
    {
        $out = [];
        $n = strlen($s);
        $i = 0;
        $nl = false;
        $regexAllowed = true;
        while ($i < $n) {
            $c = $s[$i];
            if ($c === "\n") { $nl = true; $i++; continue; }
            if (ctype_space($c)) { $i++; continue; }
            if ($c === '/' && $i + 1 < $n && $s[$i + 1] === '/') { $e = strpos($s, "\n", $i); $i = $e === false ? $n : $e; continue; }
            if ($c === '/' && $i + 1 < $n && $s[$i + 1] === '*') { $e = strpos($s, '*/', $i + 2); if ($e === false) throw new \RuntimeException('open comment'); if (strpos(substr($s, $i, $e - $i), "\n") !== false) $nl = true; $i = $e + 2; continue; }
            if ($c === '"' || $c === "'" || $c === '`') {
                $j = $i + 1; $v = '';
                while ($j < $n && $s[$j] !== $c) {
                    if ($s[$j] === '\\' && $j + 1 < $n) { $v .= $s[$j + 1] === 'n' ? "\n" : $s[$j + 1]; $j += 2; continue; }
                    $v .= $s[$j++];
                }
                if ($j >= $n) throw new \RuntimeException('open string');
                $out[] = ['t' => 'str', 'v' => $v, 'nl' => $nl]; $nl = false; $regexAllowed = false; $i = $j + 1; continue;
            }
            if ($c === '/' && $regexAllowed) {
                $j = $i + 1; $class = false;
                while ($j < $n && ($s[$j] !== '/' || $class)) {
                    if ($s[$j] === '\\') { $j += 2; continue; }
                    if ($s[$j] === '[') $class = true; elseif ($s[$j] === ']') $class = false;
                    if ($s[$j] === "\n") throw new \RuntimeException('open regular expression');
                    $j++;
                }
                $j++;
                while ($j < $n && ctype_alpha($s[$j])) $j++;
                $out[] = ['t' => 'regex', 'v' => substr($s, $i, $j - $i), 'nl' => $nl]; $nl = false; $regexAllowed = false; $i = $j; continue;
            }
            if (ctype_alpha($c) || $c === '_' || $c === '$') {
                $j = $i; while ($j < $n && (ctype_alnum($s[$j]) || $s[$j] === '_' || $s[$j] === '$')) $j++;
                $v = substr($s, $i, $j - $i);
                $out[] = ['t' => 'id', 'v' => $v, 'nl' => $nl]; $nl = false;
                $regexAllowed = in_array($v, ['return', 'typeof', 'in', 'of', 'case', 'do', 'else'], true); $i = $j; continue;
            }
            if (ctype_digit($c) || ($c === '.' && $i + 1 < $n && ctype_digit($s[$i + 1]))) {
                $j = $i; while ($j < $n && (ctype_alnum($s[$j]) || $s[$j] === '.')) $j++;
                $out[] = ['t' => 'num', 'v' => substr($s, $i, $j - $i), 'nl' => $nl]; $nl = false; $regexAllowed = false; $i = $j; continue;
            }
            $v = $c;
            foreach (['===', '!==', '>>>', '...', '==', '!=', '<=', '>=', '&&', '||', '++', '--', '+=', '-=', '*=', '/=', '=>', '??'] as $op) {
                if (substr($s, $i, strlen($op)) === $op) { $v = $op; break; }
            }
            $out[] = ['t' => 'p', 'v' => $v, 'nl' => $nl]; $nl = false;
            $regexAllowed = !in_array($v, [')', ']', '}', '++', '--'], true);
            $i += strlen($v);
        }
        return $out;
    }

    // ------------------------------------------------------------ parser

    private static function is(array $tokens, int $pos, string $v): bool
    {
        return isset($tokens[$pos]) && $tokens[$pos]['t'] !== 'str' && $tokens[$pos]['v'] === $v;
    }

    /** Tokens between a bracket at $pos and its partner; $pos ends behind the partner. */
    private static function group(array $tokens, int &$pos): array
    {
        $open = $tokens[$pos]['v'];
        $close = ['(' => ')', '[' => ']', '{' => '}'][$open];
        $depth = 0; $start = $pos + 1;
        for ($i = $pos; $i < count($tokens); $i++) {
            if ($tokens[$i]['t'] !== 'p') continue;
            if (in_array($tokens[$i]['v'], ['(', '[', '{'], true)) $depth++;
            elseif (in_array($tokens[$i]['v'], [')', ']', '}'], true) && --$depth === 0) {
                if ($tokens[$i]['v'] !== $close) throw new \RuntimeException('brackets do not match');
                $pos = $i + 1;
                return array_slice($tokens, $start, $i - $start);
            }
        }
        throw new \RuntimeException('open bracket');
    }

    private static function statements(array $tokens, int &$pos, bool $single = false): array
    {
        $out = [];
        $count = count($tokens);
        while ($pos < $count) {
            $tk = $tokens[$pos];
            if ($tk['t'] === 'p' && $tk['v'] === ';') { $pos++; continue; }
            if ($tk['t'] === 'p' && $tk['v'] === '{') {
                $inner = self::group($tokens, $pos); $p = 0;
                $out[] = ['k' => 'block', 'body' => self::statements($inner, $p)];
            } elseif ($tk['t'] === 'id' && $tk['v'] === 'if') {
                $pos++;
                if (!self::is($tokens, $pos, '(')) throw new \RuntimeException('if without condition');
                $cond = self::group($tokens, $pos);
                $then = self::statements($tokens, $pos, true);
                $else = null;
                if (self::is($tokens, $pos, ';') && self::is($tokens, $pos + 1, 'else')) $pos++;
                if (isset($tokens[$pos]) && $tokens[$pos]['t'] === 'id' && $tokens[$pos]['v'] === 'else') { $pos++; $else = self::statements($tokens, $pos, true); }
                $out[] = ['k' => 'if', 'cond' => $cond, 'then' => $then, 'else' => $else];
            } elseif ($tk['t'] === 'id' && in_array($tk['v'], ['for', 'while'], true)) {
                $pos++;
                $head = self::group($tokens, $pos);
                $out[] = ['k' => 'loop', 'head' => $head, 'body' => self::statements($tokens, $pos, true)];
            } elseif ($tk['t'] === 'id' && $tk['v'] === 'function' && isset($tokens[$pos + 1]) && $tokens[$pos + 1]['t'] === 'id') {
                $name = $tokens[$pos + 1]['v']; $pos += 2;
                self::group($tokens, $pos);
                $inner = self::group($tokens, $pos); $p = 0;
                $out[] = ['k' => 'func', 'name' => $name, 'body' => self::statements($inner, $p)];
            } else {
                $start = $pos; $depth = 0;
                while ($pos < $count) {
                    $x = $tokens[$pos];
                    if ($x['t'] === 'p') {
                        if (in_array($x['v'], ['(', '[', '{'], true)) $depth++;
                        elseif (in_array($x['v'], [')', ']', '}'], true)) $depth--;
                        elseif ($x['v'] === ';' && $depth === 0) break;
                    }
                    // A line end closes the statement where the next line cannot continue it.
                    if ($depth === 0 && $pos > $start && $x['nl'] && self::endsStatement($tokens[$pos - 1]) && self::startsStatement($x)) break;
                    $pos++;
                }
                $out[] = ['k' => 'expr', 'tokens' => array_slice($tokens, $start, $pos - $start)];
            }
            if ($single) break;
        }
        return $out;
    }

    private static function endsStatement(array $t): bool
    {
        return $t['t'] !== 'p' || in_array($t['v'], [')', ']', '}', '++', '--'], true);
    }

    private static function startsStatement(array $t): bool
    {
        return $t['t'] === 'id' || $t['t'] === 'str' || $t['t'] === 'num' || in_array($t['v'], ['{', '++', '--'], true);
    }

    private static function text(array $tokens): string
    {
        $s = ''; $prev = null;
        foreach ($tokens as $t) {
            $v = $t['t'] === 'str' ? "'" . str_replace("'", "\\'", $t['v']) . "'" : $t['v'];
            if ($prev !== null && ($prev['t'] === 'id' || $prev['t'] === 'num') && ($t['t'] === 'id' || $t['t'] === 'num')) $s .= ' ';
            $s .= $v; $prev = $t;
        }
        return $s;
    }

    // ------------------------------------------------------------ walker

    private const SKELETON = [
        '~^u5cmsswitchtowebapp=~',
        '~^(var )?webapp(mobile|desktop)symbol=~',
        '~^frombtmwebappnavlinkscrollto=~',
        '~^jQuery\.loadScript=function\(~',
        '~^(var )?contentinner=document\.createElement\(~',
        '~^contentinner\.id=~',
        '~^contentinner\.appendChild\(~',
        '~^content\.appendChild\(contentinner\)$~',
        '~^document\.getElementById\(\'(content|footer)\'\)\.innerHTML=\'<div id="\1inner">\'\+document\.getElementById\(\'\1\'\)\.innerHTML\+\'</div>\'$~',
        '~\.style\.height=(document\.getElementById\(\'contentinner\'\)|contentinner)\.style\.height$~',
        '~^(document\.getElementsByTagName\(\'html\'\)\[0\])\.style\.opacity=[01]$~',
    ];

    private function walk(array $nodes, bool $mobile, array $has = []): void
    {
        foreach ($nodes as $node) {
            switch ($node['k']) {
                case 'block': $this->walk($node['body'], $mobile, $has); break;
                case 'func':
                    if ($node['name'] === 'u5mkmobile') $this->walk($node['body'], $mobile, $has);
                    else $this->unknown[] = 'function ' . $node['name'] . '() { … }';
                    break;
                case 'loop':
                    $head = self::text($node['head']);
                    if (preg_match('~^(var )?\w+=0;\w+<\w+\.length;\w+\+\+$~', $head)) $this->walk($node['body'], $mobile, $has);
                    elseif ($head === 'content.firstChild') break;                       // moves the content into its wrapper
                    else $this->unknown[] = 'for/while (' . self::clip($head) . ') { … }';
                    break;
                case 'if': $this->condition($node, $mobile, $has); break;
                case 'expr': $this->expression($node['tokens'], $has); break;
            }
        }
    }

    private function condition(array $node, bool $mobile, array $has): void
    {
        $cond = self::text($node['cond']);
        // The older form of the view switch, and the control that leads back from the desktop view.
        $only = static fn(string $re) => $node['then'] && !array_filter($node['then'], static fn($n) => $n['k'] !== 'expr' || !preg_match($re, self::text($n['tokens'])));
        if ($only('~^u5cmsswitchtowebapp=(true|false)$~')) return;
        if (strpos($cond, "u5cmsfrcthsvw=desktop')>-1") !== false && $only('~webapp_monadesktop~')) return;
        $atoms = self::splitTop($node['cond'], '&&');
        $desktopOnly = false;
        foreach ($atoms as $atom) {
            $a = self::text($atom);
            if ($a === 'u5cmsswitchtowebapp') continue;
            if ($a === '!u5cmsswitchtowebapp') { $desktopOnly = true; continue; }
            if (preg_match('~^document\.getElementById\(\'([\w-]+)\'\)$~', $a, $m)) { $has[] = '#' . $m[1]; continue; }
            if (preg_match('~^document\.querySelector\(\'([^\'{};]+)\'\)$~', $a, $m)) { $has[] = $m[1]; continue; }
            if (preg_match('~^document\.getElements?By(Name|TagName|ClassName)\(\'[\w-]+\'\)(\[0\])?$~', $a)) continue;
            if (preg_match('~^typeof jsmobilegeneralloaded===?\'undefined\'$~', $a)) continue;
            if (preg_match('~^!(contentinner|document\.getElementById\(\'contentinner\'\))$~', $a)) return;   // wrapper element
            if (isset($this->bound[$a]) && $this->bound[$a][0] === 'el') { $has[] = $this->bound[$a][1]; continue; }
            if (strpos($cond, '!u5cmsswitchtowebapp') !== false) { $desktopOnly = true; continue; }
            $this->unknown[] = 'if (' . self::clip($cond) . ') { … }';
            return;
        }
        if ($desktopOnly) return;                                                        // the control that leads back to the mobile view
        $this->walk($node['then'], $mobile, $has);
        // An else branch of a mobile condition is desktop behaviour; of another condition it is not understood.
        if ($node['else'] !== null && !in_array('u5cmsswitchtowebapp', array_map([self::class, 'text'], $atoms), true)) $this->unknown[] = 'else branch of if (' . self::clip($cond) . ')';
    }

    private static function splitTop(array $tokens, string $op): array
    {
        $parts = [[]]; $depth = 0;
        foreach ($tokens as $t) {
            if ($t['t'] === 'p') {
                if (in_array($t['v'], ['(', '[', '{'], true)) $depth++;
                elseif (in_array($t['v'], [')', ']', '}'], true)) $depth--;
                elseif ($depth === 0 && $t['v'] === $op) { $parts[] = []; continue; }
            }
            $parts[count($parts) - 1][] = $t;
        }
        return $parts;
    }

    private function expression(array $tokens, array $has): void
    {
        if (!$tokens) return;
        $s = self::text($tokens);

        if (preg_match('~^u5cmsswitchtowebappifscreennarrowerthan=(\d+)$~', $s, $m)) { $this->threshold = (int)$m[1]; return; }

        // Element and element-list variables.
        if (preg_match('~^(?:var |let |const )?([A-Za-z_]\w*)=(.+)$~s', $s, $m) && strpos($m[1], '.') === false) {
            if (($sel = $this->element($m[2])) !== null) { $this->bound[$m[1]] = ['el', $sel]; return; }
            if (($sel = $this->elements($m[2])) !== null) { $this->bound[$m[1]] = ['list', $sel]; return; }
        }

        // The statement this is all about.
        if (preg_match('~^(.+)\.style\.([A-Za-z]+)=(.+)$~s', $s, $m) && ($sel = $this->element($m[1])) !== null) {
            foreach (self::SKELETON as $re) if (preg_match($re, $s)) return;
            $value = $this->value($m[3]);
            if ($value === null) { $this->unknown[] = self::clip($s); return; }
            if ($value !== '') $this->rule($sel, $m[2], $value, $has);
            return;
        }

        foreach (self::SKELETON as $re) if (preg_match($re, $s)) return;
        // Deferred steps of the stock script: fade-in, scroll position, search link of the menu.
        if ($tokens[0]['v'] === 'setTimeout' && isset($tokens[2]) && $tokens[2]['t'] === 'str' && preg_match('~opacity|scrollTo|webapp_monafloat~', $tokens[2]['v'])) return;

        // Loading of the general helper: its callback holds the site's styles.
        if (preg_match('~^jQuery\.loadScript\(\'([^\']*)\',function\(\)~', $s)) {
            $this->usesHelper = true;
            for ($i = 0; $i < count($tokens); $i++) {
                if ($tokens[$i]['t'] === 'id' && $tokens[$i]['v'] === 'function') {
                    $pos = $i + 1;
                    self::group($tokens, $pos);
                    $body = self::group($tokens, $pos); $p = 0;
                    $this->walk(self::statements($body, $p), true, $has);
                    return;
                }
            }
        }
        $this->unknown[] = self::clip($s);
    }

    private static function clip(string $s): string
    {
        $s = preg_replace('/\s+/', ' ', $s);
        return strlen($s) > 160 ? substr($s, 0, 157) . '…' : $s;
    }

    /** CSS selector of an expression that stands for one element. */
    private function element(string $e): ?string
    {
        if (preg_match('~^document\.getElementById\(\'([A-Za-z][\w-]*)\'\)$~', $e, $m)) return '#' . $m[1];
        if (preg_match('~^document\.getElementsByName\(\'([\w-]+)\'\)\[0\]$~', $e, $m)) return '[name="' . $m[1] . '"]';
        if (preg_match('~^document\.getElementsByTagName\(\'([a-z0-9]+)\'\)\[0\]$~i', $e, $m)) return strtolower($m[1]);
        if (preg_match('~^document\.(body|documentElement)$~', $e, $m)) return $m[1] === 'body' ? 'body' : 'html';
        if (preg_match('~^document\.querySelector\(\'([^\'{};]+)\'\)$~', $e, $m)) return $m[1];
        if (isset($this->bound[$e]) && $this->bound[$e][0] === 'el') return $this->bound[$e][1];
        if (preg_match('~^([A-Za-z_]\w*)\[\w+\]$~', $e, $m) && isset($this->bound[$m[1]]) && $this->bound[$m[1]][0] === 'list') return $this->bound[$m[1]][1];
        return null;
    }

    /** CSS selector of an expression that stands for a list of elements. */
    private function elements(string $e): ?string
    {
        if (preg_match('~^(.+)\.(getElementsByTagName|getElementsByClassName|querySelectorAll)\(\'([^\'{};]+)\'\)$~', $e, $m)) {
            $inner = $m[2] === 'getElementsByClassName' ? '.' . $m[3] : ($m[2] === 'getElementsByTagName' ? strtolower($m[3]) : $m[3]);
            if ($m[1] === 'document') return $inner;
            $outer = $this->element($m[1]);
            return $outer === null ? null : $outer . ' ' . $inner;
        }
        return null;
    }

    private const UNITLESS = ['opacity', 'zIndex', 'lineHeight', 'fontWeight', 'flex', 'flexGrow', 'flexShrink', 'order', 'zoom'];

    /** CSS value of a JavaScript expression; '' when the browser would ignore it, null when not understood. */
    private function value(string $v): ?string
    {
        if (preg_match('~^\'([^\'{};<>]*)\'$~', $v, $m)) return trim($m[1]);
        if (preg_match('~^-?\d+(\.\d+)?$~', $v)) return $v;                               // checked against the property in rule()
        // Share of the content width, as the stock script computes it for images and lists.
        if (preg_match('~^Math\.(?:floor|round|ceil)\(document\.getElementById\(\'content\'\)\.clientWidth\*(\d*\.?\d+)\)\+\'px\'$~', $v, $m)) {
            return 'calc(' . rtrim(rtrim(number_format((float)$m[1] * 100, 2, '.', ''), '0'), '.') . ' * var(--u5r-width) / 100)';
        }
        return null;
    }

    private function rule(string $selector, string $property, string $value, array $has): void
    {
        if (preg_match('~^-?\d+(\.\d+)?$~', $value) && (float)$value != 0.0 && !in_array($property, self::UNITLESS, true)) return;   // a length without unit has no effect
        if ($property === 'cssFloat') $property = 'float';
        $css = strtolower(preg_replace('/[A-Z]/', '-$0', $property));
        if (preg_match('~^(webkit|moz|ms)-~', $css)) $css = '-' . $css;

        // The wrappers the script created around content and footer are the elements themselves here.
        $selector = preg_replace('~^#(content|footer)inner\b~', '#$1', $selector);

        // The web-app menu is the NG navigation bar: colours and type carry over, its geometry does not.
        if (preg_match('~^#webapp_(mona\w*)~', $selector, $m)) {
            $map = [
                'monalinka' => ['background' => '--u5r-bar-background', 'background-color' => '--u5r-bar-background', 'color' => '--u5r-bar-color'],
                'monaclose' => ['background' => '--u5r-accent', 'background-color' => '--u5r-accent'],
                'mona' => ['font-size' => '--u5r-nav-font-size', 'background' => '--u5r-nav-background', 'background-color' => '--u5r-nav-background', 'color' => '--u5r-nav-color', 'font-family' => '--u5r-nav-font-family'],
            ];
            if ($selector === '#webapp_' . $m[1] && isset($map[$m[1]][$css])) $this->vars[$map[$m[1]][$css]] = $value;
            else $this->dropped[] = $selector . ' { ' . $css . ': ' . $value . ' }';
            return;
        }
        $own = strtok($selector, ' ');
        $has = array_values(array_unique(array_filter($has, static fn($h) => $h !== $selector && $h !== $own && $h !== $own . 'inner' && strpos($h, '#webapp_') !== 0)));
        $this->rules[] = [$selector, $css, $value, $has];
    }

    // ------------------------------------------------------------ output

    /** The rules as a stylesheet for small screens. */
    public function css(string $indent = '  '): string
    {
        $out = '';
        if ($this->vars) {
            $out .= $indent . ".u5r {\n";
            foreach ($this->vars as $k => $v) $out .= $indent . '  ' . $k . ': ' . $v . ";\n";
            $out .= $indent . "}\n";
        }
        $groups = [];
        foreach ($this->rules as [$sel, $prop, $value, $has]) {
            $prefix = '.u5r' . implode('', array_map(static fn($h) => ':has(' . $h . ')', $has)) . ' ';
            $full = preg_match('~^(html|body)\b~', $sel) ? ($sel === 'html' ? rtrim($prefix) : $prefix . $sel) : $prefix . $sel;
            $last = count($groups) - 1;
            if ($last >= 0 && $groups[$last][0] === $full) $groups[$last][1][$prop] = $value;
            else $groups[] = [$full, [$prop => $value]];
        }
        foreach ($groups as [$sel, $decl]) {
            $out .= $indent . $sel . " {\n";
            // Inline styles outrank every stylesheet; "!important" keeps that rank.
            foreach ($decl as $p => $v) $out .= $indent . '  ' . $p . ': ' . $v . " !important;\n";
            $out .= $indent . "}\n";
        }
        return $out;
    }
}
