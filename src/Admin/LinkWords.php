<?php
namespace U5\Admin;

use U5\App;
use U5\Text;

/**
 * Where the title of a page is the text of a link.
 *
 * A link without words of its own, [name], reads as the title of the page
 * it leads to (Objects::linkText). So a change to a title changes the
 * text of links on other pages, and of entries in the navigation, that
 * nobody opened. This lists them for the editor of the title, text by text:
 * the links that take the title, and the links to the same page that carry
 * words of their own and therefore keep them. A button to the page is a link
 * here: with words it keeps them, without it reads the title.
 *
 * A text in one language takes the title of that language. Once a page has
 * been indexed, which every save brings about, each language has one: the
 * title typed, or, where none is typed, the first words of the text followed
 * by " . . ." (indexer.php), made again whenever the page is saved. So the
 * answer is given per language of the texts the links stand in.
 */
final class LinkWords
{
    /**
     * @return array<int, array{title: list<array{page: string, n: int}>, own: list<array{page: string, words: string, n: int}>}>
     *         by the language (1 to 5) of the text the links stand in; only languages with a link to $name
     */
    public static function of(App $app, string $name): array
    {
        $like = '%' . addcslashes($name, '%_\\') . ']%';
        $rows = $app->db()->all("SELECT name, content_1, content_2, content_3, content_4, content_5 FROM resources
            WHERE deleted=0 AND typ='p' AND (content_1 LIKE ? OR content_2 LIKE ? OR content_3 LIKE ? OR content_4 LIKE ? OR content_5 LIKE ?) ORDER BY name", [$like, $like, $like, $like, $like]);
        $out = [];
        foreach ($rows as $r) {
            for ($i = 1; $i <= 5; $i++) {
                $text = (string)($r['content_' . $i] ?? '');
                if (!str_contains($text, $name . ']')) continue;
                // A reference keeps its meaning inside an HTML section written by hand, so those are read too.
                if (!preg_match_all('/\[([^\[\]\n]*)\]/', $text, $m)) continue;
                $title = 0; $own = [];
                foreach ($m[1] as $inner) {
                    $pos = strrpos($inner, ':');
                    $target = explode('?', $pos === false ? $inner : substr($inner, $pos + 1), 2)[0];
                    if ($target !== $name) continue;
                    $human = $pos === false ? '' : substr($inner, 0, $pos);
                    if ($human === '$$$') continue;                                   // the page is included there, not linked
                    if ($human !== '' && $human[0] === ':') $human = substr($human, 1); // a button: [:words:name], or [:name] with the title
                    if ($human === '' || $human === 'linktext') { $title++; continue; }
                    $own[$human] = ($own[$human] ?? 0) + 1;
                }
                if ($title) $out[$i]['title'][] = ['page' => (string)$r['name'], 'n' => $title];
                foreach ($own as $words => $n) $out[$i]['own'][] = ['page' => (string)$r['name'], 'words' => Text::decode((string)$words), 'n' => $n];
            }
        }
        foreach ($out as $i => $x) $out[$i] += ['title' => [], 'own' => []];
        ksort($out);
        return $out;
    }
}
