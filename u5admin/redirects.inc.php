<?php
/*
 * Old addresses after a rename.
 *
 * When an object is renamed, its old name keeps leading visitors to it. The
 * table u5ng_redirect is the list of renames, one row each, in their order:
 * the old name, the name the object has now (kept current on every later
 * rename, so every old address arrives in one step), and whether the row
 * still leads visitors anywhere ("retired" is 0).
 *
 *   rename walks -> trails     walks -> trails
 *   rename trails -> paths     walks -> paths, trails -> paths   (no chain)
 *   rename paths -> walks      trails -> walks, paths -> walks   (walks is a page again: its rows are retired; no loop)
 *
 * A public page always wins over a row of the same name. While a page under
 * an old name is new and not yet public (offline, or still empty), the old
 * address keeps leading to where it led; the rows are retired when the page
 * there is saved public (src/Admin/Api.php) or the editor stops the address.
 *
 * A retired row is kept, because the list also says which form a visitor
 * had in front of them: every form is drawn with the number of the last
 * rename at that moment (g= in its address, src/Render/Markup.php). When it
 * is sent, the first rename of its name after that number tells where its
 * page went, whatever has taken the name since (u5RedirectFormName).
 *
 * Used by the classic rename (resource-rename.inc.php), the form handler
 * (formsave.php) and the NG backend; written with the classic mysql_*
 * layer, which all of them have.
 */
if (isset($_SERVER['SCRIPT_FILENAME']) && realpath($_SERVER['SCRIPT_FILENAME']) === __FILE__) { http_response_code(404); exit; }

function u5RedirectTable() {
    static $done=false;
    if ($done) return;
    if (!mysql_query("CREATE TABLE IF NOT EXISTS u5ng_redirect (id INT NOT NULL AUTO_INCREMENT, old VARCHAR(64) NOT NULL, target VARCHAR(64) NOT NULL, since INT NOT NULL DEFAULT 0, retired INT NOT NULL DEFAULT 0, PRIMARY KEY (id), KEY old (old), KEY target (target)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin"))
        throw new RuntimeException('The table of old addresses could not be created.');
    // A table made by the first builds of this feature had one row per old name and no numbers.
    $has=mysql_query("SHOW COLUMNS FROM u5ng_redirect LIKE 'retired'");
    if ($has && !mysql_fetch_array($has)) mysql_query("ALTER TABLE u5ng_redirect DROP PRIMARY KEY, ADD id INT NOT NULL AUTO_INCREMENT PRIMARY KEY FIRST, ADD retired INT NOT NULL DEFAULT 0, ADD KEY old (old)");
    $done=true;
}

function u5RedirectValid($name) {
    return is_string($name) && preg_match('/^!?[a-z0-9]{1,60}$/D',$name);
}

/* Record that $old is now called $new. Safe to repeat. */
function u5RedirectRenamed($old,$new) {
    if (!u5RedirectValid($old) || !u5RedirectValid($new) || $old===$new) return;
    u5RedirectTable();
    $o="'".mysql_real_escape_string($old)."'";$n="'".mysql_real_escape_string($new)."'";$now=time();
    // The links that were there before the object got the old name have been rewritten with the others now (resource-rename-rehearse.inc.php).
    // A page that holds such links keeps its note under its new name.
    try {mysql_query("DELETE FROM u5ng_adopted WHERE BINARY name=$o");mysql_query("UPDATE u5ng_adopted SET page=$n WHERE BINARY page=$o");} catch (Throwable $e) {}
    $last=mysql_query("SELECT target, retired FROM u5ng_redirect WHERE BINARY old=$o ORDER BY id DESC LIMIT 1");
    $last=$last?mysql_fetch_array($last):false;
    if ($last && (string)$last['target']===$new && (int)$last['retired']===0) return;   // recorded already
    // the new name is an object now: nothing forwards away from it
    mysql_query("UPDATE u5ng_redirect SET retired=$now WHERE BINARY old=$n AND retired=0");
    // what led to the old name, or was drawn under it, now belongs to the new one directly
    mysql_query("UPDATE u5ng_redirect SET target=$n WHERE BINARY target=$o");
    mysql_query("INSERT INTO u5ng_redirect (old,target,since) VALUES ($o,$n,$now)");
}

/* The old address $name no longer leads visitors anywhere. Returns the number of rows retired. */
/* An object was deleted: the notes about links that were there before it got its name end with it, and so do the notes about its own links. */
function u5RedirectObjectGone($name) {
    $n="'".mysql_real_escape_string($name)."'";
    try {mysql_query("DELETE FROM u5ng_adopted WHERE BINARY name=$n OR BINARY page=$n");} catch (Throwable $e) {}   // no table yet: nothing was noted
}

function u5RedirectRetire($name) {
    if (!u5RedirectValid($name)) return 0;
    if (!mysql_query("UPDATE u5ng_redirect SET retired=".time()." WHERE retired=0 AND BINARY old='".mysql_real_escape_string($name)."'")) return 0;
    return (int)mysql_affected_rows();
}

/*
 * The name under which a form sent to $name is stored.
 *
 * $seen is the number the form was drawn with (g= in its address): the
 * number of the last rename at that moment. The first rename of $name after
 * it tells where the page of that form went, and the answer goes there,
 * whatever has taken the name since: a visitor who had a form open while its
 * page was renamed, and while another form moved in under the old name, has
 * still answered the first form. If that page no longer exists, the result
 * is false: the answer must not be stored with another form.
 *
 * A form whose name was not renamed after it was drawn belongs to the page
 * that has the name. If there is none, or without $seen (a page drawn by the
 * classic renderer, a request made by hand), the old name leads to the
 * renamed form as long as it leads visitors there: a form on another page
 * that sends to the old name by an address written by hand keeps working
 * when the links were left as they were. Any other name is returned as it is.
 */
function u5RedirectFormName($name,$seen=null) {
    if (!u5RedirectValid($name)) return $name;
    try {
        $n="'".mysql_real_escape_string($name)."'";
        $exists=static function($page) { $r=mysql_query("SELECT name FROM resources WHERE deleted!=1 AND name='".mysql_real_escape_string($page)."' LIMIT 1"); return $r && mysql_fetch_array($r); };
        if ($seen!==null) {
            $moved=mysql_query("SELECT target FROM u5ng_redirect WHERE BINARY old=$n AND id>".(int)$seen." ORDER BY id LIMIT 1");
            $row=$moved?mysql_fetch_array($moved):false;
            if ($row && (string)$row['target']!==$name) return $exists((string)$row['target']) ? (string)$row['target'] : false;
            // not renamed since it was drawn, or renamed and back: the page that has the name, a draft included
        }
        $here=mysql_query("SELECT hidden FROM resources WHERE deleted!=1 AND name=$n LIMIT 1");
        $row=$here?mysql_fetch_array($here):false;
        if ($row && ((int)$row['hidden']<1 || $seen!==null)) return $name;   // a public page under that name wins; a draft only for a form drawn since
        $old=mysql_query("SELECT target FROM u5ng_redirect WHERE retired=0 AND BINARY old=$n ORDER BY id DESC LIMIT 1");
        $row=$old?mysql_fetch_array($old):false;
        if (!$row) return $name;
        return $exists((string)$row['target']) ? (string)$row['target'] : $name;
    } catch (Throwable $e) {
        return $name;   // no table yet: no rename since the update
    }
}
