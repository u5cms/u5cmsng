<a id="gemeinsame-korrektur-der-login-domainprüfung"></a>
# Shared correction to login-domain checks

31 October 2026. This correction is carried forward to all 16 existing branches. It changes neither the version number nor the schema or stored user identifiers.

The four existing login checks used transitional IDNA processing. For example, this treats `faß.example` as equal to `fass.example`, although the valid ASCII representation of the first domain is `xn--fa-hia.example`. As a result, a different domain could be accepted and a valid Unicode/Punycode pair rejected.

The checks in `loginsave.php`, `u5admin/loginsave.php`, `saml/login.php` and `u5sys._login.php` now use non-transitional ASCII processing. Existing path, port and protocol checks are retained. Historical CMS normalisation of stored email/user identifiers is a separate contract and is not changed. Without an available IDN API, the previous direct host comparison remains.

The direct backend endpoint also had an incorrect relative include path (`u5admin/u5idn.inc.php` from the `u5admin` directory). The path is now unambiguously relative to its own source file. The failure was reproduced in the real HTTP endpoint, rather than worked around by weakening the domain check.

`tests/login-host-regression.php` executes the actual four checking blocks without database or login side effects. Ten independent permitted and rejected cases per file cover ordinary domains, case differences, distinct IDN domains, the valid Unicode/Punycode pair, relative paths, protocol-relative URLs and different ports.

The test is part of the suite of the classic components (`tests/run-classic-suite.sh`) and passes on this tree. It is a local test in a disposable installation.
