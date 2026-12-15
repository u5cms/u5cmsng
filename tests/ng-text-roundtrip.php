<?php
/*
 * Storage round trip of the NG editor: for every stored text of an
 * installation, showing it in the editor (Text::fromLegacySafe) and saving it
 * unchanged (Text::legacySafe, then Windows-1252 through the classic
 * connection) must reproduce the stored characters exactly.
 *
 *   php tests/ng-text-roundtrip.php HOST USER PASSWORD DATABASE
 */
if (PHP_SAPI !== 'cli' || $argc < 5) exit("usage: ng-text-roundtrip.php HOST USER PASSWORD DATABASE\n");
require dirname(__DIR__) . '/src/Text.php';
use U5\Text;

$pdo = new PDO('mysql:host=' . $argv[1] . ';dbname=' . $argv[4] . ';charset=utf8mb4', $argv[2], $argv[3], [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]);
$checked = 0;
$failed = [];
$sources = [
    'resources' => ['content_1', 'content_2', 'content_3', 'content_4', 'content_5', 'title_1', 'title_2', 'title_3', 'desc_1', 'desc_2', 'desc_3', 'key_1', 'logins'],
    'resources_log' => ['content_1', 'content_2', 'content_3'],
    'formdata' => ['headcsv', 'datacsv', 'notes'],
];
foreach ($sources as $table => $columns) {
    foreach ($pdo->query('SELECT ' . implode(',', $columns) . ' FROM ' . $table, PDO::FETCH_ASSOC) as $row) {
        foreach ($row as $column => $stored) {
            if ($stored === null || $stored === '') continue;
            $checked++;
            $shown = Text::fromLegacySafe($stored);
            $saved = Text::fromCp1252(Text::toCp1252($shown));       // what reaches the database through the classic connection
            if ($saved !== $stored) $failed[] = $table . '.' . $column . ': ' . substr($stored, 0, 60);
            if (Text::legacySafe($stored) !== $stored && preg_match('/[^\x00-\x7F]/', $stored) && mb_check_encoding($stored, 'UTF-8')) {
                // Stored by something other than the CMS (a character Windows-1252 lacks, stored directly): NG would rewrite it as a reference.
                $failed[] = $table . '.' . $column . ' holds characters outside Windows-1252: ' . substr($stored, 0, 60);
            }
        }
    }
}
echo json_encode(['checked' => $checked, 'failed' => count($failed), 'examples' => array_slice($failed, 0, 5)], JSON_UNESCAPED_UNICODE), "\n";
exit($failed ? 1 : 0);
