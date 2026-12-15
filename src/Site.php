<?php
namespace U5;

/**
 * Site-wide settings stored in the database (languages, sizes, title suffix,
 * login texts, syntax definitions) and the resource lookup used while one
 * request renders.
 */
final class Site
{
    private App $app;
    private ?array $languages = null;
    private ?array $sizes = null;
    private ?array $inserts = null;
    private ?array $loginTexts = null;
    private ?array $titleSuffix = null;
    private array $resourceCache = [];

    /**
     * Request state. As in earlier releases $_GET['c'] and $_GET['l'] are the
     * single source of truth: template slots and classic page code may change
     * them while a page is assembled (the content slot falls back to the
     * homepage, the navigation fills an empty page name, ...), and everything
     * rendered afterwards sees the new value.
     *
     * @property string $page  current object name ($_GET['c'])
     * @property string $lang  language code as requested ($_GET['l'])
     * @property-read int $slot language slot 1..5 (1 when the code is unknown)
     */
    public int $previewMode = 0;   // 1 = backend preview (forms disabled), 2 = classic p=2

    public function __get(string $name)
    {
        if ($name === 'page') return is_string($_GET['c'] ?? null) ? $_GET['c'] : '';
        if ($name === 'lang') return is_string($_GET['l'] ?? null) ? $_GET['l'] : '';
        if ($name === 'slot') return $this->slotOf($this->lang) ?? 1;
        throw new \LogicException('Unknown site property ' . $name);
    }

    public function __set(string $name, $value): void
    {
        if ($name === 'page') { $_GET['c'] = (string)$value; return; }
        if ($name === 'lang') { $_GET['l'] = (string)$value; return; }
        throw new \LogicException('Unknown site property ' . $name);
    }

    public function __construct(App $app) { $this->app = $app; }

    // ------------------------------------------------------------ languages

    public function languageRow(): array
    {
        if ($this->languages === null) {
            $this->languages = $this->app->db()->one('SELECT * FROM languages') ?? [];
        }
        return $this->languages;
    }

    /** Language codes of the five slots; blank slots use the legacy placeholders 10..50. */
    public function codes(): array
    {
        $row = $this->languageRow();
        $codes = [];
        for ($i = 1; $i <= 5; $i++) {
            $c = (string)($row['lan' . $i . 'na'] ?? '');
            $codes[$i] = str_replace(' ', '', $c) === '' ? (string)($i * 10) : $c;
        }
        return $codes;
    }

    public function names(): array
    {
        $row = $this->languageRow();
        $n = [];
        for ($i = 1; $i <= 5; $i++) $n[$i] = (string)($row['lan' . $i . 'name'] ?? '');
        return $n;
    }

    /** Slots that are actually configured (have a real code). */
    public function activeSlots(): array
    {
        $row = $this->languageRow();
        $out = [];
        for ($i = 1; $i <= 5; $i++) if (trim((string)($row['lan' . $i . 'na'] ?? '')) !== '') $out[] = $i;
        return $out ?: [1];
    }

    public function slotOf(string $code): ?int
    {
        foreach ($this->codes() as $i => $c) if ($c === $code) return $i;
        return null;
    }

    /** A translated system text from the languages table (term, notpub, czoom, ...). */
    public function phrase(string $key): string
    {
        $row = $this->languageRow();
        return (string)Text::pick([$row[$key . '_1'] ?? '', $row[$key . '_2'] ?? '', $row[$key . '_3'] ?? '', $row[$key . '_4'] ?? '', $row[$key . '_5'] ?? ''], $this->slot);
    }

    // ------------------------------------------------------------ other settings

    public function sizes(): array
    {
        if ($this->sizes === null) {
            $row = $this->app->db()->one('SELECT * FROM sizes') ?? [];
            $this->sizes = array_map(static fn($v) => (int)$v, $row);
            $this->sizes += ['tosquare' => 1, 'cropedge' => 0];
        }
        return $this->sizes;
    }

    public function size(string $k): int { return (int)($this->sizes()[$k] ?? 0); }

    public function titleSuffix(): string
    {
        if ($this->titleSuffix === null) $this->titleSuffix = $this->app->db()->one('SELECT * FROM titlefixum') ?? [];
        $r = $this->titleSuffix;
        return (string)Text::pick([$r['1'] ?? '', $r['2'] ?? '', $r['3'] ?? '', $r['4'] ?? '', $r['5'] ?? ''], $this->slot);
    }

    public function loginText(string $key): string
    {
        if ($this->loginTexts === null) $this->loginTexts = $this->app->db()->one('SELECT * FROM loginglobals') ?? [];
        $r = $this->loginTexts;
        return (string)Text::pick([$r[$key . '_1'] ?? '', $r[$key . '_2'] ?? '', $r[$key . '_3'] ?? '', $r[$key . '_4'] ?? '', $r[$key . '_5'] ?? ''], $this->slot);
    }

    /** Syntax definitions, longest opening token first (same order as earlier releases). */
    public function inserts(): array
    {
        if ($this->inserts === null) {
            $this->inserts = $this->app->db()->all("SELECT * FROM inserts WHERE source1 NOT LIKE '[' AND source1 NOT LIKE '[h:]' ORDER BY LENGTH(source1) DESC");
        }
        return $this->inserts;
    }

    // ------------------------------------------------------------ resources

    /** The live (not deleted) resource; archived resources (deleted=2) stay reachable as before. */
    public function resource(string $name): ?array
    {
        if (!array_key_exists($name, $this->resourceCache)) {
            $this->resourceCache[$name] = $this->app->db()->one('SELECT * FROM resources WHERE deleted!=1 AND name=? LIMIT 1', [$name]);
        }
        return $this->resourceCache[$name];
    }

    public function forget(string $name): void { unset($this->resourceCache[$name]); }

    public function homepage(): ?array
    {
        return $this->app->db()->one('SELECT * FROM resources WHERE deleted!=1 AND ishomepage=1 LIMIT 1');
    }

    /** Field of a resource in the current language with the legacy fallback. */
    public function field(?array $row, string $field): string
    {
        return $row ? (string)Text::field($row, $field, $this->slot) : '';
    }

    /** Uploaded files of a media resource: language file first, then any file (legacy getfile.inc.php). */
    public function files(string $name): array
    {
        $dir = $this->app->path('r/' . $name);
        $byLang = ['', '', '', '', ''];
        $fallback = '';
        if (!is_dir($dir)) return ['slots' => $byLang, 'fallback' => ''];
        $codes = $this->codes();
        foreach (scandir($dir) ?: [] as $f) {
            if ($f === '.' || $f === '..') continue;
            for ($i = 1; $i <= 5; $i++) if (str_contains($f, $name . '_' . $codes[$i])) $byLang[$i - 1] = $f;
            if ($f !== '') $fallback = $f;
        }
        if ($byLang[0] === '') $byLang[0] = $fallback;
        return ['slots' => $byLang, 'fallback' => $fallback];
    }

    /** The file of a media resource for the current language (legacy def($file_1..5)). */
    public function file(string $name): string
    {
        return (string)Text::pick($this->files($name)['slots'], $this->slot);
    }
}
