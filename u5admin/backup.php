<?php

require('connect.inc.php');
if ($backupRqHIADRI != 'no') require('accadmin.inc.php');
$src = preg_replace("/[^a-z0-9]/", "", strtolower($db));
// A backup is started from within the backend. Opened by a link from elsewhere (another site, an e-mail), the page asks first.
$u5BackupFrom = isset($_SERVER['HTTP_SEC_FETCH_SITE']) ? strtolower($_SERVER['HTTP_SEC_FETCH_SITE']) : '';
$u5BackupAsk = $u5BackupFrom !== '' && $u5BackupFrom !== 'same-origin';
if ($u5BackupFrom === '' && isset($_SERVER['HTTP_REFERER'])) {
    $u5BackupHost = parse_url($_SERVER['HTTP_REFERER'], PHP_URL_HOST);
    $u5BackupAsk = is_string($u5BackupHost) && strcasecmp($u5BackupHost, preg_replace('/:[0-9]+$/', '', isset($_SERVER['HTTP_HOST']) ? $_SERVER['HTTP_HOST'] : '')) !== 0;
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta http-equiv="Content-Type" content="text/html; charset=WINDOWS-1252"/>
    <title>...<?php echo $src ?> backup</title>
    <script src="shortcut.js"></script>
    <script>
        shortcut.add("Ctrl+S", function () {
            parent.close();
        })
    </script>
    <?php require('backendcss.php'); ?></head>

<body>
<h1>Backup content</h1>

<p>
    Store these 3 files (database structure (sql), database data (sql) and files (zip*)) in a safe place.
    <br>
    *<span style="font-size:60%">If the zip-file containing your uploaded files is missing on the list below (after waiting 1 minute or more and getting an error), there are too many or heavy files. In that case you have to backup your uploaded files by (s)ftp-ing the folders 'r' and 'fileversions/useruploads' in the CMS's filesystem. The zip-file containing your uploaded files does not contain the CMS system files; the latter you get at <a
            href="http://www.yuba.ch/u5cms/">http://www.yuba.ch/u5cms/</a>.</span>
</p>
<?php if ($u5BackupAsk) { ?>
<p><a id="startbackup" href="backup.php" style="display:inline-block;padding:0.5em 1em;border:1px solid;border-radius:4px;text-decoration:none">Start the backup</a></p>
<?php } else { ?>
<iframe src="backupdb.php" width="100%" height="100" frameborder="0"></iframe>
<iframe id="backupfiles" src="../upload/spinner.gif" width="100%" height="100" frameborder="0"></iframe>
<?php } ?>
<?php include('selfclose.inc.php')?>
</body>
</html>
