<?php
/*
 * Rehearse a rename: what u5ResourceRename() would change, counted by the
 * rename's own code, without changing anything.
 *
 * The rows are read as the rename reads them and passed through the same
 * u5RenameRow(), u5RenameStorageValidateRow() and u5RenameFiles(); nothing is
 * queued, locked or written, in the database or on disk. What the rename
 * would refuse (a taken name, a file in the way, a row that cannot be
 * stored) is thrown here with the same message.
 */
if (isset($_SERVER['SCRIPT_FILENAME']) && realpath($_SERVER['SCRIPT_FILENAME']) === __FILE__) { http_response_code(404); exit; }
require_once __DIR__.'/resource-rename.inc.php';

/* What the rename answers when the site has changed since the rehearsal its editor saw. */
const U5_RENAME_REHEARSAL_STALE='The site has changed since this rename was rehearsed. Nothing was renamed.';

/*
 * The mark of a rehearsal: one value for everything it told the editor that
 * the rename will do. The rename takes it along and begins only if a
 * rehearsal made under its own lock gives the same mark.
 */
function u5RenameRehearseMark($plan) {
    return sha1(json_encode(array($plan['typ'],$plan['code'],$plan['pages'],$plan['records'],$plan['recordLinks'],$plan['files'],$plan['templates'],$plan['signin'],$plan['opened'],$plan['oldNames'],$plan['leads'],$plan['adopted'],array_map(static function($x) {return array($x['page'],array_map('bin2hex',$x['links']),$x['lang'],$x['now'],$x['found'],$x['twins'],$x['same'],$x['later']);},$plan['adoptedThen']))));
}

/*
 * The pages whose text names $name, found as a rename finds them: every row is passed through u5RenameRow() as if
 * $name were renamed, and counts if its text would change. Used for the new name of a rename: a page that names it
 * already (a link that leads nowhere today, or one that arrives by an old address) will lead to the renamed object,
 * and a later rename back will rewrite it with the others.
 */
function u5RenameRehearseNaming($name,$options,$except=array()) {
    $as='zzzz'.substr(sha1($name),0,16);   // a name no object has; never stored
    $options['links']=true;$options['names']=array($name=>$as);$options['legacyCode']=false;
    $columns=u5RenameStorageColumns('resources');$found=array();
    u5RenameStorageEachRow('resources',$columns,function($before) use($name,$as,$options,$except,&$found) {
        if ((int)$before['deleted']===1 || $before['name']===$name || in_array($before['name'],$except,true)) return;
        if (u5RenameRow('resources',$before,$name,$as,$options)!==$before) $found[$before['name']]=true;
    },u5RenameCandidates('resources',$columns,$name,$options));
    $found=array_keys($found);sort($found);
    return $found;
}

/*
 * Links that were there first.
 *
 * A page can link to a name before any object has it. When an object is renamed onto that name, such a link
 * leads to it, and from then on nothing in the text tells it from the links the rename rewrote: a rename away
 * from the name, back or onward, rewrites them all. So the rename notes them before it rewrites anything
 * (u5RenameRehearseRemember, called under its lock): one row in u5ng_adopted per link, as it was written. The
 * rehearsal of the next rename of that object shows them, with what the page holds now. The rows are dropped
 * when the object leaves the name (u5RedirectRenamed), because their links exist no longer.
 */
function u5RenameRehearseLinks($text,$name) {   // the bracket references to $name in a classic text, as they are written
    $found=array();
    if (preg_match_all('/\[([^\[\]\n]*)\]/',(string)$text,$m)) foreach ($m[0] as $k=>$piece) {
        $inner=$m[1][$k];$pos=strrpos($inner,':');
        $target=preg_split('/[?#]/',$pos===false?$inner:substr($inner,$pos+1),2)[0];
        if ($target===$name) $found[]=$piece;
    }
    return $found;
}

function u5RenameRehearsePagesLinking($name,$except) {   // page => language (1 to 5) => its links to $name in the text of that language
    $like="'".mysql_real_escape_string($name)."'";$terms=array();$out=array();
    foreach (range(1,5) as $i) $terms[]="INSTR(content_$i,$like)>0";
    $r=mysql_query("SELECT name,content_1,content_2,content_3,content_4,content_5 FROM resources WHERE deleted!=1 AND typ!='c' AND (".implode(' OR ',$terms).") ORDER BY name");
    while ($r && ($row=mysql_fetch_array($r))) {
        if (in_array($row['name'],$except,true)) continue;
        foreach (range(1,5) as $i) {$links=u5RenameRehearseLinks($row['content_'.$i],$name);if ($links) $out[(string)$row['name']][$i]=$links;}
    }
    return $out;
}

