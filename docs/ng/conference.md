# Run a conference site

[Handbook](../README.md) · [Install a new site](install.md) · [Show the records of a form on a page](form-records.md)

## Summary

The package contains a second starting site, `u5conference.sql`: a conference site with a programme, registration, submission of abstracts with a file, review by assigned reviewers and a public list of accepted abstracts. Import it in place of `u5standard.sql` when you install. This page follows one abstract from the participant to the public list.

**For** organisers and administrators. **Version** builds of `main` after 1.0.0-alpha.1. **You need** a new installation with `u5conference.sql` and working e-mail: logins are sent by e-mail.

![The abstracts in Form data: status and staff notes first, then time, user and the submitted fields.](../images/ng/conference-records.png)

## Who does what

| Who | Where | What happens |
|---|---|---|
| Participant | **Registration → 1. Get a Login** | Enters the e-mail address twice and once more on the next page. The password arrives by e-mail; the address is the user name. |
| Participant | **2. Upload Abstract(s)** (`!uploadabstract`) | Signs in, enters authors, affiliations, title and abstract, may add a file, and sends. A confirmation with the data arrives by e-mail. |
| Participant | **3. Register for Conference** (`!registerforconf`) | Sends the registration and is led to the payment instructions (`!paymenthowto`). |
| Organiser | Backend, **Form data** → `!uploadabstract` | Sees each abstract as a record. To assign a reviewer, writes the reviewer's user name in round brackets into **Staff notes**, for example `(reviewer@example.org)`. |
| Reviewer | **REVIEWERS' ACCESS** → the review list (`!reviewprocess`) | Signs in with a login ordered the same way. The list shows the abstracts with status *new* that carry the reviewer's name in the notes. A title opens the abstract with the scales (`!reviewscore`). |
| Organiser | **Form data** → `!reviewscore` | Reads the scores. |
| Organiser | **Form data** → `!uploadabstract` | Sets the status of an accepted abstract to *4) done*. It then appears on the public page **All Abstracts** (`abstracts`), ordered by the staff notes. |

## Before you open the site

| Setting | Where | Why |
|---|---|---|
| The address of the organisers | `$mymail` in `config.php` | Forms send their notices to it, and pages show it. |
| Mail transport | `config.php` | Without working e-mail nobody gets a login. |
| The wait between two orders of a login | `$waitsecondsbetweenintranetpworders` in `config.php` (600 seconds as delivered) | One order per ten minutes for the whole site is too slow on the day registration opens. |
| The texts of the pages | Backend | The pages contain placeholders such as "Conference XY" and notes for administrators in veiled text. |

## If the result differs

| What you see | Likely cause | What to do |
|---|---|---|
| "Too many login attempts. Try again in …" on the second page of **Get a Login** | Someone ordered a login less than the wait ago. | Shorten the wait in `config.php`. |
| The review list is empty | The abstract no longer has the status *new*, or the name in the notes is not exactly the reviewer's user name in round brackets. | Check both in **Form data**. |
| An abstract is missing on the public page | Its status is not *4) done*. | Set it. |
| The password arrives twice | The site sends it twice on purpose (`$doublepasswordmailing`). | Set it to `'no'` in `config.php` to send it once. |

## Reference

| Subject | Value |
|---|---|
| Verified by | `python3 tests/ng-tutorial-conference.py NG_URL MAIL_DIR`: the rows of the table above in a browser with three people and captured e-mail, 17 checks, on a new installation from the full package |
| Not verified | Payment (the PayPal pages), the participants' profiles, the evaluation questionnaire, the programme pages |
