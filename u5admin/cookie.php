<?php 
require_once('connect.inc.php'); require_once __DIR__.'/from-backend.inc.php';
// A link must not be able to plant a cookie that a page later writes into its script, nor to touch the session.
$_GET['a']=preg_replace('/[^A-Za-z0-9_]/','',(string)$_GET['a']);
$_GET['b']=preg_replace('/[^A-Za-z0-9_.,:-]/','',(string)$_GET['b']);
if (in_array($_GET['a'],array('','u','p'),true)) exit;
if ($_GET['a']!='ns') {
if ($_GET['b']!='_') setcookie($_GET['a'], $_GET['b'], time()+3600*24*365*10,'/'); 
echo 'a='.$_GET['a'].' b='.$_GET['b'];
}

else {
if ($_GET['b']!='_') setcookie($_GET['a'], $_GET['b'], time()+3600*10*1*1,'/'); 
echo 'a='.$_GET['a'].' b='.$_GET['b'];
}
?>