function u5RenameRehearseAdoptedTable() {
    mysql_query("CREATE TABLE IF NOT EXISTS u5ng_adopted (id INT NOT NULL AUTO_INCREMENT, name VARCHAR(64) NOT NULL, page VARCHAR(64) NOT NULL, lang TINYINT NOT NULL DEFAULT 0, link BLOB NOT NULL, alike INT NOT NULL DEFAULT 0, since INT NOT NULL DEFAULT 0, PRIMARY KEY (id), KEY name (name)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin");
    $r=mysql_query("SHOW COLUMNS FROM u5ng_adopted LIKE 'lang'");   // a table from before the notes were kept language by language
    if ($r && !mysql_fetch_array($r)) mysql_query("ALTER TABLE u5ng_adopted ADD COLUMN lang TINYINT NOT NULL DEFAULT 0 AFTER page");
}

/*
 * Before a rename of $old to $new rewrites anything: the links to $new that pages hold already, each as it is written and in
 * the language it is written in, and for each how many links of that text will read exactly like it once the rename has
 * rewritten the page (alike). More than one of a kind means that the rename makes the older link and a rewritten one identical.
 * Languages are kept apart because an editor reads and changes one language at a time: a link in the French text is no twin
 * of one in the English text.
 */
function u5RenameRehearseRemember($old,$new,$options=array()) {
    try {
        u5RenameRehearseAdoptedTable();
        $n="'".mysql_real_escape_string($new)."'";$now=time();
        mysql_query("DELETE FROM u5ng_adopted WHERE BINARY name=$n");   // notes of an earlier object under that name
        foreach (u5RenameRehearsePagesLinking($new,array($old,$new)) as $page=>$texts) {
            $row=false;
            if (!empty($options['links'])) {
                $r=mysql_query("SELECT * FROM resources WHERE deleted!=1 AND BINARY name='".mysql_real_escape_string($page)."' ORDER BY deleted LIMIT 1");
                $row=$r?mysql_fetch_assoc($r):false;
                if ($row) $row=u5RenameRow('resources',$row,$old,$new,$options+array('names'=>array($old=>$new)));
            }
            foreach ($texts as $i=>$links) {
                $after=$row?array_count_values(u5RenameRehearseLinks($row['content_'.$i] ?? '',$new)):array();
                foreach ($links as $link)
                    mysql_query("INSERT INTO u5ng_adopted (name,page,lang,link,alike,since) VALUES ($n,'".mysql_real_escape_string($page)."',".(int)$i.",'".mysql_real_escape_string($link)."',".(int)($after[$link] ?? 0).",$now)");
            }
        }
    } catch (Throwable $e) {
        error_log('u5CMS NG links before a rename '.$old.' -> '.$new.': '.$e->getMessage());   // a note; it never stops a rename
    }
}

/*
 * For the rehearsal of a rename of $old: the links that were there before $old got its name, per page and language, and what
 * that text holds now.
 *   found  so many of the noted links are still there as they were written
 *   twins  so many links came to read exactly like a noted one at the rename (0: none did); same: so many read so now
 *   later  so many links read exactly like a noted one now, although only the noted ones did at the rename (0: no more than then)
 * A note from before the languages were kept apart (lang 0) is read against all languages together.
 */
function u5RenameRehearseAdoptedThen($old) {
    $out=array();
    try {
        $r=mysql_query("SELECT page,lang,link,alike,since FROM u5ng_adopted WHERE BINARY name='".mysql_real_escape_string($old)."' ORDER BY page,lang,id");
        $then=array();while ($r && ($row=mysql_fetch_array($r))) {
            $p=(string)$row['page'];$l=(int)$row['lang'];$then[$p][$l]['links'][]=(string)$row['link'];$then[$p][$l]['since']=(int)$row['since'];$then[$p][$l]['alike'][(string)$row['link']]=(int)$row['alike'];
        }
        if (!$then) return $out;
        $now=u5RenameRehearsePagesLinking($old,array($old));
        foreach ($then as $page=>$texts) foreach ($texts as $lang=>$was) {
            $page=(string)$page;
            if (!isset($now[$page])) continue;   // the page is gone, or links there no more: nothing the rename could mix up
            $there=$lang ? ($now[$page][$lang] ?? array()) : array_merge(...array_values($now[$page]));
            if (!$there) continue;               // that text links there no more
            $left=$there;$found=0;
            foreach ($was['links'] as $link) {$k=array_search($link,$left,true);if ($k!==false) {$found++;unset($left[$k]);}}
            $twins=0;$same=0;$later=0;$older=array_count_values($was['links']);$reads=array_count_values($there);
            foreach ($older as $link=>$count) {
                $link=(string)$link;$m=(int)($reads[$link] ?? 0);
                if ($was['alike'][$link]>$count) {if ($was['alike'][$link]>$twins) {$twins=$was['alike'][$link];$same=$m;}}
                elseif ($m>$count && $m>$later) $later=$m;
            }
            $out[]=array('page'=>$page,'lang'=>$lang,'links'=>$was['links'],'since'=>$was['since'],'now'=>count($there),'found'=>$found,'twins'=>$twins,'same'=>$same,'later'=>$later);
        }
    } catch (Throwable $e) {}   // no table yet: no object was renamed onto a name that pages linked to
    return $out;
}

