<?php
require_once('connect.inc.php'); require_once __DIR__.'/from-backend.inc.php';
// A link must not be able to plant a cookie that a page later writes into its script, nor to touch the session.
$_GET['f']=preg_replace('/[^A-Za-z0-9_]/','',(string)$_GET['f']);
$_GET['v']=preg_replace('/[^A-Za-z0-9_.,:-]/','',(string)$_GET['v']);
if (in_array($_GET['f'],array('','u','p'),true)) exit;
setcookie($_GET['f'], $_GET['v'] , time()+3600*24*365*10,'/');
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta http-equiv="Content-Type" content="text/html; charset=WINDOWS-1252" />
<script>
parent.location.href=parent.location.href;
</script>
<?php require('backendcss.php'); ?></head>
<body>
</body>
</html>