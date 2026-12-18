<?php ignore_user_abort(true);set_time_limit(3600); ?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta http-equiv="Content-Type" content="text/html; charset=WINDOWS-1252" />
<?php require('backendcss.php'); ?></head>
<body>
<span id="wait">deleting, please wait...</span>
<div id="recipients"></div>
<?php 
require('connect.inc.php'); require_once __DIR__.'/from-backend.inc.php';
// The choice of records travels as base64: nothing else may come back into the page.
if (isset($_GET['t'])) $_GET['t']=preg_replace('/[^A-Za-z0-9+\/=]/','',(string)$_GET['t']);

$_GET['id']=intval($_GET['id']);
$sql_b="UPDATE mailing SET maildeleted=1 WHERE id=".mysql_real_escape_string($_GET['id']);
$result_b=mysql_query($sql_b);

if ($result_b==false) {
echo 'SQL_b-Query failed!...!<p>';
}

echo '<script>
parent.me.location.href="mailingeditorpre.php?n='.$_GET['n'].'&id='.$id.'&t='.$_GET['t'].'";
location.href="mailinglist.php?n='.$_GET['n'].'&t='.$_GET['t'].'";
</script>';
?>
</body>
</html>