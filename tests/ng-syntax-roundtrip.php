<?php
/*
 * The converter between the classic and the NG notation (src/Syntax/Converter.php).
 *
 *   php tests/ng-syntax-roundtrip.php SITE_ROOT [DATABASE ...]
 *
 * 1. Named cases: a classic text gives the expected NG text and comes back.
 * 2. Every page text of the site (and of each further DATABASE of the same
 *    account) comes back character for character; the share converted
 *    without a ":::classic" block is printed.
 * 3. Generated texts - tokens, references, punctuation and line breaks in
 *    random order, well formed or not - come back character for character.
 * Reads only.
 */
if (PHP_SAPI !== 'cli' || empty($argv[1]) || !is_file($argv[1] . '/bootstrap.php')) { fwrite(STDERR, "usage: php tests/ng-syntax-roundtrip.php SITE_ROOT [DATABASE ...]\n"); exit(2); }
$root = realpath($argv[1]);
chdir($root);
$_SERVER += ['REQUEST_URI' => '/', 'HTTP_HOST' => 'localhost', 'SERVER_NAME' => 'localhost'];
require $root . '/bootstrap.php';

use U5\App;
use U5\Text;
use U5\Syntax\Converter;

$pass = $fail = 0;
$check = function ($ok, $what, $detail = '') use (&$pass, &$fail) {
    if ($ok) { $pass++; echo "PASS $what\n"; } else { $fail++; echo "FAIL $what " . (is_string($detail) ? $detail : json_encode($detail, JSON_UNESCAPED_UNICODE)) . "\n"; }
};

// ---- 1. named cases, with the syntax table of the standard site and a few objects
$table = [['[b]', '[/]'], ['[i]', '[/]'], ['[u]', '[/]'], ['[x]', '[/]'], ['[h]', '[/]'], ['[m]', '[/]'], ['[up]', '[/]'], ['[dn]', '[/]'], ['[hot]', '[/]'], ['[<]', '[/]'], ['[>]', '[/]'], ['[v]', '[/]'],
    ['[c]', '[-]'], ['[r]', '[-]'], ['[j]', '[-]'], ['[n]', '[-]'], ['[!]', '[-]'], ['[[[[', ']]]]'], ['[[[', ']]]'], ['[[', ']]'], ['[/]', ''], ['[-]', ''], ['[_]', ''],
    ['[u:]', '[:u]'], ['[o:]', '[:o]'], ['---', '---<br />'], ['[t:]', '[:t]'], ['[fo:]', '[:fo]'], ['[:fi]', '[:fo]'], ['[?:]', '[:?]'], ['[??:]', '[:??]'], ['[ca:]', '[:ca]'], ['[:??]', ''], ['[bq:]', '[:bq]'], ['[ab]', '[/ab]'], ['[au:]', '[:au]'], ['[go:]', '[:go]'], ['[mf]', ''], ['[pr:]', '[:pr]'], ['[:fo]', ''], ['[:u]', ''], ['[:o]', ''], ['[:?]', ''], ['[h:]', '[:h]'], ['[', ']'], ['(¨', '¨)'], ['¶', '']];
