# Sign in through an identity provider

[Documentation home](README.md) · [Accounts and permissions](permissions.md)

## Summary

An identity provider can authenticate a person for u5CMS; u5CMS still decides which pages, records and administration functions that person may use. NG has the SAML integration it inherited. Sign-in with OpenID Connect (OIDC) is planned and not part of NG yet; see the [roadmap](ng/roadmap.md).

**For** installation administrators and identity-provider administrators. **Version** inherited; the SAML sign-in has not been run on NG with a real identity provider.

## What there is

| | SAML | OIDC |
| --- | --- | --- |
| In NG | Yes, as inherited | Not yet |
| What supplies the protocol | A separately installed and configured SimpleSAMLphp service provider | — |
| How the CMS identity is selected | The provider's e-mail address attribute, read by the SAML bridge | — |
| Where permissions are kept | The CMS accounts, the intranet members and the logins of pages | — |
| Does an external sign-in create a backend administrator? | No | — |
| Setup | [SAML integration](saml.md) | — |

## Keep authentication and ownership separate

Before switching providers or protocols, identify the exact CMS username that each person must retain. That username can own existing form records. Changing it can change what a personal `[mf]` form or a SELF list finds; authentication does not transfer those records. Review [MF and MFS](ng/edit-own-data.md#one-answer-for-all-users-of-the-page) and [SELF ownership](permissions.md) as part of the migration.

## Check the complete path

Use a test installation with a real provider registration. Check an authorised backend user, an ordinary member and someone without local rights. Include a protected page, a form save, a private download, an expired session and logout. Record the provider and CMS versions and the observed results. A protocol fixture or successful redirect alone does not establish production acceptance.

For append-only authenticated messages, [sender evidence](authenticated-messaging.md) is a separate integration. A SAML login alone does not install an assertion archive.
