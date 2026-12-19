# Set up e-mail, and prove that it works

[Handbook](../README.md) · [Backend](backend.md#system) · [Configuration](../configuration.md) · [A message to the senders of a form](message-to-senders.md)

## Summary

A site sends e-mail for forms, for logins and passwords, and for messages to the senders of a form. All of it takes one route, set in `config.php`: the mail program of the web server, or an SMTP server. **System** names the route and the sender, and **Send me a test message** hands a message to it. When the mail server refuses, the view gives the server's reason.

**For** administrators. **Version** builds of `main` after NG 1.0.0-alpha.7. **You need** an account with higher admin rights, access to `config.php`, and for SMTP the details from your mail provider.

![System, E-mail: the route, the sender, the button, and the answer after a test message was handed over](../images/ng/mail-route.png)

## The settings

| Setting in `config.php` | Meaning |
|---|---|
| `$mymail` | The address of the site: the sender of every message, and the recipient of form notifications. As supplied it is a placeholder; **System** says so until it is set. |
| `$usesmtp` | `'no'`: the mail program of the web server. `'yes'`: the SMTP server of `$mysmtpoptions`. |
| `$mysmtpoptions` | Name of the web server, host, port, kind of sign-in (`smtp` for none, `login`, `plain`, `crammd5`), and under `connection_config` the encryption (`tls` or `ssl`), user name and password. |
| `$doublepasswordmailing` | `'yes'` (as supplied): a message with a password is also sent a second time by the mail program of the web server. |

Changing `$mymail` signs every backend user out once: the sign-in is bound to it.

## Use the SMTP server of your provider

Many providers accept mail only through their SMTP server, and only from an address of your domain. Ask for the host, the port, the encryption and the sign-in.

1. In `config.php`, set `$mymail` to an address the provider lets you send from.
2. Set `$usesmtp='yes';` and fill in `$mysmtpoptions`. The block as supplied is for a sign-in with STARTTLS on port 587:

   ```php
   $usesmtp='yes';
   $mysmtpoptions = new SmtpOptions([
       'name' => 'www.example.org',
       'host' => 'smtp.example.org',
       'port' => 587,
       'connection_class' => 'login',
       'connection_config' => [
           'ssl'      => 'tls',
           'username' => 'website@example.org',
           'password' => '…',
       ],
   ]);
   ```

   For a server without sign-in, set `'connection_class' => 'smtp'` and leave `connection_config` out.
3. Open **System**. The line **E-mail** must name your server and port.
4. Choose **Send me a test message**.

## Read the answer

| The view says | Meaning | Do this |
|---|---|---|
| Handed over in … ms, addressed to … | The mail program or the server took the message. | Look for it in the inbox and the spam folder. Arrival is the proof; acceptance is not. |
| Not sent: … 535 … | The server refused the sign-in. | Check user name and password. The view never shows the password. |
| Not sent: … 550 … | The server refused the recipient or the sender. | Use a sender address of your domain in `$mymail`. |
| Not sent: cannot connect to host … | Nothing answered at that host and port. | Check host and port, and whether the hosting lets the web server connect out. |
| Not sent: there is nobody to send it to | Your sign-in name is not an address and `$mymail` is not set. | Set `$mymail`. |

The test message goes to the address you signed in with. If the sign-in name is not an address, it goes to `$mymail`.

A message that was handed over and does not arrive was dropped later, usually because the domain of the sender does not permit the sending server (SPF, DKIM). That is settled with the mail provider, not in the CMS.

## Addresses with letters beyond ASCII

| Address | What delivery needs |
|---|---|
| `info@bücher.example` | Nothing special: the domain is converted to its ASCII form. |
| `jörg@example.org` | An SMTP server that offers SMTPUTF8 (`$usesmtp='yes'`). Without it the message fails; the address is never rewritten. |

The delivery of such addresses is covered by `tests/international-email-smtp.py` and `tests/international-email-native.py` in the suite of the classic components.

## Verified

`tests/ng-mail-route.py`, 15 checks, in Chromium against a small SMTP server of the test on the same machine:

| Checked | Result |
|---|---|
| Sender as supplied | The view says it must be set; pressing the button sends nothing and says what is missing. |
| Mail program of the web server | Route and sender named; the message handed over with subject, sender and the route in words. |
| SMTP without sign-in | Server and port named; envelope sender, one recipient, subject, plain text in UTF-8. |
| SMTP with sign-in | User name and password of `config.php` used; message taken. With a wrong password nothing is sent, the reason is shown, the password is not. |
| Recipient refused | Reported with the words of the server. |
| No server listening | Reported, within a minute. |
| SMTP on, server name as supplied | Pointed out. |
| The end | `config.php` is as it was. |

The test message is refused with 403 to an account without higher admin rights (`tests/ng-backend-accounts.py`).

**Not verified:** a real mail provider; encryption (TLS, SSL) and `crammd5`; arrival in an inbox, which no test on one machine can show.
