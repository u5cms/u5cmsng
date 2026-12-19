<?php
namespace U5\Admin;

use U5\App;
use U5\Text;

/**
 * E-mail as the site sends it: by the web server's own mail program or through
 * an SMTP server, as config.php says ($usesmtp, $mysmtpoptions, $mymail).
 *
 * The delivery itself is the site's one routine (mail/delivery.php), the same
 * for forms, logins and messages to senders. This class describes the route
 * for the System view, and sends two messages of its own: the sign-in of an
 * intranet member, and a test message to the administrator who asks for one -
 * with the reason in plain words when the mail server refuses.
 */
final class Post
{
    /** The route and the sender, and what is still as supplied in config.php. */
    public static function transport(): array
    {
        $sender = (string)($GLOBALS['mymail'] ?? '');
        $out = ['sender' => $sender, 'senderUnset' => $sender === '' || stripos($sender, 'YOURPROVIDER.TLD') !== false || !str_contains($sender, '@'),
            'smtp' => ($GLOBALS['usesmtp'] ?? 'no') === 'yes', 'duplicate' => ($GLOBALS['doublepasswordmailing'] ?? 'yes') !== 'no'];
        if ($out['smtp']) {
            $o = $GLOBALS['mysmtpoptions'] ?? null;
            if (is_object($o) && method_exists($o, 'getHost')) {
                $config = (array)$o->getConnectionConfig();
                $out['host'] = (string)$o->getHost(); $out['port'] = (int)$o->getPort();
                $out['encryption'] = (string)($config['ssl'] ?? '');
                $out['signIn'] = strtolower((string)$o->getConnectionClass()) !== 'smtp';
                $out['hostUnset'] = stripos($out['host'], 'type_your') !== false || $out['host'] === '';
            } else $out['hostUnset'] = true;
        }
        return $out;
    }

    /** The words on the envelope beside the sender's address, as the site forms them. */
    private static function senderName(string $address): string
    {
        $parts = explode('@', $address, 2);
        if (count($parts) < 2) return $address;
        return strtoupper(explode('.', $parts[0])[0]) . ' ' . strtoupper(explode('.', $parts[1])[0]);
    }

    /**
     * One plain-text message from the site's address. $to is an address as the site stores it.
     * Returns null when the mail program or server accepted it, otherwise the reason.
     */
    public static function send(string $to, string $subject, string $body, bool $duplicate = false): ?string
    {
        $sender = (string)($GLOBALS['mymail'] ?? '');
        try {
            if ($duplicate && ($GLOBALS['doublepasswordmailing'] ?? 'yes') !== 'no') \u5mail_duplicate($to, Text::toCp1252($subject), Text::toCp1252($body));
            $names = [];
            $addresses = \u5mail_addresses($to, 'cms', $names);
            $sent = \u5mail_send(['from' => \u5mail_address($sender), 'to' => $addresses, 'to_names' => $names,
                'name' => self::senderName($sender), 'subject' => $subject, 'body' => $body], false, [], $message);
            return $sent ? null : 'the mail program did not accept the message';
        } catch (\Throwable $e) {
            error_log('u5CMS NG mail: ' . $e->getMessage());
            $why = trim(preg_replace('/\s+/', ' ', strip_tags($e->getMessage())));
            return $why !== '' ? mb_substr($why, 0, 400, 'UTF-8') : get_class($e);
        }
    }

    /** A message to the administrator who is signed in, by the route every message of the site takes. */
    public static function test(): array
    {
        $app = App::get(); $account = $app->auth()->account();
        $to = (string)\u5mail_account_address($account);
        $route = self::transport();
        if (!str_contains($to, '@')) {      // a sign-in name that is no address: the site's own address reads the test
            if ($route['senderUnset']) return ['ok' => false, 'to' => '', 'ms' => 0, 'route' => $route,
                'error' => 'there is nobody to send it to: your sign-in name is not an e-mail address, and the address of the site ($mymail in config.php) is not set'];
            $to = $route['sender'];
        }
        $by = $route['smtp'] ? 'the SMTP server ' . ($route['host'] ?? '') . ', port ' . ($route['port'] ?? '') : 'the mail program of the web server';
        $site = rtrim($app->baseUrl(), '/') . '/';
        $subject = 'Test message from ' . $site;
        $body = $subject . "\n\nThis message was asked for in the System view of the backend on " . gmdate('Y-m-d H:i') . " UTC.\n"
            . 'It was handed to ' . $by . ', with the sender ' . $route['sender'] . ".\n\n"
            . "If you are reading it, the site can send e-mail: forms, logins and messages to senders take the same route.\n";
        $started = microtime(true);
        $why = self::send((string)$to, $subject, $body);
        $app->trxlog('test message ' . ($why === null ? 'sent' : 'failed'));
        return ['ok' => $why === null, 'to' => html_entity_decode(Text::fromLegacySafe((string)$to), ENT_QUOTES | ENT_HTML5, 'UTF-8'), 'error' => $why,
            'ms' => (int)round((microtime(true) - $started) * 1000), 'route' => $route];
    }
}