/* Old addresses: the names that lead to $old today, and the page that $new still leads visitors to (redirects.inc.php). */
function u5RenameRehearseAddresses(&$out,$old,$new) {
    $out['oldNames']=array();$out['leads']=null;
    try {
        $o="'".mysql_real_escape_string($old)."'";$n="'".mysql_real_escape_string($new)."'";
        $r=mysql_query("SELECT DISTINCT old FROM u5ng_redirect WHERE BINARY target=$o AND retired=0 AND old<>target ORDER BY old");
        while ($r && ($row=mysql_fetch_array($r))) $out['oldNames'][]=(string)$row['old'];
        $r=mysql_query("SELECT target FROM u5ng_redirect WHERE BINARY old=$n AND retired=0 ORDER BY id DESC LIMIT 1");
        $row=$r?mysql_fetch_array($r):false;
        if ($row && (string)$row['target']!==$old) $out['leads']=(string)$row['target'];
    } catch (Throwable $e) {}   // no table yet: no rename since the update
}

function u5RenameRehearse($root,$old,$new,$options) {
    u5RenameName($old,true);u5RenameName($new);
    if ($old===$new) throw new RuntimeException('Choose a different valid resource name.');
    $source=u5RenameStorageRows('SELECT typ,deleted FROM resources WHERE BINARY name='.u5RenameStorageValue($old).' AND deleted!=1');
    if (!$source) throw new RuntimeException('The resource to rename does not exist.');
    $out=array('typ'=>strtolower((string)$source[0]['typ']),'code'=>false,'pages'=>array(),'history'=>0,'records'=>0,'recordLinks'=>0,'signin'=>0,
        'files'=>0,'templates'=>array(),'adopted'=>array(),'adoptedThen'=>array(),'opened'=>$old[0]==='!' && $new[0]!=='!');
    if ($out['typ']==='c' && function_exists('u5CodeAssetsRename')) {$out['code']=true;u5RenameRehearseAddresses($out,$old,$new);return $out;}   // code objects have a rename of their own
    foreach ($source as $row) if (strcasecmp((string)$row['typ'],(string)$source[0]['typ'])!==0) throw new RuntimeException('The resource has incompatible active/archive types. Reconcile them before renaming.');
    $options['names']=array($old=>$new);$options['legacyCode']=$out['typ']==='c';
    if ($out['typ']==='v') {
        $companion=u5RenameStorageRows('SELECT typ FROM resources WHERE name='.u5RenameStorageValue('v'.$old).' AND deleted!=1');
        foreach ($companion as $row) if (!in_array(strtolower((string)$row['typ']),array('i','f'),true)) throw new RuntimeException('The video poster name is occupied by a different kind of resource.');
        $options['names']['v'.$old]='v'.$new;
        $out['files']+=count(u5RenameFiles($root,'v'.$old,'v'.$new,$options['languages'],'rehearsal')['files']);
    }
    $targetTerms=array();foreach ($options['names'] as $targetName) $targetTerms[]='name='.u5RenameStorageValue($targetName);
    foreach (u5RenameStorageRows('SELECT deleted FROM resources WHERE '.implode(' OR ',$targetTerms)) as $row) if ((int)$row['deleted']!==1) throw new RuntimeException('The target resource already exists.');
    $out['files']+=count(u5RenameFiles($root,$old,$new,$options['languages'],'rehearsal')['files']);
    foreach (array('resources','resources_log','loginglobals','formdata') as $table) {
        $columns=u5RenameStorageColumns($table);
        u5RenameStorageEachRow($table,$columns,function($before) use($table,$columns,$old,$new,$options,&$out) {
            $after=u5RenameRow($table,$before,$old,$new,$options);
            u5RenameStorageValidateRow($table,$before,$after,$columns);
            if ($after===$before) return;
            if ($table==='resources') { if (!isset($options['names'][$before['name']]) && (int)$before['deleted']!==1) $out['pages'][$before['name']]=true; }
            elseif ($table==='resources_log') $out['history']++;
            elseif ($table==='loginglobals') $out['signin']++;
            elseif (($after['formname'] ?? null)!==($before['formname'] ?? null)) $out['records']++;
            else $out['recordLinks']++;
        },u5RenameCandidates($table,$columns,$old,$options));
    }
    if ($options['links']) foreach (glob($root.'/r/*.tpl') ?: array() as $path) {
        if (is_link($path)) throw new RuntimeException('A linked reset template must be reconciled before renaming.');
        $before=file_get_contents($path);if (!is_string($before)) throw new RuntimeException('Cannot read reset template.');
        if (u5RenameText($before,$old,$new,$options,array('content'=>true,'template'=>true,'format'=>u5RenameSyntaxFormat(basename($path,'.tpl'))))!==$before) $out['templates'][]=basename($path,'.tpl');
    }
    $out['pages']=array_keys($out['pages']);sort($out['pages']);
    $out['adopted']=u5RenameRehearseNaming($new,$options,array($old));
    $out['adoptedThen']=$options['links'] ? u5RenameRehearseAdoptedThen($old) : array();   // with links left as they are, nothing is mixed up
    u5RenameRehearseAddresses($out,$old,$new);
    return $out;
}
