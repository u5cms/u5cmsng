<?php
// The remembered characters are kept as JavaScript's escape() writes them and are written into a script: nothing else may be in them.
foreach (array('mc1','mc2','mc3','mc4','mc5') as $u5CharCookie) if (isset($_COOKIE[$u5CharCookie])) $_COOKIE[$u5CharCookie]=preg_replace('/[^A-Za-z0-9@*_+.\/%-]/','',(string)$_COOKIE[$u5CharCookie]);
if (isset($_GET['c'])) $_GET['c']=preg_replace('/[^A-Za-z0-9@*_+.\/%-]/','',(string)$_GET['c']);
if ($_GET['c']!='' && $_COOKIE['mc1']!=$_GET['c'] && $_COOKIE['mc2']!=$_GET['c'] && $_COOKIE['mc3']!=$_GET['c'] && $_COOKIE['mc4']!=$_GET['c'] && $_COOKIE['mc5']!=$_GET['c']) {
setcookie('mc5', $_COOKIE['mc4'] , time()+3600*24*365*10,'/');
setcookie('mc4', $_COOKIE['mc3'] , time()+3600*24*365*10,'/');
setcookie('mc3', $_COOKIE['mc2'] , time()+3600*24*365*10,'/');
setcookie('mc2', $_COOKIE['mc1'] , time()+3600*24*365*10,'/');
setcookie('mc1', $_GET['c'] , time()+3600*24*365*10,'/');
}
?>