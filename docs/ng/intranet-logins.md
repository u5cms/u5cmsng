# Let visitors order a login by e-mail

[Handbook](../README.md) · [Forms](forms.md) · [Run a conference site](conference.md)

## Summary

Two pages with fixed names let a visitor order a login for the protected pages of the site: on `getaloginstep1` the visitor gives an e-mail address, on `getaloginstep2` the site sends the login to it. The address is the user name. The conference starting site has both pages; this page shows them in the NG notation.

To let people in yourself, or to see and change who is in, use [System › Intranet members](intranet-members.md).

**For** administrators. **Version** NG 1.0.0-alpha.8. **You need** a backend account, a site in the NG notation and working e-mail.

## The two pages

`getaloginstep1`:

```
# Get a login
:::form
:::fields
thanks = getaloginstep2
mail: owner
E-mail*: email as youremail
E-mail once more*: email as youremail2
How much is hundred minus one (enter digits)?: captcha
next step: submit
:::
:::
```

`getaloginstep2`:

```
# Get a login
Order your login by entering your e-mail address once more.

:intranetlogin[Welcome! Here is your login for {{myurl}}]

<iframe frameborder="0" src="autointranet.php"></iframe>
```

| Part | Purpose |
|---|---|
| The names of the two pages | Fixed: the site looks for the addresses among the records of `getaloginstep1`. |
| `as youremail` | The field whose answer is the address and the user name. It may stand anywhere in the form. |
| `captcha` | Keeps programs from ordering logins. [The kinds of field](forms.md#the-kinds-of-field) |
| `:intranetlogin[…]` | The text of the message that carries the login. |
| The frame with `autointranet.php` | Asks for the address once more and sends the login. |

## What happens

1. The visitor sends step 1; the address becomes a record of the form.
2. On step 2 the visitor enters the address again; the login arrives by e-mail: the address as user name, and a password.
3. With it the pages that ask for a login open.

| Setting in `config.php` | Meaning |
|---|---|
| `$waitsecondsbetweenintranetpworders` | Seconds that must pass between two orders, against misuse. The starting value is 600. |

To take a login away, set the record of the address in **Form data** of `getaloginstep1` to status 5. While that form has records with status 1 to 4, the members of the intranet are these addresses and cannot be kept by hand as well.

## Reference

| Subject | Value |
|---|---|
| Verified by | `python3 tests/ng-tutorial-auto-intranet.py NG_URL MAIL_DIR`: step 1 written as above on the conference starting site and step 2 as supplied there (the same text, its frame in an HTML block), a wrong answer refused, the login received by captured e-mail, an intranet page opened with it, the record found. 9 checks. The same flow with the pages as supplied: `tests/ng-tutorial-conference.py` |
| Corrected | The site took the address from the first field of the record, so that a form with another field before it, such as the switches of `mail:`, gave no login. It now takes the field `youremail` wherever it stands |
| Not verified | The waiting time between two orders (the test site sets it to 0); taking a login away by status 5; step 1 with two different addresses |