$types = ['start' => 'p', 'contact' => 'p', 'sneaker' => 'i', 'album' => 'a', 'film' => 'v', 'terms' => 'd', 'partner' => 'e', 'dat' => 's', 'footer' => 'p'];
$c = new Converter($table, static fn($n) => $types[$n] ?? null);
$cases = [
    'main title'                         => ['[[[[Welcome]]]]', '# Welcome'],
    'subtitle and under-subtitle'        => ["[[[Courses]]]\n[[Dates]]", "## Courses\n### Dates"],
    'bold and italic'                    => ['A [b]bold[/] and an [i]italic[/] word', 'A **bold** and an *italic* word'],
    'bold around italic'                 => ['[b]very [i]much[/] so[/]', '**very *much* so**'],
    'italic directly around bold'        => ['[i][b]x[/][/]', '*:bold[x]*'],
    'bold directly around italic'        => ['[b][i]x[/] y[/]', '***x* y**'],
    'bold inside bold'                   => ['[b]a [b]b[/] c[/]', '**a :bold[b] c**'],
    'a span over two paragraphs'         => ["[b]one\n\ntwo[/] and [i]three[/]", ":bold[one\n\ntwo] and *three*"],
    'underlined, crossed out, marked'    => ['[u]a[/] [x]b[/] [h]c[/]', '__a__ ~~b~~ ==c=='],
    'superscript and subscript'          => ['m[up]2[/] and H[dn]2[/]O', 'm^2^ and H~2~O'],
    'spans without a Markdown form'      => ['[hot]new[/] [<]big[/] [m]code[/]', ':hot[new] :larger[big] :mono[code]'],
    'title with a span'                  => ['[[[[The [i]new[/] hall]]]]', '# The *new* hall'],
    'title inside a line'                => ['Before [[[x]]] after', 'Before :h2[x] after'],
    'link to a page'                     => ['See [contact] or [write to us:contact].', 'See [[contact]] or [[contact|write to us]].'],
    'link with a query'                  => ['[more:start?x=1]', '[[start?x=1|more]]'],
    'picture and album on the page'      => ["[sneaker]\n[album]", "![[sneaker]]\n![[album]]"],
    'picture with a layout'              => ['[:::sneaker] [::::::sneaker]', '![[sneaker|right small]] ![[sneaker|right large]]'],
    'included page'                      => ['[$$$:footer]', '![[footer]]'],
    'button'                             => ['[:Register now:contact]', '[[contact|Register now|button]]'],
    'document and link object with text' => ['[Terms (PDF):terms], [our partner:partner]', '[[terms|Terms (PDF)]], [[partner|our partner]]'],
    'record command'                     => ['[course*,town|courseentry|?|(authuser)|1|<b>$id: |</b>:dat]', '{{dat fields="course*,town" form="courseentry" id="?" where="(authuser)" status="1" before="<b>$id: " after="</b>"}}'],
    'record command with empty parts'    => ['[name|orders||||<li>|:dat]', '{{dat fields="name" form="orders" before="<li>" after=""}}'],
    'record command with a quote mark'   => ['[name|orders|ALL|||<p class="x">|</p>||~name ASC:dat]', '{{dat fields="name" form="orders" id="ALL" before="<p class=\\"x\\">" after="</p>" sort="~name ASC"}}'],
    'preformatted text'                  => ["[pr:]line one\n  line * two[:pr]", "```\nline one\n  line * two\n```"],
    'preformatted text with notation'    => ["[pr:]a [b]b[/][:pr]", ":pre[a **b**]"],
    'text in brackets stays text'        => ['Price [1] and [see below]', 'Price [1] and [see below]'],
    'placeholders'                       => ['[_pagename_] in [_language_]', '{{pagename}} in {{language}}'],
    'centred block on its lines'         => ["[c]Opening hours\nMon to Fri[-]\nNext", ":::center\nOpening hours\nMon to Fri\n:::\nNext"],
    'block inside a line'                => ['a [r]b[-] c', 'a :right[b] c'],
    'block that starts with a picture'    => ["[j][sneaker] A [b]shoe[/] is\n\nfootwear.[-]", ":::justify\n![[sneaker]] A **shoe** is\n\nfootwear.\n:::"],
    'note with a bold word'              => ['[n]Please [b]register[/] early.[-]', ":::note\nPlease **register** early.\n:::"],
    'separator'                          => ["above\n[_]\nbelow", "above\n---\nbelow"],
    'HTML section on its lines'          => ["[h:]\n<div class=\"x\">\n<?php echo 1; ?>\n</div>\n[:h]", ":::html\n<div class=\"x\">\n<?php echo 1; ?>\n</div>\n:::"],
    'HTML inside a line'                 => ['Total: [h:]<b>12</b>[:h] items', 'Total: `<b>12</b>`{=html} items'],
    'a line of HTML'                     => ["Before\n[h:]<table class=\"x\"><tr><th>Name</th></tr>[:h]\n[h:]</table>[:h]\nAfter", "Before\n<table class=\"x\"><tr><th>Name</th></tr>\n</table>\nAfter"],
    'a line of PHP'                      => ['[h:]<?php echo date("Y"); ?>[:h]', '<?php echo date("Y"); ?>'],
    'single tags inside a line'          => ['A [h:]<span class="x">[:h]marked[h:]</span>[:h] word[h:]<br>[:h]', 'A <span class="x">marked</span> word<br>'],
    'a tag that starts a line'           => ['[h:]<b>[:h]Hello[h:]</b>[:h] world', '`<b>`{=html}Hello</b> world'],
    'text that looks like HTML'          => ["<b> is a tag\nUse <br> here, and 3 < 4 > 2", "\\<b> is a tag\nUse \\<br> here, and 3 < 4 > 2"],
    'HTML with a backtick'               => ['x [h:]<code>a`b</code> y[:h]', 'x ``<code>a`b</code> y``{=html}'],
    'references in HTML stay as typed'   => ["[h:]\n<p>[sneaker] [b]x[/]</p>\n[:h]", ":::html\n<p>[sneaker] [b]x[/]</p>\n:::"],
    'characters that are notation'       => ['2 * 3 = 6, a_b, ~5, x^2, C:\\dir, `tick`', '2 \\* 3 = 6, a_b, \\~5, x\\^2, C:\\\\dir, \\`tick\\`'],
    'a line that looks like a title'     => ['# not a title', '\\# not a title'],
    'brackets written out'               => ['(¨b¨) is bold', '\\[b\\] is bold'],
    'a word and a colon before brackets' => ['see note:hot[1]', 'see note\\:hot[1]'],
    'unordered list'                     => ["Intro\n[u:]\n---one---\n---[b]two[/]---\n[:u]\nOutro", "Intro\n- one\n- **two**\nOutro"],
    'ordered list'                       => ["[o:]\n---first---\n---second---\n[:o]", "1. first\n2. second"],
    'two lists, one after the other'     => ["[u:]\n---a---\n[:u]\n[u:]\n---b---\n[:u]", "- a\n:::classic\n[u:]\n---b---\n[:u]\n:::"],
    'a list written another way'         => ["[u:]---a---[:u]", ":::classic\n[u:]---a---[:u]\n:::"],
    'quotation'                          => ["[bq:]To be,\n\nor not.[:bq]", "> To be,\n>\n> or not."],
    'tabs in a row'                      => ["[?:]Beethoven???Born in Bonn.[:?]\\¶\n\\¶\n[?:]Mozart???Born in [b]Salzburg[/].[:?]\\¶\n[?:]Haydn???\nBorn in Rohrau.[:?]\nAfter", ":::tab Beethoven\nBorn in Bonn.\n:::\n\n:::tab Mozart\nBorn in **Salzburg**.\n:::\n:::tab Haydn\n\nBorn in Rohrau.\n:::\nAfter"],
    'tabs on lines of their own'         => ["[?:]One???a[:?]\n[?:]Two???b[:?]", ":::tab One\na\n:::\n:tab[Two???b]"],
    'expandable items'                   => ["¶[??:]First question???First answer.[:??]\n¶[??:]Second???Second answer,\nin two lines.[:??]", ":::details First question\nFirst answer.\n:::\n:::details Second\nSecond answer,\nin two lines.\n:::"],
    'a title that is a question'         => ["¶[??:]Where is it? ???In the hall.[:??]", ":::details Where is it?\nIn the hall.\n:::"],
    'an expandable item inside a line'   => ['See [??:]more???the rest[:??] here', 'See :details[more???the rest] here'],
    'captions of album pictures'         => ["[ca:][ca]100>>>The hall[/]\n     [ca]101>>>Stage & lights[/]\n[ca]102>>>[/][:ca]", ":::captions\n100: The hall\n     101: Stage & lights\n102:\n:::"],
    'abbreviation'                       => ['[ab]Learning Management System=LMS[/ab]', ':abbr[LMS]{Learning Management System}'],
    'table with header cells'            => ["[t:]\n||    |* ZH *|* BE *||;\n||* Temp *| 22 | [more:contact] ||;\n[:t]", "|    |# ZH |# BE |\n|# Temp | 22 | [[contact|more]] |"],
    'a table with a stray bar stays'     => ["[t:]\n||a|b|\n[:t]", ":::classic\n[t:]\n||a|b|\n[:t]\n:::"],
    'form with a group of fields'        => ["[fo:]\n[fi:]\n[le:]Your data[:le]\n[h:]\n<input name=\"x\" />\n[:h]\n[:fi]\n[:fo]", ":::form\n:::fieldset Your data\n:::html\n<input name=\"x\" />\n:::\n:::\n:::"],
    'spaces at the ends of lines stay'   => ["[[[[Title]]]]  \n[c]mid[-] \n[fo:] \n[h:] \n<p>\n[:h]\t\n[:fo]  ", "# Title  \n:::center\nmid\n::: \n:::form \n:::html \n<p>\n:::\t\n:::  "],
    'named pairs inside a line'          => ['[au:]You are signed in as[:au] [go:]start[:go]', ':auth[You are signed in as] :goto[start]'],
    'records a visitor may edit'         => ['[mf]', ':editable[]'],
    'lines that look like a list'        => ["- not an item\n1. not numbered\n> not quoted\n| not a table |", "\\- not an item\n1\\. not numbered\n\\> not quoted\n\\| not a table |"],
    'a stray close stays classic'        => ["fine [b]x[/]\nstray [/] here\nfine", "fine **x**\n:::classic\nstray [/] here\n:::\nfine"],
    'an open HTML section stays classic' => ["a\n[h:]<p>", ":::classic\na\n[h:]<p>\n:::"],
    'classic text with a line of colons' => ["[b]open\n:::\nand never closed", "::::classic\n[b]open\n:::\nand never closed\n::::"],
    'table followed by spaces'           => ["[t:]\n||a|b||;\n[:t]  \nnext", "|a|b|  \nnext"],
    'a chart of the answers of a form'   => ["Results\n[h:]<!--u5ng-chart|walks|-->[:h]\nMore", "Results\n{{chart form=\"walks\"}}\nMore"],
    'a chart with its options'           => ['[h:]<!--u5ng-chart|!poll|fields=slot,day_mandatory;status=4;from=10-->[:h]', '{{chart form="!poll" fields="slot,day_mandatory" status="4" from="10"}}'],
    'a chart inside a line'              => ['See [h:]<!--u5ng-chart|walks|from=3-->[:h] here', 'See {{chart form="walks" from="3"}} here'],
];
foreach ($cases as $what => [$classic, $ng]) {
    $got = $c->toNg($classic);
    $check($got === $ng && $c->toClassic($got) === $classic, $what, ['ng' => $got, 'back' => $c->toClassic($got)]);
}
// A chart mark that the converter would not write itself stays the HTML it is: nothing is read into it.
foreach (['[h:]<!--u5ng-chart|walks|from=1-->[:h]', '[h:]<!--u5ng-chart|walks|status=4;fields=slot-->[:h]', '[h:]<!--u5ng-chart|walks|colour=red-->[:h]', '[h:]<!--u5ng-chart|walks-->[:h]'] as $k => $odd) {
    $got = $c->toNg($odd);
    $check(!str_contains($got, '{{chart') && $c->toClassic($got) === $odd, 'a chart mark written another way stays HTML (' . ($k + 1) . ')', ['ng' => $got, 'back' => $c->toClassic($got)]);
}
// What an author types in the NG notation reads as intended.
$typed = [
    'typed HTML: a table around a command'     => ["<table id=\"t\">\n{{dat fields=\"name\" form=\"orders\" before=\"<tr><td>\" after=\"</td></tr>\"}}\n</table>", "[h:]<table id=\"t\">[:h]\n[name|orders||||<tr><td>|</td></tr>:dat]\n[h:]</table>[:h]"],
    'typed HTML: tags in a sentence'           => ['Press <kbd>Ctrl</kbd> and **S** <br> now', 'Press [h:]<kbd>[:h]Ctrl[h:]</kbd>[:h] and [b]S[/] [h:]<br>[:h] now'],
    'typed HTML: a script tag is text in a line' => ['see <script> here', 'see <script> here'],
    'typed: tabs separated by an empty line'   => [":::tab One\na\n:::\n\n:::tab Two\nb\n:::", "[?:]One???a[:?]\\¶\n\\¶\n[?:]Two???b[:?]"],
    'typed: a button for all expandable items' => [':expandall[Open all|Close all]', null],
    'code in backticks is literal'             => ['Type `[b]` for bold', 'Type [m](¨b¨)[/] for bold'],
    'a block of code is literal'               => ["```\nif (a[0]) *p = 1;\n```", "[pr:]if (a(¨0¨)) *p = 1;[:pr]"],
    'record command, parts in any order'       => ['{{dat form="orders" fields="name"}}', '[name|orders:dat]'],
    'records as a table'                       => ['{{dat fields="name*,town" form="orders" status="1" table="Name, Town & country"}}', '[h:]<table class="table"><tr><th>Name</th><th>Town &amp; country</th></tr>[:h][name*,town|orders|||1|<tr><td>|</td></tr>|</td><td>:dat][h:]</table>[:h]'],
    'records with links to edit and delete'    => ['{{dat fields="name*" form="!jokes" id="ALL" table="Name" actions="edit,delete=Remove"}}', '[h:]<table class="table"><tr><th>Name</th><th></th></tr>[:h][name*|!jokes|ALL|||<tr><td>|</td><td><a class="u5recordedit" href="e?n=!jokes&id=$id">edit</a> <a class="u5recorddelete" href="d?n=!jokes&id=$id">Remove</a></td></tr>|</td><td>:dat][h:]</table>[:h]'],
    'actions need a table'                     => ['{{dat fields="name" form="orders" actions="edit"}}', '{{dat fields="name" form="orders" actions="edit"}}'],
    'a note for editors, as a block'            => ["Before\n:::comment\nAsk Ada [see mail] <b>x</b> --> 100% \\ ok\nsecond line\n:::\nAfter", "Before\n[h:]<!--u5ng-comment:\nAsk Ada %5Bsee mail%5D %3Cb%3Ex%3C/b%3E --%3E 100%25 %5C ok\nsecond line\n-->[:h]\nAfter"],
    'a note for editors, inside a line'         => ['A line :comment[check \\[2027\\] <?php x ?>] goes on.', 'A line [h:]<!--u5ng-comment:check %5B2027%5D %3C?php x ?%3E-->[:h] goes on.'],
    'an empty note'                             => ['a :comment[] b', 'a [h:]<!--u5ng-comment:-->[:h] b'],
    'an article with a limited stock'           => [":::form\n:::fields\nPears: stock 6 each 2 as pear\n:::\n:::", "[fo:]\n[h:]\n<label for=\"u5f-pear\">Pears</label><input type=\"text\" inputmode=\"numeric\" size=\"5\" id=\"u5f-pear\" name=\"pear_MAX_1234_6_2\" onchange=\"MAX(this.name)\" /><span></span>\n<script src=\"MAX\"></script>\n[:h]\n[:fo]"],
    'a stock cannot be mandatory'               => [":::fields\nPears*: stock 6\n:::", ":::fields\nPears*: stock 6\n:::"],
    'remember goes with fields that are typed'  => [":::fields\nAgree: checkbox remember\n:::", ":::fields\nAgree: checkbox remember\n:::"],
    'a submit line takes one option only'       => [":::fields\nsave: submit quickly\n:::", ":::fields\nsave: submit quickly\n:::"],
    'a scale with a choice that is no step'     => [":::fields\nUseful*: scale No | Yes | (I do not know)\n:::", "[h:]\n<label for=\"u5f-useful_mandatory\">Useful*</label><select id=\"u5f-useful_mandatory\" name=\"useful_mandatory\"><option value=\"\"></option><option value=\"+1\">No</option><option value=\"+2\">Yes</option><option value=\"+9\">I do not know</option></select>\n[:h]"],
    'a step after a choice that is none'        => [":::fields\nUseful: scale No | (unsure) | Yes\n:::", ":::fields\nUseful: scale No | (unsure) | Yes\n:::"],
    'who gets a message, in one line'          => [":::form\n:::fields\nmail: visitor, organizer\nName: text\n:::\n:::", "[fo:]\n[h:]\n<input type=\"hidden\" name=\"in2my\" value=\"off\" />\n<label for=\"u5f-name\">Name</label><input type=\"text\" id=\"u5f-name\" name=\"name\" />\n[:h]\n[:fo]"],
    'records as a list'                        => ['{{dat fields="course*,town" form="courses" list=", "}}', '[h:]<ul class="u5records">[:h][course*,town|courses||||<li>|</li>|, :dat][h:]</ul>[:h]'],
    'a list whose entries lead to a page'      => ['{{dat fields="course*,town" form="courses" status="1" list=" / " link="coursedetail"}}', '[h:]<ul class="u5records">[:h][course*,town|courses|||1|<li><a class="u5recordlink" href="index.php?c=coursedetail&id=$id">|</li>|</a> / :dat][h:]</ul>[:h]'],
    'a list of one field with a link'          => ['{{dat fields="course*" form="courses" list="" link="coursedetail"}}', '[h:]<ul class="u5records">[:h][course*|courses||||<li><a class="u5recordlink" href="index.php?c=coursedetail&id=$id">|</a></li>|:dat][h:]</ul>[:h]'],
    'a table whose first column leads to a page' => ['{{dat fields="course*,town,fee" form="courses" table="Course,Town,Fee" link="!detail" actions="edit"}}', '[h:]<table class="table"><tr><th>Course</th><th>Town</th><th>Fee</th><th></th></tr>[:h][course*,town,fee|courses||||<tr><td><a class="u5recordlink" href="index.php?c=!detail&id=$id">|</td><td><a class="u5recordedit" href="e?n=courses&id=$id">edit</a></td></tr>|</a></td><td>@@</td><td>:dat][h:]</table>[:h]'],
    'a link needs a list or a table'           => ['{{dat fields="course*" form="courses" link="coursedetail"}}', '{{dat fields="course*" form="courses" link="coursedetail"}}'],
    'a list is not a table'                    => ['{{dat fields="course*" form="courses" list=", " table="Course"}}', '{{dat fields="course*" form="courses" list=", " table="Course"}}'],
    'a link leads to a page name only'         => ['{{dat fields="course*" form="courses" list=", " link="x\" onclick=\"y"}}', '{{dat fields="course*" form="courses" list=", " link="x\" onclick=\"y"}}'],
    'records as a table without titles'        => ['{{dat fields="name" form="orders" table=""}}', '[h:]<table class="table">[:h][name|orders||||<tr><td>|</td></tr>|</td><td>:dat][h:]</table>[:h]'],
    'a table and separators of one\'s own'     => ['{{dat fields="name" form="orders" table="Name" before="<li>"}}', '{{dat fields="name" form="orders" table="Name" before="<li>"}}'],
    'form fields, one per line'                => [":::form\n:::fields\nthanks = thanks\nName*: text\nE-mail*: email as youremail\nDo you like jazz?*: select +1 | +2 as LikeJazz\nPhoto: upload\nsend: submit\n:::\n:::",
        "[fo:]\n[h:]\n<input type=\"hidden\" name=\"thanks\" value=\"thanks\" />\n<label for=\"u5f-name_mandatory\">Name*</label><input type=\"text\" id=\"u5f-name_mandatory\" name=\"name_mandatory\" />\n"
        . "<label for=\"u5f-youremail_mandatory\">E-mail*</label><input type=\"email\" id=\"u5f-youremail_mandatory\" name=\"youremail_mandatory\" />\n"
        . "<label for=\"u5f-LikeJazz_mandatory\">Do you like jazz?*</label><select id=\"u5f-LikeJazz_mandatory\" name=\"LikeJazz_mandatory\"><option value=\"\"></option><option>+1</option><option>+2</option></select>\n"
        . "<label>Photo</label><script src=\"upload\"></script>\n<input type=\"submit\" value=\"send\" />\n[:h]\n[:fo]"],
    'more kinds of form fields'                => [":::fields\nMessage: textarea\nMeal*: radio meat | fish\nI agree*: checkbox\nHow much is hundred minus one?: captcha\n:::",
        "[h:]\n<label for=\"u5f-message\">Message</label><textarea id=\"u5f-message\" name=\"message\" rows=\"5\"></textarea>\n"
        . "<label id=\"u5f-meal_mandatory-label\">Meal*</label><span class=\"u5choices\" role=\"radiogroup\" aria-labelledby=\"u5f-meal_mandatory-label\"><label><input type=\"radio\" name=\"meal_mandatory\" value=\"meat\" /> meat</label> <label><input type=\"radio\" name=\"meal_mandatory\" value=\"fish\" /> fish</label></span>\n"
        . "<input type=\"hidden\" name=\"iagree_mandatory\" id=\"u5f-iagree_mandatory\" /><label><input type=\"checkbox\" id=\"u5f-iagree_mandatory-box\" onchange=\"document.getElementById(&quot;u5f-iagree_mandatory&quot;).value=this.checked?&quot;yes&quot;:&quot;&quot;\" /> I agree*</label>"
        . "<script>setTimeout(function(){document.getElementById(\"u5f-iagree_mandatory-box\").checked=document.getElementById(\"u5f-iagree_mandatory\").value!==\"\"},1500)</script>\n"
        . "<label for=\"u5f-cliving_mandatory\">How much is hundred minus one?</label><input type=\"text\" id=\"u5f-cliving_mandatory\" name=\"cliving_mandatory\" />\n[:h]"],
    'form fields with ranges and options'      => [":::fields\nSeats*: number 1..10\nDay: date 2026-01-01..2026-12-31\nNote: textarea ..200\nPoster: upload public\nHow much is ninety plus eight?: captcha 98\n:::",
        "[h:]\n<label for=\"u5f-seats_mandatory\">Seats*</label><input type=\"number\" id=\"u5f-seats_mandatory\" name=\"seats_mandatory\" min=\"1\" max=\"10\" />\n"
        . "<label for=\"u5f-day\">Day</label><input type=\"date\" id=\"u5f-day\" name=\"day\" min=\"2026-01-01\" max=\"2026-12-31\" />\n"
        . "<label for=\"u5f-note\">Note</label><textarea id=\"u5f-note\" name=\"note\" rows=\"8\" maxlength=\"200\"></textarea>\n"
        . "<label>Poster</label><script src=\"Pupload\"></script>\n"
        . "<label for=\"u5f-bliving_mandatory\">How much is ninety plus eight?</label><input type=\"text\" id=\"u5f-bliving_mandatory\" name=\"bliving_mandatory\" />\n[:h]"],
    'an option a field does not have'          => [":::fields\nName: text 1..3\n:::", ":::fields\nName: text 1..3\n:::"],
    'counted text'                             => [":::fields\nAbstract*: textarea 500..2500\n:::", null],
    'a line that is not a field leaves the block as text' => [":::fields\nName*: text\njust some words\n:::", ":::fields\nName*: text\njust some words\n:::"],
    'an unknown part of a record command'      => ['{{dat form="orders" colour="red"}}', '{{dat form="orders" colour="red"}}'],
    'a form that lets its chart be shown'      => [":::fields\nchart: public\nSession: select Morning | Afternoon\n:::", null],
    'choices with a value to store'            => [":::fields\nSession: select Morning => am | Afternoon => pm | Either\nMeal: radio Fish => fish | No meal\n:::", null],
    'chart options in another order'           => ['{{chart from="5" fields="slot" form="walks"}}', '[h:]<!--u5ng-chart|walks|fields=slot;from=5-->[:h]'],
    'a chart from the first answer on'         => ['{{chart form="walks" from="1"}}', '[h:]<!--u5ng-chart|walks|-->[:h]'],
    'a chart without a form is text'           => ['{{chart fields="slot"}}', '{{chart fields="slot"}}'],
    'a chart with an unknown option is text'   => ['{{chart form="walks" colour="red"}}', '{{chart form="walks" colour="red"}}'],
    'a chart with a status that is none is text' => ['{{chart form="walks" status="done"}}', '{{chart form="walks" status="done"}}'],
    'a chart with a field that is no name is text' => ['{{chart form="walks" fields="slot|day"}}', '{{chart form="walks" fields="slot|day"}}'],
    'a chart of a name that is none is text'   => ['{{chart form="two words"}}', '{{chart form="two words"}}'],
    'brackets that would be a token are text'  => ['A [b] in the text', 'A (¨b¨) in the text'],
    'a name in brackets is not a reference'    => ['Call [contact] now', 'Call (¨contact¨) now'],
    'a lone asterisk is an asterisk'           => ['5 * 3', '5 * 3'],
    'an unknown block name is text'            => [":::nothing\nx\n:::", ":::nothing\nx\n:::"],
];
foreach ($typed as $what => [$ng, $classic]) {
    $got = $c->toClassic($ng);
    if ($classic === null && $what === 'counted text') $check(str_contains($got, '<textarea id="u5f-abstract_mandatory" name="abstract_mandatory" rows="8" data-min="500" data-max="2500"') && str_contains($got, 'name="abstractlength_mandatory" id="u5f-abstract_mandatory-ok"')
        && !preg_match('/[\[\]]/', substr($got, 4, -4)), $what, $got);
    elseif ($classic === null && $what === 'choices with a value to store') $check(str_contains($got, '<option value="am">Morning</option><option value="pm">Afternoon</option><option>Either</option>')
        && str_contains($got, '<input type="radio" name="meal" value="fish" /> Fish</label>') && str_contains($got, 'value="No meal" /> No meal</label>') && !str_contains($got, '=&gt;'), $what, $got);
    elseif ($classic === null && $what === 'a form that lets its chart be shown') $check(str_starts_with($got, "[h:]\n<!-- ALLOW_CHART_PUBLICATION -->\n<label") && str_contains($got, '<option>Morning</option>'), $what, $got);
    elseif ($classic === null) $check(str_starts_with($got, '[h:]<button type="button" class="u5expandall"') && str_contains($got, 'data-open="Open all" data-shut="Close all"') && str_ends_with($got, '>Open all</button>[:h]'), $what, $got);
    else $check($got === $classic, $what, $got);
}

