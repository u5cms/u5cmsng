-- u5CMS NG compatibility corpus. Load with: iconv -f utf-8 -t cp1252 corpus.sql | mariadb --default-character-set=latin1 DB
-- (written in UTF-8, transported in Windows-1252 exactly as the classic runtime stores text)
DELETE FROM formdata WHERE formname IN ('courseentry','workshopevaluation','ngfields');
INSERT INTO formdata (id,formname,headcsv,datacsv,time,ip,status,notes,lastmut,authuser,humantime) VALUES
(101,'courseentry','·course_mandatory;·town_mandatory;','·Map reading;·Bern;',1765000000,'10.0.0.1 (x)',1,'',1765000100,'alice@example.org','2025.12.06 06:46:40'),
(102,'courseentry','·course_mandatory;·town_mandatory;','·Bookbinding;·Biel;',1765000200,'10.0.0.2',1,'staff note|||private part',0,'bob@example.org','2025.12.06 06:50:00'),
(103,'courseentry','·course_mandatory;·town_mandatory;','·Zürich walk – café;·Zürich;',1765000300,'10.0.0.3',4,'publish-summary (alice@example.org)',1765000400,'alice@example.org','2025.12.06 06:51:40'),
(201,'workshopevaluation','·reference_mandatory;·useful_mandatory;·session_mandatory;·comments;','·Sample A;·+1;·Morning;·Map reading,. bring a compass;',1765001000,'10.0.0.4',1,'',0,'','2025.12.06 07:03:20'),
(202,'workshopevaluation','·reference_mandatory;·useful_mandatory;·session_mandatory;·comments;','·Sample B;·+2;·Afternoon;·Zürich – café, naïve &#8364; &#945;&#946;;',1765001100,'10.0.0.5',1,'',0,'','2025.12.06 07:05:00'),
(203,'workshopevaluation','·reference_mandatory;·useful_mandatory;·session_mandatory;·comments;','·Sample C;·+9;·Morning;·A < B & C > D\r\nsecond line www.example.org/x and https://example.org/a/very/long/path/that/goes/on/and/on;',1765001200,'10.0.0.6',1,'',0,'','2025.12.06 07:06:40'),
(204,'workshopevaluation','·reference_mandatory;·useful_mandatory;·session_mandatory;·comments;','·Sample D;·+4;·Afternoon;·;',1765001300,'10.0.0.7',1,'',0,'','2025.12.06 07:08:20'),
(301,'ngfields','·name;·age;·html;','·Zoë;·42;·<b>bold</b> [b]u5[/];',1765002000,'10.0.0.8',1,'',0,'','2025.12.06 07:20:00'),
(302,'ngfields','·name;·age;·html;','·Ärni;·7;·<i>it</i>;',1765002100,'10.0.0.9',1,'',0,'','2025.12.06 07:21:40'),
(303,'ngfields','·name;·age;·html;','·adam;·19;·plain;',1765002200,'10.0.0.10',1,'',0,'','2025.12.06 07:23:20');

