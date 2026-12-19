<?php

require_once('../myfunctions.inc.php');
require('usercheck.inc.php');
if ($backupRqHIADRI != 'no') require('accadmin.inc.php');

$coba=file_get_contents('../config.php');

// The settings travel with the backup, without the two passwords. Only the values are replaced:
// the assignment to $password, and the entry 'password' => '...' of the SMTP options. (Cutting the
// file at every comma, as this was done before, also cut a comment that mentions a password and
// took the line after it along; the copy of the settings as supplied was not valid PHP.)
$coba=preg_replace('/^([ \t]*\$password[ \t]*=[ \t]*)(\'(?:[^\'\\\\]|\\\\.)*\'|"(?:[^"\\\\]|\\\\.)*")/m','$1\'?????????????????\'',$coba);
$coba=preg_replace('/([\'"]password[\'"][ \t]*=>[ \t]*)(\'(?:[^\'\\\\]|\\\\.)*\'|"(?:[^"\\\\]|\\\\.)*")/','$1\'?????????????????\'',$coba);

$leadin='<'.'?php
//This is the backup of the file config.php of your u5CMS installation. The database password and the SMTP password have been replaced with questionmarks. To use configBACKUPED.php, remove the string BACKUPED in its filename and replace the questionmarks with the respective passwords. The SMTP password is only necessary if $usesmtp=\'yes\'; is set in the file at hand. For a full restore of your u5CMS installation, you further need the CMS itself and your backuped database tables. Download the CMS at http://yuba.ch/u5cms/. Your backuped database tables are located in the ZIP file where you found the file configBACKUPED.php at hand, there go to the directory fileversions/_dbbackup/. 
?'.'>';

file_put_contents('../fileversions/configBACKUPED.php',$leadin.$coba);
?>