// ---- 2. the texts of the site(s)
$db = App::get()->db();
$dbs = array_slice($argv, 2) ?: [null];
foreach ($dbs as $name) {
    if ($name !== null) $db->pdo()->exec('USE `' . str_replace('`', '', $name) . '`');
    $conv = Converter::forSite(App::get());
    $n = $exact = $clean = 0; $chars = $kept = 0; $not = []; $with = [];
    foreach ($db->all("SELECT * FROM resources WHERE deleted!=1 AND typ='p' ORDER BY name") as $r) {
        for ($i = 1; $i <= 5; $i++) {
            $src = str_replace("\r\n", "\n", Text::decode((string)$r['content_' . $i]));
            if (trim($src) === '') continue;
            $n++;
            $ng = $conv->toNg($src);
            if ($conv->toClassic($ng) === $src) $exact++; else $not[] = $r['name'] . '_' . $i;
            $chars += $conv->last['chars']; $kept += $conv->last['classicChars'];
            if ($conv->last['classic'] === 0) $clean++; else $with[] = $r['name'] . '_' . $i;
        }
    }
    $label = $name ?? 'site';
    $check($n > 0 && $exact === $n, "$label: all $n page texts come back character for character", $not);
    echo sprintf("     %s: %d of %d texts without a classic block (%.1f %%), %.1f %% of the characters converted\n     with a classic block: %s\n",
        $label, $clean, $n, $n ? 100 * $clean / $n : 0, $chars ? 100 * ($chars - $kept) / $chars : 0, implode(' ', $with));
}