DELETE FROM resources WHERE name LIKE 'zz%';
INSERT INTO resources (name,typ,deleted,hidden,lastmut,operator,content_1,content_2,content_3,title_1,title_2) VALUES
('zzdat','p',0,0,1765000000,'test','[[[[DAT corpus]]]]
[h:]
<ul id="a">[course*,town*|courseentry|ALL||1|<li><a href="?c=zzdat&amp;l=de&amp;id=$id">|</a></li>| / |id ASC:dat]</ul>
<p id="b">[course*,town*|courseentry|?||1|<strong>|</strong>| in :dat]</p>
<p id="c">[course*|courseentry|ALL||1||||id DESC LIMIT 1:dat]</p>
<p id="d">[town*|courseentry|ALL||1|||||||Bern|Local course|0:dat]</p>
<table id="e">[reference*,useful*,session*,comments|workshopevaluation|ALL||1|<tr><td>|</td></tr>|</td><td>|id ASC|<br>:dat]</table>
<ul id="f">[reference*,session*,useful*|workshopevaluation|ALL||1|<li>|</li>| attended @@; score |id ASC:dat]</ul>
<p id="g">[useful*|workshopevaluation|ALL||1|||||||+9|No numerical answer|0:dat]</p>
<ul id="h">[course*|courseentry|ALL|publish-summary|4|<li>|</li>||id ASC:dat]</ul>
<ul id="i">[course*|courseentry|ALL|staff|||<li>|</li>:dat]</ul>
<ul id="j">[?id,?status,?notes,?sent,?humantime,?authuser,course*|courseentry|ALL|||<li>$id/$st/$la/$hu/$au/$ah/$ip:|</li>|,|id ASC:dat]</ul>
<ul id="k">[comments|workshopevaluation|ALL||1|<li>|</li>||id ASC||||0!:dat]</ul>
<ul id="l">[comments|workshopevaluation|ALL||1|<li>|</li>||id ASC|<br />|||1:dat]</ul>
<ul id="m">[comments|workshopevaluation|ALL||1|<li>|</li>||id ASC|||||2:dat]</ul>
<ul id="n">[comments|workshopevaluation|ALL||1|<li>|</li>||id ASC|||||3:dat]</ul>
<ul id="o">[html|ngfields|ALL||1|<li>|</li>||id ASC|||||4:dat]</ul>
<ul id="p">[html|ngfields|ALL||1|<li>|</li>||id ASC|||||5:dat]</ul>
<ul id="q">[nothere,course*|courseentry|ALL||1|<li>|</li>|#|id ASC:dat]</ul>
<ul id="r">[course*|courseentry|ALL|datacsv LIKE %Bern%||| <li>|</li>:dat]</ul>
<ul id="t">[course*|courseentry|ALL|WHERE status=4||<li>|</li>:dat]</ul>
<ul id="u">[course*|courseentry|ALL|(authuser)||<li>|</li>:dat]</ul>
<ul id="v">[course*|courseentry|ALL|?||<li>|</li>||? LIMIT 0,10:dat]</ul>
<ul id="w">[ course* | courseentry |ALL||1|<li>|</li>:dat]</ul>
<ul id="x">[?notes|courseentry|ALL|||<li>|</li>||id ASC||||1:dat]</ul>
[:h]
Outside HTML: [course*|courseentry|ALL||1|<li>|</li>:dat]','','','DAT corpus','DAT corpus'),

('zzphp','p',0,0,1765000000,'test','[[[[PHP corpus]]]]
[h:]
<?php
if (!function_exists(''gfdf'')) {
  function gfdf($fieldname, $headcsv, $datacsv) {
    $names = explode('';'', $headcsv); $values = explode('';'', $datacsv);
    foreach ($names as &$name) $name = substr($name, 1); unset($name);
    $p = array_search($fieldname, $names, true);
    if ($p === false || !array_key_exists($p, $values)) return null;
    return str_replace('',.'', '';'', substr($values[$p], 1));
  }
}
$r = mysql_query("SELECT id, headcsv, datacsv FROM formdata WHERE formname=''workshopevaluation'' AND status=1 ORDER BY id ASC");
echo ''<table id="gfdf">'';
while ($row = mysql_fetch_assoc($r)) {
  echo ''<tr><td>''.ehtml(gfdf(''reference_mandatory'',$row[''headcsv''],$row[''datacsv''])).''</td><td>''.ehtml(gfdf(''comments'',$row[''headcsv''],$row[''datacsv''])).''</td><td>''.(gfdf(''nope'',$row[''headcsv''],$row[''datacsv''])===null?''Not present'':''?'').''</td></tr>'';
}
echo ''</table>'';
$shared = ''Grüezi €'';
echo ''<p id="lang">''.$_GET[''c''].''|''.$_GET[''l''].''|''.$lan1na.''|''.def(''eins'',''two'',''trois'').''|''.ehtml(''Ä & <ü>'').''</p>'';
echo ''<div id="render">''.render(''[b]fett[/] und [[[Titel]]]'').''</div>'';
$x = mysql_query("SELECT title_1 FROM resources WHERE name=''gotthard'' AND deleted=0"); $t = mysql_fetch_assoc($x);
echo ''<p id="db">''.ehtml($t[''title_1'']).'' – ''.strlen(''ü'').''</p>'';
?>
<p id="literal">Grüße &#91;b&#93;kept&#91;/&#93; &#7838;</p>
[:h]
Text with ü, €, “quotes”, &#945; and a [b]bold[/] word.
[$$$:zzinclude]','','','PHP corpus','PHP corpus'),

('zzscope','p',0,0,1765000000,'test','[h:]<?php
$zzprobe = ''outer '' . $_GET[''c''];
if (!function_exists(''zzprobe'')) { function zzprobe() { global $zzprobe, $lan1na, $row_a; return $zzprobe . ''/'' . $lan1na . ''/'' . $row_a[''name''] . ''/'' . strlen(''ü''); } }
echo ''<p id="scope">'' . zzprobe() . ''</p>'';
$zzshared = isset($zzshared) ? $zzshared + 1 : 1;
?>[:h]
Counter slot test: [$$$:zzinclude]','','','Scope','Scope'),

('zzcharset','p',0,0,1765000000,'test','[h:]<?php
$zzs = ''Zürich – “café” €'';
echo ''<p id="implicit">'' . htmlspecialchars($zzs) . ''|'' . htmlentities($zzs) . ''|'' . mb_strlen($zzs) . ''|'' . strlen($zzs) . ''|'' . mb_strtoupper($zzs) . ''|'' . mb_substr($zzs, 1, 3) . ''|'' . substr($zzs, 0, 2) . ''|'' . html_entity_decode(''&uuml;&euro;'') . ''|'' . ini_get(''default_charset'') . ''|'' . mb_internal_encoding() . ''|'' . ucfirst(''ärger'') . ''|'' . bin2hex(''ü'') . ''</p>'';
echo ''<p id="posted">'' . htmlspecialchars(isset($_GET[''t'']) ? $_GET[''t''] : ''none'') . ''|'' . strlen(isset($_GET[''t'']) ? $_GET[''t''] : '''') . ''</p>'';
?>[:h]','','','Charset','Charset'),

('zzinclude','p',0,0,1765000000,'test','Included: [i]it[/] <?php echo "not executed"; ?>
[h:]<p id="incl"><?php echo isset($shared) ? $shared : ''unset''; ?></p>[:h]','','','','');

DELETE FROM resources WHERE name='zzsyntax';
INSERT INTO resources (name,typ,deleted,hidden,lastmut,operator,content_1,title_1) SELECT 'zzsyntax','p',0,0,1765000000,'test',
 CONCAT('[[[[All inserts]]]]\r\n', GROUP_CONCAT(insstring ORDER BY id SEPARATOR '\r\n'), '\r\n[::::gotthard]\r\n[:::gotthard]\r\n[::gotthard]\r\n[:gotthard]\r\n[gotthard]\r\n[Linktext:gotthard]\r\n[::::::::album]\r\n[:::::::album]\r\n[::::::album]\r\n[:::::album]\r\n[::::album]\r\n[:::album]\r\n[::album]\r\n[:album]\r\n[album]\r\n[::afreestyleimage]\r\n[:afreestyleimage]\r\n[afreestyleimage]\r\n[shortreference]\r\n[:Button:shortreference]\r\n[::::::testmp3]\r\n[:::testmp3]\r\n[testmp3]\r\n[:Audio:testmp3]\r\n[::::::eyetrackingvideo]\r\n[eyetrackingvideo]\r\n[:::::trottinettevideo]\r\n[trottinettevideo]\r\n[mailtome]\r\n[Write:mailtome]\r\n[u5cmsusermanual]\r\n[:Go:start]\r\n[start?x=1&y=2]\r\n[_pagename_] [_language_] [_mymail_]\r\nfirst paragraph\r\n\r\nsecond paragraph\r\n\\\r\n[unknownobject] [1] [] [:]'),
 'Syntax' FROM inserts WHERE insstring IS NOT NULL AND insstring!='';

-- Responsive layout: a page that must never be converted, and content that is wider than a phone.
DELETE FROM resources WHERE name IN ('zznevermobile','zzwide');
INSERT INTO resources (name,typ,deleted,hidden,lastmut,operator,content_1,content_2,content_3,title_1,title_2) VALUES
('zznevermobile','p',0,0,1765000000,'test','[h:]<span id="nevermobile"></span>[:h]
This page keeps the wide layout on every screen.','','','Never mobile','Never mobile'),
('zzwide','p',0,0,1765000000,'test','[[[Wide content]]]
[h:]<table id="widetable" border="1"><tr><th>Number</th><th>Description of the item</th><th>Quantity</th><th>Unit price</th><th>Discount</th><th>Amount</th><th>Remark for the warehouse</th><th>Delivery date</th></tr>
<tr><td>1000234</td><td>Cross-country ski boots</td><td>12</td><td>189.00</td><td>5.5%</td><td>2143.26</td><td>fragile, keep dry</td><td>2026-01-15</td></tr></table>
<pre id="widepre">A preformatted line that is considerably longer than the screen of a phone and therefore has to wrap or scroll in its own frame.</pre>
<p id="longword">Donaudampfschifffahrtsgesellschaftskapitaensmuetzenabzeichenhersteller https://example.org/a/very/long/address/that/does/not/contain/any/space/at/all/and/goes/on</p>
<p><input id="widefield" type="text" size="80" value="a field with size 80"> <select id="wideselect"><option>An option with a rather long label that would make the select wider than a phone screen</option></select></p>[:h]','','','Wide','Wide');
