<?php
/*
 * "When the records came in" (U5\Admin\Api::timeline): the periods a row of
 * columns is counted by.
 *
 *   php tests/ng-records-timeline.php SITE_ROOT
 *   php tests/ng-records-timeline.php SITE_ROOT backdate FORM DAYS[,DAYS…]
 *
 * The first form checks the counting on made-up times and writes nothing.
 * The second is a helper for tests/ng-records-chart.py: it moves the records
 * of FORM (a test form, its name must start with "zzt") back by the given
 * numbers of days, the oldest record first, so that a browser test has
 * records of several days to show.
 */
if (PHP_SAPI !== 'cli' || empty($argv[1]) || !is_file($argv[1] . '/bootstrap.php')) { fwrite(STDERR, "usage: php tests/ng-records-timeline.php SITE_ROOT [backdate FORM DAYS,…]\n"); exit(2); }
$root = realpath($argv[1]);
chdir($root);
$_SERVER += ['REQUEST_URI' => '/', 'HTTP_HOST' => 'localhost', 'SERVER_NAME' => 'localhost'];
require $root . '/bootstrap.php';

if (($argv[2] ?? '') === 'backdate') {
    $form = (string)($argv[3] ?? ''); $days = array_map('intval', explode(',', (string)($argv[4] ?? '')));
    if (!preg_match('/^!?zzt[a-z0-9]+$/', $form)) { fwrite(STDERR, "only a test form (zzt…) is moved in time\n"); exit(2); }
    $db = U5\App::get()->db();
    $rows = $db->all('SELECT id, time FROM formdata WHERE formname=? ORDER BY id', [$form]);
    if (count($rows) !== count($days)) { fwrite(STDERR, count($rows) . " records, " . count($days) . " numbers of days\n"); exit(1); }
    foreach ($rows as $i => $r) {
        $t = (int)$r['time'] - $days[$i] * 86400;
        $db->exec('UPDATE formdata SET time=?, humantime=? WHERE id=?', [$t, date('Y.m.d H:i:s', $t), (int)$r['id']]);
    }
    echo "moved " . count($rows) . " records of $form\n"; exit(0);
}

$timeline = new ReflectionMethod(U5\Admin\Api::class, 'timeline');
$run = static fn(array $times) => $timeline->invoke(null, array_map(static fn($t) => ['time' => $t], $times));
$pass = $fail = 0;
$check = function ($ok, $what, $detail = '') use (&$pass, &$fail) {
    if ($ok) { $pass++; echo "PASS $what\n"; } else { $fail++; echo "FAIL $what " . (is_string($detail) ? $detail : json_encode($detail)) . "\n"; }
};
$at = static fn(string $when): int => (new DateTimeImmutable($when, new DateTimeZone(date_default_timezone_get())))->getTimestamp();
$counts = static fn(array $tl) => array_column($tl['buckets'], 'n');
$froms = static fn(array $tl) => array_column($tl['buckets'], 'from');

$check($run([]) === null && $run([0]) === null, 'no record, or records without a time: no row of columns');

$tl = $run([$at('2027-03-01 09:00'), $at('2027-03-01 17:30'), $at('2027-03-01 23:59')]);
$check($tl['unit'] === 'day' && $froms($tl) === ['2027-03-01'] && $counts($tl) === [3] && $tl['records'] === 3 && $tl['max'] === 3, 'three records of one day: one day, counted 3', $tl);

$tl = $run([$at('2027-03-04 08:00'), $at('2027-03-01 09:00'), $at('2027-03-01 10:00')]);
$check($tl['unit'] === 'day' && $froms($tl) === ['2027-03-01', '2027-03-02', '2027-03-03', '2027-03-04'] && $counts($tl) === [2, 0, 0, 1] && $tl['max'] === 2 && $tl['first'] === '2027-03-01' && $tl['last'] === '2027-03-04',
    'days without a record are part of the row, with 0; the order of the records does not matter', $tl);

$tl = $run([$at('2027-03-01 23:30'), $at('2027-03-02 00:30')]);
$check($counts($tl) === [1, 1], 'a record before and one after midnight, by the clock of the site, belong to two days', $tl);

$tl = $run([$at('2027-03-28 12:00'), $at('2027-03-29 12:00')]);   // the night the clocks change in much of Europe
$check($froms($tl) === ['2027-03-28', '2027-03-29'] && $counts($tl) === [1, 1], 'the day the clocks change is one day like any other', $tl);

$tl = $run([$at('2027-01-01 12:00'), $at('2027-03-03 12:00')]);   // 62 days
$check($tl['unit'] === 'day' && count($tl['buckets']) === 62, 'up to 62 days are shown by the day', [$tl['unit'], count($tl['buckets'])]);

$tl = $run([$at('2027-01-06 12:00'), $at('2027-01-07 12:00'), $at('2027-04-05 12:00')]);   // a Wednesday, a Thursday, a Monday 90 days on
$mondays = array_filter($froms($tl), static fn($d) => (new DateTimeImmutable($d))->format('N') === '1');
$check($tl['unit'] === 'week' && count($mondays) === count($tl['buckets']) && $froms($tl)[0] === '2027-01-04' && end($tl['buckets'])['from'] === '2027-04-05' && $counts($tl)[0] === 2 && array_sum($counts($tl)) === 3 && count($tl['buckets']) === 14,
    'a longer span is shown by the week, from Monday; every week between is in the row', $tl);

$tl = $run([$at('2025-01-31 12:00'), $at('2026-02-28 12:00'), $at('2027-03-15 12:00')]);
$check($tl['unit'] === 'month' && $froms($tl)[0] === '2025-01-01' && $froms($tl)[1] === '2025-02-01' && end($tl['buckets'])['from'] === '2027-03-01' && count($tl['buckets']) === 27 && array_sum($counts($tl)) === 3 && $counts($tl)[13] === 1,
    'more than 62 weeks are shown by the month; a record of the 31st does not skip a month', [$tl['unit'], count($tl['buckets']), $froms($tl)[1] ?? null]);

$tl = $run([$at('2012-06-04 21:00'), $at('2027-03-15 12:00')]);
$check($tl['unit'] === 'year' && $froms($tl)[0] === '2012-01-01' && count($tl['buckets']) === 16 && $counts($tl)[0] === 1 && end($tl['buckets'])['n'] === 1,
    'many years are shown by the year', [$tl['unit'], count($tl['buckets'])]);

echo "--- $pass passed, $fail failed ---\n";
exit($fail ? 1 : 0);