// ---- 3. generated texts
mt_srand(20261217);
$atoms = ['[b]', '[i]', '[u]', '[x]', '[h]', '[m]', '[up]', '[dn]', '[hot]', '[/]', '[/]', '[/]', '[c]', '[n]', '[-]', '[-]', '[[[[', ']]]]', '[[[', ']]]', '[[', ']]', '[_]',
    '[h:]', '[:h]', '[u:]', '[:u]', '---', '[o:]', '[:o]', '[t:]', '[:t]', '||', '|', '||;', '*|', '|*', '[bq:]', '[:bq]', '[ca:]', '[ca]', '100>>>x', '[:ca]', '[?:]', '???', '[:?]', '[??:]', '[:??]', '¶', '\\¶', "[:?]\\¶\n[?:]", "\n¶[??:]", '[ab]', 'a=b', '[/ab]', '[fo:]', '[fi:]', '[le:]', '[:le]', '[:fi]', '[:fo]', '[au:]', '[:au]', '[mf]', '- ', '1. ', '> ', '>', ';', '#', '[contact]', '[text:contact]', '[sneaker]', '[::sneaker]', '[$$$:footer]', '[:go:start]', '[nothing]', '[a:b]', '[_pagename_]', '[cmd x:dat]', '[a|b||:dat]', '[x|y|?|(authuser)|1|"q"|\\:dat]', '{{dat', ' form="x"', '"', '[pr:]', '[:pr]', '```',
    "\n", "\n", "\n", "\n\n", ' ', ' ', 'word', 'Zürich', '*', '**', '_', '__', '~', '~~', '=', '==', '^', '`', '``', '\\', '[', ']', '(¨', '¨)', '{{', '}}', '!', ':', ':bold', ':::', ':::html', ':::classic',
    '# ', '## ', '---', '|', '<b>', '</b>', '<br>', '<table>', '<x', '<', '>', '<?php', '?>', '&amp;', '{=html}', '€', '日本'];
$bad = []; $rounds = 20000; $fenced = 0;
for ($k = 0; $k < $rounds; $k++) {
    $len = mt_rand(1, 14); $s = '';
    for ($j = 0; $j < $len; $j++) $s .= $atoms[mt_rand(0, count($atoms) - 1)];
    $ng = $c->toNg($s);
    if ($c->toClassic($ng) !== $s) { $bad[] = $s; if (count($bad) >= 3) break; }
    if ($c->last['classic'] ?? 0) $fenced++;
}
$check(!$bad, "$rounds generated texts come back character for character", $bad);
echo sprintf("     %.1f %% of the generated texts needed a classic block (they are mostly not well formed)\n", 100 * $fenced / $rounds);
echo "--- $pass passed, $fail failed ---\n";
exit($fail ? 1 : 0);
