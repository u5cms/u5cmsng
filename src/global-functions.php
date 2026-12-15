<?php
/*
 * Global-scope execution for classic page code.
 *
 * The classic runtime evaluated page PHP at the top level of index.php, so
 * page code reads and creates global variables directly ($row_a, $lan1na,
 * variables shared between {{{content}}} and {{{right}}}). These helpers bind
 * every global by reference before running the code and publish variables the
 * code created afterwards.
 */

function u5ng_global_eval(string $__u5code): string
{
    foreach (array_keys($GLOBALS) as $__u5k) {
        if ($__u5k === 'GLOBALS' || $__u5k === '__u5code' || $__u5k === '__u5k') continue;
        $$__u5k = &$GLOBALS[$__u5k];
    }
    unset($__u5k);
    ob_start();
    try {
        eval($__u5code);
    } finally {
        $__u5out = ob_get_clean();
    }
    foreach (get_defined_vars() as $__u5k => $__u5v) {
        if ($__u5k === '__u5code' || $__u5k === '__u5out' || $__u5k === '__u5v') continue;
        if (!array_key_exists($__u5k, $GLOBALS)) $GLOBALS[$__u5k] = $__u5v;
    }
    return (string)$__u5out;
}

function u5ng_global_include(string $__u5file): string
{
    foreach (array_keys($GLOBALS) as $__u5k) {
        if ($__u5k === 'GLOBALS' || $__u5k === '__u5file' || $__u5k === '__u5k') continue;
        $$__u5k = &$GLOBALS[$__u5k];
    }
    unset($__u5k);
    ob_start();
    try {
        include $__u5file;
    } finally {
        $__u5out = ob_get_clean();
    }
    foreach (get_defined_vars() as $__u5k => $__u5v) {
        if ($__u5k === '__u5file' || $__u5k === '__u5out' || $__u5k === '__u5v') continue;
        if (!array_key_exists($__u5k, $GLOBALS)) $GLOBALS[$__u5k] = $__u5v;
    }
    return (string)$__u5out;
}
