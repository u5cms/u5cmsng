<?php
/*
 * Old addresses after a rename.
 *
 * When an object is renamed, its old name keeps leading visitors to it: the
 * table u5ng_redirect holds one row per old name with the name it leads to.
 * The rows are kept flat, so every old address arrives in one step:
 *
 *   rename walks -> trails     walks -> trails
 *   rename trails -> paths     walks -> paths, trails -> paths   (no chain)
 *   rename paths -> walks      trails -> walks, paths -> walks   (walks is a page again: its row goes; no loop)
 *
 * A public page always wins over a row of the same name. While a page under
 * an old name is new and not yet public (offline, or still empty), the old
 * address keeps leading to where it led; the row is retired when the page
 * there is saved public (src/Admin/Api.php) or removed by hand.
 *
 * Used by the classic rename (resource-rename.inc.php) and by the NG backend;
 * written with the classic mysql_* layer, which both of them have.
 */
if (isset($_SERVER['SCRIPT_FILENAME']) && realpath($_SERVER['SCRIPT_FILENAME']) === __FILE__) { http_response_code(404); exit; }

function u5RedirectTable() {
    static $done=false;
    if ($done) return;
    if (!mysql_query("CREATE TABLE IF NOT EXISTS u5ng_redirect (old VARCHAR(64) NOT NULL, target VARCHAR(64) NOT NULL, since INT NOT NULL DEFAULT 0, PRIMARY KEY (old), KEY target (target)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin"))
        throw new RuntimeException('The table of old addresses could not be created.');
    $done=true;
}

function u5RedirectValid($name) {
    return is_string($name) && preg_match('/^!?[a-z0-9]{1,60}$/D',$name);
}

/* Record that $old is now called $new. Safe to repeat. */
function u5RedirectRenamed($old,$new) {
    if (!u5RedirectValid($old) || !u5RedirectValid($new) || $old===$new) return;
    u5RedirectTable();
    $o="'".mysql_real_escape_string($old)."'";$n="'".mysql_real_escape_string($new)."'";
    // the new name is an object now: nothing may forward away from it
    mysql_query("DELETE FROM u5ng_redirect WHERE BINARY old=$n");
    // addresses that led to the old name now lead to the new one directly
    mysql_query("UPDATE u5ng_redirect SET target=$n WHERE BINARY target=$o");
    mysql_query("REPLACE INTO u5ng_redirect (old,target,since) VALUES ($o,$n,".time().")");
    mysql_query("DELETE FROM u5ng_redirect WHERE BINARY old=BINARY target");
}

/* The old address $name no longer forwards. Returns the number of rows removed. */
function u5RedirectRetire($name) {
    if (!u5RedirectValid($name)) return 0;
    if (!mysql_query("DELETE FROM u5ng_redirect WHERE BINARY old='".mysql_real_escape_string($name)."'")) return 0;
    return (int)mysql_affected_rows();
}

/*
 * The name under which a form sent to $name is stored. A visitor who opened
 * a form before its page was renamed still sends it to the old name: the
 * answer belongs to the renamed form, as long as the old name leads there
 * (no public page has taken it). Any other name is returned as it is.
 */
function u5RedirectFormName($name) {
    if (!u5RedirectValid($name)) return $name;
    try {
        $n="'".mysql_real_escape_string($name)."'";
        $here=mysql_query("SELECT hidden FROM resources WHERE deleted!=1 AND name=$n LIMIT 1");
        $row=$here?mysql_fetch_array($here):false;
        if ($row && (int)$row['hidden']<1) return $name;   // a public page under that name wins
        $old=mysql_query("SELECT target FROM u5ng_redirect WHERE BINARY old=$n");
        $row=$old?mysql_fetch_array($old):false;
        if (!$row) return $name;
        $target=(string)$row['target'];
        $there=mysql_query("SELECT name FROM resources WHERE deleted!=1 AND name='".mysql_real_escape_string($target)."' LIMIT 1");
        return ($there && mysql_fetch_array($there)) ? $target : $name;
    } catch (Throwable $e) {
        return $name;   // no table yet: no rename since the update
    }
}
