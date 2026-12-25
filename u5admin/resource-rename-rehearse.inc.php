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

function u5RenameRehearse($root,$old,$new,$options) {
    u5RenameName($old,true);u5RenameName($new);
    if ($old===$new) throw new RuntimeException('Choose a different valid resource name.');
    $source=u5RenameStorageRows('SELECT typ,deleted FROM resources WHERE BINARY name='.u5RenameStorageValue($old).' AND deleted!=1');
    if (!$source) throw new RuntimeException('The resource to rename does not exist.');
    $out=array('typ'=>strtolower((string)$source[0]['typ']),'code'=>false,'pages'=>array(),'history'=>0,'records'=>0,'recordLinks'=>0,'signin'=>0,
        'files'=>0,'templates'=>array(),'opened'=>$old[0]==='!' && $new[0]!=='!');
    if ($out['typ']==='c' && function_exists('u5CodeAssetsRename')) {$out['code']=true;return $out;}   // code objects have a rename of their own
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
    return $out;
}
