<?php
namespace U5;

/**
 * Read-only view on the installation's settings.
 *
 * Settings live in the unchanged legacy config.php (global variables). The
 * documented defaults of config.php.sample apply when a variable is absent,
 * so an older config.php behaves as it did before the upgrade.
 */
final class Config
{
    private const DEFAULTS = [
        'mymail' => '',
        'host' => 'localhost', 'username' => '', 'password' => '', 'db' => '',
        'autocreateparagraphs' => 'yes',
        'executephp' => 'onallpages',
        'usesessioninsteadofbasicauth' => 'yes',
        'sessioncookiehashsalt' => '',
        'sticksessiontoip' => 'no',
        'showdatcommandsqlerrors' => 'yes',
        'allowfullwhereasdatparameterd' => 'yes',
        'recalculateonpagejpgs' => 'no',
        'recalculateonpagethumbs' => 'yes',
        'stdimagequality' => 80,
        'sharptillnfoldmanualzoom' => 3,
        'audiovideopreload' => 'none',
        'videoportalegyoutubeembedurl' => '//www.youtube-nocookie.com/embed/',
        'canonicalprotocolanddomain' => '',
        'u5showlinkofactivelanguageinmetanavi' => 'no',
        'allowuseruploads' => 'yes',
        'allowuserPuploads' => 'no',
        'usesmtp' => 'no',
        'mfwhereclause' => 'status=1',
        'minutestowaitaftertoomanyloginattempts' => 1,
        'allowedloginattemptsbeforepausing' => 7,
        'u5onlyminescope' => 'user',
        'u5onlymineadmindomains' => [],
        'allowu5pwprotectedpageashomepage' => 'no',
        'excludedobjecttypesinsearchresults' => 'ifavye',
        'doesfindpasswordprotectedcontent' => 'yes',
        'doeshideintranetcontenttopublic' => 'yes',
        'resulttitlemaxlength' => 60,
        'forcehttpsonfrontend' => 'no',
        'forcehttpsonbackend' => 'no',
        'requireturnstileonfrontendformsave' => 'no',
        'u5turnstilesitekey' => '',
        'u5turnstilesecret' => '',
        'disableformfieldchecker' => 'no',
        'disableformsourcenamecheck' => 'no',
        // NG-only settings (config.ng.php or config.php)
        'u5ng_legacy_safe_writes' => 'yes',  // store non-Windows-1252 characters as &#NNN; (rollback-safe)
        'u5ng_keep_legacy_hashes' => 'yes',  // keep accounts.pw so an older release can still log in
        'u5ng_backend_title' => 'u5CMS',
    ];

    public function get(string $key, $default = null)
    {
        // Settings are the global variables of config.php (read live).
        if (array_key_exists($key, $GLOBALS) && $GLOBALS[$key] !== null) {
            return $GLOBALS[$key];
        }
        if ($default !== null) return $default;
        return self::DEFAULTS[$key] ?? null;
    }

    public function is(string $key, string $value = 'yes'): bool
    {
        return (string)$this->get($key) === $value;
    }

    /** Legacy settings test "!= 'no'" in many places; keep that meaning. */
    public function notNo(string $key): bool
    {
        return (string)$this->get($key) !== 'no';
    }

    public function smtpOptions(): array
    {
        $o = $this->get('mysmtpoptions');
        if (is_object($o) && method_exists($o, 'toArray')) return $o->toArray();
        if (is_object($o)) {
            return [
                'name' => $o->getName(), 'host' => $o->getHost(), 'port' => $o->getPort(),
                'connection_class' => $o->getConnectionClass(),
                'connection_config' => $o->getConnectionConfig(),
            ];
        }
        return is_array($o) ? $o : [];
    }
}
