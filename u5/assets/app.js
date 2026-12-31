/* u5CMS NG backend. Plain JavaScript, no build step. API: api.php (see src/Admin/Api.php). */
(function () {
  'use strict';
  var BOOT = window.U5BOOT, V = window.U5Visual;

  // ------------------------------------------------------------------ i18n
  var L = {
    en: {
      objects: 'Content', pvDesktop: 'Desktop', pvMobile: 'Mobile', pvTablet: 'Tablet', pvFit: '1:1', pvAll: 'All widths', fitOk: 'fits {w}px', fitBad: 'sticks out at {w}px: {what}', fitPage: 'the page', fitCheck: 'Check all pages at phone width', fitCheckTablet: '… at tablet width', fitRunning: 'Checking {n} of {m}…', fitDone: '{m} pages checked at {w}px, {bad} with content wider than the screen', fitAllOk: '{m} pages checked at {w}px: all fit', fitHelp: 'Loads every page in a window 360 (tablet: 820) pixels wide and lists what is wider than the screen.', retranslate: 'Translate again', retranslateAsk: 'Replace the rules in cssresponsive by a new translation of jsmobilespecific? The present rules stay available under Versions.', scriptStock: 'Mobile script jsmobilespecific: the stock script (threshold {th}px).', scriptOwn: 'Mobile script jsmobilespecific: {r} style settings can be translated (threshold {th}px).', scriptDropped: '{n} settings of the former web-app menu have no counterpart', scriptUnknown: '{n} statements are not styles and cannot be translated', fitStop: 'Stop',
      c_r: 'r/ is writable (exports, uploads)', c_fv: 'fileversions/ is writable (versions, backups, index state)', c_files_wait: 'Asking the web server for a file behind the access rules in r/ …', c_files_ok: 'Pictures and documents of pages that ask for a login are closed: the web server applies the access rules in r/ ({n} protected folders)', c_files_open: 'The web server does not apply the access rules in r/: the pictures and documents of {n} protected folders can be fetched by anyone who knows their address. See “What NG hardens” in the handbook.', c_files_open0: 'The web server does not apply the access rules in r/. Nothing is protected at present; the files of a page that asks for a login would be open to anyone who knows their address.', c_private_wait: 'Asking the web server for a file in fileversions/ …', c_private_ok: 'fileversions/ cannot be read from the web', c_private_open: 'fileversions/ can be read from the web: uploads of visitors, backups and versions are open to anyone who knows an address. The web server has to refuse this folder; see “What NG hardens” in the handbook.', c_runonce: 'r/runonce.php has been processed', c_php: 'PHP {v} (8.2 or newer)', c_front: 'Visitor pages come from u5CMS NG (no fileversions/u5ng-off.txt)', c_ext: 'mbstring and gd available', c_intl: 'intl available (accent-insensitive search)', c_short: 'Short addresses active',
      pages: 'Pages', images: 'Images', free: 'Free images', albums: 'Albums', docs: 'Documents', media: 'Audio/Video', youtube: 'YouTube',
      links: 'Links', code: 'Code', special: 'Special', all: 'All', filter: 'Filter by name or title…', archived: 'Archive', newObj: 'New',
      forms: 'Form data', system: 'System', classic: 'Classic backend', logout: 'Sign out', site: 'Website', quick: 'Open… (Ctrl+K)',
      save: 'Save', saved: 'Saved', saving: 'Saving…', unsaved: 'Unsaved changes', view: 'View page', preview: 'Preview', versions: 'Versions',
      more: 'More', upload: 'Upload / replace file…', uploadPick: 'Choose file', uploadPickMany: 'Choose pictures', uploadDrop: 'or drop it here', uploadLang: 'Language version of the file', uploadMain: 'main version', uploading: 'Uploading…', uploaded: 'Uploaded', uploadFailed: 'The file was not accepted.', uploadNoForm: 'The upload form of the classic backend did not answer. Are you still signed in?', uploadClassic: 'Classic upload dialog (keep original file names, sort albums)', deleteFile: 'Delete file', deleteFileAsk: 'Delete {f}? Pages that show this file will miss it.', fileDeleted: 'File deleted', usedIn: '{n} is used in', usedNowhere: 'No page, navigation or other object refers to it.', rename: 'Rename…', bakTitle: 'Backup', bakHelp: 'A backup is three files: the structure of the database, its data, and the files of the site (pictures, documents, uploads of visitors, the settings).', bakMake: 'Make a backup now', bakDb: 'Writing the database…', bakFiles: 'Packing the files…', bakDone: 'The backup is ready. Download the three files and keep them somewhere else.', bakFailed: 'The backup did not finish.', bak_structure: 'database, structure', bak_data: 'database, data', bak_files: 'files of the site', bakClear: 'Remove the backup from the server', bakClearAsk: 'Remove the backup files from the server?', bakClearWarn: 'Do this when the files are downloaded. The site itself is not touched.', bakClearHelp: 'A backup that stays on the server is a copy of everything in one place.', bakCleared: '{n} files removed from the server', bakNoWrite: 'The server cannot write into fileversions/.', accTitle: 'Backend users', accName: 'Sign-in name', accRights: 'Rights', accLast: 'Last used', accAdmin: 'higher admin rights', accEditor: 'editor', accYou: 'you', accGrant: 'Grant higher rights', accWithdraw: 'Withdraw higher rights', accGranted: '{n} has higher admin rights', accWithdrawn: '{n} is an editor', accDeleteAsk: 'Delete the account {n}?', accDeleteWarn: 'The person can no longer sign in. Pages, versions and the log keep the name.', accDeleted: '{n} deleted', accInvite: 'Invite', accInvited: 'Account made for {n}', accInvitedPw: 'The sign-in name and this first password went to the address by e-mail. In case the e-mail gets lost:', accInvitedSso: 'The person signs in through the single sign-on of the site.', accFailed: 'That did not work; nothing was changed. If an e-mail could not be sent, see the mail settings of the site.', accInviteHelp: 'The address becomes the sign-in name; a password is sent to it by e-mail.', accInviteSso: 'The address becomes the sign-in name; the person signs in through the single sign-on of the site.', accHelp: 'What needs higher admin rights is set in config.php (…RqHIADRI): form data, code objects, the archive, backups and more.',
      oldTitle: 'Old addresses that lead here', oldHelp: 'Bookmarks and links with these names arrive here, in one step. A page created under one of them later takes the address over once it is public.', oldSince: 'renamed {d}', oldRemove: 'Stop', oldRemoveAsk: 'Stop leading “{n}” here? Visitors who ask for it then get the homepage.', oldRemoved: '“{n}” no longer leads here.', fwdNote: 'While this page is not public, visitors who ask for “{n}” are led to “{t}”, the page that had this name before. Make it public, and it takes the address over.', fwdCreated: '“{n}” was created offline: until it is public, its address keeps leading to “{t}”.', fwdTook: '“{n}” is public and now has its address; it no longer leads to “{t}”.',
      rehTitle: 'Rehearsal: what the rename will do. Nothing is changed yet.', rehStale: 'The site has changed since you looked. Nothing was renamed. Read the rehearsal again, then rename or cancel.', rehNowNames: 'New: “{n}” now names it and will be rewritten.', rehNoLonger: 'Gone: “{n}” no longer names it.', rehCount: '{what}: {a} before, {b} now.', rehWhatRecords: 'Records of its form', rehWhatFiles: 'Files', rehOther: 'Other lines below have changed too.', rehOtherOnly: 'The rehearsal below is not the one you read: a line or a warning has changed.', rehLook: 'Read the warning in red first, then press Rename again.', rehRefused: 'The rename would be refused: {m}', rehCode: 'A code object is renamed by its own routine, which cannot be rehearsed here.', rehPages1: '1 page names it and will be rewritten: {l}', rehPagesN: '{n} pages name it and will be rewritten: {l}', rehPages0: 'No other page names it.', rehNamed1: '1 page names it and stays as it is: {l}. What it names is found by the old address: a link leads on, a picture or an included page is still shown.', rehNamedN: '{n} pages name it and stay as they are: {l}. What they name is found by the old address: a link leads on, a picture or an included page is still shown.', rehMore: ' and {n} more', rehRecords1: '1 record of its form moves with it.', rehRecordsN: '{n} records of its form move with it.', rehForm: 'A form that a visitor has open now still saves its answer here.', rehFiles1: '1 file is renamed with it.', rehFilesN: '{n} files are renamed with it.', rehAddress: 'Bookmarks of “{a}” will lead to “{b}” in one step.', rehOld: 'Its old addresses ({l}) will lead to “{b}” directly.', rehBack: '“{b}” was a name of this page before. It becomes the page again and stops being an old address.', rehLeads: '“{b}” is an old address that leads visitors to “{t}” today. After the rename it is this page.', rehAdopted1: '1 page already names “{b}”: {l}. Its link will lead to this page, and a rename back will rewrite it with the others.', rehAdoptedN: '{n} pages already name “{b}”: {l}. Their links will lead to this page, and a rename back will rewrite them with the others.', rehThen: '“{p}”:', rehThenGone: 'no longer there in those words, reworded or removed since', rehThenFewer: 'noted {r} times, {m} still there in those words', rehThenN: ' References to it there now: {n}.', rehThenHead: 'Before this page was named “{a}” ({d}), other pages already referred to that name. The rename will rewrite those references with all the others:', rehThenThere: 'still there in those words', rehThenTwin: 'at that rename {k} came to read exactly like that, now {m}; nothing in the text, then or now, tells which is the older one', rehThenIn: '“{p}”, {g} text:', rehThenLater: 'another has come to read exactly like that since, now {m}; nothing in the text tells which is the older one', rehOpened: 'This page is for members. Under a name without “!” it is open to everyone, and its logins are removed.', rehTemplates: 'The reset templates of {l} are rewritten too.', rehTyped: 'Addresses typed by hand that name it are rewritten too.', rehTypedNot: 'Addresses typed by hand keep the old name (a setting of this site).',
      renameStopped: 'The rename began and has stopped. Nothing is lost: its record is kept, and it is continued from there in', rnTitle: 'Unfinished renames', rnHelp: 'A rename that began and stopped: a file could not be moved or written, or the request was cut off. Remove the cause, then continue; the work goes on from its record.', rnResume: 'Continue', rnLinks: 'with the references', rnNoLinks: 'without the references', rnUnreadable: '{n} further records cannot be read here; see the classic list:', setTitle: 'Settings in force', setFilter: 'Name, value or word…', setOnly: 'only what differs from the settings as supplied ({n})', setCount: '{n} settings', setName: 'Setting', setHere: 'On this site', setSupplied: 'As supplied', setAbout: 'What config.php.sample says about it', setNotSupplied: 'not in the sample', setNoneDiffer: 'Every setting is as supplied.', setHelp: 'Settings are changed in config.php on the server. Passwords, keys and addresses of servers are not shown here.', siteTitle: 'Languages, title, sizes', siteLanguages: 'Languages', siteCode: 'Code', siteName: 'Name visitors choose', siteFirst: 'first', sitePhrases: 'Phrases the site shows in each language', siteLangHelp: 'The first language is the one a visitor gets when a text is missing in another. A code is two letters (fr, it, en). Texts belong to the place, not to the code: changing a code or the order does not move any text.', siteSuffix: 'After every page title', siteSuffixHelp: 'These words follow the title of every page in the browser tab and in search engines, for instance « — Example Ltd». Begin with a space.', siteSizes: 'Sizes', siteSizesSum: 'large picture {l} px wide, small {s} px; enlarged up to {zw} × {zh}; thumbnails {th} px, {sq}', siteSizesHelp: 'In pixels. Pictures are made in these sizes when a page shows them; players take theirs.', siteFailed: 'The setting did not change as asked. See the classic dialog.', change: 'Change…', siteLogin: 'Sign-in page', siteLoginHelp: 'What a visitor reads where a page asks for the sign-in. The two texts are written like a page; a language without words of its own shows those of the first.', lg_logintitle: 'Heading', lg_loginintro: 'Text above the form', lg_username: 'Word for the user name', lg_password: 'Word for the password', lg_loginbutton: 'Button', lg_loginoutro: 'Text below the form', lg_logout: 'Word for signing out', lg_wait: 'After too many wrong attempts', ph_recherche: 'Name of the search field', ph_term: 'When nothing was typed', ph_andhit: 'One hit with all words', ph_andhits: 'Several hits with all words', ph_orhit: 'One hit with part of the words', ph_orhits: 'Several hits with part of the words', ph_nohit: 'No hit, before the proposal', ph_notpub: 'A page that is not published', ph_czoom: 'Hint to enlarge a picture', ph_picsfound: 'After the number of pictures', ph_morepics: 'An album has more pictures', szLarge: 'Large picture, width', szSmallL: 'Small picture left, width', szSmallC: 'Small picture centred, width', szSmallR: 'Small picture right, width', szZoomW: 'Enlarged picture, greatest width', szZoomH: 'Enlarged picture, greatest height', szThumb: 'Thumbnails of an album, height', szCrop: 'Thumbnails, cut off at each edge', szAlbumW: 'Album that scrolls sideways, width', szAlbumH: 'Album that scrolls sideways, height', szVideoW: 'Video player, width', szVideoH: 'Video player, height', szYouW: 'YouTube player, width', szYouH: 'YouTube player, height', szAudioW: 'Audio player, width', szAudioH: 'Audio player, height', szShape: 'Thumbnails', szSquare: 'square', szRatio: 'in their proportions', actTitle: 'Activity', actFilter: 'Words: an object, an action, an address…', actEveryone: 'everyone', actAlways: 'all time', actDay: 'last 24 hours', actWeek: 'last 7 days', actMonth: 'last 30 days', actWhen: 'When', actWho: 'Who', actWhat: 'What', actFrom: 'From', actCount: '{n} entries', actOlder: 'Older entries', actNone: 'No entry matches.', actOpen: 'Open {n}', actHelp: 'Every change is noted with the account that made it: pages saved, created, deleted and renamed, records, members, users, backups, sign-ins.', memTitle: 'Intranet members', memSum: '{n} members · {p} intranet pages', memNoPages: 'No page name begins with ! yet: there is no intranet to read.', memOrder: 'Members order their sign-in on: {l}', memNoOrder: 'No page offers the form to order the sign-in ([in:] or the "intranetlogin" placeholder): members only get it when you send it.', memOrderOff: 'Ordering the sign-in is switched off in config.php ($orderingintranetpasswordsisforbidden).',
      memPaste: 'Paste addresses, or any text that contains them', memFound: '{n} new', memKnown: '{n} already members', memAdd: 'Add {n}', memRemoveThese: 'Remove {n}', memNone: 'No address found in this text.', memFilter: 'Filter…', memCopy: 'Copy the list', memCopied: 'List copied ({n} addresses).', memMore: '… and {n} more: use the filter.',
      memRemoveAsk: 'Remove {n} from the intranet?', memRemoveManyAsk: 'Remove {n} members from the intranet?', memRemoveWarn: 'The sign-in stops working for the intranet pages and their files as soon as the access rules are renewed, which follows at once.', memRemove: 'Remove', memSaved: 'Members: {a} added, {r} removed. Now {n}.', memFailed: 'The list did not change as asked. See the classic members page.',
      memSend: 'Send the sign-in', memSent: 'Sign-in sent to {n}.', memBackend: 'backend user: signs in with the backend password', memEmpty: 'No members yet.',
      memAuto: 'The list follows the form "{f}": {n} records enrol their senders. A member is added or removed there, as a record (status 5 removes).', memAutoOpen: 'Open the records', memHistory: 'Changes', memRestore: 'Take this list', memRestoreAsk: 'Take the list of {d} again?', memRestoreWarn: 'The list then has {n} members, as it had after that change; today’s list goes into the journal.', memBy: '{d} · {by} · {n} members', memSso: 'Members sign in through the identity provider; no passwords are sent.',
      postTitle: 'E-mail', postMail: 'by the mail program of the web server', postSmtp: 'through the SMTP server {h}, port {p}{e}', postFrom: 'Sender: {a}', postUnset: 'The sender in config.php ($mymail) is still the one supplied: most mail servers refuse it.', postHostUnset: 'config.php says SMTP, but the server name is still the one supplied.', postTest: 'Send me a test message', postSending: 'Handing the message over…', postOk: 'Handed over in {ms} ms, addressed to {to}. Look for it in the inbox, and in the spam folder.', postFail: 'Not sent: {why}', impBtn: 'Import from a table…', impTitle: 'Records from a spreadsheet or a CSV file', impTarget: 'Form', impTargetHelp: 'An existing form, or a new name: a–z, 0–9, 4 to 20 characters.', impTable: 'Table', impPaste: 'Copy the cells in the spreadsheet and paste them here, or choose a CSV file below.', impHead: 'The first row holds the names of the columns', impFacts: '{n} rows with {m} columns for {form}.', impUneven: '{n} rows have fewer or more cells than the widest; missing cells stay empty.', impDo: 'Import {n} records', impDone: '{n} records imported into {form}', impSoFar: '{n} rows before it are stored.', massBtn: 'Set the status of the {n} shown…', massAsk: 'One status for the {n} records of {form} shown', massHelp: 'The status chosen beside the search field and the search say which records these are.', massDo: 'Set {n} records', massDone: '{n} records changed', eraseBtn: 'Erase for good…', eraseTitle: 'Remove the deleted records shown here from the database', eraseAsk: 'Erase {n} deleted records of {form} for good?', eraseWarn: 'The records, every earlier version of them and the files uploaded with them are removed from the database and the disk. This cannot be taken back, and a backup made earlier still holds them.', eraseDo: 'Erase {n} records', erased: '{n} records erased, with {v} earlier versions and {f} files', mailBtn: 'Message', mailTitle: 'Write to the people who sent these records', mailTo: 'One message for each of {n} records of {form}', mailAddresses: '{n} different addresses in {f}', mailRepeated: 'Used more than once: {n}. Such an address gets the message once per record.', mailNoAddress: 'Records without an address: {n}.', mailPaced: 'This site sends {n} per call of its mail queue.', mailJobs: 'Message', mailNew: 'New message', mailDraft: 'draft', mailTested: 'tested', mailSentOn: 'sent {d}', mailFrom: 'From', mailToField: 'To', mailCopies: 'Copies (Cc, Bcc) with every message', mailSubject: 'Subject', mailMessage: 'Text', mailVars: 'Insert an answer:', mailSyntax: '[field] puts in the answer. [field|value|text] puts in the text if the answer is that value. A line break stays a line break.', mailTest: 'Test', mailSend: 'Send…', mailSendN: 'Send {n} messages', mailSendHelp: 'Save and test first. A change needs a new test.', mailSendAsk: 'Send {n} messages to the senders of {form}?', mailSendWarn: 'This cannot be taken back.', mailSkipped: '{n} records with an error get nothing.', mailDeleteAsk: 'Delete this message?', mailTestOk: 'Tested, nothing sent: {n} of {m} messages are ready.', mailWasSent: '{n} messages sent.', mailQueued: 'Handed to the mail queue of the site: {n} messages go out step by step.', mailRecordNo: 'Message {n}', mailRecipients: '{n} recipients', mailSentNote: 'Sent {d} by {who} to {n} recipients. A sent message cannot be changed.', mailCopy: 'Use as a new message', mailPrev: 'Previous record', mailNext: 'Next record', mailPos: '{n} of {m} · record {id}', mailBody: 'The message as it goes out', mailBad_from: 'The sender is not a valid address.', mailBad_to: 'The recipient is not a valid address.', mailBad_subject: 'The subject is too short.', mailBad_message: 'The text is too short.', renameOf: 'Rename {n}', copyOf: 'Copy {n}', newName: 'New name', renameLinks: 'Also change the name wherever the object is used', renameDo: 'Rename', copyDo: 'Copy', renameHelp: 'Files, versions and references go with the object.', copyHelp: 'The copy gets the texts, settings and files of the object.', nameOther: 'Choose another name: a–z, 0–9, 4 to 20 characters, ! only in front.', nameTaken: 'The name {n} is in use.', working: 'Working…', noAnswer: 'The server gave no usable answer. Nothing was changed, or the change can be resumed: see More › Rename again.', renamed: '{a} is now {b}', copied: '{a} copied to {b}', copy: 'Copy…', whereused: 'Where is it used…', archive: 'Move to archive',
      makeHome: 'Make this the homepage', makeHomeConfirm: '«{name}» becomes the page at the address of the site; the page that is the homepage now stays a normal page.', saveFirst: 'Save your changes first.', unarchive: 'Take out of archive', del: 'Delete…', content: 'Content', meta: 'Metadata', access: 'Access', codeMode: 'Code', visualMode: 'Visual',
      insertObject: 'Insert object…', picUploading: 'Creating the image object {name}…', picDone: 'Picture stored as {name} and put into the text', notation: 'Notation of the texts', notClassic: 'classic', notNgText: 'Texts are written in the NG notation: Markdown, [[name]] for objects, named blocks. They are stored compiled, so pages and the classic backend read them as before.',
      notClassicText: 'Texts are edited in the classic notation.', notUseClassic: 'Edit in the classic notation', notUseNg: 'Edit in the NG notation', notHelp: 'The notation', notRest: '{n} texts keep a part in a :::classic block: {list}', check: 'Site check', ckAgain: 'Check again', ckRunning: 'Reading every object…', ckScope: '{n} objects · {l} · {ms} ms', ckAll: 'All', ckClean: 'Nothing to report: no lost references, no missing files, every page can be reached.',
      ckError: 'error', ckWarning: 'warning', ckInfo: 'note', ckWhere: 'Object', ckWhat: 'Finding', ckLang: 'Lang.',
      ck_nohome: 'No homepage', ck_gone: 'Lost references', ck_missing: 'References to nothing', ck_navgone: 'Navigation without page', ck_nofile: 'No file', ck_formgone: 'Forms that send to nowhere', ck_formold: 'Forms that send to an old name', ck_formtaken: 'Forms that send to a replaced page', ck_offline: 'Links to offline pages', ck_navoffline: 'Navigation to offline pages', ck_noalt: 'No alternative text', ck_fallback: 'Language missing', ck_notitle: 'No title', ck_orphan: 'Not reachable', ck_unused: 'Not used', ck_classicpart: 'Classic notation',
      ckt_nohome: 'No object is marked as the homepage.', ckt_missing: '{ref} refers to «{target}», which does not exist. Visitors see the name in brackets.', ckt_gone: '{ref} refers to «{target}», which has been deleted. Visitors see the brackets as text.', ckt_navgone: '{ref} leads to «{target}», which does not exist.', ckt_nofile: 'No file has been uploaded for this object.',
      ckt_formgone: '{ref}: a form here sends its answers to «{target}», which does not exist. They are refused.', ckt_formold: '{ref}: a form here sends its answers to an old name of «{target}». They arrive while the old address lasts; write the new name.', ckt_formtaken: '{ref}: a form here sends its answers to a name that another page has now. The page that had it is «{target}» today. Check which form the answers belong to.', ckt_offline: '{ref} links to «{target}», which is offline.', ckt_navoffline: '{ref} leads to «{target}», which is offline.', ckt_noalt: 'Used on «{target}» without a title: screen readers and search engines get no alternative text.',
      ckt_fallback: 'No text in {lang}; visitors there read the {target} text.', ckt_notitle: 'In the navigation, but without a title for the browser tab and search results.', ckt_orphan: 'Public, but neither in the navigation nor mentioned by any other object.', ckt_unused: 'Not mentioned by any page or code object.', ckt_classicpart: 'A part of this text could not be written in the NG notation and stands in a :::classic block.', palette: 'Syntax', status: 'Publicity status', st0: 'public, indexing ok', stm1: 'public, no indexing', st1: 'offline', st2: 'htaccess forcer only',
      logins: 'Logins (one per line: ?user:password;)', loginsHelp: 'Empty = public. Intranet objects (!name) get their member logins automatically.',
      home: 'Homepage', protected: 'Protected', offline: 'offline', noindex: 'no index', isArchived: 'archived',
      emptyPick: 'Choose an object on the left, or press Ctrl+K.', confirmLeave: 'Discard unsaved changes?',
      conflictTitle: 'A newer version exists', conflictText: '{op} saved this object at {time} while you were editing. Your text is stored under “Versions” (marked (!)), but it is not live.',
      overwrite: 'Overwrite with my version', loadTheirs: 'Load the newer version', keepEditing: 'Keep editing',
      delConfirm: 'Delete “{name}”? It can be restored by creating an object with the same name.', created: 'Created', name: 'Name', type: 'Type', create: 'Create',
      nameHelp: 'a–z, 0–9 and !, 4 to 20 characters. A leading ! makes an intranet object.', cancel: 'Cancel', close: 'Close',
      restore: 'Put this version into the editor', current: 'Editor', noVersions: 'No text versions yet.', identical: 'Identical to the editor content in this language.',
      visualWarnTitle: 'Visual editing will normalise this source', visualWarn: 'This source contains constructs whose spacing or closing marks the visual editor writes slightly differently. Protected code blocks stay untouched. Continue?',
      visualNoPage: 'Visual editing is available for page content.', chipEdit: 'Source of this block:',
      formsNone: 'No form has stored records yet.', records: 'records', notes: 'Staff notes', recStatus: 'Status', recOpen: 'Show all of it', sent: 'Sent', user: 'User', csv: 'CSV', csvTitle: 'The records shown, as a table for a spreadsheet (UTF-8, semicolons)', recFile: 'file', recSearch: 'Search the records…', recWith: 'One form', recWithTitle: 'Add the answers the same person gave in another form (a survey over several pages)', recMatched: '{n} with answers in {form} (matched by {by})', recSummary: 'Summary', recTime: 'When the records came in', recUnit_day: 'per day', recUnit_week: 'per week', recUnit_month: 'per month', recUnit_year: 'per year', recCount1: '1 record', recCountN: '{n} records', recSpan: '{count} · {a} to {b} · {unit}', recSpanOne: '{count} · {a}', recPeak: 'most: {n}', recBucket_day: '{d}: {n}', recBucket_week: 'week from {d}: {n}', recBucket_month: '{d}: {n}', recBucket_year: '{d}: {n}', recSvg: 'SVG', recSvgTitle: 'Save this chart as a picture (SVG) for a report or a slide', recNone: 'No record matches.', recAnswered: '{n} of {m} answered', recOnScale: '{n} on the scale', recOutside: 'not part of the scale: counted among the answers, left out of the figures', recDifferent: '{n} different answers', recFigures: '{min} to {max} · mean {mean} · median {median} · deviation {dev}', exportCsv: 'Classic view…',
      s1: 'new', s2: 'pending', s3: 'problem', s4: 'done', s5: 'deleted by user', s6: 'earlier version', s7: 'imported', allStatus: 'all statuses', loadMore: 'Load more',
      updatePending: 'An update package is waiting (r/runonce.php).', runUpdate: 'Run update now', updateRunning: 'Updating… do not close this page.',
      report: 'Last update', checks: 'Checks', tables: 'Database tables', shortUrls: 'Short addresses (/de/page)', smallScreens: 'Small screens', layResponsive: 'responsive by stylesheet below {bp}px (object cssresponsive)', layClassic: 'classic mobile script (jsmobilespecific)', layTemplate: 'the template brings its own responsive design', layNone: 'classic mobile script; supply r/runonce.php and sign in to prepare the responsive layout', useResponsive: 'Use the responsive layout', useClassic: 'Use the classic mobile script', editRules: 'Edit the rules', enable: 'Enable', disable: 'Disable',
      noReport: 'No update has been recorded yet.', label: 'Label', variant: 'Variant', insert: 'Insert', files: 'Files', noFiles: 'No file uploaded yet.',
      lang: 'Deutsch', theme: 'Light/dark', line: 'Ln', col: 'Col', chars: 'characters', loadErr: 'The request failed', fallback: 'empty — visitors see {lang}',
      wUnits: 'Width (px)', hUnits: 'Height (px)', help: 'Handbook', trx: 'Transactions', by: 'by'
    },
    de: {
      objects: 'Inhalte', pvDesktop: 'Desktop', pvMobile: 'Mobil', pvTablet: 'Tablet', pvFit: '1:1', pvAll: 'Alle Breiten', fitOk: 'passt auf {w}px', fitBad: 'ragt bei {w}px hinaus: {what}', fitPage: 'die Seite', fitCheck: 'Alle Seiten in Handybreite prüfen', fitCheckTablet: '… in Tablet-Breite', fitRunning: 'Prüfe {n} von {m}…', fitDone: '{m} Seiten bei {w}px geprüft, {bad} mit Inhalt breiter als der Bildschirm', fitAllOk: '{m} Seiten bei {w}px geprüft: alle passen', fitHelp: 'Lädt jede Seite in einem 360 (Tablet: 820) Pixel breiten Fenster und listet auf, was breiter ist als der Bildschirm.', retranslate: 'Neu übersetzen', retranslateAsk: 'Die Regeln in cssresponsive durch eine neue Übersetzung von jsmobilespecific ersetzen? Die bisherigen Regeln bleiben unter Versionen erhalten.', scriptStock: 'Mobile-Skript jsmobilespecific: das Standardskript (Schwelle {th}px).', scriptOwn: 'Mobile-Skript jsmobilespecific: {r} Stil-Einstellungen sind übersetzbar (Schwelle {th}px).', scriptDropped: '{n} Einstellungen des früheren Web-App-Menüs haben kein Gegenstück', scriptUnknown: '{n} Anweisungen sind keine Stile und nicht übersetzbar', fitStop: 'Stopp',
      c_r: 'r/ ist beschreibbar (Exporte, Uploads)', c_fv: 'fileversions/ ist beschreibbar (Versionen, Sicherungen, Indexstatus)', c_files_wait: 'Frage den Webserver nach einer Datei hinter den Zugriffsregeln in r/ …', c_files_ok: 'Bilder und Dokumente von Seiten mit Login sind geschlossen: Der Webserver wendet die Zugriffsregeln in r/ an ({n} geschützte Ordner)', c_files_open: 'Der Webserver wendet die Zugriffsregeln in r/ nicht an: Die Bilder und Dokumente von {n} geschützten Ordnern kann jeder abrufen, der ihre Adresse kennt. Siehe «What NG hardens» im Handbuch.', c_files_open0: 'Der Webserver wendet die Zugriffsregeln in r/ nicht an. Zurzeit ist nichts geschützt; die Dateien einer Seite mit Login stünden jedem offen, der ihre Adresse kennt.', c_private_wait: 'Frage den Webserver nach einer Datei in fileversions/ …', c_private_ok: 'fileversions/ ist aus dem Web nicht lesbar', c_private_open: 'fileversions/ ist aus dem Web lesbar: Uploads von Besuchern, Sicherungen und Versionen stehen jedem offen, der eine Adresse kennt. Der Webserver muss diesen Ordner sperren; siehe «What NG hardens» im Handbuch.', c_runonce: 'r/runonce.php ist verarbeitet', c_php: 'PHP {v} (8.2 oder neuer)', c_front: 'Besucherseiten kommen von u5CMS NG (kein fileversions/u5ng-off.txt)', c_ext: 'mbstring und gd vorhanden', c_intl: 'intl vorhanden (akzentunabhängige Suche)', c_short: 'Kurzadressen aktiv',
      pages: 'Seiten', images: 'Bilder', free: 'Freie Bilder', albums: 'Alben', docs: 'Dokumente', media: 'Audio/Video', youtube: 'YouTube',
      links: 'Links', code: 'Code', special: 'Spezial', all: 'Alle', filter: 'Nach Name oder Titel filtern…', archived: 'Archiv', newObj: 'Neu',
      forms: 'Formulardaten', system: 'System', classic: 'Klassisches Backend', logout: 'Abmelden', site: 'Website', quick: 'Öffnen… (Ctrl+K)',
      save: 'Speichern', saved: 'Gespeichert', saving: 'Speichert…', unsaved: 'Ungespeicherte Änderungen', view: 'Seite ansehen', preview: 'Vorschau', versions: 'Versionen',
      more: 'Mehr', upload: 'Datei hochladen / ersetzen…', uploadPick: 'Datei wählen', uploadPickMany: 'Bilder wählen', uploadDrop: 'oder hierher ziehen', uploadLang: 'Sprachversion der Datei', uploadMain: 'Hauptversion', uploading: 'Lädt hoch…', uploaded: 'Hochgeladen', uploadFailed: 'Die Datei wurde nicht angenommen.', uploadNoForm: 'Das Upload-Formular des klassischen Backends hat nicht geantwortet. Bist du noch angemeldet?', uploadClassic: 'Klassischer Upload-Dialog (Originaldateinamen behalten, Alben sortieren)', deleteFile: 'Datei löschen', deleteFileAsk: '{f} löschen? Seiten, die diese Datei zeigen, finden sie dann nicht mehr.', fileDeleted: 'Datei gelöscht', usedIn: '{n} wird verwendet in', usedNowhere: 'Keine Seite, Navigation oder anderes Objekt verweist darauf.', rename: 'Umbenennen…', bakTitle: 'Sicherung', bakHelp: 'Eine Sicherung besteht aus drei Dateien: der Struktur der Datenbank, ihren Daten und den Dateien der Site (Bilder, Dokumente, Uploads von Besuchern, die Einstellungen).', bakMake: 'Jetzt sichern', bakDb: 'Schreibe die Datenbank…', bakFiles: 'Packe die Dateien…', bakDone: 'Die Sicherung ist bereit. Die drei Dateien herunterladen und an einem anderen Ort aufbewahren.', bakFailed: 'Die Sicherung wurde nicht fertig.', bak_structure: 'Datenbank, Struktur', bak_data: 'Datenbank, Daten', bak_files: 'Dateien der Site', bakClear: 'Sicherung vom Server entfernen', bakClearAsk: 'Die Sicherungsdateien vom Server entfernen?', bakClearWarn: 'Erst wenn die Dateien heruntergeladen sind. Die Site selbst wird nicht berührt.', bakClearHelp: 'Eine Sicherung, die auf dem Server bleibt, ist eine Kopie von allem an einem Ort.', bakCleared: '{n} Dateien vom Server entfernt', bakNoWrite: 'Der Server kann nicht in fileversions/ schreiben.', accTitle: 'Backend-Benutzer', accName: 'Anmeldename', accRights: 'Rechte', accLast: 'Zuletzt benutzt', accAdmin: 'höhere Adminrechte', accEditor: 'Redaktor', accYou: 'Sie', accGrant: 'Höhere Rechte geben', accWithdraw: 'Höhere Rechte entziehen', accGranted: '{n} hat höhere Adminrechte', accWithdrawn: '{n} ist Redaktor', accDeleteAsk: 'Das Konto {n} löschen?', accDeleteWarn: 'Die Person kann sich nicht mehr anmelden. Seiten, Versionen und das Protokoll behalten den Namen.', accDeleted: '{n} gelöscht', accInvite: 'Einladen', accInvited: 'Konto für {n} erstellt', accInvitedPw: 'Der Anmeldename und dieses erste Passwort gingen per E-Mail an die Adresse. Falls die E-Mail verloren geht:', accInvitedSso: 'Die Person meldet sich über das Single Sign-on der Site an.', accFailed: 'Das hat nicht geklappt; es wurde nichts geändert. Falls keine E-Mail verschickt werden konnte: siehe Mail-Einstellungen der Site.', accInviteHelp: 'Die Adresse wird der Anmeldename; ein Passwort geht per E-Mail an sie.', accInviteSso: 'Die Adresse wird der Anmeldename; die Person meldet sich über das Single Sign-on der Site an.', accHelp: 'Was höhere Adminrechte braucht, steht in config.php (…RqHIADRI): Formulardaten, Code-Objekte, das Archiv, Sicherungen und mehr.',
      oldTitle: 'Alte Adressen, die hierher führen', oldHelp: 'Lesezeichen und Links mit diesen Namen kommen in einem Schritt hier an. Eine Seite, die später unter einem davon entsteht, übernimmt die Adresse, sobald sie öffentlich ist.', oldSince: 'umbenannt {d}', oldRemove: 'Beenden', oldRemoveAsk: '«{n}» nicht mehr hierher führen? Wer danach fragt, erhält dann die Startseite.', oldRemoved: '«{n}» führt nicht mehr hierher.', fwdNote: 'Solange diese Seite nicht öffentlich ist, werden Besucher, die «{n}» aufrufen, zu «{t}» geführt, der Seite, die vorher so hiess. Wird sie öffentlich, übernimmt sie die Adresse.', fwdCreated: '«{n}» ist offline angelegt: Bis sie öffentlich ist, führt ihre Adresse weiter zu «{t}».', fwdTook: '«{n}» ist öffentlich und hat jetzt ihre Adresse; sie führt nicht mehr zu «{t}».',
      rehTitle: 'Probe: was das Umbenennen bewirkt. Noch ist nichts geändert.', rehStale: 'Die Site hat sich geändert, seit Sie hingesehen haben. Nichts wurde umbenannt. Lesen Sie die Probe erneut, dann umbenennen oder abbrechen.', rehNowNames: 'Neu: «{n}» nennt es jetzt und wird angepasst.', rehNoLonger: 'Weg: «{n}» nennt es nicht mehr.', rehCount: '{what}: vorher {a}, jetzt {b}.', rehWhatRecords: 'Datensätze des Formulars', rehWhatFiles: 'Dateien', rehOther: 'Auch andere Zeilen unten haben sich geändert.', rehOtherOnly: 'Die Probe unten ist nicht mehr die, die Sie gelesen haben: Eine Zeile oder eine Warnung hat sich geändert.', rehLook: 'Lesen Sie zuerst die rote Warnung, dann erneut «Umbenennen».', rehRefused: 'Das Umbenennen würde abgelehnt: {m}', rehCode: 'Ein Code-Objekt wird von seiner eigenen Routine umbenannt; sie lässt sich hier nicht proben.', rehPages1: '1 Seite nennt es und wird angepasst: {l}', rehPagesN: '{n} Seiten nennen es und werden angepasst: {l}', rehPages0: 'Keine andere Seite nennt es.', rehNamed1: '1 Seite nennt es und bleibt, wie sie ist: {l}. Was sie nennt, wird über die alte Adresse gefunden: Ein Link führt weiter, ein Bild oder eine eingebundene Seite wird weiterhin gezeigt.', rehNamedN: '{n} Seiten nennen es und bleiben, wie sie sind: {l}. Was sie nennen, wird über die alte Adresse gefunden: Ein Link führt weiter, ein Bild oder eine eingebundene Seite wird weiterhin gezeigt.', rehMore: ' und {n} weitere', rehRecords1: '1 Datensatz des Formulars zieht mit.', rehRecordsN: '{n} Datensätze des Formulars ziehen mit.', rehForm: 'Ein Formular, das ein Besucher jetzt offen hat, speichert seine Antwort weiterhin hier.', rehFiles1: '1 Datei wird mit umbenannt.', rehFilesN: '{n} Dateien werden mit umbenannt.', rehAddress: 'Lesezeichen auf «{a}» führen in einem Schritt zu «{b}».', rehOld: 'Seine alten Adressen ({l}) führen direkt zu «{b}».', rehBack: '«{b}» war schon ein Name dieser Seite. Es wird wieder die Seite und ist keine alte Adresse mehr.', rehLeads: '«{b}» ist eine alte Adresse, die Besucher heute zu «{t}» führt. Nach dem Umbenennen ist es diese Seite.', rehAdopted1: '1 Seite nennt «{b}» bereits: {l}. Ihr Link führt dann zu dieser Seite, und ein Zurückbenennen passt ihn mit den anderen an.', rehAdoptedN: '{n} Seiten nennen «{b}» bereits: {l}. Ihre Links führen dann zu dieser Seite, und ein Zurückbenennen passt sie mit den anderen an.', rehThen: '«{p}»:', rehThenGone: 'steht nicht mehr in diesem Wortlaut dort, seither umformuliert oder entfernt', rehThenFewer: '{r}-mal notiert, {m} stehen noch im selben Wortlaut dort', rehThenN: ' Verweise darauf dort jetzt: {n}.', rehThenHead: 'Bevor diese Seite «{a}» hiess ({d}), verwiesen andere Seiten bereits auf diesen Namen. Das Umbenennen passt diese Verweise mit allen anderen an:', rehThenThere: 'steht noch im selben Wortlaut dort', rehThenTwin: 'bei jenem Umbenennen lauteten {k} genau gleich, jetzt {m}; im Text unterscheidet nichts, weder damals noch jetzt, welcher der ältere ist', rehThenIn: '«{p}», Text {g}:', rehThenLater: 'seither lautet ein weiterer genau gleich, jetzt {m}; im Text unterscheidet nichts, welcher der ältere ist', rehOpened: 'Diese Seite ist für Mitglieder. Unter einem Namen ohne «!» ist sie für alle offen, und ihre Logins werden entfernt.', rehTemplates: 'Die Rücksetz-Vorlagen von {l} werden ebenfalls angepasst.', rehTyped: 'Von Hand getippte Adressen, die es nennen, werden ebenfalls angepasst.', rehTypedNot: 'Von Hand getippte Adressen behalten den alten Namen (Einstellung dieser Site).',
      renameStopped: 'Das Umbenennen hat begonnen und ist stehen geblieben. Es geht nichts verloren: Das Protokoll bleibt erhalten, fortgesetzt wird in', rnTitle: 'Unfertige Umbenennungen', rnHelp: 'Ein Umbenennen, das begonnen hat und stehen blieb: Eine Datei liess sich nicht verschieben oder schreiben, oder die Anfrage wurde abgebrochen. Ursache beheben, dann fortsetzen; die Arbeit geht ab ihrem Protokoll weiter.', rnResume: 'Fortsetzen', rnLinks: 'mit den Verweisen', rnNoLinks: 'ohne die Verweise', rnUnreadable: '{n} weitere Protokolle sind hier nicht lesbar; siehe klassische Liste:', setTitle: 'Geltende Einstellungen', setFilter: 'Name, Wert oder Wort…', setOnly: 'nur was von den mitgelieferten Einstellungen abweicht ({n})', setCount: '{n} Einstellungen', setName: 'Einstellung', setHere: 'Auf dieser Site', setSupplied: 'Mitgeliefert', setAbout: 'Was config.php.sample dazu sagt', setNotSupplied: 'nicht im Muster', setNoneDiffer: 'Jede Einstellung ist wie mitgeliefert.', setHelp: 'Einstellungen werden in config.php auf dem Server geändert. Passwörter, Schlüssel und Serveradressen werden hier nicht gezeigt.', siteTitle: 'Sprachen, Titel, Grössen', siteLanguages: 'Sprachen', siteCode: 'Code', siteName: 'Name für Besucher', siteFirst: 'erste', sitePhrases: 'Wendungen, die die Site in jeder Sprache zeigt', siteLangHelp: 'Die erste Sprache erhält ein Besucher, wenn ein Text in einer anderen fehlt. Ein Code hat zwei Buchstaben (fr, it, en). Texte gehören zum Platz, nicht zum Code: Ein Code oder die Reihenfolge zu ändern, verschiebt keinen Text.', siteSuffix: 'Nach jedem Seitentitel', siteSuffixHelp: 'Diese Wörter folgen dem Titel jeder Seite im Browser-Tab und in Suchmaschinen, zum Beispiel « — Beispiel AG». Mit einem Leerzeichen beginnen.', siteSizes: 'Grössen', siteSizesSum: 'grosses Bild {l} px breit, kleines {s} px; vergrössert bis {zw} × {zh}; Vorschaubilder {th} px, {sq}', siteSizesHelp: 'In Pixeln. Bilder werden in diesen Grössen erzeugt, wenn eine Seite sie zeigt; Player übernehmen ihre.', siteFailed: 'Die Einstellung hat sich nicht wie verlangt geändert. Siehe klassischer Dialog.', change: 'Ändern…', siteLogin: 'Anmeldeseite', siteLoginHelp: 'Was ein Besucher liest, wo eine Seite die Anmeldung verlangt. Die zwei Texte werden wie eine Seite geschrieben; eine Sprache ohne eigene Wörter zeigt die der ersten.', lg_logintitle: 'Überschrift', lg_loginintro: 'Text über dem Formular', lg_username: 'Wort für den Benutzernamen', lg_password: 'Wort für das Passwort', lg_loginbutton: 'Knopf', lg_loginoutro: 'Text unter dem Formular', lg_logout: 'Wort fürs Abmelden', lg_wait: 'Nach zu vielen Fehlversuchen', ph_recherche: 'Name des Suchfelds', ph_term: 'Wenn nichts eingegeben wurde', ph_andhit: 'Ein Treffer mit allen Wörtern', ph_andhits: 'Mehrere Treffer mit allen Wörtern', ph_orhit: 'Ein Treffer mit einem Teil der Wörter', ph_orhits: 'Mehrere Treffer mit einem Teil der Wörter', ph_nohit: 'Kein Treffer, vor dem Vorschlag', ph_notpub: 'Eine Seite, die nicht veröffentlicht ist', ph_czoom: 'Hinweis zum Vergrössern eines Bildes', ph_picsfound: 'Nach der Anzahl Bilder', ph_morepics: 'Ein Album hat weitere Bilder', szLarge: 'Grosses Bild, Breite', szSmallL: 'Kleines Bild links, Breite', szSmallC: 'Kleines Bild zentriert, Breite', szSmallR: 'Kleines Bild rechts, Breite', szZoomW: 'Vergrössertes Bild, grösste Breite', szZoomH: 'Vergrössertes Bild, grösste Höhe', szThumb: 'Vorschaubilder eines Albums, Höhe', szCrop: 'Vorschaubilder, Beschnitt je Kante', szAlbumW: 'Seitwärts scrollendes Album, Breite', szAlbumH: 'Seitwärts scrollendes Album, Höhe', szVideoW: 'Videoplayer, Breite', szVideoH: 'Videoplayer, Höhe', szYouW: 'YouTube-Player, Breite', szYouH: 'YouTube-Player, Höhe', szAudioW: 'Audioplayer, Breite', szAudioH: 'Audioplayer, Höhe', szShape: 'Vorschaubilder', szSquare: 'quadratisch', szRatio: 'in ihren Proportionen', actTitle: 'Aktivität', actFilter: 'Wörter: ein Objekt, eine Aktion, eine Adresse…', actEveryone: 'alle', actAlways: 'gesamte Zeit', actDay: 'letzte 24 Stunden', actWeek: 'letzte 7 Tage', actMonth: 'letzte 30 Tage', actWhen: 'Wann', actWho: 'Wer', actWhat: 'Was', actFrom: 'Von', actCount: '{n} Einträge', actOlder: 'Ältere Einträge', actNone: 'Kein Eintrag passt.', actOpen: '{n} öffnen', actHelp: 'Jede Änderung wird mit dem Konto notiert, das sie gemacht hat: Seiten gespeichert, angelegt, gelöscht und umbenannt, Datensätze, Mitglieder, Benutzer, Sicherungen, Anmeldungen.', memTitle: 'Intranet-Mitglieder', memSum: '{n} Mitglieder · {p} Intranet-Seiten', memNoPages: 'Noch kein Seitenname beginnt mit !: Es gibt kein Intranet zu lesen.', memOrder: 'Mitglieder bestellen ihre Anmeldung auf: {l}', memNoOrder: 'Keine Seite bietet das Formular zum Bestellen der Anmeldung an ([in:] bzw. der Platzhalter «intranetlogin»): Mitglieder erhalten sie nur, wenn Sie sie senden.', memOrderOff: 'Das Bestellen der Anmeldung ist in config.php ausgeschaltet ($orderingintranetpasswordsisforbidden).',
      memPaste: 'Adressen einfügen – oder beliebigen Text, der sie enthält', memFound: '{n} neu', memKnown: '{n} bereits Mitglied', memAdd: '{n} hinzufügen', memRemoveThese: '{n} entfernen', memNone: 'In diesem Text steht keine Adresse.', memFilter: 'Filtern…', memCopy: 'Liste kopieren', memCopied: 'Liste kopiert ({n} Adressen).', memMore: '… und {n} weitere: Filter verwenden.',
      memRemoveAsk: '{n} aus dem Intranet entfernen?', memRemoveManyAsk: '{n} Mitglieder aus dem Intranet entfernen?', memRemoveWarn: 'Die Anmeldung gilt für die Intranet-Seiten und ihre Dateien nicht mehr, sobald die Zugriffsregeln erneuert sind – das folgt sofort.', memRemove: 'Entfernen', memSaved: 'Mitglieder: {a} hinzugefügt, {r} entfernt. Jetzt {n}.', memFailed: 'Die Liste hat sich nicht wie verlangt geändert. Siehe klassische Mitgliederseite.',
      memSend: 'Anmeldung senden', memSent: 'Anmeldung an {n} gesendet.', memBackend: 'Backend-Benutzer: meldet sich mit dem Backend-Passwort an', memEmpty: 'Noch keine Mitglieder.',
      memAuto: 'Die Liste folgt dem Formular «{f}»: {n} Datensätze schreiben ihre Absender ein. Ein Mitglied wird dort hinzugefügt oder entfernt, als Datensatz (Status 5 entfernt).', memAutoOpen: 'Datensätze öffnen', memHistory: 'Änderungen', memRestore: 'Diese Liste nehmen', memRestoreAsk: 'Die Liste vom {d} wieder nehmen?', memRestoreWarn: 'Die Liste hat dann {n} Mitglieder, wie nach jener Änderung; die heutige Liste kommt ins Journal.', memBy: '{d} · {by} · {n} Mitglieder', memSso: 'Mitglieder melden sich über den Identitätsanbieter an; es werden keine Passwörter versandt.',
      postTitle: 'E-Mail', postMail: 'über das Mailprogramm des Webservers', postSmtp: 'über den SMTP-Server {h}, Port {p}{e}', postFrom: 'Absender: {a}', postUnset: 'Der Absender in config.php ($mymail) ist noch der mitgelieferte: Die meisten Mailserver lehnen ihn ab.', postHostUnset: 'config.php sagt SMTP, aber der Servername ist noch der mitgelieferte.', postTest: 'Testnachricht an mich senden', postSending: 'Nachricht wird übergeben…', postOk: 'In {ms} ms übergeben, adressiert an {to}. Im Posteingang nachsehen – und im Spam-Ordner.', postFail: 'Nicht gesendet: {why}', impBtn: 'Aus einer Tabelle importieren…', impTitle: 'Datensätze aus einer Tabellenkalkulation oder CSV-Datei', impTarget: 'Formular', impTargetHelp: 'Ein bestehendes Formular oder ein neuer Name: a–z, 0–9, 4 bis 20 Zeichen.', impTable: 'Tabelle', impPaste: 'Die Zellen in der Tabellenkalkulation kopieren und hier einfügen, oder unten eine CSV-Datei wählen.', impHead: 'Die erste Zeile enthält die Namen der Spalten', impFacts: '{n} Zeilen mit {m} Spalten für {form}.', impUneven: '{n} Zeilen haben weniger oder mehr Zellen als die breiteste; fehlende Zellen bleiben leer.', impDo: '{n} Datensätze importieren', impDone: '{n} Datensätze in {form} importiert', impSoFar: '{n} Zeilen davor sind gespeichert.', massBtn: 'Status der {n} gezeigten setzen…', massAsk: 'Ein Status für die {n} gezeigten Datensätze von {form}', massHelp: 'Der neben dem Suchfeld gewählte Status und die Suche bestimmen, welche Datensätze das sind.', massDo: '{n} Datensätze setzen', massDone: '{n} Datensätze geändert', eraseBtn: 'Endgültig löschen…', eraseTitle: 'Die hier gezeigten gelöschten Datensätze aus der Datenbank entfernen', eraseAsk: '{n} gelöschte Datensätze von {form} endgültig löschen?', eraseWarn: 'Die Datensätze, alle ihre früheren Versionen und die mit ihnen hochgeladenen Dateien werden aus der Datenbank und von der Platte entfernt. Das lässt sich nicht zurücknehmen; eine früher erstellte Sicherung enthält sie weiterhin.', eraseDo: '{n} Datensätze löschen', erased: '{n} Datensätze gelöscht, mit {v} früheren Versionen und {f} Dateien', mailBtn: 'Nachricht', mailTitle: 'Den Absendern dieser Datensätze schreiben', mailTo: 'Eine Nachricht für jeden der {n} Datensätze von {form}', mailAddresses: '{n} verschiedene Adressen in {f}', mailRepeated: 'Mehrfach verwendet: {n}. Eine solche Adresse erhält die Nachricht einmal pro Datensatz.', mailNoAddress: 'Datensätze ohne Adresse: {n}.', mailPaced: 'Diese Site versendet {n} pro Aufruf ihrer Mail-Warteschlange.', mailJobs: 'Nachricht', mailNew: 'Neue Nachricht', mailDraft: 'Entwurf', mailTested: 'getestet', mailSentOn: 'gesendet {d}', mailFrom: 'Von', mailToField: 'An', mailCopies: 'Kopien (Cc, Bcc) mit jeder Nachricht', mailSubject: 'Betreff', mailMessage: 'Text', mailVars: 'Antwort einsetzen:', mailSyntax: '[feld] setzt die Antwort ein. [feld|wert|text] setzt den Text ein, wenn die Antwort diesem Wert entspricht. Ein Zeilenumbruch bleibt ein Zeilenumbruch.', mailTest: 'Testen', mailSend: 'Senden…', mailSendN: '{n} Nachrichten senden', mailSendHelp: 'Zuerst speichern und testen. Eine Änderung braucht einen neuen Test.', mailSendAsk: '{n} Nachrichten an die Absender von {form} senden?', mailSendWarn: 'Das lässt sich nicht zurücknehmen.', mailSkipped: '{n} Datensätze mit Fehler erhalten nichts.', mailDeleteAsk: 'Diese Nachricht löschen?', mailTestOk: 'Getestet, nichts gesendet: {n} von {m} Nachrichten sind bereit.', mailWasSent: '{n} Nachrichten gesendet.', mailQueued: 'An die Mail-Warteschlange der Site übergeben: {n} Nachrichten gehen schrittweise hinaus.', mailRecordNo: 'Nachricht {n}', mailRecipients: '{n} Empfänger', mailSentNote: 'Gesendet {d} von {who} an {n} Empfänger. Eine gesendete Nachricht lässt sich nicht ändern.', mailCopy: 'Als neue Nachricht verwenden', mailPrev: 'Vorheriger Datensatz', mailNext: 'Nächster Datensatz', mailPos: '{n} von {m} · Datensatz {id}', mailBody: 'Die Nachricht, wie sie hinausgeht', mailBad_from: 'Der Absender ist keine gültige Adresse.', mailBad_to: 'Der Empfänger ist keine gültige Adresse.', mailBad_subject: 'Der Betreff ist zu kurz.', mailBad_message: 'Der Text ist zu kurz.', renameOf: '{n} umbenennen', copyOf: '{n} kopieren', newName: 'Neuer Name', renameLinks: 'Den Namen auch überall ändern, wo das Objekt verwendet wird', renameDo: 'Umbenennen', copyDo: 'Kopieren', renameHelp: 'Dateien, Versionen und Verweise gehen mit dem Objekt.', copyHelp: 'Die Kopie erhält Texte, Einstellungen und Dateien des Objekts.', nameOther: 'Anderen Namen wählen: a–z, 0–9, 4 bis 20 Zeichen, ! nur vorn.', nameTaken: 'Der Name {n} ist vergeben.', working: 'In Arbeit…', noAnswer: 'Der Server gab keine brauchbare Antwort. Es wurde nichts geändert, oder die Änderung lässt sich fortsetzen: nochmals Mehr › Umbenennen.', renamed: '{a} heisst jetzt {b}', copied: '{a} nach {b} kopiert', copy: 'Kopieren…', whereused: 'Wo wird es verwendet…', archive: 'Ins Archiv verschieben',
      makeHome: 'Zur Startseite machen', makeHomeConfirm: '«{name}» wird die Seite unter der Adresse der Site; die bisherige Startseite bleibt eine normale Seite.', saveFirst: 'Zuerst die Änderungen speichern.', unarchive: 'Aus dem Archiv holen', del: 'Löschen…', content: 'Inhalt', meta: 'Metadaten', access: 'Zugriff', codeMode: 'Code', visualMode: 'Visuell',
      insertObject: 'Objekt einfügen…', picUploading: 'Bildobjekt {name} wird angelegt…', picDone: 'Bild als {name} gespeichert und in den Text gesetzt', notation: 'Schreibweise der Texte', notClassic: 'klassisch', notNgText: 'Texte werden in der NG-Schreibweise geschrieben: Markdown, [[name]] für Objekte, benannte Blöcke. Gespeichert werden sie übersetzt, Seiten und das klassische Backend lesen sie wie bisher.',
      notClassicText: 'Texte werden in der klassischen Schreibweise bearbeitet.', notUseClassic: 'In klassischer Schreibweise bearbeiten', notUseNg: 'In NG-Schreibweise bearbeiten', notHelp: 'Die Schreibweise', notRest: '{n} Texte behalten einen Teil in einem :::classic-Block: {list}', check: 'Prüfung', ckAgain: 'Erneut prüfen', ckRunning: 'Alle Objekte werden gelesen…', ckScope: '{n} Objekte · {l} · {ms} ms', ckAll: 'Alle', ckClean: 'Nichts zu melden: keine verlorenen Verweise, keine fehlenden Dateien, jede Seite ist erreichbar.',
      ckError: 'Fehler', ckWarning: 'Warnung', ckInfo: 'Hinweis', ckWhere: 'Objekt', ckWhat: 'Befund', ckLang: 'Spr.',
      ck_nohome: 'Keine Startseite', ck_gone: 'Verlorene Verweise', ck_missing: 'Verweise ins Leere', ck_navgone: 'Navigation ohne Seite', ck_nofile: 'Keine Datei', ck_formgone: 'Formulare, die ins Leere senden', ck_formold: 'Formulare, die an einen alten Namen senden', ck_formtaken: 'Formulare, die an eine ersetzte Seite senden', ck_offline: 'Links auf Offline-Seiten', ck_navoffline: 'Navigation auf Offline-Seiten', ck_noalt: 'Kein Alternativtext', ck_fallback: 'Sprache fehlt', ck_notitle: 'Kein Titel', ck_orphan: 'Nicht erreichbar', ck_unused: 'Nicht verwendet', ck_classicpart: 'Klassische Schreibweise',
      ckt_nohome: 'Kein Objekt ist als Startseite markiert.', ckt_missing: '{ref} verweist auf «{target}», das es nicht gibt. Besucher sehen den Namen in Klammern.', ckt_gone: '{ref} verweist auf «{target}», das gelöscht wurde. Besucher sehen die Klammern als Text.', ckt_navgone: '{ref} führt zu «{target}», das es nicht gibt.', ckt_nofile: 'Zu diesem Objekt wurde keine Datei hochgeladen.',
      ckt_formgone: '{ref}: Ein Formular hier sendet seine Antworten an «{target}», das es nicht gibt. Sie werden abgelehnt.', ckt_formold: '{ref}: Ein Formular hier sendet seine Antworten an einen alten Namen von «{target}». Sie kommen an, solange die alte Adresse gilt; tragen Sie den neuen Namen ein.', ckt_formtaken: '{ref}: Ein Formular hier sendet seine Antworten an einen Namen, den jetzt eine andere Seite hat. Die Seite, die ihn hatte, heisst heute «{target}». Prüfen Sie, zu welchem Formular die Antworten gehören.', ckt_offline: '{ref} verlinkt «{target}», das offline ist.', ckt_navoffline: '{ref} führt zu «{target}», das offline ist.', ckt_noalt: 'Auf «{target}» ohne Titel verwendet: Screenreader und Suchmaschinen erhalten keinen Alternativtext.',
      ckt_fallback: 'Kein Text in {lang}; Besucher lesen dort den Text in {target}.', ckt_notitle: 'In der Navigation, aber ohne Titel für Browser-Tab und Suchresultate.', ckt_orphan: 'Öffentlich, aber weder in der Navigation noch von einem anderen Objekt erwähnt.', ckt_unused: 'Von keiner Seite und keinem Code-Objekt erwähnt.', ckt_classicpart: 'Ein Teil dieses Textes liess sich nicht in der NG-Schreibweise schreiben und steht in einem :::classic-Block.', palette: 'Syntax', status: 'Publikationsstatus', st0: 'öffentlich, indexierbar', stm1: 'öffentlich, nicht indexieren', st1: 'offline', st2: 'nur htaccess-Forcer',
      logins: 'Logins (eines pro Zeile: ?benutzer:passwort;)', loginsHelp: 'Leer = öffentlich. Intranet-Objekte (!name) erhalten ihre Mitglieder-Logins automatisch.',
      home: 'Startseite', protected: 'Geschützt', offline: 'offline', noindex: 'kein Index', isArchived: 'archiviert',
      emptyPick: 'Links ein Objekt wählen oder Ctrl+K drücken.', confirmLeave: 'Ungespeicherte Änderungen verwerfen?',
      conflictTitle: 'Es gibt eine neuere Version', conflictText: '{op} hat dieses Objekt um {time} gespeichert, während du es bearbeitet hast. Dein Text liegt unter «Versionen» (mit (!) markiert), ist aber nicht live.',
      overwrite: 'Mit meiner Version überschreiben', loadTheirs: 'Neuere Version laden', keepEditing: 'Weiter bearbeiten',
      delConfirm: '«{name}» löschen? Wiederherstellen geht, indem ein Objekt mit demselben Namen neu angelegt wird.', created: 'Angelegt', name: 'Name', type: 'Typ', create: 'Anlegen',
      nameHelp: 'a–z, 0–9 und !, 4 bis 20 Zeichen. Ein führendes ! ergibt ein Intranet-Objekt.', cancel: 'Abbrechen', close: 'Schliessen',
      restore: 'Diese Version in den Editor übernehmen', current: 'Editor', noVersions: 'Noch keine Textversionen.', identical: 'Identisch mit dem Editorinhalt dieser Sprache.',
      visualWarnTitle: 'Visuelles Bearbeiten normalisiert diesen Quelltext', visualWarn: 'Dieser Quelltext enthält Konstrukte, deren Abstände oder Schlussmarken der visuelle Editor leicht anders schreibt. Geschützte Code-Blöcke bleiben unangetastet. Fortfahren?',
      visualNoPage: 'Visuelles Bearbeiten gibt es für Seiteninhalte.', chipEdit: 'Quelltext dieses Blocks:',
      formsNone: 'Noch kein Formular hat Datensätze gespeichert.', records: 'Datensätze', notes: 'Interne Notizen', recStatus: 'Status', recOpen: 'Ganz anzeigen', sent: 'Gesendet', user: 'Benutzer', csv: 'CSV', csvTitle: 'Die angezeigten Datensätze als Tabelle für eine Tabellenkalkulation (UTF-8, Strichpunkte)', recFile: 'Datei', recSearch: 'Datensätze durchsuchen…', recWith: 'Ein Formular', recWithTitle: 'Antworten derselben Person aus einem anderen Formular dazunehmen (Umfrage über mehrere Seiten)', recMatched: '{n} mit Antworten in {form} (verbunden über {by})', recSummary: 'Auswertung', recTime: 'Wann die Datensätze eintrafen', recUnit_day: 'pro Tag', recUnit_week: 'pro Woche', recUnit_month: 'pro Monat', recUnit_year: 'pro Jahr', recCount1: '1 Datensatz', recCountN: '{n} Datensätze', recSpan: '{count} · {a} bis {b} · {unit}', recSpanOne: '{count} · {a}', recPeak: 'höchstens: {n}', recBucket_day: '{d}: {n}', recBucket_week: 'Woche ab {d}: {n}', recBucket_month: '{d}: {n}', recBucket_year: '{d}: {n}', recSvg: 'SVG', recSvgTitle: 'Dieses Diagramm als Bild (SVG) speichern, für einen Bericht oder eine Folie', recNone: 'Kein Datensatz passt.', recAnswered: '{n} von {m} beantwortet', recOnScale: '{n} auf der Skala', recOutside: 'nicht Teil der Skala: zählt zu den Antworten, nicht zu den Kennzahlen', recDifferent: '{n} verschiedene Antworten', recFigures: '{min} bis {max} · Mittel {mean} · Median {median} · Streuung {dev}', exportCsv: 'Klassische Ansicht…',
      s1: 'neu', s2: 'pendent', s3: 'Problem', s4: 'erledigt', s5: 'vom Benutzer gelöscht', s6: 'frühere Version', s7: 'importiert', allStatus: 'alle Status', loadMore: 'Mehr laden',
      updatePending: 'Ein Update-Paket wartet (r/runonce.php).', runUpdate: 'Update jetzt ausführen', updateRunning: 'Update läuft… Seite nicht schliessen.',
      report: 'Letztes Update', checks: 'Prüfungen', tables: 'Datenbanktabellen', shortUrls: 'Kurzadressen (/de/seite)', smallScreens: 'Kleine Bildschirme', layResponsive: 'responsiv per Stylesheet unter {bp}px (Objekt cssresponsive)', layClassic: 'klassisches Mobile-Skript (jsmobilespecific)', layTemplate: 'das Template bringt sein eigenes responsives Design mit', layNone: 'klassisches Mobile-Skript; r/runonce.php einspielen und anmelden, um das responsive Layout vorzubereiten', useResponsive: 'Responsives Layout verwenden', useClassic: 'Klassisches Mobile-Skript verwenden', editRules: 'Regeln bearbeiten', enable: 'Einschalten', disable: 'Ausschalten',
      noReport: 'Es ist noch kein Update protokolliert.', label: 'Beschriftung', variant: 'Variante', insert: 'Einfügen', files: 'Dateien', noFiles: 'Noch keine Datei hochgeladen.',
      lang: 'English', theme: 'Hell/dunkel', line: 'Z', col: 'Sp', chars: 'Zeichen', loadErr: 'Die Anfrage ist fehlgeschlagen', fallback: 'leer — Besucher sehen {lang}',
      wUnits: 'Breite (px)', hUnits: 'Höhe (px)', help: 'Handbuch', trx: 'Transaktionen', by: 'von'
    }
  };
  // The site check for charts on pages; on lines of their own, apart from the long lines above.
  L.en.ck_chartgone = 'Chart without form'; L.en.ckt_chartgone = '{ref} is to show the answers of «{target}», which does not exist. Visitors see nothing there.';
  L.en.ck_chartshut = 'Chart not allowed'; L.en.ckt_chartshut = '{ref} is to show the answers of «{target}», but that form does not say “chart: public”. Visitors see nothing there.';
  L.de.ck_chartgone = 'Diagramm ohne Formular'; L.de.ckt_chartgone = '{ref} soll die Antworten von «{target}» zeigen, das es nicht gibt. Besucher sehen dort nichts.';
  L.de.ck_chartshut = 'Diagramm nicht erlaubt'; L.de.ckt_chartshut = '{ref} soll die Antworten von «{target}» zeigen, aber dieses Formular sagt nicht «chart: public». Besucher sehen dort nichts.';
  // The site check for references that work by an old address; again on lines of their own.
  L.en.ck_refwaits = 'Reference waits for a new page'; L.en.ckt_refwaits = '{ref} names a new page that is still offline. Until it is public, visitors get «{target}» there, which had the name before; from then on, the new page.';
  L.en.ck_refold = 'Reference by an old address'; L.en.ckt_refold = '{ref} uses a name that its object has left. Visitors get «{target}» there. Write the new name when convenient.';
  L.de.ck_refwaits = 'Verweis wartet auf eine neue Seite'; L.de.ckt_refwaits = '{ref} nennt eine neue Seite, die noch offline ist. Bis sie öffentlich ist, erhalten Besucher dort «{target}», das den Namen vorher hatte; danach die neue Seite.';
  L.de.ck_refold = 'Verweis über eine alte Adresse'; L.de.ckt_refold = '{ref} verwendet einen Namen, den sein Objekt verlassen hat. Besucher erhalten dort «{target}». Bei Gelegenheit den neuen Namen schreiben.';
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
  var uiLang = store('u5ng.lang') || ((navigator.language || 'en').slice(0, 2) === 'de' ? 'de' : 'en');
  function t(k, vars) { var s = (L[uiLang] && L[uiLang][k]) || L.en[k] || k; if (vars) Object.keys(vars).forEach(function (x) { s = s.split('{' + x + '}').join(String(vars[x])); }); return s; }   // every occurrence of a placeholder

  // ------------------------------------------------------------------ helpers
  function h(tag, attrs) {
    var e = document.createElement(tag), i, k;
    if (attrs) for (k in attrs) {
      var v = attrs[k];
      if (v === null || v === undefined || v === false) continue;
      if (k === 'class') e.className = v; else if (k === 'text') e.textContent = v; else if (k === 'html') e.innerHTML = v;
      else if (k.slice(0, 2) === 'on') e.addEventListener(k.slice(2), v); else if (k === 'value') e.value = v; else if (v === true) e.setAttribute(k, ''); else e.setAttribute(k, v);
    }
    for (i = 2; i < arguments.length; i++) {
      var c = arguments[i];
      if (c === null || c === undefined || c === false) continue;
      if (Array.isArray(c)) c.forEach(function (x) { if (x) e.appendChild(typeof x === 'string' ? document.createTextNode(x) : x); });
      else e.appendChild(typeof c === 'string' ? document.createTextNode(c) : c);
    }
    return e;
  }
  function time(ts) { if (!ts) return '—'; var d = new Date(ts * 1000), p = function (n) { return (n < 10 ? '0' : '') + n; }; return p(d.getDate()) + '.' + p(d.getMonth() + 1) + '.' + d.getFullYear() + ' ' + p(d.getHours()) + ':' + p(d.getMinutes()); }
  function api(action, params, body) {
    var q = 'api.php?a=' + encodeURIComponent(action);
    if (params) for (var k in params) if (params[k] !== undefined && params[k] !== null) q += '&' + encodeURIComponent(k) + '=' + encodeURIComponent(params[k]);
    var opt = { credentials: 'same-origin', headers: { 'Accept': 'application/json' } };
    if (body !== undefined) { opt.method = 'POST'; opt.headers['Content-Type'] = 'application/json'; opt.headers['X-U5-Token'] = BOOT.token; opt.body = JSON.stringify(body); }
    return fetch(q, opt).then(function (r) {
      return r.text().then(function (txt) {
        var data; try { data = JSON.parse(txt); } catch (e) { data = { ok: false, error: t('loadErr') + ' (' + r.status + ')' }; }
        if (r.status === 401) { location.reload(); }
        data.httpStatus = r.status; return data;
      });
    }, function () { return { ok: false, error: t('loadErr') }; });
  }
  var toastTimer;
  function toast(msg, bad) {
    var el = document.getElementById('toast');
    el.textContent = msg; el.className = 'toast show' + (bad ? ' bad' : '');
    clearTimeout(toastTimer); toastTimer = setTimeout(function () { el.className = 'toast'; }, bad ? 6000 : 2200);
  }
  function dialog(title, body, buttons) {
    var back = h('div', { class: 'modal-back' }), box = h('div', { class: 'modal', role: 'dialog', 'aria-modal': 'true', 'aria-label': title });
    function close() { back.remove(); document.removeEventListener('keydown', esc, true); }
    function esc(e) { if (e.key === 'Escape') { e.stopPropagation(); close(); } }
    box.appendChild(h('h2', { text: title }));
    box.appendChild(typeof body === 'string' ? h('p', { text: body }) : body);
    var bar = h('div', { class: 'modal-bar' });
    (buttons || [{ label: t('close') }]).forEach(function (b) {
      bar.appendChild(h('button', { class: b.primary ? 'primary' : (b.danger ? 'danger' : ''), text: b.label, onclick: function () { if (!b.action || b.action() !== false) close(); } }));
    });
    box.appendChild(bar); back.appendChild(box);
    back.addEventListener('mousedown', function (e) { if (e.target === back) close(); });
    document.addEventListener('keydown', esc, true);
    document.body.appendChild(back);
    var f = box.querySelector('input,select,textarea,button.primary'); if (f) f.focus();
    return { close: close, box: box };
  }

  // ------------------------------------------------------------------ state
  var S = { boot: null, objects: [], type: store('u5ng.type') || 'p', text: '', showArchived: false, view: 'editor',
            pv: store('u5ng.pv') || 'desktop', classic: {}, cur: null, orig: null, slot: 1, tab: 'content', mode: 'code', dirty: false, preview: store('u5ng.preview') !== '0', savedAt: 0 };
  var TYPES = [['p', 'pages'], ['i', 'images'], ['f', 'free'], ['a', 'albums'], ['d', 'docs'], ['v', 'media'], ['y', 'youtube'], ['e', 'links'], ['c', 'code'], ['', 'all']];
  var FIELDS = {   // which fields a type uses and what they mean (from the renderer)
    p: { content: 'Source', title: 'Browser title', desc: 'Description (search engines)', key: 'Keywords' },
    i: { title: 'Alt text', desc: 'Short caption', content: 'Long caption (enlarged view)' },
    f: { title: 'Alt text', desc: 'Caption', content: 'Link target (page name or URL)' },
    a: { title: 'Alt text', desc: 'Caption', content: 'Captions per image ([ca:] … [:ca])' },
    d: { title: 'Link text', desc: 'Tooltip', content: 'Description (what the search finds)' },
    v: { title: 'Link text', desc: 'Tooltip', content: 'Caption' },
    y: { title: 'Title', desc: 'YouTube video ID', content: 'Caption' },
    e: { title: 'Link text', desc: 'Address (https://…, mailto:…)', content: 'Description (what the search finds)' },
    c: { content: 'Code' }, s: {}
  };
  var VARIANTS = {
    p: [['[{label}:{name}]', 'Link'], ['[$$$:{name}]', 'Include content'], ['[:{label}:{name}]', 'Button']],
    i: [['[:::::{name}]', 'Large, centred'], ['[::::{name}]', 'Large, right'], ['[:{name}]', 'Large, left'], ['[:::{name}]', 'Small, centred'], ['[::{name}]', 'Small, right'], ['[{name}]', 'Small, left']],
    f: [['[{name}]', 'Left'], ['[:{name}]', 'Right'], ['[::{name}]', 'Centred']],
    a: [['[::::::::{name}]', 'Thumbnails'], ['[:::::::{name}]', 'Slideshow large, centred'], ['[::::::{name}]', 'Slideshow large, right'], ['[:{name}]', 'Slideshow large, left'],
        ['[:::::{name}]', 'Scrolling strip, centred'], ['[::{name}]', 'Scrolling strip, left'], ['[::::{name}]', 'Slideshow small, centred'], ['[:::{name}]', 'Slideshow small, right'], ['[{name}]', 'Slideshow small, left']],
    d: [['[{label}:{name}]', 'Link'], ['[:{label}:{name}]', 'Button']],
    v: [['[{name}]', 'Player large, left'], ['[:::{name}]', 'Player large, centred'], ['[::{name}]', 'Player large, right'], ['[::::::{name}]', 'Player small, centred'], ['[:::::{name}]', 'Player small, right'], ['[::::{name}]', 'Player small, left'], ['[:{label}:{name}]', 'Download link']],
    y: [['[{name}]', 'Large, left'], ['[::{name}]', 'Large, centred'], ['[:{name}]', 'Large, right'], ['[:::::{name}]', 'Small, centred'], ['[::::{name}]', 'Small, right'], ['[:::{name}]', 'Small, left']],
    e: [['[{label}:{name}]', 'Link'], ['[{name}]', 'Link with stored text']]
  };
  function langs() { return S.boot.languages.filter(function (l) { return l.active; }); }
  function langOf(slot) { return S.boot.languages.filter(function (l) { return l.slot === slot; })[0]; }
  function fieldKey(f) { return f + '_' + S.slot; }
  /* In the NG notation the visual editor still works on the classic form: S.classic names the fields that hold it right now. */
  function ngSite() { return S.boot && S.boot.notation === 'ng' && S.cur && S.cur.typ !== 'c'; }
  function inNotation(key, want, then) {
    var is = S.classic[key] ? 'classic' : 'ng';
    if (!ngSite() || is === want) { then(); return; }
    api('convert', null, { to: want, texts: { cur: S.cur.fields[key] || '', orig: S.orig.fields[key] || '' } }).then(function (r) {
      if (!r.ok) { toast(r.error || t('loadErr'), true); return; }
      S.cur.fields[key] = r.texts.cur; S.orig.fields[key] = r.texts.orig;
      if (want === 'classic') S.classic[key] = true; else delete S.classic[key];
      then();
    });
  }
  function setDirty(d) { S.dirty = d; var b = document.getElementById('savebtn'); if (b) { b.disabled = !d; } var st = document.getElementById('savestate'); if (st) st.textContent = d ? t('unsaved') : (S.savedAt ? t('saved') + ' ' + time(S.savedAt) : ''); document.title = (d ? '● ' : '') + (S.cur ? S.cur.name + ' · ' : '') + 'u5CMS'; }
  function guardLeave() { return !S.dirty || window.confirm(t('confirmLeave')); }

  // ------------------------------------------------------------------ shell
  var app = document.getElementById('app');
  function shell() {
    app.innerHTML = ''; app.removeAttribute('aria-busy');
    app.appendChild(h('header', { class: 'top' },
      h('a', { class: 'brand', href: './', title: 'u5CMS NG ' + S.boot.version }, h('span', { class: 'brand-mark', text: 'u5' }), h('span', { text: 'CMS' })),
      h('button', { class: 'quick', id: 'quickbtn', text: t('quick'), onclick: quickOpen }),
      h('nav', { class: 'views' },
        viewBtn('editor', t('objects')), viewBtn('forms', t('forms')), viewBtn('sitecheck', t('check')), viewBtn('system', t('system'))),
      h('span', { class: 'spacer' }),
      h('a', { class: 'link', href: '../', target: '_blank', rel: 'noopener', text: t('site') }),
      h('a', { class: 'link', href: '../u5admin/', text: t('classic') }),
      h('button', { class: 'ghost', title: t('lang'), text: uiLang === 'de' ? 'EN' : 'DE', onclick: function () { store('u5ng.lang', uiLang === 'de' ? 'en' : 'de'); uiLang = uiLang === 'de' ? 'en' : 'de'; shell(); } }),
      h('span', { class: 'user', text: S.boot.user }),
      h('a', { class: 'link', href: './?logout=' + encodeURIComponent(BOOT.token), text: t('logout'), onclick: function (e) { if (!guardLeave()) e.preventDefault(); else S.dirty = false; } })));
    if (S.boot.updatePending) app.appendChild(h('div', { class: 'banner', id: 'updatebanner' }, h('span', { text: t('updatePending') + ' ' }), h('button', { class: 'primary', text: t('runUpdate'), onclick: runUpdate })));
    app.appendChild(h('div', { class: 'body', id: 'body' }));
    app.appendChild(h('div', { id: 'toast', class: 'toast', role: 'status', 'aria-live': 'polite' }));
    renderView();
  }
  function viewBtn(v, label) { return h('button', { class: 'view' + (S.view === v ? ' on' : ''), text: label, onclick: function () { if (S.view === v) return; if (v !== 'editor' || true) { S.view = v; shell(); } } }); }
  function renderView() {
    var body = document.getElementById('body'); body.innerHTML = ''; body.className = 'body ' + S.view;
    if (S.view === 'editor') { body.appendChild(sidebar()); body.appendChild(h('main', { class: 'main', id: 'main' })); renderEditor(); }
    else if (S.view === 'forms') formsView(body);
    else if (S.view === 'sitecheck') checkView(body);
    else systemView(body);
  }

  // ------------------------------------------------------------------ sidebar
  function sidebar() {
    var side = h('aside', { class: 'side' });
    var chips = h('div', { class: 'types' });
    TYPES.forEach(function (ty) {
      var n = S.objects.filter(function (o) { return (ty[0] === '' || o.typ === ty[0]) && o.archived === S.showArchived; }).length;
      chips.appendChild(h('button', { class: 'chip' + (S.type === ty[0] ? ' on' : ''), onclick: function () { S.type = ty[0]; store('u5ng.type', ty[0]); refreshSide(); } }, t(ty[1]), h('small', { text: String(n) })));
    });
    side.appendChild(chips);
    side.appendChild(h('div', { class: 'side-tools' },
      h('input', { type: 'search', placeholder: t('filter'), value: S.text, id: 'filter', oninput: function (e) { S.text = e.target.value; fillList(); } }),
      h('button', { class: 'primary small', text: '+ ' + t('newObj'), onclick: newObject })));
    side.appendChild(h('label', { class: 'check' }, h('input', { type: 'checkbox', checked: S.showArchived, onchange: function (e) { S.showArchived = e.target.checked; refreshSide(); } }), ' ' + t('archived')));
    side.appendChild(h('ul', { class: 'objects', id: 'objects' }));
    setTimeout(fillList, 0);
    return side;
  }
  function refreshSide() { var old = document.querySelector('.side'); if (old) old.replaceWith(sidebar()); }
  function fillList() {
    var ul = document.getElementById('objects'); if (!ul) return; ul.innerHTML = '';
    var q = S.text.trim().toLowerCase();
    var rows = S.objects.filter(function (o) { return (S.type === '' || o.typ === S.type) && o.archived === S.showArchived && (!q || o.name.toLowerCase().indexOf(q) >= 0 || o.title.toLowerCase().indexOf(q) >= 0); });
    rows.slice(0, 600).forEach(function (o) {
      ul.appendChild(h('li', { class: (S.cur && S.cur.name === o.name ? 'on' : ''), onclick: function () { openObject(o.name); } },
        h('span', { class: 'o-name' }, S.type === '' ? h('b', { class: 'ty', text: o.typ }) : null, o.name),
        o.title && o.title !== o.name ? h('span', { class: 'o-title', text: o.title }) : null,
        h('span', { class: 'o-badges' }, o.home ? h('i', { class: 'badge home', title: t('home'), text: '⌂' }) : null, o.protected ? h('i', { class: 'badge lock', title: t('protected'), text: '🔒' }) : null,
          o.hidden === 1 ? h('i', { class: 'badge off', text: t('offline') }) : null, o.hidden === -1 ? h('i', { class: 'badge', text: t('noindex') }) : null)));
    });
    if (!rows.length) ul.appendChild(h('li', { class: 'none', text: '—' }));
  }
  function loadList() { return api('list').then(function (r) { if (r.ok) { S.objects = r.objects; refreshSide(); } }); }

  // ------------------------------------------------------------------ editor
  function openObject(name, slot) {
    if (!guardLeave()) return;
    return api('object', { name: name }).then(function (r) {
      if (!r.ok) { toast(r.error, true); return; }
      S.cur = r.object; S.orig = JSON.parse(JSON.stringify(r.object)); S.dirty = false; S.savedAt = 0; S.tab = 'content'; S.mode = 'code'; S.classic = {};
      if (slot) S.slot = slot;
      if (!langOf(S.slot) || !langOf(S.slot).active) S.slot = langs()[0].slot;
      if (S.cur.typ === 'c') S.slot = 1;
      if (S.type !== '' && S.type !== S.cur.typ) { S.type = S.cur.typ; }
      S.showArchived = S.cur.archived;
      if (S.view !== 'editor') { S.view = 'editor'; shell(); } else { refreshSide(); renderEditor(); }
      try { history.replaceState(null, '', './?edit=' + encodeURIComponent(name)); } catch (e) {}
    });
  }
  function labelFor(f) { var m = (FIELDS[S.cur.typ] || {})[f]; return m || f; }
  function renderEditor() {
    var main = document.getElementById('main'); if (!main) return; main.innerHTML = '';
    if (!S.cur) { main.appendChild(h('div', { class: 'empty' }, h('p', { text: t('emptyPick') }))); setDirty(false); return; }
    var o = S.cur, isPage = o.typ === 'p', isCode = o.typ === 'c', fields = FIELDS[o.typ] || {};
    // title bar
    var typeName = (TYPES.filter(function (x) { return x[0] === o.typ; })[0] || ['', 'special'])[1];
    var bar = h('div', { class: 'ed-bar' },
      h('h1', {}, o.name, h('small', { text: t(typeName) }), o.home ? h('i', { class: 'badge home', text: '⌂ ' + t('home') }) : null, o.archived ? h('i', { class: 'badge off', text: t('isArchived') }) : null),
      h('span', { class: 'spacer' }),
      h('span', { class: 'savestate', id: 'savestate' }),
      h('button', { class: 'primary', id: 'savebtn', disabled: true, text: t('save'), title: 'Ctrl+S', onclick: save }),
      isCode ? null : h('a', { class: 'btn', href: '../index.php?c=' + encodeURIComponent(o.name) + '&l=' + encodeURIComponent(langOf(S.slot).code), target: '_blank', rel: 'noopener', text: t('view') }),
      isCode ? null : h('button', { class: S.preview ? 'on' : '', text: t('preview'), onclick: function () { S.preview = !S.preview; store('u5ng.preview', S.preview ? '1' : '0'); renderEditor(); } }),
      h('button', { text: t('versions'), onclick: versions }),
      moreMenu());
    main.appendChild(bar);
    // language + section tabs
    var tabs = h('div', { class: 'ed-tabs' });
    if (!isCode) langs().forEach(function (l) {
      var empty = !((o.fields['content_' + l.slot] || '') + (o.fields['title_' + l.slot] || '') + (o.fields['desc_' + l.slot] || '')).trim();
      tabs.appendChild(h('button', { class: 'lang' + (S.slot === l.slot ? ' on' : '') + (empty ? ' empty' : ''), title: l.name || l.code, text: (l.name || l.code).toUpperCase(), onclick: function () { syncVisual(); S.slot = l.slot; renderEditor(); } }));
    });
    tabs.appendChild(h('span', { class: 'spacer' }));
    if (isPage) [['content', t('content')], ['meta', t('meta')], ['access', t('access')]].forEach(function (x) {
      tabs.appendChild(h('button', { class: 'sec' + (S.tab === x[0] ? ' on' : ''), text: x[1], onclick: function () { syncVisual(); S.tab = x[0]; renderEditor(); } }));
    });
    if (isPage && S.tab === 'content') {
      tabs.appendChild(h('span', { class: 'seg' },
        h('button', { class: S.mode === 'code' ? 'on' : '', text: t('codeMode'), onclick: function () { if (S.mode !== 'code') { syncVisual(); S.mode = 'code'; renderEditor(); } } }),
        h('button', { class: S.mode === 'visual' ? 'on' : '', text: t('visualMode'), onclick: enterVisual })));
    }
    main.appendChild(tabs);

    var split = h('div', { class: 'split' + (S.preview && !isCode ? ' with-preview' : '') });
    var pane = h('div', { class: 'pane' });
    if (isPage && S.tab === 'content' && ngSite() && (S.mode === 'visual') !== !!S.classic[fieldKey('content')]) {
      // the field is in the other notation than this mode edits: convert, then draw again
      var wantKey = fieldKey('content'), wantMode = S.mode;
      pane.appendChild(h('div', { class: 'empty', text: '…' }));
      inNotation(wantKey, S.mode === 'visual' ? 'classic' : 'ng', function () { if (S.cur && S.mode === wantMode && fieldKey('content') === wantKey) renderEditor(); });
    }
    else if (isPage && S.tab === 'content') { pane.appendChild(toolbar()); pane.appendChild(S.mode === 'visual' ? visualArea() : codeArea('content')); pane.appendChild(h('div', { class: 'statusline', id: 'statusline' })); }
    else if (isPage && S.tab === 'meta') pane.appendChild(metaForm(['title', 'desc', 'key']));
    else if (isPage && S.tab === 'access') pane.appendChild(accessForm());
    else if (isCode) { pane.appendChild(codeArea('content')); pane.appendChild(h('div', { class: 'statusline', id: 'statusline' })); }
    else { pane.appendChild(filesBox()); pane.appendChild(metaForm(Object.keys(fields))); pane.appendChild(accessForm()); }
    split.appendChild(pane);
    if (S.preview && !isCode) {
      var modes = h('div', { class: 'pv-modes' }, [['desktop', t('pvDesktop')], ['mobile', t('pvMobile')], ['tablet', t('pvTablet')], ['fit', t('pvFit')]].map(function (m) {
        return h('button', { class: 'small' + (S.pv === m[0] ? ' on' : ''), text: m[1], onclick: function () { S.pv = m[0]; store('u5ng.pv', m[0]); [].forEach.call(modes.querySelectorAll('button'), function (b) { b.classList.toggle('on', b.textContent === m[1]); }); fitPreview(); setTimeout(fitHint, 350); } });
      }));
      modes.appendChild(h('button', { class: 'small', id: 'pvall', text: t('pvAll'), onclick: allWidths }));
      modes.appendChild(h('span', { id: 'pvfit', class: 'pv-fit' }));
      split.appendChild(h('div', { class: 'pane preview' }, modes, h('div', { class: 'pv-stage', id: 'pvstage' }, h('iframe', { name: 'u5preview', id: 'u5preview', title: t('preview') }))));
    }
    main.appendChild(split);
    setDirty(S.dirty);
    fillList();
    fitPreview();
    schedulePreview(50);
    fallbackNote();
  }
  function fallbackNote() {
    var sl = document.getElementById('statusline'); if (!sl || !S.cur || S.cur.typ !== 'p') return;
    var v = S.cur.fields[fieldKey('content')] || '', note = '';
    if (!v.trim()) { for (var i = 1; i <= 5; i++) if ((S.cur.fields['content_' + i] || '').trim()) { note = t('fallback', { lang: (langOf(i).name || langOf(i).code).toUpperCase() }); break; } }
    sl.textContent = v.length + ' ' + t('chars') + (note ? ' · ' + note : '');
  }
  function onFieldInput(key, value) { S.cur.fields[key] = value; setDirty(true); schedulePreview(); fallbackNote(); }

  function codeArea(f) {
    var ta = h('textarea', { class: 'code', id: 'code', spellcheck: 'false', autocapitalize: 'off', autocomplete: 'off', wrap: S.cur.typ === 'c' ? 'off' : 'soft', 'aria-label': labelFor(f) });
    ta.value = (S.cur.fields[fieldKey(f)] || '').replace(/\r\n?/g, '\n');
    ta.addEventListener('input', function () { onFieldInput(fieldKey(f), ta.value); });
    if (f === 'content' && S.cur.typ === 'p') {
      ta.addEventListener('keyup', function (e) { if (/^(Arrow|Page|Home|End)/.test(e.key)) showCaretInPreview(); });
      ta.addEventListener('click', showCaretInPreview);
      ta.addEventListener('paste', function (e) { var fs = e.clipboardData && e.clipboardData.files; if (fs && fs.length && pictureIntoText(fs[0])) e.preventDefault(); });
      ta.addEventListener('dragover', function (e) { if (e.dataTransfer && [].indexOf.call(e.dataTransfer.types || [], 'Files') >= 0) { e.preventDefault(); ta.classList.add('over'); } });
      ta.addEventListener('dragleave', function () { ta.classList.remove('over'); });
      ta.addEventListener('drop', function (e) { ta.classList.remove('over'); var fs = e.dataTransfer && e.dataTransfer.files; if (fs && fs.length && pictureIntoText(fs[0])) e.preventDefault(); });
    }
    ta.addEventListener('keydown', function (e) {
      if (e.key === 'Tab' && !e.shiftKey && !e.ctrlKey && !e.altKey && S.cur.typ === 'c') { e.preventDefault(); insertText('\t'); }
    });
    return ta;
  }
  function insertText(text, selectFrom, selectTo) {
    var ta = document.getElementById('code'); if (!ta) return;
    ta.focus();
    var s = ta.selectionStart, e = ta.selectionEnd;
    if (!document.execCommand || !document.execCommand('insertText', false, text)) { ta.setRangeText(text, s, e, 'end'); ta.dispatchEvent(new Event('input')); }
    if (selectFrom !== undefined) ta.setSelectionRange(s + selectFrom, s + selectTo);
  }
  function wrapSelection(open, close, sample) {
    var ta = document.getElementById('code'); if (!ta) return;
    var sel = ta.value.slice(ta.selectionStart, ta.selectionEnd);
    if (sel === '' && sample) { insertText(sample.replace(/\r\n?/g, '\n')); return; }
    insertText(open + sel + close, open.length, open.length + sel.length);
  }

  function toolbar() {
    var bar = h('div', { class: 'toolbar' });
    function btn(label, title, fn, cls) { var b = h('button', { class: 'tool ' + (cls || ''), title: title, onmousedown: function (e) { e.preventDefault(); }, onclick: fn }); b.innerHTML = label; return b; }
    if (S.mode === 'visual') {
      [['<b>B</b>', 'bold', 'bold'], ['<i>I</i>', 'italic', 'italic'], ['<u>U</u>', 'underline', 'underline'], ['<s>S</s>', 'strike', 'strikeThrough'], ['x²', 'superscript', 'superscript'], ['x₂', 'subscript', 'subscript']].forEach(function (c) {
        bar.appendChild(btn(c[0], c[1], function () { document.execCommand(c[2]); visualChanged(); }));
      });
      bar.appendChild(btn('<mark>H</mark>', 'highlight', function () { wrapVisual('mark'); }));
      bar.appendChild(btn('H1', 'main title', function () { blockVisual('h1'); })); bar.appendChild(btn('H2', 'subtitle', function () { blockVisual('h2'); })); bar.appendChild(btn('H3', 'under-subtitle', function () { blockVisual('h3'); }));
      bar.appendChild(btn('• —', 'list', function () { listVisual('ul'); })); bar.appendChild(btn('1. —', 'numbered list', function () { listVisual('ol'); }));
    } else {
      // The syntax helpers fold away to one line; the choice is remembered.
      var folded = store('u5ng.palette') === '0';
      bar.classList.toggle('folded', folded);
      bar.appendChild(h('button', { class: 'tool fold', id: 'palettefold', title: t('palette'), 'aria-expanded': folded ? 'false' : 'true', text: (folded ? '\u25B8 ' : '\u25BE ') + t('palette'),
        onclick: function () { store('u5ng.palette', folded ? '1' : '0'); renderEditor(); var again = document.getElementById('palettefold'); if (again) again.focus(); } }));
      var cats = {}; S.boot.inserts.forEach(function (i) { (cats[i.cat] = cats[i.cat] || []).push(i); });
      Object.keys(cats).forEach(function (cat) {
        var group = h('span', { class: 'tgroup' }, h('em', { text: cat.replace(/ /g, ' ') }));
        cats[cat].forEach(function (i) { group.appendChild(btn(escHtml(i.label || i.open), i.open + ' … ' + i.close, function () { wrapSelection(i.open, i.close, i.sample); })); });
        bar.appendChild(group);
      });
    }
    var ins = btn('＋ ' + t('insertObject'), '', pickObject, 'wide');
    // In code mode it sits right after the fold switch, so it stays reachable when the helpers are folded away.
    var fold = bar.querySelector('#palettefold'); if (fold) bar.insertBefore(ins, fold.nextSibling); else bar.appendChild(ins);
    return bar;
  }

  // ---- visual mode
  function enterVisual() {
    if (S.mode === 'visual') return;
    var key = fieldKey('content');
    inNotation(key, 'classic', function () {
      var rt = V.roundTrip(S.cur.fields[key] || '');
      function go() { S.mode = 'visual'; renderEditor(); }
      function back() { inNotation(key, 'ng', function () { renderEditor(); }); }
      if (rt.same) go();
      else dialog(t('visualWarnTitle'), t('visualWarn'), [{ label: t('cancel'), action: back }, { label: t('visualMode'), primary: true, action: go }]);
    });
  }
  function visualArea() {
    var ed = h('div', { class: 'visual', id: 'visual', contenteditable: 'true', spellcheck: 'true', role: 'textbox', 'aria-multiline': 'true' });
    ed.innerHTML = V.toHtml(S.cur.fields[fieldKey('content')] || '');
    ed.addEventListener('input', visualChanged);
    ed.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') {
        var li = closest(window.getSelection().anchorNode, 'LI');
        if (!li || e.shiftKey) { e.preventDefault(); document.execCommand('insertLineBreak'); visualChanged(); }
      }
    });
    ed.addEventListener('paste', function (e) {
      e.preventDefault();
      var txt = (e.clipboardData || window.clipboardData).getData('text/plain').replace(/\r\n?/g, '\n').split('\n');
      txt.forEach(function (line, i) { if (i) document.execCommand('insertLineBreak'); if (line) document.execCommand('insertText', false, line); });
      visualChanged();
    });
    ed.addEventListener('dblclick', function (e) {
      var c = e.target.closest ? e.target.closest('.u5chip') : null; if (!c) return;
      var ta = h('textarea', { class: 'code small', rows: '12' }); ta.value = c.getAttribute('data-src');
      dialog(t('chipEdit'), ta, [{ label: t('cancel') }, { label: 'OK', primary: true, action: function () {
        var tmp = document.createElement('div'); tmp.innerHTML = V.toHtml(ta.value); var frag = document.createDocumentFragment(); while (tmp.firstChild) frag.appendChild(tmp.firstChild); c.replaceWith(frag); visualChanged();
      } }]);
    });
    return ed;
  }
  function closest(node, tag) { while (node && node.id !== 'visual') { if (node.nodeType === 1 && node.tagName === tag) return node; node = node.parentNode; } return null; }
  function visualChanged() { var ed = document.getElementById('visual'); if (ed) onFieldInput(fieldKey('content'), V.toSource(ed)); }
  function syncVisual() { if (S.mode === 'visual' && S.cur && document.getElementById('visual') && S.dirty) S.cur.fields[fieldKey('content')] = V.toSource(document.getElementById('visual')); }
  function selText() { var s = window.getSelection(); return s && s.rangeCount ? s.toString() : ''; }
  function escHtml(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function wrapVisual(tag) { var s = selText(); if (!s) return; document.getElementById('visual').focus(); document.execCommand('insertHTML', false, '<' + tag + '>' + escHtml(s) + '</' + tag + '>'); visualChanged(); }
  function blockVisual(tag) { var s = selText() || 'Title'; document.getElementById('visual').focus(); document.execCommand('insertHTML', false, '<' + tag + '>' + escHtml(s.replace(/\n/g, ' ')) + '</' + tag + '><br>'); visualChanged(); }
  function listVisual(tag) { var s = (selText() || 'item').split('\n').filter(function (x) { return x.trim(); }); document.getElementById('visual').focus(); document.execCommand('insertHTML', false, '<' + tag + '>' + s.map(function (x) { return '<li>' + escHtml(x) + '</li>'; }).join('') + '</' + tag + '><br>'); visualChanged(); }
  function insertSource(src) {
    if (S.mode === 'visual' && document.getElementById('visual')) { document.getElementById('visual').focus(); document.execCommand('insertHTML', false, V.toHtml(src)); visualChanged(); }
    else if (ngSite()) api('convert', null, { to: 'ng', texts: { x: src } }).then(function (r) { insertText(r.ok ? r.texts.x : src); });   // the picker offers classic forms; the text is in the NG notation
    else insertText(src);
  }

  // ---- forms inside the editor
  function metaForm(keys) {
    var form = h('div', { class: 'form' });
    keys.forEach(function (f) {
      var key = fieldKey(f), big = f === 'content' || f === 'desc';
      var input = big ? h('textarea', { rows: f === 'content' ? '8' : '3' }) : h('input', { type: 'text' });
      input.value = (S.cur.fields[key] || '').replace(/\r\n?/g, '\n');
      input.addEventListener('input', function () { onFieldInput(key, input.value); });
      form.appendChild(h('label', {}, h('span', { text: labelFor(f) }), input));
    });
    if (S.cur.typ === 'f') {
      [['key_1', t('wUnits')], ['key_2', t('hUnits')]].forEach(function (x) {
        var input = h('input', { type: 'number', min: '0' }); input.value = S.cur.fields[x[0]] || '';
        input.addEventListener('input', function () { onFieldInput(x[0], input.value); });
        form.appendChild(h('label', { class: 'narrow' }, h('span', { text: x[1] }), input));
      });
    }
    return form;
  }
  function accessForm() {
    var o = S.cur, form = h('div', { class: 'form' });
    var sel = h('select', {}, h('option', { value: '0', text: t('st0') }), h('option', { value: '-1', text: t('stm1') }), h('option', { value: '1', text: t('st1') }), h('option', { value: '2', text: t('st2') }));
    sel.value = String(o.hidden); sel.addEventListener('change', function () { o.hidden = parseInt(sel.value, 10); setDirty(true); });
    form.appendChild(h('label', { class: 'narrow' }, h('span', { text: t('status') }), sel));
    if (o.forwards) form.appendChild(h('p', { class: 'muted', id: 'fwdnote', text: t('fwdNote', { n: o.name, t: o.forwards }) }));
    var ta = h('textarea', { rows: '5', class: 'mono', spellcheck: 'false' }); ta.value = (o.logins || '').replace(/\r\n?/g, '\n');
    ta.addEventListener('input', function () { o.logins = ta.value; setDirty(true); });
    if (o.name.charAt(0) === '!') ta.readOnly = true;
    form.appendChild(h('label', {}, h('span', { text: t('logins') }), ta, h('small', { text: t('loginsHelp') })));
    if ((o.oldNames || []).length) form.appendChild(oldNamesBox(o));
    return form;
  }
  /* Old names of this page that still lead visitors here (after a rename), each one can be stopped. */
  function oldNamesBox(o) {
    var box = h('div', { id: 'oldnames' }, h('h3', { text: t('oldTitle') }), h('p', { class: 'muted', text: t('oldHelp') }));
    box.appendChild(h('ul', { class: 'oldlist' }, o.oldNames.map(function (x) {
      return h('li', { 'data-old': x.name }, h('b', { text: x.name }), h('span', { class: 'muted', text: ' ' + t('oldSince', { d: time(x.since) }) + ' ' }),
        h('button', { class: 'small', text: t('oldRemove'), onclick: function () {
          dialog(t('oldTitle'), t('oldRemoveAsk', { n: x.name }), [{ label: t('cancel') }, { label: t('oldRemove'), danger: true, action: function () {
            api('redirectremove', null, { old: x.name }).then(function (r) {
              if (!r.ok) return toast(r.error, true);
              toast(t('oldRemoved', { n: x.name })); openObject(o.name, S.slot);
            });
          } }]);
        } }));
    })));
    return box;
  }
  function filesBox() {
    var o = S.cur, box = h('div', { class: 'files' }, h('h3', { text: t('files') }));
    if (!o.files.length) box.appendChild(h('p', { class: 'muted', text: t('noFiles') }));
    else box.appendChild(h('ul', {}, o.files.map(function (f) { return h('li', {}, /\.(jpe?g|png|gif|webp|svg)$/i.test(f.name) ? h('img', { class: 'thumb', alt: '', loading: 'lazy', src: '../r/' + encodeURIComponent(o.name) + '/' + encodeURIComponent(f.name) + '?' + f.mtime }) : null, h('a', { href: '../f.php?f=r/' + encodeURIComponent(o.name) + '/' + encodeURIComponent(f.name), target: '_blank', rel: 'noopener', text: f.name }), h('small', { text: ' ' + Math.max(1, Math.round(f.size / 1024)) + ' kB · ' + time(f.mtime) }), h('button', { class: 'small filedel', title: t('deleteFile') + ': ' + f.name, 'aria-label': t('deleteFile') + ': ' + f.name, text: '\u00d7', onclick: function () { deleteFile(o, f.name); } })); })));
    box.appendChild(uploadZone(o));
    box.appendChild(h('p', { class: 'muted' }, h('a', { href: '#', id: 'classicupload', text: t('uploadClassic'), onclick: function (e) { e.preventDefault(); classicDialog('upload.php?name=' + encodeURIComponent(o.name) + '&typ=' + o.typ); } })));
    return box;
  }
  /* Where is an object used? The classic backend answers (localize.php: source references, links, file paths);
     the answer is shown as a list of objects that open in this editor. */
  function whereUsed(o) {
    fetch('../u5admin/localize.php?name=' + encodeURIComponent(o.name), { credentials: 'same-origin' })
      .then(function (r) { return r.arrayBuffer(); }).then(function (b) {
        var doc = new DOMParser().parseFromString(new TextDecoder('windows-1252').decode(b), 'text/html');
        if (!doc.querySelector('h1')) throw new Error(t('uploadNoForm'));
        var names = [].map.call(doc.querySelectorAll('[id^="o_"]'), function (e) { return e.id.slice(2); }).filter(function (n, i, a) { return n && a.indexOf(n) === i; });
        var body = h('div', { id: 'whereused' });
        if (!names.length) body.appendChild(h('p', { class: 'muted', text: t('usedNowhere') }));
        else body.appendChild(h('ul', { class: 'steps' }, names.map(function (n) {
          var known = (S.objects || []).filter(function (x) { return x.name === n; })[0];
          var type = known ? t((TYPES.filter(function (x) { return x[0] === known.typ; })[0] || ['', 'special'])[1]) : '';
          return h('li', {}, h('b', {}, h('a', { href: './?edit=' + encodeURIComponent(n), text: n })), h('i', { text: type }), h('span', { text: known && known.title ? known.title : '' }));
        })));
        dialog(t('usedIn', { n: o.name }), body);
      }).catch(function (e) { toast(String(e.message || e), true); });
  }
  /* Removes one file of an object, through the classic handler (deletefile.php), after a question. */
  function deleteFile(o, file) {
    dialog(t('deleteFile'), t('deleteFileAsk', { f: file }), [{ label: t('cancel') }, { label: t('deleteFile'), danger: true, action: function () {
      fetch('../u5admin/' + (o.typ === 'a' ? 'deletefilea.php' : 'deletefile.php') + '?name=' + encodeURIComponent(o.name) + '&f=' + encodeURIComponent(file) + '&typ=' + encodeURIComponent(o.typ), { credentials: 'same-origin' })
        .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.text(); })
        .then(function () { toast(t('fileDeleted')); return openObject(o.name, S.slot); }).catch(function (e) { toast(String(e.message || e), true); });
    } }]);
  }
  /* Upload in place. The files go to the upload handlers of the classic backend (sendfile2.php, sendfilea2.php):
     one set of rules for file names per language, allowed extensions, conversion to JPG, versions and access. */
  function uploadZone(o) {
    var album = o.typ === 'a', images = album || o.typ === 'i';
    var pick = h('input', { type: 'file', id: 'uploadfile', style: 'display:none' }); if (album) pick.multiple = true; if (images) pick.accept = 'image/jpeg,image/png,image/gif,image/webp,image/bmp,image/avif';
    var lang = h('select', { id: 'uploadlang', title: t('uploadLang') }, langs().map(function (l, i) { return h('option', { value: l.code, text: l.code.toUpperCase() + (i ? '' : ' · ' + t('uploadMain')) }); }));
    var status = h('span', { id: 'uploadstatus', class: 'muted' });
    var zone = h('div', { class: 'dropzone', id: 'dropzone' }, h('button', { id: 'uploadpick', text: t(album ? 'uploadPickMany' : 'uploadPick'), onclick: function () { pick.click(); } }),
      album ? null : lang, h('span', { class: 'muted', text: ' ' + t('uploadDrop') + ' ' }), status, pick);
    function send(files) {
      if (!files || !files.length) return;
      var list = album ? [].slice.call(files) : [files[0]];
      var form = album ? 'sendfilea.php?name=' + encodeURIComponent(o.name) + '&typ=a' : 'sendfile.php?name=' + encodeURIComponent(o.name) + '&l=_' + encodeURIComponent(lang.value) + '&typ=' + o.typ;
      zone.classList.add('busy'); status.textContent = t('uploading');
      var cp = function (r) { return r.arrayBuffer().then(function (b) { return new TextDecoder('windows-1252').decode(b); }); };
      fetch('../u5admin/' + form, { credentials: 'same-origin' }).then(cp).then(function (html) {
        var f = new DOMParser().parseFromString(html, 'text/html').querySelector('form[name=form1]'); if (!f) throw new Error(t('uploadNoForm'));
        var data = new FormData(); [].forEach.call(f.querySelectorAll('input[type=hidden]'), function (i) { data.append(i.name, i.value); });
        list.forEach(function (file) { data.append(album ? 'userfile[]' : 'userfile', file, file.name); });
        return fetch('../u5admin/' + f.getAttribute('action'), { method: 'POST', body: data, credentials: 'same-origin' }).then(cp);
      }).then(function (html) {
        var said = []; html.replace(/alert\((["'])((?:\\.|(?!\1).)*)\1\)/g, function (m, q, text) { said.push(text.replace(/\\n/g, ' ').replace(/\\(.)/g, '$1')); return m; });
        var ok = html.indexOf('<b>ok</b>') >= 0 || html.indexOf('done.php?n=uploaded') >= 0;
        toast(said.length ? said.join(' ') : t(ok ? 'uploaded' : 'uploadFailed'), !ok || said.length > 0);
        var again = openObject(o.name, S.slot); if (!again) { zone.classList.remove('busy'); status.textContent = ''; }
        return again;
      }).catch(function (e) { zone.classList.remove('busy'); status.textContent = ''; toast(String(e.message || e), true); });
    }
    pick.onchange = function () { send(pick.files); };
    zone.ondragover = function (e) { e.preventDefault(); zone.classList.add('over'); };
    zone.ondragleave = function () { zone.classList.remove('over'); };
    zone.ondrop = function (e) { e.preventDefault(); zone.classList.remove('over'); send(e.dataTransfer.files); };
    return zone;
  }
  function classicDialog(path) {
    var w = window.open('../u5admin/' + path, '_blank', 'toolbar=0,location=0,status=1,menubar=0,scrollbars=1,resizable=1,width=820,height=900');
    if (!w) return;
    var name = S.cur && S.cur.name, timer = setInterval(function () {
      if (!w.closed) return; clearInterval(timer);
      loadList().then(function () { if (name && !S.dirty) { var still = S.objects.some(function (x) { return x.name === name; }); if (still) openObject(name); else { S.cur = null; renderEditor(); } } });
    }, 600);
  }
  // Rename and Copy are the classic transactions (files, references, histories, recovery); the dialog is NG's.
  function classicTransaction(kind, old, fields) {
    var base = '../u5admin/' + kind;
    return fetch(base + '.php?name=' + encodeURIComponent(old), { credentials: 'same-origin' }).then(function (r) { return r.text(); }).then(function (page) {
      var m = /name="u5scrtytknfrfrms"[^>]*value="([0-9a-f]+)"/.exec(page);
      if (!m) return { ok: false, error: t('noAnswer') };
      var body = new URLSearchParams(fields); body.set('u5scrtytknfrfrms', m[1]);
      return fetch(base + '2.php?name=' + encodeURIComponent(old), { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: body.toString() })
        .then(function (r) { return r.text().then(function (text) {
          var done = kind === 'rename' ? /references and history have completed/.test(text) : text.indexOf('<!--ok -->') >= 0 && text.indexOf('ERROR') < 0;
          if (r.ok && done) return { ok: true };
          var why = /<h1>[^<]*<\/h1>\s*<p>([^<]+)<\/p>/.exec(text) || /alert\("([^"]+)"\)/.exec(text);
          return { ok: false, error: why ? why[1].replace(/&[a-z]+;/g, ' ') : t('noAnswer') };
        }); });
    }).catch(function () { return { ok: false, error: t('noAnswer') }; });
  }
  function renameOrCopy(o, copy) {
    var name = h('input', { type: 'text', id: 'newname', maxlength: '20', pattern: '[a-z0-9!]{4,20}', autocapitalize: 'off', spellcheck: 'false', value: o.name });
    name.addEventListener('input', function () { var v = name.value.toLowerCase().replace(/[^a-z0-9!]/g, ''); if (v !== name.value) name.value = v; });
    var links = h('input', { type: 'checkbox', id: 'renamelinks' }); links.checked = true;
    var note = h('p', { class: 'muted', id: 'renamenote', text: t(copy ? 'copyHelp' : 'renameHelp') });
    var form = h('div', { class: 'form' }, h('label', {}, h('span', { text: t('newName') }), name, h('small', { text: t('nameHelp') })));
    if (!copy) form.appendChild(h('label', { class: 'check' }, links, h('span', { text: ' ' + t('renameLinks') })));
    form.appendChild(note);
    // Rehearsal: while the new name is typed, say what the rename will do, counted by the rename's own code. Nothing is changed.
    // The rename takes the mark of the rehearsal shown along; if the site has changed since, it begins nothing and the dialog says what differs.
    var rehearsal = h('div', { id: 'rehearsal', hidden: true }), rehTimer = 0, rehAsked = '', shown = null;
    var rehKey = function () { return name.value + '|' + links.checked; };
    var rehApplies = function () { var to = name.value; return !copy && to.length >= 4 && to !== o.name && to.indexOf('!', 1) < 0; };
    function rehShow(r, to, key, before) {
      var list = h('ul', { class: 'rehearsal' }), say = function (text, cls, id) { list.appendChild(h('li', { class: cls || '', 'data-is': id, text: text })); };
      var some = function (a) { return a.slice(0, 6).join(', ') + (a.length > 6 ? t('rehMore', { n: a.length - 6 }) : ''); };
      rehearsal.innerHTML = '';
      if (before) {   // what differs from the rehearsal the editor had read
        var diff = h('ul', { class: 'rehearsal stale' }), told = 0, tell = function (text, id) { told++; diff.appendChild(h('li', { class: 'bad', 'data-is': id, text: text })); };
        var was = before.pages || [], now = r.pages || [];
        now.filter(function (x) { return was.indexOf(x) < 0; }).forEach(function (x) { tell(t('rehNowNames', { n: x }), 'stale-new'); });
        was.filter(function (x) { return now.indexOf(x) < 0; }).forEach(function (x) { tell(t('rehNoLonger', { n: x }), 'stale-gone'); });
        if ((before.records || 0) !== (r.records || 0)) tell(t('rehCount', { what: t('rehWhatRecords'), a: before.records || 0, b: r.records || 0 }), 'stale-records');
        if ((before.files || 0) !== (r.files || 0)) tell(t('rehCount', { what: t('rehWhatFiles'), a: before.files || 0, b: r.files || 0 }), 'stale-files');
        if (!told || !!before.refused !== !!r.refused || before.leads !== r.leads || before.opened !== r.opened || (before.adopted || []).join() !== (r.adopted || []).join() || JSON.stringify(before.adoptedThen || []) !== JSON.stringify(r.adoptedThen || [])) tell(t(told ? 'rehOther' : 'rehOtherOnly'), 'stale-other');
        rehearsal.appendChild(h('p', { class: 'bad', id: 'rehstale', text: t('rehStale') })); rehearsal.appendChild(diff);
      }
      if (r.refused) say(t('rehRefused', { m: r.refused }), 'bad', 'refused');
      else if (r.code) say(t('rehCode'), '', 'code');
      else {
        if (r.opened) say(t('rehOpened'), 'bad', 'opened');
        if (r.leads) say(t('rehLeads', { b: to, t: r.leads }), 'bad', 'leads');
        if (r.takesBack) say(t('rehBack', { b: to }), '', 'back');
        if ((r.adoptedThen || []).length) say(t('rehThenHead', { a: o.name, d: time(r.adoptedThen[0].since).split(' ')[0] }), 'bad', 'thenhead');
        (r.adoptedThen || []).forEach(function (x) {   // one short line per page and language under that heading
          var g = langs().length > 1 && x.lang ? langOf(x.lang) : null;   // on a site with one language, the page is its text
          say(t(g ? 'rehThenIn' : 'rehThen', { p: x.page, g: g ? g.name || g.code : '' })
            + x.items.map(function (i) {   // each wording that was noted, and what became of it: two things can have happened to one text
              return ' ' + i.link + (i.noted > 1 ? ' (×' + i.noted + ')' : '') + ': '
                + (i.then > i.noted ? t('rehThenTwin', { k: i.then, m: i.now }) : i.now > i.noted ? t('rehThenLater', { m: i.now }) : !i.now ? t('rehThenGone') : i.now < i.noted ? t('rehThenFewer', { r: i.noted, m: i.now }) : t('rehThenThere')) + '.';
            }).join('')
            + t('rehThenN', { n: x.now }), 'bad sub', 'then');
        });
        if (r.adopted && r.adopted.length) say(t(r.adopted.length === 1 ? 'rehAdopted1' : 'rehAdoptedN', { n: r.adopted.length, b: to, l: some(r.adopted) }), '', 'adopted');
        if (r.links) say(r.pages.length ? t(r.pages.length === 1 ? 'rehPages1' : 'rehPagesN', { n: r.pages.length, l: some(r.pages) }) : t('rehPages0'), '', 'pages');
        else say(r.named.length ? t(r.named.length === 1 ? 'rehNamed1' : 'rehNamedN', { n: r.named.length, l: some(r.named) }) : t('rehPages0'), '', 'named');
        if (r.links && (r.pages.length || !r.typed)) say(t(r.typed ? 'rehTyped' : 'rehTypedNot'), 'muted', 'typed');
        if (r.templates.length) say(t('rehTemplates', { l: some(r.templates) }), '', 'templates');
        if (r.records) say(t(r.records === 1 ? 'rehRecords1' : 'rehRecordsN', { n: r.records }), '', 'records');
        if (r.form) say(t('rehForm'), 'muted', 'form');
        if (r.files) say(t(r.files === 1 ? 'rehFiles1' : 'rehFilesN', { n: r.files }), '', 'files');
        if (!r.takesBack || r.oldNames.length) say(t('rehAddress', { a: o.name, b: to }), '', 'address');
        if (r.oldNames.length) say(t('rehOld', { l: some(r.oldNames), b: to }), '', 'old');
      }
      rehearsal.appendChild(h('p', { class: 'muted', text: t('rehTitle') })); rehearsal.appendChild(list);
      rehearsal.setAttribute('data-for', to); rehearsal.hidden = false;
      shown = { key: key, r: r };
    }
    function rehFetch(before) {   // the rehearsal for what is typed now, shown; resolves with it
      var to = name.value, key = rehKey();
      rehAsked = key;
      return api('renamerehearse', { name: o.name, to: to, links: links.checked ? 'yes' : 'no' }).then(function (r) {
        if (key !== rehAsked || !r.ok) return null;
        rehShow(r, to, key, before); return r;
      });
    }
    function rehearse() {
      clearTimeout(rehTimer);
      if (!rehApplies()) { rehAsked = ''; shown = null; rehearsal.hidden = true; return; }
      if (rehKey() === rehAsked) return;
      shown = null;
      rehTimer = setTimeout(function () { if (rehApplies()) rehFetch(null); }, 300);
    }
    if (!copy) { form.appendChild(rehearsal); name.addEventListener('input', rehearse); links.addEventListener('change', rehearse); }
    var busy = false, dlg = dialog(t(copy ? 'copyOf' : 'renameOf', { n: o.name }), form, [{ label: t('cancel'), action: function () { return !busy; } }, { label: t(copy ? 'copyDo' : 'renameDo'), primary: true, action: function () {
      var to = name.value;
      if (busy) return false;
      if (to.length < 4 || to === o.name || to.indexOf('!', 1) >= 0) { note.textContent = t('nameOther'); note.className = 'bad'; return false; }
      busy = true; note.className = 'muted'; note.textContent = t('working');
      clearTimeout(rehTimer);
      api('object', { name: to }).then(function (r) {
        if (r.ok) return { ok: false, before: true, error: t('nameTaken', { n: to }) };
        if (copy) return classicTransaction('copy', o.name, { name: to, go: 'no' });
        // A rename goes with the mark of the rehearsal the editor has read. Pressed before the rehearsal was there, it is
        // fetched first; a warning in it is never passed over unread.
        var ready = shown && shown.key === rehKey() ? Promise.resolve(shown.r) : rehFetch(null).then(function (x) { return x && (x.refused || x.leads || x.opened || (x.adoptedThen || []).length) ? { unread: true } : x; });
        return ready.then(function (seen) {
          if (seen && seen.unread) return { ok: false, before: true, error: t('rehLook') };
          var fields = { name: to, ulinks: links.checked ? 'yes' : 'no' };
          if (seen && seen.mark) fields.rehearsed = seen.mark;
          return classicTransaction('rename', o.name, fields).then(function (done) {
            if (done.ok || !seen || !/changed since this rename was rehearsed/.test(done.error || '')) return done;
            // the site changed between the rehearsal and the rename: nothing was begun; show what differs
            return rehFetch(seen).then(function () { return { ok: false, before: true, error: '' }; });
          });
        });
      }).then(function (r) {
        if (!r.ok) {
          busy = false; note.textContent = r.error; note.className = r.error ? 'bad' : 'muted';
          // a rename that stopped after it began has left its record: say so, and where it is continued
          if (!copy && !r.before) api('renames').then(function (x) {
            if (!x.ok || !x.plans.some(function (pl) { return pl.old === o.name && pl.new === to; })) return;
            note.textContent = r.error + ' ' + t('renameStopped');
            note.appendChild(document.createTextNode(' ')); note.appendChild(h('button', { id: 'renametosystem', text: t('system'), onclick: function () { dlg.close(); S.view = 'system'; shell(); } }));
          });
          return;
        }
        return api('carrysource', null, { from: o.name, to: to, copy: copy }).then(function () {
          busy = false; dlg.close(); toast(t(copy ? 'copied' : 'renamed', { a: o.name, b: to }));
          loadList().then(function () { openObject(to); });
        });
      });
      return false;
    } }]);
    name.select();
  }
  function moreMenu() {
    var o = S.cur, wrap = h('span', { class: 'menu' }), list = h('div', { class: 'menu-list', hidden: true });
    function item(label, fn, cls) { list.appendChild(h('button', { class: cls || '', text: label, onclick: function () { list.hidden = true; fn(); } })); }
    if (o.typ !== 'p' && o.typ !== 'c' && o.typ !== 'e' && o.typ !== 'y') item(t('upload'), function () { classicDialog('upload.php?name=' + encodeURIComponent(o.name) + '&typ=' + o.typ); });
    item(t('rename'), function () { if (S.dirty) return toast(t('saveFirst'), true); renameOrCopy(o, false); });
    item(t('copy'), function () { if (S.dirty) return toast(t('saveFirst'), true); renameOrCopy(o, true); });
    item(t('whereused'), function () { whereUsed(o); });
    if (o.typ === 'p' && !o.home && !o.archived && S.boot.may.homepage) item(t('makeHome'), function () {
      if (S.dirty) return toast(t('saveFirst'), true);
      dialog(t('makeHome'), t('makeHomeConfirm', { name: o.name }), [{ label: t('cancel') }, { label: t('makeHome'), primary: true, action: function () {
        api('homepage', null, { name: o.name }).then(function (r) { if (!r.ok) return toast(r.error, true); toast(t('home') + ' · ' + o.name); loadList().then(function () { openObject(o.name); }); });
      } }]);
    });
    if (S.boot.may.archive) item(o.archived ? t('unarchive') : t('archive'), function () { api('archive', null, { name: o.name }).then(function (r) { if (!r.ok) return toast(r.error, true); S.dirty = false; loadList().then(function () { openObject(o.name); }); }); });
    item(t('del'), function () {
      dialog(t('del'), t('delConfirm', { name: o.name }), [{ label: t('cancel') }, { label: t('del').replace('…', ''), danger: true, action: function () {
        api('delete', null, { name: o.name }).then(function (r) { if (!r.ok) return toast(r.error, true); S.cur = null; S.dirty = false; try { history.replaceState(null, '', './'); } catch (e) {} loadList(); renderEditor(); });
      } }]);
    }, 'danger');
    wrap.appendChild(h('button', { text: t('more') + ' ▾', onclick: function (e) { e.stopPropagation(); list.hidden = !list.hidden; } }));
    wrap.appendChild(list);
    document.addEventListener('click', function () { list.hidden = true; });
    return wrap;
  }

  // ---- preview
  /* Desktop: a 1280px page scaled to the pane. Mobile: 390px. 1:1: the pane's own width. */
  function fitPreview() {
    var f = document.getElementById('u5preview'), stage = document.getElementById('pvstage'); if (!f || !stage) return;
    var w = stage.clientWidth, hgt = stage.clientHeight, target = S.pv === 'desktop' ? 1280 : S.pv === 'mobile' ? 390 : S.pv === 'tablet' ? 820 : w;
    var scale = Math.min(1, w / target);
    f.style.width = target + 'px'; f.style.height = Math.round(hgt / scale) + 'px';
    f.style.transform = scale < 1 ? 'scale(' + scale + ')' : 'none';
    f.style.marginLeft = target < w ? Math.round((w - target) / 2) + 'px' : '0';
  }
  window.addEventListener('resize', fitPreview);

  /* What is wider than the window of a page? Elements of the content that stick out, or a page that scrolls sideways.
     An element inside a frame that scrolls by itself (a wide table, an album) is fine. */
  function sticksOut(win) {
    var doc = win.document, vw = doc.documentElement.clientWidth, out = [];
    if (doc.documentElement.scrollWidth > vw + 1) out.push({ what: t('fitPage'), by: doc.documentElement.scrollWidth - vw });
    [].forEach.call(doc.querySelectorAll('#content *'), function (el) {
      if (out.length > 4) return;
      var cs = win.getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden' || cs.position === 'fixed') return;
      var r = el.getBoundingClientRect(); if (!r.width || !r.height || (r.right <= vw + 1 && r.left >= -1)) return;
      for (var p = el.parentElement; p && p !== doc.body; p = p.parentElement) { var o = win.getComputedStyle(p).overflowX; if (o === 'auto' || o === 'scroll' || o === 'hidden') return; }
      if (out.some(function (x) { return x.el && x.el.contains(el); })) return;
      out.push({ el: el, what: el.tagName.toLowerCase() + (el.id ? '#' + el.id : el.className && typeof el.className === 'string' ? '.' + el.className.split(' ')[0] : ''), by: Math.round(Math.max(r.right - vw, -r.left)) });
    });
    return out.map(function (x) { return x.what + ' (+' + x.by + 'px)'; });
  }
  /* Below the preview buttons: does the page as it is being edited fit the phone or tablet width? */
  function fitHint() {
    var f = document.getElementById('u5preview'), hint = document.getElementById('pvfit'); if (!f || !hint) return;
    hint.textContent = ''; hint.className = 'pv-fit';
    if (S.pv !== 'mobile' && S.pv !== 'tablet') return;
    try {
      var w = f.contentWindow.document.documentElement.clientWidth, out = sticksOut(f.contentWindow);
      hint.textContent = out.length ? t('fitBad', { w: w, what: out.join(', ') }) : t('fitOk', { w: w });
      hint.className = 'pv-fit ' + (out.length ? 'warn' : 'ok');
    } catch (e) {}
  }
  /* System: what the site's classic mobile script contains, read live by the update's translator. */
  function scriptReport(a) {
    var box = h('div', { id: 'scriptreport' }); if (!a) return box;
    var line = h('p', { class: 'muted' }, h('span', { text: (a.stock ? t('scriptStock', { th: a.threshold }) : t('scriptOwn', { r: a.rules, th: a.threshold })) + ' ' }));
    if (S.boot.admin) line.appendChild(h('button', { id: 'retranslate', class: 'small', text: t('retranslate'), onclick: function () { if (!window.confirm(t('retranslateAsk'))) return; api('retranslate', null, {}).then(function (x) { toast(x.ok ? t('saved') : x.error, !x.ok); S.view = 'system'; shell(); }); } }));
    box.appendChild(line);
    [['dropped', 'scriptDropped', 'skipped'], ['unknown', 'scriptUnknown', 'warning']].forEach(function (x) {
      if (a.stock && x[0] === 'dropped' || !a[x[0]].length) return;
      box.appendChild(h('details', { class: 'script-' + x[0] }, h('summary', { text: t(x[1], { n: a[x[0]].length }) }), h('ul', { class: 'steps' }, a[x[0]].map(function (line) { return h('li', { class: x[2] }, h('span', { text: line })); }))));
    });
    return box;
  }
  /* System: every page in a hidden window of 360 or 820 pixels. */
  var fitRun = 0;
  function checkAllPages(box, width) {
    width = width || 360;
    var run = ++fitRun, pages = (S.objects || []).filter(function (o) { return o.typ === 'p' && !o.archived; }), lang = langs()[0].code, bad = [], i = 0;
    var frame = h('iframe', { style: 'position:absolute;left:-9999px;top:0;width:' + width + 'px;height:' + (width > 500 ? 1100 : 740) + 'px;border:0', title: 'fit check', 'aria-hidden': 'true', tabindex: '-1' });
    var status = h('p', { id: 'fitstatus', class: 'muted' }), list = h('ul', { id: 'fitlist', class: 'steps' });
    box.innerHTML = ''; box.appendChild(status); box.appendChild(list); document.body.appendChild(frame);
    function finish() { frame.remove(); status.id = 'fitresult'; status.textContent = t(bad.length ? 'fitDone' : 'fitAllOk', { m: i, bad: bad.length, w: width }); status.className = bad.length ? '' : 'muted'; }
    function next() {
      if (run !== fitRun || i >= pages.length) { finish(); return; }
      var o = pages[i++], done = false; status.textContent = t('fitRunning', { n: i, m: pages.length });
      function settle() {
        if (done) return; done = true;
        var out = []; try { if (!frame.contentWindow.document.getElementById('nevermobile')) out = sticksOut(frame.contentWindow); } catch (e) {}
        if (out.length) { bad.push(o.name); list.appendChild(h('li', { class: 'warning' }, h('b', {}, h('a', { href: './?edit=' + encodeURIComponent(o.name), text: o.name })), h('i', { text: width + 'px' }), h('span', { text: out.join(', ') }))); }
        next();
      }
      frame.onload = function () { setTimeout(settle, 120); };
      setTimeout(settle, 8000);
      frame.src = '../index.php?c=' + encodeURIComponent(o.name) + '&l=' + encodeURIComponent(lang) + '&u5fit=' + run;
    }
    next();
  }
  var previewTimer;
  function schedulePreview(ms) { clearTimeout(previewTimer); previewTimer = setTimeout(doPreview, ms === undefined ? 700 : ms); }
  /* Sends the object as it stands in the editor to preview.php, into the frame with the given name. */
  function postPreview(target) {
    var form = h('form', { method: 'post', action: 'preview.php', target: target, style: 'display:none' });
    function add(k, v) { form.appendChild(h('input', { type: 'hidden', name: k, value: v })); }
    add('token', BOOT.token); add('name', S.cur.name); add('l', langOf(S.slot).code); add('classic', Object.keys(S.classic).join(','));
    ['content', 'title', 'desc', 'key'].forEach(function (f) { for (var i = 1; i <= 5; i++) add(f + '_' + i, S.cur.fields[f + '_' + i] || ''); });
    document.body.appendChild(form); form.submit(); form.remove();
  }
  function doPreview() {
    var frame = document.getElementById('u5preview'); if (!frame || !S.cur) return;
    syncVisual();
    var y = 0; try { y = frame.contentWindow.scrollY || 0; } catch (e) {}
    frame.onload = function () { try { frame.contentWindow.scrollTo(0, y); } catch (e) {} bindPreview(frame); setTimeout(fitHint, 150); };
    postPreview('u5preview');
  }

  // ---- preview and source point at each other
  function plainText(s) { return String(s).replace(/\u00ad/g, '').replace(/\s+/g, ' '); }
  /* A click in the preview selects the same words in the source. */
  function bindPreview(frame) {
    var doc; try { doc = frame.contentWindow.document; } catch (e) { return; }
    if (!doc || !doc.body || doc.u5bound) return; doc.u5bound = true;
    doc.addEventListener('click', function (e) {
      var ta = document.getElementById('code'); if (!ta || S.mode !== 'code') return;
      var src = ta.value, found = null, el = e.target;
      // a picture or another object: its name is in an address
      var holder = el.closest ? el.closest('img, a[href], iframe, video, audio') : null;
      var node = null, offset = 0;
      if (doc.caretRangeFromPoint) { var r = doc.caretRangeFromPoint(e.clientX, e.clientY); if (r) { node = r.startContainer; offset = r.startOffset; } }
      else if (doc.caretPositionFromPoint) { var cp = doc.caretPositionFromPoint(e.clientX, e.clientY); if (cp) { node = cp.offsetNode; offset = cp.offset; } }
      if (node && node.nodeType === 3 && plainText(node.nodeValue).trim().length >= 2 && !(holder && holder.tagName === 'IMG')) {
        var text = node.nodeValue.replace(/\u00ad/g, ''), from = offset, to = offset;
        while (from > 0 && /[^\s]/.test(text[from - 1])) from--;
        while (to < text.length && /[^\s]/.test(text[to])) to++;
        var word = text.slice(from, to), tries = [], a = from, b = to, k;
        for (k = 0; k < 4; k++) {       // the word with more and more of its neighbours, longest first
          while (a > 0 && /\s/.test(text[a - 1])) a--; while (a > 0 && /[^\s]/.test(text[a - 1])) a--;
          while (b < text.length && /\s/.test(text[b])) b++; while (b < text.length && /[^\s]/.test(text[b])) b++;
          tries.unshift([text.slice(a, b), from - a]);
        }
        tries.push([word, 0]);
        var where = el.getBoundingClientRect ? (el.getBoundingClientRect().top + frame.contentWindow.scrollY) / Math.max(1, doc.documentElement.scrollHeight) : 0;
        for (k = 0; k < tries.length && !found; k++) {
          var needle = tries[k][0]; if (needle.trim().length < 2) continue;
          var hits = [], at = src.indexOf(needle);
          while (at >= 0 && hits.length < 200) { hits.push(at); at = src.indexOf(needle, at + 1); }
          if (!hits.length) continue;
          hits.sort(function (x, y) { return Math.abs(x / src.length - where) - Math.abs(y / src.length - where); });
          found = [hits[0] + tries[k][1], hits[0] + tries[k][1] + word.length];
        }
      }
      if (!found && holder) {
        var address = holder.getAttribute('src') || holder.getAttribute('href') || '', names = S.objects.map(function (o) { return o.name; }).sort(function (x, y) { return y.length - x.length; });
        for (var i = 0; i < names.length && !found; i++) {
          if (address.indexOf('/' + names[i] + '/') < 0 && address.indexOf('c=' + names[i] + '&') < 0 && address.indexOf('c=' + encodeURIComponent(names[i]) + '&') < 0) continue;
          var m = new RegExp('!?\\[\\[?[^\\[\\]\\n]*' + names[i].replace(/[!]/g, '\\$&') + '[^\\[\\]\\n]*\\]\\]?').exec(src);
          if (m) found = [m.index, m.index + m[0].length];
        }
      }
      if (!found) return;
      ta.focus(); ta.setSelectionRange(found[0], found[0]); ta.blur(); ta.focus(); ta.setSelectionRange(found[0], found[1]);
      ta.dataset.jump = String(Date.now());
    }, false);
  }
  /* The place of the cursor in the source is shown in the preview. */
  var caretTimer;
  function showCaretInPreview() {
    clearTimeout(caretTimer);
    caretTimer = setTimeout(function () {
      var ta = document.getElementById('code'), frame = document.getElementById('u5preview'); if (!ta || !frame || S.mode !== 'code') return;
      if (ta.dataset.jump && Date.now() - parseInt(ta.dataset.jump, 10) < 600) return;       // the cursor was just put there by a click in the preview
      var doc; try { doc = frame.contentWindow.document; } catch (e) { return; }
      if (!doc || !doc.body) return;
      var v = ta.value, pos = ta.selectionStart, ls = v.lastIndexOf('\n', pos - 1) + 1, le = v.indexOf('\n', pos); if (le < 0) le = v.length;
      var line = v.slice(ls, le), col = pos - ls, parts = [], re = /[^*\[\]()|`_=~^#:{}<>\\"!]+/g, m;
      while ((m = re.exec(line))) parts.push([m.index, plainText(m[0]).trim()]);
      parts = parts.filter(function (x) { return x[1].length >= 3; });
      if (!parts.length) return;
      parts.sort(function (x, y) { return Math.abs(x[0] - col) - Math.abs(y[0] - col); });
      var needle = parts[0][1], root = doc.getElementById('content') || doc.body, walker = doc.createTreeWalker(root, NodeFilter.SHOW_TEXT, null), n, hits = [];
      while ((n = walker.nextNode()) && hits.length < 200) { var i = plainText(n.nodeValue).indexOf(needle.slice(0, 40)); if (i >= 0 && n.parentNode && n.parentNode.offsetParent !== null) hits.push(n); }
      if (!hits.length) return;
      var where = pos / Math.max(1, v.length), H = Math.max(1, doc.documentElement.scrollHeight), win = frame.contentWindow;
      var top = function (node) { var r = doc.createRange(); r.selectNodeContents(node); return r.getBoundingClientRect().top + win.scrollY; };
      hits.sort(function (x, y) { return Math.abs(top(x) / H - where) - Math.abs(top(y) / H - where); });
      var range = doc.createRange(); range.selectNodeContents(hits[0]);
      var box = range.getBoundingClientRect(), y = box.top + win.scrollY;
      if (box.top < 0 || box.bottom > win.innerHeight) win.scrollTo({ top: Math.max(0, y - win.innerHeight / 3), behavior: 'auto' });
      var old = doc.getElementById('u5ng-here'); if (old) old.remove();
      var mark = doc.createElement('div'); mark.id = 'u5ng-here';
      mark.style.cssText = 'position:absolute;z-index:2147483000;pointer-events:none;left:' + Math.max(0, box.left + win.scrollX - 8) + 'px;top:' + y + 'px;width:4px;height:' + Math.max(12, box.height) + 'px;background:#0b6e4f;border-radius:2px;opacity:.85;transition:opacity .6s';
      doc.body.appendChild(mark);
      setTimeout(function () { mark.style.opacity = '0'; }, 900); setTimeout(function () { if (mark.parentNode) mark.remove(); }, 1600);
    }, 220);
  }

  // ---- a picture dropped on the source or pasted into it becomes an image object
  function uploadFile(name, typ, langCode, file) {
    var cp = function (r) { return r.arrayBuffer().then(function (b) { return new TextDecoder('windows-1252').decode(b); }); };
    return fetch('../u5admin/sendfile.php?name=' + encodeURIComponent(name) + '&l=_' + encodeURIComponent(langCode) + '&typ=' + typ, { credentials: 'same-origin' }).then(cp).then(function (html) {
      var f = new DOMParser().parseFromString(html, 'text/html').querySelector('form[name=form1]'); if (!f) throw new Error(t('uploadNoForm'));
      var data = new FormData(); [].forEach.call(f.querySelectorAll('input[type=hidden]'), function (i) { data.append(i.name, i.value); });
      data.append('userfile', file, file.name);
      return fetch('../u5admin/' + f.getAttribute('action'), { method: 'POST', body: data, credentials: 'same-origin' }).then(cp);
    }).then(function (html) { return html.indexOf('<b>ok</b>') >= 0 || html.indexOf('done.php?n=uploaded') >= 0; });
  }
  function pictureIntoText(file) {
    if (!file || !/^image\/(jpeg|png|gif|webp|bmp|avif)$/.test(file.type)) return false;
    var base = (file.name || '').replace(/\.[^.]*$/, '').toLowerCase().replace(/[^a-z0-9]+/g, '').slice(0, 14);
    if (base.length < 4 || /^image\d*$/.test(base)) base = 'bild';
    var taken = {}; S.objects.forEach(function (o) { taken[o.name] = 1; });
    var name = base, n = 2; while (taken[name] || name.length < 4) name = base + (n++);
    toast(t('picUploading', { name: name }));
    api('create', null, { name: name, typ: 'i' }).then(function (r) {
      if (!r.ok) { toast(r.error || t('uploadFailed'), true); return; }
      return uploadFile(name, 'i', langs()[0].code, file).then(function (ok) {
        if (!ok) { toast(t('uploadFailed'), true); api('delete', null, { name: name }).then(loadList); return; }      // no empty object is left behind
        insertText(ngSite() ? '![[' + name + ']]' : '[' + name + ']');
        toast(t('picDone', { name: name })); loadList(); schedulePreview(300);
      });
    }).catch(function (e) { toast(String(e.message || e), true); });
    return true;
  }
  /* The page as it stands in the editor in three windows side by side: phone, tablet, desktop. */
  function allWidths() {
    if (!S.cur || document.getElementById('allwidths')) return;
    syncVisual();
    var sizes = [[390, t('pvMobile')], [820, t('pvTablet')], [1280, t('pvDesktop')]], gap = 16;
    var avail = window.innerWidth - gap * (sizes.length + 1), availH = window.innerHeight - 96;
    var scale = Math.min(1, avail / sizes.reduce(function (a, x) { return a + x[0]; }, 0));
    function close() { document.removeEventListener('keydown', esc); layer.remove(); }
    function esc(e) { if (e.key === 'Escape') close(); }
    var layer = h('div', { id: 'allwidths', role: 'dialog', 'aria-modal': 'true', 'aria-label': t('pvAll') },
      h('div', { class: 'aw-head' }, h('b', { text: S.cur.name + ' · ' + t('pvAll') }), h('span', { class: 'spacer' }), h('button', { id: 'aw-close', text: t('close'), onclick: close })),
      h('div', { class: 'aw-row', style: 'gap:' + gap + 'px;padding:0 ' + gap + 'px' }, sizes.map(function (x, i) {
        var hint = h('span', { class: 'pv-fit', id: 'aw-fit' + x[0] });
        var frame = h('iframe', { name: 'u5aw' + i, id: 'u5aw' + x[0], title: x[1] + ' ' + x[0] + 'px', style: 'width:' + x[0] + 'px;height:' + Math.round(availH / scale) + 'px;transform:scale(' + scale + ');transform-origin:0 0;border:0;background:#fff' });
        frame.onload = function () { setTimeout(function () { try { var d = frame.contentWindow.document; if (frame.contentWindow.location.href === 'about:blank' || !d.body || !d.body.children.length) return; var out = x[0] < 1000 ? sticksOut(frame.contentWindow) : []; if (x[0] < 1000) { hint.textContent = out.length ? t('fitBad', { w: x[0], what: out.join(', ') }) : t('fitOk', { w: x[0] }); hint.className = 'pv-fit ' + (out.length ? 'warn' : 'ok'); } } catch (e) {} }, 200); };
        return h('div', { class: 'aw-col', style: 'width:' + Math.round(x[0] * scale) + 'px' }, h('div', { class: 'aw-label' }, h('b', { text: x[1] }), h('span', { class: 'muted', text: ' ' + x[0] + 'px' }), hint),
          h('div', { class: 'aw-frame', style: 'height:' + availH + 'px' }, frame));
      })));
    document.body.appendChild(layer); document.addEventListener('keydown', esc);
    sizes.forEach(function (x, i) { postPreview('u5aw' + i); });
    document.getElementById('aw-close').focus();
  }

  // ---- save
  function changed() {
    var out = {}, k;
    for (k in S.cur.fields) if ((S.cur.fields[k] || '').replace(/\r\n?/g, '\n') !== (S.orig.fields[k] || '').replace(/\r\n?/g, '\n')) out[k] = S.cur.fields[k];
    return out;
  }
  function save(force) {
    if (!S.cur || (!S.dirty && force !== true)) return;
    syncVisual();
    var body = { name: S.cur.name, lastmut: S.cur.lastmut, fields: changed(), classic: Object.keys(S.classic) };
    if (S.cur.hidden !== S.orig.hidden) body.hidden = S.cur.hidden;
    if ((S.cur.logins || '').replace(/\r\n?/g, '\n') !== (S.orig.logins || '').replace(/\r\n?/g, '\n')) body.logins = S.cur.logins;
    if (force === true) body.force = true;
    var st = document.getElementById('savestate'); if (st) st.textContent = t('saving');
    return api('save', null, body).then(function (r) {
      if (r.ok) {
        S.cur.lastmut = r.lastmut; S.orig = JSON.parse(JSON.stringify(S.cur)); S.savedAt = Math.floor(Date.now() / 1000); setDirty(false); toast(r.tookOver ? t('fwdTook', { n: S.cur.name, t: r.tookOver }) : t('saved') + ' · ' + S.cur.name);
        if (r.tookOver) { S.cur.forwards = null; S.orig.forwards = null; }
        if (r.index) { try { fetch('../indexer.php?n=' + encodeURIComponent(S.cur.name), { credentials: 'same-origin' }); } catch (e) {} }
        loadList();
        return;
      }
      setDirty(true);
      if (r.conflict) {
        dialog(t('conflictTitle'), t('conflictText', { op: r.operator, time: time(r.lastmut) }), [
          { label: t('keepEditing') },
          { label: t('loadTheirs'), action: function () { S.dirty = false; openObject(S.cur.name); } },
          { label: t('overwrite'), danger: true, action: function () { S.cur.lastmut = r.lastmut; save(true); } }]);
      } else toast(r.error || t('loadErr'), true);
    });
  }

  // ---- versions with diff
  function diffLines(a, b) {
    a = a.split('\n'); b = b.split('\n');
    var n = a.length, m = b.length, i, j;
    if (n * m > 4000000) return [{ t: '-', s: a.join('\n') }, { t: '+', s: b.join('\n') }];
    var dp = []; for (i = 0; i <= n; i++) { dp.push(new Uint32Array(m + 1)); }
    for (i = n - 1; i >= 0; i--) for (j = m - 1; j >= 0; j--) dp[i][j] = a[i] === b[j] ? dp[i + 1][j + 1] + 1 : Math.max(dp[i + 1][j], dp[i][j + 1]);
    var out = []; i = 0; j = 0;
    while (i < n && j < m) { if (a[i] === b[j]) { out.push({ t: ' ', s: a[i] }); i++; j++; } else if (dp[i + 1][j] >= dp[i][j + 1]) out.push({ t: '-', s: a[i++] }); else out.push({ t: '+', s: b[j++] }); }
    while (i < n) out.push({ t: '-', s: a[i++] }); while (j < m) out.push({ t: '+', s: b[j++] });
    return out;
  }
  function versions() {
    if (!S.cur) return;
    syncVisual();
    var list = h('ul', { class: 'vlist' }), view = h('div', { class: 'vdiff' }), body = h('div', { class: 'vwrap' }, list, view), d;
    api('versions', { name: S.cur.name }).then(function (r) {
      if (!r.ok) { view.textContent = r.error; return; }
      if (!r.versions.length) { view.textContent = t('noVersions'); return; }
      r.versions.forEach(function (v, idx) {
        var li = h('li', { onclick: function () { [].forEach.call(list.children, function (c) { c.className = ''; }); li.className = 'on'; show(v); } }, h('b', { text: time(v.lastmut) }), h('span', { text: ' ' + v.operator }));
        list.appendChild(li); if (idx === 0) li.click();
      });
    });
    function show(v) {
      view.textContent = '…';
      api('version', { name: S.cur.name, lastmut: v.lastmut, operator: v.operator }).then(function (r) {
        if (!r.ok) { view.textContent = r.error; return; }
        var key = S.cur.typ === 'c' ? 'content_1' : fieldKey('content');
        var theirs = (r.fields[key] || '').replace(/\r\n?/g, '\n'), mine = (S.cur.fields[key] || '').replace(/\r\n?/g, '\n');
        view.innerHTML = '';
        view.appendChild(h('div', { class: 'vhead' }, h('span', { text: time(v.lastmut) + ' → ' + t('current') + ' (' + (S.cur.typ === 'c' ? 'code' : langOf(S.slot).code) + ')' }),
          h('button', { class: 'primary small', text: t('restore'), onclick: function () { for (var k in r.fields) S.cur.fields[k] = r.fields[k]; S.classic = {}; setDirty(true); d.close(); S.mode = 'code'; renderEditor(); } })));
        if (theirs === mine) { view.appendChild(h('p', { class: 'muted', text: t('identical') })); return; }
        var pre = h('pre', { class: 'diff' });
        diffLines(theirs, mine).forEach(function (x) { pre.appendChild(h('span', { class: x.t === '+' ? 'add' : x.t === '-' ? 'rem' : '', text: x.t + ' ' + x.s + '\n' })); });
        view.appendChild(pre);
      });
    }
    d = dialog(t('versions') + ' · ' + S.cur.name, body); d.box.classList.add('wide');
  }

  // ---- dialogs: object picker, quick open, new object
  function objectChooser(onPick, title) {
    var input = h('input', { type: 'search', placeholder: t('filter') }), ul = h('ul', { class: 'pick' }), d;
    function fill() {
      var q = input.value.trim().toLowerCase(); ul.innerHTML = '';
      S.objects.filter(function (o) { return !o.archived && o.typ !== 'c' && o.typ !== 's' && (!q || o.name.toLowerCase().indexOf(q) >= 0 || o.title.toLowerCase().indexOf(q) >= 0); }).slice(0, 80).forEach(function (o, i) {
        ul.appendChild(h('li', { class: i === 0 ? 'on' : '', onclick: function () { d.close(); onPick(o); } }, h('b', { class: 'ty', text: o.typ }), o.name, o.title ? h('span', { class: 'o-title', text: o.title }) : null));
      });
    }
    input.addEventListener('input', fill);
    input.addEventListener('keydown', function (e) {
      var on = ul.querySelector('.on'), next;
      if (e.key === 'Enter' && on) { e.preventDefault(); on.click(); }
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); next = on && (e.key === 'ArrowDown' ? on.nextSibling : on.previousSibling); if (next) { on.className = ''; next.className = 'on'; next.scrollIntoView({ block: 'nearest' }); } }
    });
    fill();
    d = dialog(title, h('div', {}, input, ul), [{ label: t('cancel') }]);
    return d;
  }
  function quickOpen() { objectChooser(function (o) { openObject(o.name); }, t('quick')); }
  function pickObject() {
    objectChooser(function (o) {
      var vars = VARIANTS[o.typ] || [['[{name}]', 'Reference']];
      var sel = h('select', {}, vars.map(function (v, i) { return h('option', { value: String(i), text: v[1] + '   ' + v[0].replace('{name}', o.name).replace('{label}', '…') }); }));
      var label = h('input', { type: 'text', value: selText() || (document.getElementById('code') ? document.getElementById('code').value.slice(document.getElementById('code').selectionStart, document.getElementById('code').selectionEnd) : '') || o.title || o.name });
      dialog(o.name, h('div', { class: 'form' }, h('label', {}, h('span', { text: t('variant') }), sel), h('label', {}, h('span', { text: t('label') }), label)),
        [{ label: t('cancel') }, { label: t('insert'), primary: true, action: function () { insertSource(vars[parseInt(sel.value, 10)][0].replace('{name}', o.name).replace('{label}', label.value.replace(/[\[\]]/g, ''))); } }]);
    }, t('insertObject'));
  }
  function newObject() {
    var name = h('input', { type: 'text', maxlength: '20', pattern: '[a-z0-9!]{4,20}', autocapitalize: 'off', spellcheck: 'false' });
    name.addEventListener('input', function () { var v = name.value.toLowerCase().replace(/[^a-z0-9!]/g, ''); if (v !== name.value) name.value = v; });
    var type = h('select', {}, TYPES.filter(function (x) { return x[0] && (x[0] !== 'c' || S.boot.may.css); }).map(function (x) { return h('option', { value: x[0], text: t(x[1]) }); }));
    type.value = S.type && S.type !== 'c' ? S.type : 'p';
    dialog(t('newObj'), h('div', { class: 'form' }, h('label', {}, h('span', { text: t('name') }), name, h('small', { text: t('nameHelp') })), h('label', {}, h('span', { text: t('type') }), type)),
      [{ label: t('cancel') }, { label: t('create'), primary: true, action: function () {
        api('create', null, { name: name.value, typ: type.value }).then(function (r) { if (!r.ok) return toast(r.error, true); toast(r.forwards ? t('fwdCreated', { n: r.name, t: r.forwards }) : t('created') + ' · ' + r.name); loadList().then(function () { openObject(r.name); }); });
      } }]);
  }

  // ------------------------------------------------------------------ form data
  var F = { forms: [], form: null, status: '', rows: [], cols: [], total: 0, q: '', summary: false, seq: 0, timer: 0, with: '' };
  function formsView(body) {
    var side = h('aside', { class: 'side' }, h('ul', { class: 'objects', id: 'formlist' })), main = h('main', { class: 'main', id: 'formmain' });
    body.appendChild(side); body.appendChild(main);
    api('forms').then(function (r) {
      var ul = document.getElementById('formlist');
      if (!r.ok) { main.appendChild(h('div', { class: 'empty' }, h('p', { text: r.error }))); return; }
      F.forms = r.forms;
      if (!r.forms.length) { main.appendChild(h('div', { class: 'empty' }, h('p', { text: t('formsNone') }), h('p', {}, h('button', { id: 'recimport', text: t('impBtn'), onclick: function () { importDialog(); } })))); return; }
      r.forms.forEach(function (f) {
        ul.appendChild(h('li', { id: 'form-' + f.name, onclick: function () { F.form = f.name; F.status = ''; F.q = ''; F.with = ''; loadRecords(true); } }, h('span', { class: 'o-name', text: f.name }),
          h('span', { class: 'o-title', text: f.total + ' ' + t('records') + (f.byStatus['1'] ? ' · ' + f.byStatus['1'] + ' ' + t('s1') : '') })));
      });
      if (!F.form || !r.forms.some(function (f) { return f.name === F.form; })) F.form = r.forms[0].name;
      loadRecords(true);
    });
  }
  function loadRecords(reset) {
    if (reset) { F.rows = []; }
    [].forEach.call(document.querySelectorAll('#formlist li'), function (li) { li.className = li.id === 'form-' + F.form ? 'on' : ''; });
    var seq = ++F.seq, typing = document.activeElement && document.activeElement.id === 'recsearch';
    api('records', F.summary ? { form: F.form, status: F.status, find: F.q, with: F.with, summary: 1 } : { form: F.form, status: F.status, find: F.q, with: F.with, offset: F.rows.length, limit: 100 }).then(function (r) {
      var main = document.getElementById('formmain'); if (!main || seq !== F.seq) return; main.innerHTML = '';
      if (!r.ok && F.with) { toast(r.error, true); F.with = ''; loadRecords(true); return; }
      if (!r.ok) { main.appendChild(h('div', { class: 'empty' }, h('p', { text: r.error }))); return; }
      F.total = r.total;
      if (!F.summary) {
        F.rows = F.rows.concat(r.records);
        r.columns.forEach(function (c) { if (F.cols.indexOf(c) < 0) F.cols.push(c); });
        if (reset) F.cols = r.columns.slice();
      }
      var sel = h('select', {}, h('option', { value: '', text: t('allStatus') }), [1, 2, 3, 4, 5, 6, 7].map(function (s) { return h('option', { value: String(s), text: s + ') ' + t('s' + s) }); }));
      sel.value = F.status; sel.addEventListener('change', function () { F.status = sel.value; loadRecords(true); });
      var others = F.forms.filter(function (f) { return f.name !== F.form; });
      var withSel = h('select', { id: 'recwith', title: t('recWithTitle'), 'aria-label': t('recWithTitle') }, h('option', { value: '', text: t('recWith') }), others.map(function (f) { return h('option', { value: f.name, text: '+ ' + f.name }); }));
      withSel.value = F.with; withSel.addEventListener('change', function () { F.with = withSel.value; loadRecords(true); });
      if (!others.length) withSel.hidden = true;
      var search = h('input', { type: 'search', id: 'recsearch', placeholder: t('recSearch'), 'aria-label': t('recSearch') }); search.value = F.q;
      search.addEventListener('input', function () { clearTimeout(F.timer); F.timer = setTimeout(function () { if (search.value.trim() !== F.q) { F.q = search.value.trim(); loadRecords(true); } }, 250); });
      main.appendChild(h('div', { class: 'ed-bar' }, h('h1', {}, F.form, h('small', { id: 'reccount', 'data-find': F.q, 'data-with': r.with || '', text: F.total + ' ' + t('records') + (r.with ? ' · ' + t('recMatched', { n: r.matched, form: r.with, by: r.by.replace('_mandatory', '*') }) : '') })), h('span', { class: 'spacer' }), search, sel, withSel,
        h('button', { id: 'recsummary', class: F.summary ? 'on' : '', 'aria-pressed': F.summary ? 'true' : 'false', text: t('recSummary'), onclick: function () { F.summary = !F.summary; if (F.summary) M.on = false; loadRecords(true); } }),
        F.status === '5' && S.boot.may.erase && F.total && !F.summary && !M.on ? h('button', { id: 'recerase', class: 'danger', title: t('eraseTitle'), text: t('eraseBtn'), onclick: function () {
          var n = F.total;
          dialog(t('eraseAsk', { n: n, form: F.form }), t('eraseWarn'), [{ label: t('cancel') }, { label: t('eraseDo', { n: n }), danger: true, action: function () {
            api('recordserase', null, { form: F.form, find: F.q, expect: n }).then(function (r) { if (!r.ok) return toast(r.error, true); toast(t('erased', { n: r.erased, v: r.versions, f: r.files })); shell(); });
          } }]);
        } }) : null,
        h('button', { id: 'recmail', class: M.on ? 'on' : '', 'aria-pressed': M.on ? 'true' : 'false', title: t('mailTitle'), text: t('mailBtn'), onclick: function () { M.on = !M.on; if (M.on) F.summary = false; loadRecords(true); } }),
        h('a', { class: 'btn', href: '../index.php?c=' + encodeURIComponent(F.form), target: '_blank', rel: 'noopener', text: t('view') }),
        h('a', { class: 'btn', id: 'csvexport', href: 'api.php?a=records&format=csv&form=' + encodeURIComponent(F.form) + '&status=' + encodeURIComponent(F.status) + '&find=' + encodeURIComponent(F.q) + '&with=' + encodeURIComponent(F.with), download: '', title: t('csvTitle'), text: t('csv') }),
        recordsMenu()));
      if (typing) { search.focus(); search.setSelectionRange(search.value.length, search.value.length); }
      if (M.on && !F.summary) { main.appendChild(mailView()); return; }
      if (!F.total) { main.appendChild(h('div', { class: 'empty' }, h('p', { text: t('recNone') }))); return; }
      if (F.summary) { main.appendChild(summaryView(r.summary, r.timeline)); return; }
      var table = h('table', { class: 'records' }), head = h('tr', {}, h('th', { text: '#' }), h('th', { text: t('recStatus') }), h('th', { text: t('notes') }), h('th', { text: t('sent') }), h('th', { text: t('user') }), F.cols.map(function (c) { return h('th', { text: c.replace('_mandatory', '*') }); }));
      table.appendChild(h('thead', {}, head));
      var tb = h('tbody');
      F.rows.forEach(function (row) {
        var st = h('select', { class: 's' + row.status }, [1, 2, 3, 4, 5, 6, 7].map(function (s) { return h('option', { value: String(s), text: s + ') ' + t('s' + s) }); }));
        st.value = String(row.status);
        st.addEventListener('change', function () { api('record', null, { id: row.id, status: parseInt(st.value, 10) }).then(function (r) { if (!r.ok) { toast(r.error, true); st.value = String(row.status); } else { row.status = parseInt(st.value, 10); st.className = 's' + row.status; toast(t('saved')); } }); });
        var notes = h('textarea', { rows: '1', class: 'notes' }); notes.value = row.notes;
        notes.addEventListener('change', function () { api('record', null, { id: row.id, notes: notes.value }).then(function (r) { if (!r.ok) toast(r.error, true); else { row.notes = notes.value; toast(t('saved')); } }); });
        // What an organiser works with - status and notes - comes first; a long answer takes three lines until it is opened.
        tb.appendChild(h('tr', {}, h('td', { class: 'nowrap', text: String(row.id) }), h('td', {}, st), h('td', {}, notes), h('td', { class: 'nowrap', text: row.humantime || time(row.time) }), h('td', { class: 'nowrap', text: row.authuser }),
          F.cols.map(function (c) {
            var v = row.fields[c]; v = v === undefined ? '' : String(v);
            // An uploaded file: a small picture or the kind of file, which opens the file itself.
            var up = /(?:^|\/)fileversions\/useruploads\/([^\/?#\s]+)$/.exec(v), pub = /^https?:\/\/\S+\/r\/P\/[^\/?#\s]+$/.test(v);
            if (up || pub) {
              var href = up ? '../ffff.php?f=' + encodeURIComponent(up[1]) : v, file = up ? up[1] : v.split('/').pop();
              var picture = /\.(jpe?g|png|gif|webp|avif|bmp)$/i.test(file);
              return h('td', { class: 'nowrap' }, h('a', { class: 'upload', href: href, target: '_blank', rel: 'noopener', title: file },
                picture ? h('img', { src: href, alt: file, loading: 'lazy' }) : (file.indexOf('.') > 0 ? file.split('.').pop().toUpperCase() : t('recFile'))));
            }
            if (v.length <= 40 && v.indexOf('\n') < 0) return h('td', { class: 'nowrap', text: v });
            if (v.length < 120 && v.indexOf('\n') < 0) return h('td', { class: 'long', text: v });
            var box = h('div', { class: 'clamp', text: v, title: t('recOpen'), tabindex: '0', role: 'button', 'aria-expanded': 'false' });
            function flip() { var open = box.classList.toggle('open'); box.setAttribute('aria-expanded', open ? 'true' : 'false'); }
            box.onclick = flip; box.onkeydown = function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); flip(); } };
            return h('td', { class: 'long' }, box);
          })));
      });
      table.appendChild(tb);
      main.appendChild(h('div', { class: 'tablewrap' }, table));
      if (F.rows.length < F.total) main.appendChild(h('p', { class: 'center' }, h('button', { text: t('loadMore') + ' (' + F.rows.length + '/' + F.total + ')', onclick: function () { loadRecords(false); } })));
    });
  }

  // ---- what is done to many records at once: bring them in from a table, give all shown one status
  function recordsMenu() {
    var wrap = h('span', { class: 'menu', id: 'recmore' }), list = h('div', { class: 'menu-list', hidden: true });
    function item(id, label, fn) { list.appendChild(h('button', { id: id, text: label, onclick: function () { list.hidden = true; fn(); } })); }
    item('recimport', t('impBtn'), function () { importDialog(); });
    if (F.total && !F.summary && !M.on && F.status !== '6') item('recmass', t('massBtn', { n: F.total }), function () {
      var n = F.total, sel = h('select', { id: 'massto' }, [1, 2, 3, 4, 5, 7].map(function (x) { return h('option', { value: String(x), text: x + ') ' + t('s' + x) }); }));
      dialog(t('massAsk', { n: n, form: F.form }), h('div', { class: 'form' }, h('label', {}, h('span', { text: t('recStatus') }), sel), h('p', { class: 'muted', text: t('massHelp') })), [{ label: t('cancel') }, { label: t('massDo', { n: n }), primary: true, action: function () {
        api('recordsstatus', null, { form: F.form, status: F.status, find: F.q, to: parseInt(sel.value, 10), expect: n }).then(function (r) { if (!r.ok) return toast(r.error, true); toast(t('massDone', { n: r.changed })); shell(); });
      } }]);
    });
    list.appendChild(h('a', { id: 'recclassic', href: '../u5admin/formdata.php', target: '_blank', rel: 'noopener', text: t('exportCsv') }));
    wrap.appendChild(h('button', { class: 'nowrap', text: t('more') + ' ▾', 'aria-haspopup': 'true', onclick: function (e) { e.stopPropagation(); list.hidden = !list.hidden; } }));
    wrap.appendChild(list);
    document.addEventListener('click', function () { list.hidden = true; });
    return wrap;
  }
  // A table as text: cells copied from a spreadsheet (tabs) or a CSV file (semicolons or commas), with quoted cells.
  function parseTable(text) {
    text = text.replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n');
    var first = text.split('\n')[0] || '', d = first.indexOf('\t') >= 0 || text.indexOf('\t') >= 0 ? '\t' : ((first.match(/;/g) || []).length >= (first.match(/,/g) || []).length ? ';' : ',');
    var rows = [], row = [], cell = '', q = false, i, c;
    for (i = 0; i < text.length; i++) {
      c = text[i];
      if (q) { if (c === '"') { if (text[i + 1] === '"') { cell += '"'; i++; } else q = false; } else cell += c; }
      else if (c === '"' && cell === '') q = true;
      else if (c === d) { row.push(cell); cell = ''; }
      else if (c === '\n') { row.push(cell); rows.push(row); row = []; cell = ''; }
      else cell += c;
    }
    if (cell !== '' || row.length) { row.push(cell); rows.push(row); }
    return rows.filter(function (r) { return r.some(function (x) { return x.trim() !== ''; }); });
  }
  function importDialog() {
    var known = h('datalist', { id: 'impforms' }, F.forms.map(function (f) { return h('option', { value: f.name }); }));
    var target = h('input', { type: 'text', id: 'imptarget', list: 'impforms', maxlength: '20', value: F.form || '', autocapitalize: 'off', spellcheck: 'false' });
    target.addEventListener('input', function () { var v = target.value.toLowerCase().replace(/[^a-z0-9!]/g, ''); if (v !== target.value) target.value = v; show(); });
    var area = h('textarea', { id: 'imptext', rows: '7', class: 'mono', spellcheck: 'false', wrap: 'off', placeholder: t('impPaste') });
    var file = h('input', { type: 'file', id: 'impfile', accept: '.csv,.tsv,.txt,text/csv,text/plain' });
    var head = h('input', { type: 'checkbox', id: 'imphead' }); head.checked = true;
    var status = h('select', { id: 'impstatus' }, [7, 1].map(function (x) { return h('option', { value: String(x), text: x + ') ' + t('s' + x) }); }));
    var d = new Date(), p2 = function (n) { return (n < 10 ? '0' : '') + n; };
    var notes = h('input', { type: 'text', id: 'impnotes', value: 'imp ' + d.getFullYear() + '-' + p2(d.getMonth() + 1) + '-' + p2(d.getDate()) + ' ' + p2(d.getHours()) + ':' + p2(d.getMinutes()) });
    var pv = h('div', { class: 'imp-preview', id: 'imppreview' }), table = { columns: [], rows: [] }, go, turn = 0;
    function names(n, done) {      // without names in the table: the fields of the form, as far as they go
      api('records', { form: target.value, limit: 1 }).then(function (r) {
        var have = r.ok ? (r.columns || []).filter(function (c) { return ['in2my', 'em2cu', 'em2me'].indexOf(c) < 0; }) : [], out = [], i;
        for (i = 0; i < n; i++) out.push(have[i] ? have[i].replace('_mandatory', '*') : 'column' + (i + 1));
        done(out);
      });
    }
    function show() {
      var rows = parseTable(area.value), mine = ++turn; pv.innerHTML = ''; table = { columns: [], rows: [] }; if (go) go.disabled = true;
      if (!rows.length) return;
      var width = Math.max.apply(null, rows.map(function (r) { return r.length; })), data = head.checked ? rows.slice(1) : rows;
      function draw(cols) {
        if (mine !== turn) return;      // the table has changed while the names of the form were fetched
        pv.innerHTML = ''; table = { columns: cols, rows: data };
        var uneven = data.filter(function (r) { return r.length !== width; }).length;
        pv.appendChild(h('p', { id: 'impfacts', text: t('impFacts', { n: data.length, m: cols.length, form: target.value || '…' }) + (uneven ? ' ' + t('impUneven', { n: uneven }) : '') }));
        var tb = h('table', { class: 'records' }, h('thead', {}, h('tr', {}, cols.map(function (c) { return h('th', { text: c }); }))), h('tbody', {}, data.slice(0, 4).map(function (r) { return h('tr', {}, cols.map(function (c, i) { return h('td', { class: 'nowrap', text: (r[i] || '').slice(0, 40) }); })); })));
        pv.appendChild(h('div', { class: 'tablewrap' }, tb));
        if (go) { go.disabled = !(data.length && target.value.length >= 4); go.textContent = t('impDo', { n: data.length }); }
      }
      if (head.checked) draw(rows[0].concat(new Array(Math.max(0, width - rows[0].length)).fill('')).map(function (c, i) { return c.trim() || 'column' + (i + 1); }));
      else names(width, draw);
    }
    area.addEventListener('input', show); head.addEventListener('change', show);
    file.addEventListener('change', function () {
      var f = file.files[0]; if (!f) return;
      f.arrayBuffer().then(function (buf) {
        var text = new TextDecoder('utf-8').decode(buf);
        if (text.indexOf('\uFFFD') >= 0) text = new TextDecoder('windows-1252').decode(buf);      // a file a spreadsheet saved in the old Western character set
        area.value = text; show();
      });
    });
    var form = h('div', { class: 'form imp' }, known,
      h('label', {}, h('span', { text: t('impTarget') }), target, h('small', { text: t('impTargetHelp') })),
      h('label', {}, h('span', { text: t('impTable') }), area), h('label', { class: 'check' }, file),
      h('label', { class: 'check' }, head, h('span', { text: ' ' + t('impHead') })),
      h('div', { class: 'imp-row' }, h('label', {}, h('span', { text: t('recStatus') }), status), h('label', {}, h('span', { text: t('notes') }), notes)), pv);
    var busy = false, dlg = dialog(t('impTitle'), form, [{ label: t('cancel'), action: function () { return !busy; } }, { label: t('impDo', { n: 0 }), primary: true, action: function () {
      if (busy || !table.rows.length) return false;
      busy = true; var all = table.rows, sent = 0, name = target.value;
      (function step() {
        var part = all.slice(sent, sent + 500);
        api('recordsimport', null, { form: name, columns: table.columns, rows: part, status: parseInt(status.value, 10), notes: notes.value }).then(function (r) {
          if (!r.ok) { busy = false; pv.insertBefore(h('p', { class: 'bad', id: 'imperror', text: r.error + (sent ? ' ' + t('impSoFar', { n: sent }) : '') }), pv.firstChild); return; }
          sent += part.length;
          if (sent < all.length) return step();
          busy = false; dlg.close(); toast(t('impDone', { n: all.length, form: name }));
          F.form = name; F.status = status.value; F.q = ''; F.with = ''; F.summary = false; M.on = false; shell();
        });
      })();
      return false;
    } }]);
    go = dlg.box.querySelector('.modal-bar button.primary'); go.id = 'impgo'; go.disabled = true;
    dlg.box.classList.add('wide');
  }

  // ---- a message to the senders: one e-mail per chosen record, with its answers in it
  var M = { on: false, job: null, n: 1, info: null, result: null, dirty: false, last: 'message', timer: 0, form: '' };
  function mailSel() { return { form: F.form, status: F.status, find: F.q }; }
  function mailBlank() { return { id: 0, subject: '', from: '', to: M.info && M.info.mailField ? '[' + M.info.mailField + ']' : '', cc: '', bcc: '', message: '', saved: 0, tested: false, sent: 0, sentTo: [] }; }
  function mailView() {
    var wrap = h('div', { class: 'mailing', id: 'mailing' });
    if (M.form !== F.form) { M.form = F.form; M.job = null; M.result = null; M.dirty = false; M.n = 1; }
    api('mailing', mailSel()).then(function (r) {
      if (!r.ok) { wrap.appendChild(h('p', { class: 'bad', text: r.error })); return; }
      M.info = r; if (!M.job) M.job = mailBlank(); if (M.n > r.total) M.n = 1;
      mailDraw(wrap);
    });
    return wrap;
  }
  function mailRedraw() { var w = document.getElementById('mailing'); if (w) { w.innerHTML = ''; mailDraw(w); } }
  function mailReload() { api('mailing', mailSel()).then(function (r) { if (r.ok) { M.info = r; mailRedraw(); } }); }
  function mailDraw(wrap) {
    var info = M.info, job = M.job, locked = job.sent > 0;
    var facts = [t('mailTo', { n: info.total, form: F.form })];
    if (info.mailField) facts.push(t('mailAddresses', { n: info.addresses, f: info.mailField }));
    var repeated = Object.keys(info.repeated || {});
    var head = h('p', { class: 'mail-facts', id: 'mailfacts' }, facts.join(' · '));
    if (repeated.length) head.appendChild(h('span', { class: 'warn', id: 'mailrepeated', title: repeated.join(', '), text: ' ' + t('mailRepeated', { n: repeated.length }) }));
    if (info.withoutAddress) head.appendChild(h('span', { class: 'warn', text: ' ' + t('mailNoAddress', { n: info.withoutAddress }) }));
    if (info.paced) head.appendChild(h('span', { class: 'muted', text: ' ' + t('mailPaced', { n: info.paced }) }));
    wrap.appendChild(head);

    var pick = h('select', { id: 'mailjobs', 'aria-label': t('mailJobs') }, h('option', { value: '0', text: t('mailNew') }), info.jobs.map(function (j) {
      return h('option', { value: String(j.id), text: '#' + j.id + ' ' + j.subject + ' · ' + (j.sent ? t('mailSentOn', { d: time(j.sent) }) + (j.queue && !j.queue.done ? ' (' + j.queue.sent + '/' + j.queue.of + ')' : '') : (j.tested ? t('mailTested') : t('mailDraft'))) });
    }));
    pick.value = String(job.id || 0);
    pick.addEventListener('change', function () {
      if (M.dirty && !window.confirm(t('confirmLeave'))) { pick.value = String(job.id || 0); return; }
      M.result = null; M.dirty = false;
      if (pick.value === '0') { M.job = mailBlank(); mailRedraw(); return; }
      api('mailjob', { id: pick.value }).then(function (r) { if (!r.ok) return toast(r.error, true); M.job = r.job; mailRedraw(); });
    });

    var inputs = {};
    function field(key, label, big, hint) {
      var el = big ? h('textarea', { rows: '12', id: 'mail-' + key }) : h('input', { type: 'text', id: 'mail-' + key, placeholder: hint || '' });
      el.value = job[key] || ''; el.readOnly = locked;
      el.addEventListener('input', function () { job[key] = el.value; M.dirty = true; job.tested = false; M.result = null; buttons(); clearTimeout(M.timer); M.timer = setTimeout(preview, 300); });
      el.addEventListener('focus', function () { M.last = key; });
      inputs[key] = el;
      return h('label', {}, h('span', { text: label }), el);
    }
    var vars = h('div', { class: 'mail-vars', id: 'mailvars' }, h('span', { class: 'muted', text: t('mailVars') + ' ' }), info.variables.map(function (v) {
      return h('button', { type: 'button', class: 'chip', text: '[' + v + ']', disabled: locked ? 'disabled' : null, onclick: function () {
        var el = inputs[M.last] || inputs.message, a = el.selectionStart, b = el.selectionEnd, ins = '[' + v + ']';
        el.value = el.value.slice(0, a) + ins + el.value.slice(b); el.focus(); el.setSelectionRange(a + ins.length, a + ins.length);
        el.dispatchEvent(new Event('input'));
      } });
    }));
    var more = h('details', { class: 'mail-copies' }, h('summary', { text: t('mailCopies') }), field('cc', 'Cc'), field('bcc', 'Bcc'));
    if (job.cc || job.bcc) more.open = true;
    var bar = h('div', { class: 'mail-bar' });
    function buttons() {
      bar.innerHTML = '';
      if (locked) { bar.appendChild(h('span', { class: 'muted', id: 'mailsentnote', text: t('mailSentNote', { d: time(job.sent), who: job.sentBy, n: job.sentTo.length }) })); bar.appendChild(h('button', { id: 'mailcopy', text: t('mailCopy'), onclick: function () { var c = mailBlank(); ['subject', 'from', 'to', 'cc', 'bcc', 'message'].forEach(function (k) { c[k] = job[k]; }); M.job = c; M.dirty = true; M.result = null; mailRedraw(); } })); return; }
      bar.appendChild(h('button', { id: 'mailsave', class: 'primary', text: t('save'), disabled: M.dirty || !job.id ? null : 'disabled', onclick: function () { mailSave(); } }));
      bar.appendChild(h('button', { id: 'mailtest', text: t('mailTest'), disabled: info.total ? null : 'disabled', onclick: function () { mailRun(false); } }));
      var ready = job.tested && !M.dirty && M.result && M.result.ok > 0;
      bar.appendChild(h('button', { id: 'mailsend', class: 'danger', text: ready ? t('mailSendN', { n: M.result.ok }) : t('mailSend'), disabled: ready ? null : 'disabled', title: ready ? '' : t('mailSendHelp'), onclick: function () {
        dialog(t('mailSendAsk', { n: M.result.ok, form: F.form }), t('mailSendWarn') + (M.result.errors.length ? ' ' + t('mailSkipped', { n: M.result.errors.length }) : ''), [{ label: t('cancel') }, { label: t('mailSendN', { n: M.result.ok }), danger: true, action: function () { mailRun(true); } }]);
      } }));
      if (job.id) bar.appendChild(h('button', { id: 'maildelete', text: t('delete'), onclick: function () { if (!window.confirm(t('mailDeleteAsk'))) return; api('maildelete', null, { id: job.id }).then(function (r) { if (!r.ok) return toast(r.error, true); M.job = null; M.dirty = false; M.result = null; loadRecords(true); }); } }));
    }
    var result = h('div', { class: 'mail-result', id: 'mailresult' });
    function showResult() {
      result.innerHTML = ''; var r = M.result; if (!r) return;
      if (r.fatal) { result.appendChild(h('p', { class: 'bad', text: r.fatal })); return; }
      result.appendChild(h('p', { class: r.errors.length ? 'warn' : 'good', id: 'mailverdict', text: r.queued ? t('mailQueued', { n: r.total }) : (r.sent ? t('mailWasSent', { n: r.ok }) : t('mailTestOk', { n: r.ok, m: r.total })) }));
      if (r.errors.length) result.appendChild(h('ul', { class: 'mail-errors', id: 'mailerrors' }, r.errors.map(function (e) { return h('li', { text: t('mailRecordNo', { n: e.n }) + ': ' + e.text }); })));
      if (r.recipients.length) result.appendChild(h('details', {}, h('summary', { text: t('mailRecipients', { n: r.recipients.length }) }), h('p', { class: 'mono', id: 'mailrecipients', text: r.recipients.join(', ') })));
    }
    function mailSave() {
      return api('mailsave', null, { id: job.id, subject: job.subject, from: job.from, to: job.to, cc: job.cc, bcc: job.bcc, message: job.message, saved: job.saved }).then(function (r) {
        if (!r.ok) { toast(r.error, true); return false; }
        M.job = r.job; M.dirty = false; toast(t('saved')); mailReload(); return true;
      });
    }
    function mailRun(send) {
      var go = M.dirty || !job.id ? mailSave() : Promise.resolve(true);
      go.then(function (saved) {
        if (!saved) return;
        var body = mailSel(); body.id = M.job.id; if (send) { body.send = 1; body.expect = M.result ? M.result.total : 0; }
        result.innerHTML = ''; result.appendChild(h('p', { class: 'muted', text: t('working') }));
        api('mailrun', null, body).then(function (r) {
          if (!r.ok) { M.result = { fatal: r.error }; showResult(); return; }
          fetch(r.url, { credentials: 'same-origin' }).then(function (x) { return x.text(); }).then(function (text) {
            var res = { total: r.total, ok: 0, errors: [], recipients: [], sent: send, queued: /will be sent not at once/.test(text) };
            var limit = /ERROR: Nothing will be sent[^<]*/.exec(text), forbidden = /alert\("forbidden"\)/.test(text);
            if (limit || forbidden) res.fatal = limit ? limit[0].replace(/&#\d+;/g, '#') : t('noAnswer');
            text.replace(/getElementById\('(errors|recipients)'\)\.innerHTML\+='<div[^>]*>&#9993;(\d+):&nbsp;(.*?)<\/script>/g, function (all, kind, n, rest) {
              var plain = rest.replace(/'\+'/g, '').replace(/<\/div>'$/, '').replace(/'$/, '').replace(/<[^>]+>/g, '').replace(/&nbsp;/g, ' ');
              if (kind === 'errors') res.errors.push({ n: parseInt(n, 10), text: plain }); else res.recipients.push(plain);
              return all;
            });
            res.ok = res.queued ? r.total : res.recipients.length;
            if (!res.fatal && !res.queued && !res.ok && !res.errors.length) res.fatal = t('noAnswer');
            M.result = res;
            api('mailjob', { id: M.job.id }).then(function (j) { if (j.ok) M.job = j.job; mailReload(); });
          }).catch(function () { M.result = { fatal: t('noAnswer') }; showResult(); });
        });
      });
    }

    var pv = h('div', { class: 'mail-preview', id: 'mailpreview' });
    function preview() {
      if (!info.total) { pv.innerHTML = ''; pv.appendChild(h('p', { class: 'muted', text: t('recNone') })); return; }
      api('mailpreview', null, { form: F.form, status: F.status, find: F.q, n: M.n, job: job }).then(function (r) {
        if (!r.ok) { pv.innerHTML = ''; pv.appendChild(h('p', { class: 'bad', text: r.error })); return; }
        var m = r.mail, bad = function (k) { return m.problems.indexOf(k) >= 0 ? 'bad' : ''; };
        pv.innerHTML = '';
        pv.appendChild(h('div', { class: 'mail-nav' },
          h('button', { id: 'mailprev', text: '‹', 'aria-label': t('mailPrev'), disabled: r.n > 1 ? null : 'disabled', onclick: function () { M.n = r.n - 1; preview(); } }),
          h('span', { id: 'mailpos', text: t('mailPos', { n: r.n, m: r.total, id: m.id }) }),
          h('button', { id: 'mailnext', text: '›', 'aria-label': t('mailNext'), disabled: r.n < r.total ? null : 'disabled', onclick: function () { M.n = r.n + 1; preview(); } })));
        var dl = h('dl', { class: 'mail-head' });
        [['From', (m.name ? m.name + ' ' : '') + '<' + m.from + '>', bad('from')], ['To', m.to, bad('to')], ['Cc', m.cc, ''], ['Bcc', m.bcc, ''], ['Subject', m.subject, bad('subject')]].forEach(function (x) {
          if (!x[1] && (x[0] === 'Cc' || x[0] === 'Bcc')) return;
          dl.appendChild(h('dt', { text: x[0] })); dl.appendChild(h('dd', { class: x[2], id: 'mailpv-' + x[0].toLowerCase(), text: x[1] || '—' }));
        });
        pv.appendChild(dl);
        if (m.problems.length) pv.appendChild(h('p', { class: 'bad', id: 'mailproblems', text: m.problems.map(function (k) { return t('mailBad_' + k); }).join(' ') }));
        var frame = h('iframe', { class: 'mail-body', id: 'mailbody', sandbox: '', title: t('mailBody') });
        frame.srcdoc = '<!doctype html><meta charset="utf-8"><body style="font:14px/1.5 system-ui,sans-serif;margin:10px;color:#222">' + m.body + '</body>';
        pv.appendChild(frame);
      });
    }

    wrap.appendChild(h('div', { class: 'mail-cols' },
      h('div', { class: 'form mail-edit' }, h('label', {}, h('span', { text: t('mailJobs') }), pick),
        field('from', t('mailFrom'), false, 'Name <name@example.org>'), field('to', t('mailToField'), false, '[youremail*]'), more, field('subject', t('mailSubject')), field('message', t('mailMessage'), true),
        vars, h('small', { class: 'muted', text: t('mailSyntax') }), bar, result),
      pv));
    buttons(); showResult(); preview();
  }

  // What the records say: when they came in, then field by field, bars for a field with few different answers, figures for numbers.
  // The charts are SVG drawn here, without a library; each can be saved as a picture that stands on its own.
  var CHART = { light: { bg: '#ffffff', ink: '#1d2327', muted: '#667079', line: '#dcd9d1', accent: '#0b6e4f' } };
  function xml(x) { return String(x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function chartColours() {   // the colours of the backend as it is shown now (light or dark)
    var cs = getComputedStyle(document.documentElement), v = function (n, d) { return (cs.getPropertyValue(n) || '').trim() || d; }, L = CHART.light;
    return { bg: 'none', ink: v('--ink', L.ink), muted: v('--muted', L.muted), line: v('--line', L.line), accent: v('--accent', L.accent) };
  }
  // A scale reads from one pole to the other: its steps go from red over grey to blue, never by a colour of their own.
  function scaleColour(i, n) {
    var red = ['#b3403c', '#d98a84', '#e3aaa4'], blue = ['#2f6fb3', '#86aed8', '#a9c5e3'], half = Math.floor(n / 2);
    if (n % 2 && i === half) return '#9aa0a6';
    var low = i < half, away = low ? i : n - 1 - i;   // steps away from its pole
    return (low ? red : blue)[Math.min(2, away)];
  }
  function dayText(iso, unit) {
    var p = iso.split('-');
    return unit === 'year' ? p[0] : unit === 'month' ? p[1] + '.' + p[0] : p[2] + '.' + p[1] + '.' + p[0];
  }
  function timelineSvg(tl, c, title, width) {
    var W = width || 640, top = title ? 46 : 12, plot = 84, H = top + plot + 22, left = 8, n = tl.buckets.length, slot = (W - 2 * left) / n, bw = Math.max(1, Math.min(28, slot - 2));
    var out = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H + '" role="img" font-family="system-ui, -apple-system, Segoe UI, Roboto, sans-serif" font-size="12">';
    if (c.bg !== 'none') out += '<rect width="' + W + '" height="' + H + '" fill="' + c.bg + '"/>';
    if (title) out += '<text x="' + left + '" y="20" font-size="15" font-weight="600" fill="' + c.ink + '">' + xml(title[0]) + '</text><text x="' + left + '" y="38" fill="' + c.muted + '">' + xml(title[1]) + '</text>';
    out += '<line x1="' + left + '" x2="' + (W - left) + '" y1="' + (top + plot + .5) + '" y2="' + (top + plot + .5) + '" stroke="' + c.line + '"/>';
    tl.buckets.forEach(function (b, i) {
      var hgt = b.n ? Math.max(2, Math.round(b.n / tl.max * (plot - 14))) : 0, x = left + i * slot + (slot - bw) / 2, y = top + plot - hgt, r = Math.min(3, bw / 2, hgt);
      out += '<g class="col" data-from="' + b.from + '" data-n="' + b.n + '"><title>' + xml(t('recBucket_' + tl.unit, { d: dayText(b.from, tl.unit), n: b.n })) + '</title>'
        + '<rect x="' + (left + i * slot).toFixed(2) + '" y="' + top + '" width="' + slot.toFixed(2) + '" height="' + plot + '" fill="transparent"/>'
        + (hgt ? '<path d="M' + x.toFixed(2) + ' ' + (top + plot) + 'V' + (y + r) + 'q0 -' + r + ' ' + r + ' -' + r + 'h' + (bw - 2 * r).toFixed(2) + 'q' + r + ' 0 ' + r + ' ' + r + 'V' + (top + plot) + 'z" fill="' + c.accent + '"/>' : '') + '</g>';
      if (b.n === tl.max && tl.buckets.findIndex(function (z) { return z.n === tl.max; }) === i)
        out += '<text x="' + Math.min(W - left - 12, Math.max(left + 12, x + bw / 2)).toFixed(2) + '" y="' + (y - 4) + '" text-anchor="middle" fill="' + c.ink + '">' + b.n + '</text>';
    });
    out += '<text x="' + left + '" y="' + (H - 6) + '" fill="' + c.muted + '">' + xml(dayText(tl.buckets[0].from, tl.unit)) + '</text>';
    if (n > 1) out += '<text x="' + (W - left) + '" y="' + (H - 6) + '" text-anchor="end" fill="' + c.muted + '">' + xml(dayText(tl.buckets[n - 1].from, tl.unit)) + '</text>';
    return out + '</svg>';
  }
  function timelineWords(tl) {
    var count = tl.records === 1 ? t('recCount1') : t('recCountN', { n: tl.records });
    return tl.first === tl.last ? t('recSpanOne', { count: count, a: dayText(tl.first, 'day') }) : t('recSpan', { count: count, a: dayText(tl.first, 'day'), b: dayText(tl.last, 'day'), unit: t('recUnit_' + tl.unit) });
  }
  function fieldWords(f) {
    var w = t('recAnswered', { n: f.answered, m: f.records });
    if (f.numbers) w += ' · ' + (f.numbers.n < f.answered ? t('recOnScale', { n: f.numbers.n }) + ' · ' : '') + t('recFigures', { min: f.numbers.min, max: f.numbers.max, mean: f.numbers.mean, median: f.numbers.median, dev: f.numbers.deviation });
    return w;
  }
  function valueWords(v) { return v.label && v.label !== v.value ? v.label + ' (' + v.value + ')' : v.value; }
  function valueColour(f, v, c) {
    if (v.outside) return c.muted;
    if (!f.scale || f.scale < 3 || f.scale > 7) return c.accent;
    var on = f.values.filter(function (x) { return !x.outside; });
    return scaleColour(on.indexOf(v), on.length);
  }
  // One field as a picture of its own: the question, how many answered, a bar per answer with its count and share.
  function fieldSvg(f, form) {
    var c = CHART.light, W = 720, pad = 16, labelW = 250, barX = pad + labelW + 10, barW = 300, row = 24, top = 62, H = top + f.values.length * row + pad;
    var cut = function (x, n) { return x.length > n ? x.slice(0, n - 1) + '…' : x; };
    var out = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H + '" role="img" font-family="system-ui, -apple-system, Segoe UI, Roboto, sans-serif" font-size="13">'
      + '<rect width="' + W + '" height="' + H + '" fill="' + c.bg + '"/>'
      + '<text x="' + pad + '" y="26" font-size="15" font-weight="600" fill="' + c.ink + '">' + xml(cut(f.question || f.field.replace('_mandatory', ''), 84)) + '</text>'
      + '<text x="' + pad + '" y="46" font-size="12" fill="' + c.muted + '">' + xml(form + ' · ' + f.field.replace('_mandatory', '*') + ' · ' + fieldWords(f)) + '</text>';
    f.values.forEach(function (v, i) {
      var y = top + i * row, w = f.answered ? v.n / f.answered * barW : 0, pct = f.answered ? Math.round(v.n * 1000 / f.answered) / 10 : 0, words = valueWords(v);
      out += '<g class="val" data-value="' + xml(v.value) + '" data-n="' + v.n + '"><title>' + xml(words + ': ' + v.n + ' · ' + pct + ' %') + '</title>'
        + '<text x="' + (pad + labelW) + '" y="' + (y + 15) + '" text-anchor="end" fill="' + (v.outside ? c.muted : c.ink) + '"' + (v.outside ? ' font-style="italic"' : '') + '>' + xml(cut(words, 38)) + '</text>'
        + '<rect x="' + barX + '" y="' + (y + 5) + '" width="' + barW + '" height="12" rx="4" fill="#f1efea"/>'
        + (v.n ? '<rect x="' + barX + '" y="' + (y + 5) + '" width="' + Math.max(4, w).toFixed(1) + '" height="12" rx="4" fill="' + valueColour(f, v, c) + '"/>' : '')
        + '<text x="' + (barX + barW + 10) + '" y="' + (y + 15) + '" fill="' + c.ink + '">' + v.n + ' · ' + pct + ' %</text></g>';
    });
    return out + '</svg>';
  }
  function saveSvg(name, svg) {
    var a = h('a', { href: URL.createObjectURL(new Blob(['<?xml version="1.0" encoding="UTF-8"?>\n' + svg], { type: 'image/svg+xml' })), download: name.replace(/[^A-Za-z0-9._-]+/g, '-') + '.svg' });
    document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  }
  function svgButton(make, name) {
    return h('button', { class: 'small svgbtn', title: t('recSvgTitle'), 'aria-label': t('recSvgTitle'), text: t('recSvg'), onclick: function () { saveSvg(name, make()); } });
  }
  function summaryView(fields, timeline) {
    var wrap = h('div', { class: 'summary' });
    if (timeline) {
      // Records of a single day need no row of columns: the heading says it all.
      var many = timeline.buckets.length > 1, plot = many ? h('div', { class: 'timeplot', 'data-unit': timeline.unit }) : null, read = many ? h('small', { class: 'readout', 'aria-live': 'polite' }) : null;
      if (many) {
        // drawn at the width it has on the screen, so that its figures keep the size of the text around them
        var drawn = 0, draw = function () { var w = Math.max(280, plot.clientWidth || 640); if (w !== drawn) { drawn = w; plot.innerHTML = timelineSvg(timeline, chartColours(), null, w); } };
        draw(); requestAnimationFrame(draw);
        if (window.ResizeObserver) new ResizeObserver(draw).observe(plot);
        plot.addEventListener('mouseover', function (e) { var g = e.target.closest && e.target.closest('g.col'); read.textContent = g ? g.querySelector('title').textContent : ''; });
        plot.addEventListener('mouseleave', function () { read.textContent = ''; });
      }
      wrap.appendChild(h('section', { class: 'sum time', id: 'rectime' },
        h('h2', {}, t('recTime'), h('small', { text: timelineWords(timeline) }), many ? svgButton(function () { return timelineSvg(timeline, CHART.light, [t('recTime') + ' · ' + F.form, timelineWords(timeline)]); }, F.form + '-records') : null),
        plot, read));
    }
    fields.forEach(function (f) {
      var card = h('section', { class: 'sum', 'data-field': f.field }, h('h2', {}, f.field.replace('_mandatory', '*'), h('small', { text: t('recAnswered', { n: f.answered, m: f.records }) }),
        f.values && f.answered ? svgButton(function () { return fieldSvg(f, F.form); }, F.form + '-' + f.field.replace('_mandatory', '')) : null));
      if (f.question) card.appendChild(h('p', { class: 'question', text: f.question }));
      if (f.numbers) card.appendChild(h('p', { class: 'figures', text: (f.numbers.n < f.answered ? t('recOnScale', { n: f.numbers.n }) + ' · ' : '') + t('recFigures', { min: f.numbers.min, max: f.numbers.max, mean: f.numbers.mean, median: f.numbers.median, dev: f.numbers.deviation }) }));
      if (f.values) {
        var list = h('ul', { class: 'bars' });
        f.values.forEach(function (v) {
          var pct = Math.round(v.n * 1000 / f.answered) / 10;
          var words = valueWords(v), colour = f.scale ? valueColour(f, v, chartColours()) : '';
          list.appendChild(h('li', { class: v.outside ? 'outside' : '' }, h('span', { class: 'v', text: words, title: words + (v.outside ? ' · ' + t('recOutside') : '') }), h('span', { class: 'bar' }, h('i', { style: 'width:' + pct + '%' + (colour && !v.outside ? ';background:' + colour : '') })), h('span', { class: 'n', text: v.n + ' · ' + pct + ' %' })));
        });
        card.appendChild(list);
      } else if (f.answered) card.appendChild(h('p', { class: 'figures', text: t('recDifferent', { n: f.different }) }));
      wrap.appendChild(card);
    });
    return wrap;
  }

  // ------------------------------------------------------------------ system
  // ---- site check: one pass over every object; each finding leads to its place
  var CK = { kind: '', data: null };
  function selectInCode(ref) {
    var ta = document.getElementById('code'); if (!ta || !ref) return false;
    var at = ta.value.indexOf(ref); if (at < 0) return false;
    ta.focus(); ta.setSelectionRange(at, at); ta.blur(); ta.focus(); ta.setSelectionRange(at, at + ref.length);
    return true;
  }
  function checkView(body) {
    var main = h('main', { class: 'main checkview' }); body.appendChild(main);
    function draw() {
      main.innerHTML = '';
      var r = CK.data, scope = h('small', { id: 'ckscope', text: r ? t('ckScope', { n: r.objects, l: r.languages.join(' ').toUpperCase(), ms: r.ms }) : t('ckRunning') });
      main.appendChild(h('div', { class: 'ed-bar' }, h('h1', {}, t('check'), scope), h('span', { class: 'spacer' }), h('button', { id: 'ckagain', text: t('ckAgain'), onclick: run })));
      if (!r) return;
      if (!r.findings.length) { main.appendChild(h('p', { class: 'ck-clean', id: 'ckclean', text: '✓ ' + t('ckClean') })); return; }
      var chips = h('div', { class: 'ck-kinds', id: 'ckkinds' });
      chips.appendChild(h('button', { class: 'chip' + (CK.kind === '' ? ' on' : ''), onclick: function () { CK.kind = ''; draw(); } }, t('ckAll'), h('small', { text: String(r.findings.length) })));
      Object.keys(r.summary).forEach(function (k) {
        if (!r.summary[k]) return;
        var level = r.findings.filter(function (f) { return f.kind === k; })[0].level;
        chips.appendChild(h('button', { class: 'chip ' + level + (CK.kind === k ? ' on' : ''), 'data-kind': k, onclick: function () { CK.kind = CK.kind === k ? '' : k; draw(); } }, t('ck_' + k), h('small', { text: String(r.summary[k]) })));
      });
      main.appendChild(chips);
      var table = h('table', { class: 'records ck', id: 'cktable' }, h('tr', {}, h('th', { text: '' }), h('th', { text: t('ckWhere') }), h('th', { text: t('ckLang') }), h('th', { text: t('ckWhat') })));
      r.findings.forEach(function (f) {
        if (CK.kind && f.kind !== CK.kind) return;
        var slot = (S.boot.languages.filter(function (l) { return l.code === f.lang.split(', ')[0]; })[0] || {}).slot;
        var go = function () { if (!f.object) return; var p = openObject(f.object, slot); if (p) p.then(function () { if (f.ref) setTimeout(function () { selectInCode(f.ref); }, 60); }); };
        table.appendChild(h('tr', { class: f.level, 'data-kind': f.kind },
          h('td', {}, h('i', { class: 'badge lv ' + f.level, text: t(f.level === 'error' ? 'ckError' : f.level === 'warning' ? 'ckWarning' : 'ckInfo') })),
          h('td', {}, f.object ? h('button', { class: 'ck-go', 'data-object': f.object, title: t('ck_' + f.kind), onclick: go }, h('span', { class: 'ty', text: f.typ.toUpperCase() }), f.object) : '—'),
          h('td', { class: 'muted', text: f.lang.toUpperCase() }),
          h('td', {}, h('b', { text: t('ck_' + f.kind) + ' · ' }), t('ckt_' + f.kind, { ref: f.ref, target: f.target.length <= 3 ? f.target.toUpperCase() : f.target, lang: f.lang.toUpperCase() }))));
      });
      main.appendChild(h('div', { class: 'tablewrap' }, table));
    }
    function run() { CK.data = null; draw(); api('check').then(function (r) { if (!r.ok) { toast(r.error, true); return; } CK.data = r; if (CK.kind && !r.summary[CK.kind]) CK.kind = ''; draw(); }); }
    if (CK.data) draw(); else run();
  }
  // ---- a backup of the site: the database and the files, made on the server and taken away from it
  function backupCard(card, note) {
    card.innerHTML = ''; card.appendChild(h('h2', { text: t('bakTitle') }));
    api('backups').then(function (r) {
      if (!r.ok) { card.appendChild(h('p', { class: 'bad', text: r.error })); return; }
      var busy = false, state = h('p', { class: note && note.bad ? 'bad' : 'muted', id: 'bakstate', text: note ? note.text : t('bakHelp') });
      var make = h('button', { class: 'primary', id: 'bakmake', text: t('bakMake'), disabled: r.writable ? null : 'disabled', onclick: function () {
        if (busy) return; busy = true; make.disabled = true; state.className = 'muted'; state.textContent = t('bakDb');
        function step(url, next) {
          return fetch(url, { credentials: 'same-origin', cache: 'no-store' }).then(function (x) { return x.text().then(function (text) { if (!x.ok) throw new Error(text.replace(/<[^>]+>/g, ' ').trim().slice(0, 200) || String(x.status)); return next ? next() : null; }); });
        }
        step('../u5admin/backupdb.php', function () { state.textContent = t('bakFiles'); return step('../u5admin/backupfiles.php'); })
          .then(function () { backupCard(card, { text: t('bakDone') }); })
          .catch(function (e) { backupCard(card, { text: t('bakFailed') + ' ' + e.message, bad: true }); });
      } });
      card.appendChild(h('p', {}, make));
      card.appendChild(state);
      if (r.files.length) {
        card.appendChild(h('ul', { class: 'bak-files', id: 'bakfiles' }, r.files.map(function (f) {
          return h('li', { 'data-kind': f.kind }, h('a', { href: f.url, download: f.name, text: f.name }), h('small', { class: 'muted', text: ' ' + t('bak_' + f.kind) + ' · ' + (f.size > 1048576 ? (f.size / 1048576).toFixed(1) + ' MB' : Math.ceil(f.size / 1024) + ' kB') + ' · ' + time(f.time) }));
        })));
        card.appendChild(h('p', {}, h('button', { id: 'bakclear', text: t('bakClear'), onclick: function () {
          dialog(t('bakClearAsk'), t('bakClearWarn'), [{ label: t('cancel') }, { label: t('bakClear'), danger: true, action: function () { api('backupsclear', null, {}).then(function (x) { backupCard(card, { text: x.ok ? t('bakCleared', { n: x.removed }) : x.error, bad: !x.ok }); }); } }]);
        } }), h('small', { class: 'muted', text: ' ' + t('bakClearHelp') })));
      }
      if (!r.writable) card.appendChild(h('p', { class: 'bad', text: t('bakNoWrite') }));
    });
  }
  // ---- who may read the intranet: one list of addresses, changed by pasting
  var ADDRESS = /[^\s@<>()\[\]{}",;:\\\/|=%]+@[^\s@<>()\[\]{}"',;:\\\/|=%]+\.[^\s@<>()\[\]{}"',;:\\\/|=%.]{2,}/g;
  function addressesIn(text) {
    var seen = {}, out = [];
    (String(text).match(ADDRESS) || []).forEach(function (a) {
      a = a.replace(/^[.!?']+|[.!?]+$/g, '').toLowerCase();
      if (a.indexOf('@') > 0 && a.indexOf('..') < 0 && a.indexOf("'@") < 0 && !seen[a]) { seen[a] = 1; out.push(a); }
    });
    return out;
  }
  function membersCard(card, filterText) {
    card.innerHTML = ''; card.appendChild(h('h2', { text: t('memTitle') }));
    api('members').then(function (r) {
      if (!r.ok) { card.appendChild(h('p', { class: 'bad', text: r.error })); return; }
      var have = {}; r.members.forEach(function (m) { have[m.address.toLowerCase()] = 1; });
      card.appendChild(h('p', { id: 'memsum' }, h('b', { text: t('memSum', { n: r.members.length, p: r.pages.length }) }),
        h('small', { class: 'muted', text: ' · ' + (r.sso ? t('memSso') : !r.pages.length ? t('memNoPages') : !r.ordering ? t('memOrderOff') : r.orderPages.length ? t('memOrder', { l: r.orderPages.join(', ') }) : t('memNoOrder')) })));
      // one change: the server prepares the list, the classic transaction saves it, and the list read afterwards says whether it did
      function change(body) {
        api('memberssave', null, body).then(function (x) {
          if (!x.ok) return toast(x.error, true);
          fetch(x.url, { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: x.body }).then(function (y) { return y.text(); }).then(function () {
            // the access rules of the intranet pages and their files follow the list; the classic page starts that when it is shown again
            return fetch('../u5admin/intranetmembershtaccess.php', { credentials: 'same-origin', cache: 'no-store' }).then(function (y) { return y.text(); }, function () {});
          }).then(function () {
            api('members').then(function (now) {
              var got = now.ok ? now.members.map(function (m) { return m.address.toLowerCase(); }).sort() : null;
              toast(got && got.join('\n') === x.expect.join('\n') ? t('memSaved', { a: x.added, r: x.removed, n: got.length }) : t('memFailed'), !(got && got.join('\n') === x.expect.join('\n')));
              membersCard(card);
            });
          }).catch(function () { toast(t('noAnswer'), true); });
        });
      }
      if (r.enrolled) {
        card.appendChild(h('p', { id: 'memauto' }, t('memAuto', { f: r.enrolment, n: r.enrolled }) + ' ', S.boot.may.formdata ? h('button', { id: 'memautoopen', text: t('memAutoOpen'), onclick: function () { F.form = r.enrolment; F.status = ''; F.q = ''; F.with = ''; S.view = 'forms'; shell(); } }) : null));
      } else {
        var paste = h('textarea', { id: 'mempaste', rows: '2', placeholder: t('memPaste'), spellcheck: 'false' }), found = h('span', { id: 'memfound', class: 'muted' });
        var add = h('button', { id: 'memadd', class: 'primary', hidden: 'hidden' }), drop = h('button', { id: 'memdrop', class: 'danger', hidden: 'hidden' });
        var fresh = [], known = [];
        paste.addEventListener('input', function () {
          var all = addressesIn(paste.value);
          fresh = all.filter(function (a) { return !have[a]; }); known = all.filter(function (a) { return have[a]; });
          found.textContent = !paste.value.trim() ? '' : !all.length ? t('memNone') : t('memFound', { n: fresh.length }) + ' · ' + t('memKnown', { n: known.length });
          add.hidden = !fresh.length; add.textContent = t('memAdd', { n: fresh.length });
          drop.hidden = !known.length; drop.textContent = t('memRemoveThese', { n: known.length });
          paste.rows = Math.min(8, Math.max(2, paste.value.split('\n').length));
        });
        add.onclick = function () { change({ add: fresh }); };
        drop.onclick = function () { dialog(t('memRemoveManyAsk', { n: known.length }), t('memRemoveWarn'), [{ label: t('cancel') }, { label: t('memRemove'), danger: true, action: function () { change({ remove: known }); } }]); };
        card.appendChild(h('div', { class: 'mem-paste' }, paste, h('p', {}, add, ' ', drop, ' ', found)));
      }
      if (!r.members.length) card.appendChild(h('p', { class: 'muted', id: 'memempty', text: t('memEmpty') }));
      else {
        var filter = h('input', { type: 'search', id: 'memfilter', placeholder: t('memFilter'), value: filterText || '' }), list = h('ul', { class: 'mem-list', id: 'memlist' }), more = h('p', { class: 'muted', id: 'memmore' });
        var draw = function () {
          var q = filter.value.trim().toLowerCase(), shown = 0, hidden = 0; list.innerHTML = '';
          r.members.forEach(function (m) {
            if (q && m.address.toLowerCase().indexOf(q) < 0) return;
            if (shown >= 300) { hidden++; return; }
            shown++;
            var li = h('li', { 'data-member': m.address, title: m.backend ? t('memBackend') : null }, h('span', { text: m.address }), m.backend ? h('i', { class: 'badge', text: 'u5' }) : null);
            if (!m.backend && !r.sso && r.pages.length) li.appendChild(h('button', { class: 'mem-send', title: t('memSend'), 'aria-label': t('memSend') + ': ' + m.address, text: '✉', onclick: function () {
              var b = this; b.disabled = true;
              api('memberslogin', null, { address: m.address }).then(function (x) { b.disabled = false; toast(x.ok ? t('memSent', { n: m.address }) : x.error, !x.ok); });
            } }));
            if (!r.enrolled) li.appendChild(h('button', { class: 'mem-remove', title: t('memRemove'), 'aria-label': t('memRemove') + ': ' + m.address, text: '×', onclick: function () {
              dialog(t('memRemoveAsk', { n: m.address }), t('memRemoveWarn'), [{ label: t('cancel') }, { label: t('memRemove'), danger: true, action: function () { change({ remove: [m.address] }); } }]);
            } }));
            list.appendChild(li);
          });
          more.textContent = hidden ? t('memMore', { n: hidden }) : '';
        };
        filter.addEventListener('input', draw);
        card.appendChild(h('p', { class: 'mem-tools' }, filter, ' ', h('button', { id: 'memcopy', text: t('memCopy'), onclick: function () {
          var text = r.members.map(function (m) { return m.address; }).join('\n');
          (navigator.clipboard && navigator.clipboard.writeText ? navigator.clipboard.writeText(text) : Promise.reject()).then(function () { toast(t('memCopied', { n: r.members.length })); }, function () {
            dialog(t('memCopy'), h('textarea', { rows: '12', class: 'mem-all', readonly: 'readonly', text: text }), [{ label: t('cancel') }]);
          });
        } })));
        card.appendChild(list); card.appendChild(more); draw();
      }
      if (r.history.length && !r.enrolled) {
        card.appendChild(h('details', { id: 'memhistory' }, h('summary', { text: t('memHistory') }), h('ul', { class: 'mem-history' }, r.history.map(function (e, i) {
          var delta = e.added !== undefined ? ' (+' + e.added + ' −' + e.removed + ')' : '';
          return h('li', { 'data-entry': String(e.id) }, h('span', { text: t('memBy', { d: e.date, by: e.by || '—', n: e.n }) + delta }), i ? h('button', { class: 'mem-restore', text: t('memRestore'), onclick: function () {
            dialog(t('memRestoreAsk', { d: e.date }), t('memRestoreWarn', { n: e.n }), [{ label: t('cancel') }, { label: t('memRestore'), primary: true, action: function () {
              api('membersversion', { id: e.id }).then(function (v) { if (!v.ok) return toast(v.error, true); change({ list: v.members }); });
            } }]);
          } }) : null);
        }))));
      }
    });
  }
  // ---- how the site sends e-mail, and a message that proves it
  function postLine(mail) {
    var box = h('div', { id: 'post' });
    var route = mail.smtp ? t('postSmtp', { h: mail.host || '?', p: mail.port || '?', e: mail.encryption ? ', ' + mail.encryption.toUpperCase() : '' }) : t('postMail');
    box.appendChild(h('p', {}, h('span', { text: t('postTitle') + ': ' + route + '. ' + t('postFrom', { a: mail.sender || '—' }) + ' ' }), h('button', { id: 'posttest', text: t('postTest'), onclick: function () {
      var b = this, state = document.getElementById('poststate'); b.disabled = true; state.className = 'muted'; state.textContent = t('postSending');
      api('mailtest', null, {}).then(function (x) {
        b.disabled = false;
        state.className = x.ok ? 'good' : 'bad';
        state.textContent = x.ok ? t('postOk', { ms: x.ms, to: x.to }) : t('postFail', { why: x.error || '' });
      });
    } })));
    if (mail.senderUnset) box.appendChild(h('p', { class: 'bad', id: 'postunset', text: t('postUnset') }));
    if (mail.smtp && mail.hostUnset) box.appendChild(h('p', { class: 'bad', id: 'posthostunset', text: t('postHostUnset') }));
    box.appendChild(h('p', { id: 'poststate', class: 'muted' }));
    return box;
  }
  // ---- who did what, when: the log of the site, narrowed as one types
  function activityCard(card) {
    card.innerHTML = ''; card.appendChild(h('h2', { text: t('actTitle') }));
    var q = h('input', { type: 'search', id: 'actq', placeholder: t('actFilter') }), who = h('select', { id: 'actwho' }, h('option', { value: '', text: t('actEveryone') }));
    var days = h('select', { id: 'actdays' }, [['', 'actAlways'], ['1', 'actDay'], ['7', 'actWeek'], ['30', 'actMonth']].map(function (d) { return h('option', { value: d[0], text: t(d[1]) }); }));
    var count = h('small', { class: 'muted', id: 'actcount' }), body = h('tbody', { id: 'actrows' }), older = h('button', { id: 'actolder', text: t('actOlder'), hidden: 'hidden' });
    var turn = 0, last = 0, filled = false;
    function load(append) {
      var mine = ++turn;
      api('log', { q: q.value.trim(), who: who.value, days: days.value, before: append ? last : null }).then(function (r) {
        if (mine !== turn) return;
        if (!r.ok) { card.appendChild(h('p', { class: 'bad', text: r.error })); return; }
        if (!filled) { filled = true; r.operators.forEach(function (o) { who.appendChild(h('option', { value: o, text: o })); }); }
        if (!append) body.innerHTML = '';
        r.log.forEach(function (e) {
          var words = e.trx.split(' '), what = h('td', {});
          if (e.object && words.length > 1) {
            what.appendChild(document.createTextNode(words[0] + ' '));
            what.appendChild(h('button', { class: 'ck-go act-open', 'data-object': e.object, title: t('actOpen', { n: e.object }), text: e.object, onclick: function () { openObject(e.object); } }));
            if (words.length > 2) what.appendChild(document.createTextNode(' ' + words.slice(2).join(' ')));
          } else what.textContent = e.trx;
          body.appendChild(h('tr', { 'data-entry': String(e.id) }, h('td', { class: 'nowrap', text: time(e.ts) }), h('td', { text: e.operator || '—' }), what, h('td', { class: 'muted nowrap', text: e.ip })));
          last = e.id;
        });
        if (!r.log.length && !append) body.appendChild(h('tr', {}, h('td', { colspan: '4', class: 'muted', id: 'actnone', text: t('actNone') })));
        count.textContent = ' ' + t('actCount', { n: r.total });
        older.hidden = !r.more;
      });
    }
    var wait = null;
    q.addEventListener('input', function () { clearTimeout(wait); wait = setTimeout(function () { load(false); }, 250); });
    who.addEventListener('change', function () { load(false); }); days.addEventListener('change', function () { load(false); });
    older.onclick = function () { load(true); };
    card.appendChild(h('p', { class: 'act-tools' }, q, ' ', who, ' ', days, count));
    card.appendChild(h('div', { class: 'tablewrap act-wrap' }, h('table', { class: 'records' }, h('thead', {}, h('tr', {}, h('th', { text: t('actWhen') }), h('th', { text: t('actWho') }), h('th', { text: t('actWhat') }), h('th', { text: t('actFrom') }))), body)));
    card.appendChild(h('p', {}, older, h('small', { class: 'muted', text: ' ' + t('actHelp') })));
    load(false);
  }
  // ---- renames that began and did not finish: continued from their record
  function renamesCard(card, state) {
    card.innerHTML = ''; card.appendChild(h('h2', { text: t('rnTitle') }));
    card.appendChild(h('p', { class: 'muted', text: t('rnHelp') }));
    var ul = h('ul', { class: 'rn-list' });
    state.plans.forEach(function (pl) {
      var note = h('span', { class: 'muted rn-note', text: ' ' + t(pl.links ? 'rnLinks' : 'rnNoLinks') + ' · ' + time(pl.since) });
      var go = h('button', { class: 'primary rn-resume', text: t('rnResume'), onclick: function () {
        go.disabled = true; note.className = 'muted rn-note'; note.textContent = ' ' + t('working');
        classicTransaction('rename', pl.old, { name: pl.new, ulinks: pl.links ? 'yes' : 'no' }).then(function (r) {
          if (!r.ok) { go.disabled = false; note.className = 'bad rn-note'; note.textContent = ' ' + r.error; return; }
          return api('carrysource', null, { from: pl.old, to: pl.new }).then(function () {
            toast(t('renamed', { a: pl.old, b: pl.new })); S.objects = null;
            api('renames').then(function (x) { if (x.ok && (x.plans.length || x.unreadable)) renamesCard(card, x); else card.remove(); });
          });
        });
      } });
      ul.appendChild(h('li', { 'data-rename': pl.old + ' ' + pl.new }, h('b', { text: pl.old }), ' → ', h('b', { text: pl.new }), ' ', go, note));
    });
    card.appendChild(ul);
    if (state.unreadable) card.appendChild(h('p', { class: 'bad', id: 'rnunreadable' }, t('rnUnreadable', { n: state.unreadable }) + ' ', h('a', { href: '../u5admin/renaming.php', target: '_blank', rel: 'noopener', text: t('classic') })));
  }
  // ---- the settings in force: what config.php says, beside what it said when it was supplied
  function settingsCard(card) {
    card.innerHTML = ''; card.appendChild(h('h2', { text: t('setTitle') }));
    api('settings').then(function (r) {
      if (!r.ok) { card.appendChild(h('p', { class: 'bad', text: r.error })); return; }
      var q = h('input', { type: 'search', id: 'setq', placeholder: t('setFilter') }), only = h('input', { type: 'checkbox', id: 'setonly' }), body = h('tbody', { id: 'setrows' });
      only.checked = r.differ > 0;
      function draw() {
        var words = q.value.trim().toLowerCase().split(/\s+/).filter(Boolean); body.innerHTML = '';
        r.settings.forEach(function (x) {
          if (only.checked && !x.changed) return;
          var hay = (x.name + ' ' + x.value + ' ' + x.about).toLowerCase();
          if (words.some(function (w) { return hay.indexOf(w) < 0; })) return;
          body.appendChild(h('tr', { 'data-setting': x.name, class: x.changed ? 'set-changed' : '' },
            h('td', { class: 'mono', text: '$' + x.name }), h('td', { class: 'mono set-value', text: x.value === '' ? '\'\'' : x.value }),
            h('td', { class: 'muted mono', text: x.supplied === null ? t('setNotSupplied') : x.changed ? (x.supplied === '' ? '\'\'' : x.supplied) : '=' }),
            h('td', { class: 'muted set-about', title: x.about, text: x.about })));
        });
        if (!body.firstChild) body.appendChild(h('tr', {}, h('td', { colspan: '4', class: 'muted', id: 'setnone', text: t(only.checked && !words.length ? 'setNoneDiffer' : 'actNone') })));
      }
      q.addEventListener('input', draw); only.addEventListener('change', draw);
      card.appendChild(h('p', { class: 'act-tools' }, q, h('label', { class: 'check' }, only, h('span', { text: ' ' + t('setOnly', { n: r.differ }) })), h('small', { class: 'muted', id: 'setcount', text: t('setCount', { n: r.settings.length }) })));
      card.appendChild(h('div', { class: 'tablewrap act-wrap' }, h('table', { class: 'records set-table' }, h('thead', {}, h('tr', {}, h('th', { text: t('setName') }), h('th', { text: t('setHere') }), h('th', { text: t('setSupplied') }), h('th', { text: t('setAbout') }))), body)));
      card.appendChild(h('p', { class: 'muted', text: t('setHelp') }));
      draw();
    });
  }
  // ---- what the site keeps about itself: languages and their phrases, sizes, the words after every title
  var PHRASES = ['recherche', 'term', 'andhit', 'andhits', 'orhit', 'orhits', 'nohit', 'notpub', 'czoom', 'picsfound', 'morepics'];
  var LOGIN = ['logintitle', 'loginintro', 'username', 'password', 'loginbutton', 'loginoutro', 'logout', 'wait'];
  var SIZES = [['largeimg_w', 'szLarge'], ['smallimgL_w', 'szSmallL'], ['smallimgC_w', 'szSmallC'], ['smallimgR_w', 'szSmallR'], ['zoomedimg_w', 'szZoomW'], ['zoomedimg_h', 'szZoomH'],
    ['smallimgL_h', 'szThumb'], ['cropedge', 'szCrop'], ['scrollingalbum_w', 'szAlbumW'], ['scrollingalbum_h', 'szAlbumH'], ['videoplayer_w', 'szVideoW'], ['videoplayer_h', 'szVideoH'],
    ['youtube_w', 'szYouW'], ['youtube_h', 'szYouH'], ['audioplayer_w', 'szAudioW'], ['audioplayer_h', 'szAudioH']];
  function siteCard(card) {
    card.innerHTML = ''; card.appendChild(h('h2', { text: t('siteTitle') }));
    api('site').then(function (r) {
      if (!r.ok) { card.appendChild(h('p', { class: 'bad', text: r.error })); return; }
      // the server prepares the complete list of fields, the classic transaction writes it, and what is read afterwards says whether it did
      function change(what, values, note, done) {
        note.className = 'muted'; note.textContent = t('working');
        api('sitesave', null, Object.assign({ what: what }, values)).then(function (x) {
          if (!x.ok) { note.className = 'bad'; note.textContent = x.error; return; }
          fetch(x.url, { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: x.body }).then(function (y) { return y.text(); }).then(function () {
            return api('site');
          }).then(function (now) {
            var got = now.ok ? (what === 'title' ? now.title : now[what]) : null;
            if (got && JSON.stringify(got) === JSON.stringify(x.expect)) { toast(t('saved')); done(); }
            else { note.className = 'bad'; note.textContent = t('siteFailed'); }
          }).catch(function () { note.className = 'bad'; note.textContent = t('noAnswer'); });
        });
      }
      var used = r.languages.codes.filter(Boolean);
      var gline = null;
      // -- languages
      var lline = h('p', { id: 'sitelanguages' }, h('b', { text: t('siteLanguages') + ': ' }), r.languages.codes.map(function (c, i) { return c ? r.languages.names[i] + ' (' + c + ')' : null; }).filter(Boolean).join(' · ') + ' ');
      if (r.may.languages) lline.appendChild(h('button', { id: 'sitelangedit', text: t('change'), onclick: function () {
        var note = h('p', { class: 'muted', id: 'sitenote', text: t('siteLangHelp') }), inputs = { codes: [], names: [], phrases: {} };
        var head = h('tr', {}, h('th', {})), codes = h('tr', {}, h('th', { text: t('siteCode') })), names = h('tr', {}, h('th', { text: t('siteName') }));
        for (var i = 0; i < 5; i++) {
          head.appendChild(h('th', { text: String(i + 1) + (i ? '' : ' · ' + t('siteFirst')) }));
          var c = h('input', { type: 'text', maxlength: '2', size: '2', class: 'site-code', 'data-code': String(i + 1), value: r.languages.codes[i], autocapitalize: 'off', spellcheck: 'false' });
          c.addEventListener('input', function () { var v = this.value.toLowerCase().replace(/[^a-z]/g, ''); if (v !== this.value) this.value = v; });
          var n = h('input', { type: 'text', maxlength: '255', 'data-name': String(i + 1), value: r.languages.names[i] });
          inputs.codes.push(c); inputs.names.push(n); codes.appendChild(h('td', {}, c)); names.appendChild(h('td', {}, n));
        }
        var table = h('table', { class: 'site-lang' }, h('thead', {}, head), h('tbody', {}, codes, names));
        var phrases = h('tbody', {});
        PHRASES.forEach(function (p) {
          var row = h('tr', {}, h('th', { text: t('ph_' + p) })); inputs.phrases[p] = [];
          for (var i = 0; i < 5; i++) { var x = h('input', { type: 'text', maxlength: '255', 'data-phrase': p + '_' + (i + 1), value: r.languages.phrases[p][i] }); inputs.phrases[p].push(x); row.appendChild(h('td', {}, x)); }
          phrases.appendChild(row);
        });
        table.appendChild(h('tbody', {}, h('tr', {}, h('th', { colspan: '6', class: 'site-sub', text: t('sitePhrases') })))); table.appendChild(phrases);
        var dlg = dialog(t('siteLanguages'), h('div', {}, h('div', { class: 'tablewrap' }, table), note), [{ label: t('cancel') }, { label: t('save'), primary: true, action: function () {
          var values = { codes: inputs.codes.map(function (x) { return x.value; }), names: inputs.names.map(function (x) { return x.value; }), phrases: {} };
          PHRASES.forEach(function (p) { values.phrases[p] = inputs.phrases[p].map(function (x) { return x.value; }); });
          change('languages', values, note, function () { dlg.close(); location.href = './?view=system'; });
          return false;
        } }]);
        dlg.box.classList.add('wide');
      } }));
      card.appendChild(lline);
      // -- what the sign-in page says
      if (r.may.login) {
        gline = h('p', { id: 'sitelogin' }, h('b', { text: t('siteLogin') + ': ' }), h('span', { text: '«' + (r.login.logintitle[0] || '—') + '» · ' + (r.login.loginbutton[0] || '—') + ' ' }));
        gline.appendChild(h('button', { id: 'siteloginedit', text: t('change'), onclick: function () {
          var note = h('p', { class: 'muted', id: 'sitenote', text: t('siteLoginHelp') }), inputs = {}, body = h('tbody', {}), head = h('tr', {}, h('th', {}));
          for (var i = 0; i < 5; i++) head.appendChild(h('th', { text: r.languages.codes[i] ? r.languages.names[i] + ' (' + r.languages.codes[i] + ')' : String(i + 1) }));
          LOGIN.forEach(function (f) {
            var row = h('tr', {}, h('th', { text: t('lg_' + f) })); inputs[f] = [];
            for (var i = 0; i < 5; i++) {
              var x = f === 'loginintro' || f === 'loginoutro' ? h('textarea', { rows: '3', 'data-login': f + '_' + (i + 1), spellcheck: 'false' }) : h('input', { type: 'text', maxlength: '255', 'data-login': f + '_' + (i + 1) });
              x.value = r.login[f][i]; inputs[f].push(x); row.appendChild(h('td', {}, x));
            }
            body.appendChild(row);
          });
          var dlg = dialog(t('siteLogin'), h('div', {}, h('div', { class: 'tablewrap' }, h('table', { class: 'site-lang' }, h('thead', {}, head), body)), note), [{ label: t('cancel') }, { label: t('save'), primary: true, action: function () {
            var values = { login: {} };
            LOGIN.forEach(function (f) { values.login[f] = inputs[f].map(function (x) { return x.value; }); });
            change('login', values, note, function () { dlg.close(); siteCard(card); });
            return false;
          } }]);
          dlg.box.classList.add('wide');
        } }));
      }
      // -- the words after every title
      var tline = h('p', { id: 'sitetitleline' }, h('b', { text: t('siteSuffix') + ': ' }), h('span', { class: 'mono', text: (r.title[0] || '—') }), ' ');
      if (r.may.title) tline.appendChild(h('button', { id: 'sitetitleedit', text: t('change'), onclick: function () {
        var note = h('p', { class: 'muted', id: 'sitenote', text: t('siteSuffixHelp') }), form = h('div', { class: 'form' }), inputs = [];
        for (var i = 0; i < 5; i++) {
          var x = h('input', { type: 'text', maxlength: '255', 'data-title': String(i + 1), value: r.title[i] }); inputs.push(x);
          if (i < Math.max(used.length, 1) || r.title[i]) form.appendChild(h('label', {}, h('span', { text: (r.languages.names[i] || String(i + 1)) + (r.languages.codes[i] ? ' (' + r.languages.codes[i] + ')' : '') }), x));
        }
        form.appendChild(note);
        var dlg = dialog(t('siteSuffix'), form, [{ label: t('cancel') }, { label: t('save'), primary: true, action: function () {
          change('title', { title: inputs.map(function (x) { return x.value; }) }, note, function () { dlg.close(); siteCard(card); });
          return false;
        } }]);
      } }));
      card.appendChild(tline);
      if (gline) card.appendChild(gline);
      // -- sizes
      var z = r.sizes;
      var sline = h('p', { id: 'sitesizes' }, h('b', { text: t('siteSizes') + ': ' }), t('siteSizesSum', { l: z.largeimg_w, s: z.smallimgL_w, zw: z.zoomedimg_w, zh: z.zoomedimg_h, th: z.smallimgL_h, sq: t(z.tosquare ? 'szSquare' : 'szRatio') }) + ' ');
      if (r.may.sizes) sline.appendChild(h('button', { id: 'sitesizesedit', text: t('change'), onclick: function () {
        var note = h('p', { class: 'muted', id: 'sitenote', text: t('siteSizesHelp') }), grid = h('div', { class: 'site-sizes' }), inputs = {};
        SIZES.forEach(function (s) {
          var x = h('input', { type: 'number', min: '0', max: '99999', step: '1', 'data-size': s[0], value: String(z[s[0]]) }); inputs[s[0]] = x;
          grid.appendChild(h('label', {}, h('span', { text: t(s[1]) }), x));
        });
        var square = h('select', { 'data-size': 'tosquare' }, h('option', { value: '1', text: t('szSquare') }), h('option', { value: '0', text: t('szRatio') })); square.value = String(z.tosquare);
        grid.appendChild(h('label', {}, h('span', { text: t('szShape') }), square));
        var dlg = dialog(t('siteSizes'), h('div', {}, grid, note), [{ label: t('cancel') }, { label: t('save'), primary: true, action: function () {
          var values = { tosquare: square.value };
          SIZES.forEach(function (s) { values[s[0]] = inputs[s[0]].value.trim(); });
          change('sizes', values, note, function () { dlg.close(); siteCard(card); });
          return false;
        } }]);
      } }));
      card.appendChild(sline);
    });
  }
  // ---- who can sign in to the backend
  function accountsCard(card) {
    card.innerHTML = ''; card.appendChild(h('h2', { text: t('accTitle') }));
    api('accounts').then(function (r) {
      if (!r.ok) { card.appendChild(h('p', { class: 'bad', text: r.error })); return; }
      // The classic transaction answers with a page; whether it did what was asked is read from the accounts afterwards.
      function run(body, worked, done) {
        api('accountrun', null, body).then(function (x) {
          if (!x.ok) return toast(x.error, true);
          fetch(x.url, { credentials: 'same-origin' }).then(function (y) { return y.text(); }).then(function (text) {
            api('accounts').then(function (now) {
              if (now.ok && worked(now.accounts)) done(text); else toast(t('accFailed'), true);
              accountsCard(card);
            });
          }).catch(function () { toast(t('noAnswer'), true); });
        });
      }
      function find(list, id) { return list.filter(function (x) { return x.id === id; })[0]; }
      var rows = r.accounts.map(function (a) {
        var actions = h('td', { class: 'nowrap' });
        if (r.may.upgrade && !(a.me && a.admin)) actions.appendChild(h('button', { class: 'acc-rights', text: a.admin ? t('accWithdraw') : t('accGrant'), onclick: function () { var want = !a.admin; run({ do: a.admin ? 'withdraw' : 'grant', id: a.id }, function (list) { var x = find(list, a.id); return x && x.admin === want; }, function () { toast(t(want ? 'accGranted' : 'accWithdrawn', { n: a.name })); }); } }));
        if (r.may.delete && !a.me) actions.appendChild(h('button', { class: 'acc-delete danger', text: t('delete'), onclick: function () {
          dialog(t('accDeleteAsk', { n: a.name }), t('accDeleteWarn'), [{ label: t('cancel') }, { label: t('delete'), danger: true, action: function () { run({ do: 'delete', id: a.id }, function (list) { return !find(list, a.id); }, function () { toast(t('accDeleted', { n: a.name })); }); } }]);
        } }));
        return h('tr', { 'data-account': a.name }, h('td', {}, a.name, a.me ? h('small', { class: 'muted', text: ' · ' + t('accYou') }) : null), h('td', { class: 'acc-kind', text: a.admin ? t('accAdmin') : t('accEditor') }), h('td', { class: 'nowrap', text: a.lastUsed ? time(a.lastUsed) : '—' }), actions);
      });
      card.appendChild(h('div', { class: 'tablewrap' }, h('table', { class: 'records' }, h('thead', {}, h('tr', {}, h('th', { text: t('accName') }), h('th', { text: t('accRights') }), h('th', { text: t('accLast') }), h('th', {}))), h('tbody', {}, rows))));
      if (r.may.invite) {
        var mail = h('input', { type: 'email', id: 'accmail', placeholder: 'name@example.org', autocomplete: 'off' });
        var go = h('button', { id: 'accinvite', class: 'primary', text: t('accInvite'), onclick: function () {
          var address = mail.value.trim(), before = r.accounts.length; if (!address) return;
          run({ do: 'invite', mail: address }, function (list) { return list.length === before + 1; }, function (text) {
            var pw = /and password ([0-9a-z]+) sent/.exec(text);
            dialog(t('accInvited', { n: address }), h('div', {}, h('p', { text: t(pw ? 'accInvitedPw' : 'accInvitedSso') }), pw ? h('p', { class: 'mono', id: 'accpassword', text: pw[1] }) : null));
          });
        } });
        mail.addEventListener('keydown', function (e) { if (e.key === 'Enter') go.click(); });
        card.appendChild(h('p', { class: 'acc-invite' }, mail, ' ', go, h('small', { class: 'muted', text: ' ' + t(r.sso ? 'accInviteSso' : 'accInviteHelp') })));
      }
      card.appendChild(h('p', { class: 'muted', text: t('accHelp') }));
    });
  }
  function systemView(body) {
    var main = h('main', { class: 'main system' }); body.appendChild(main);
    main.appendChild(h('div', { class: 'ed-bar' }, h('h1', {}, 'u5CMS NG', h('small', { text: S.boot.version })), h('span', { class: 'spacer' }),
      h('a', { class: 'btn', href: 'https://github.com/u5cms/u5cmsng/blob/main/docs/ng/backend.md', target: '_blank', rel: 'noopener', text: t('help') }),
      h('a', { class: 'btn', href: '../u5admin/', text: t('classic') })));
    var grid = h('div', { class: 'cards' }); main.appendChild(grid);
    api('report').then(function (r) {
      if (!r.ok) { grid.appendChild(h('p', { text: r.error })); return; }
      if (r.renames && (r.renames.plans.length || r.renames.unreadable)) { var rn = h('section', { class: 'card wide', id: 'renames' }); grid.appendChild(rn); renamesCard(rn, r.renames); }
      var rep = h('section', { class: 'card' }, h('h2', { text: t('report') }));
      if (!r.report) rep.appendChild(h('p', { class: 'muted', text: t('noReport') }));
      else {
        rep.appendChild(h('p', { class: 'muted', text: 'u5CMS NG ' + r.report.version + ' · ' + time(r.report.time) }));
        rep.appendChild(h('ul', { class: 'steps' }, r.report.steps.map(function (s) { return h('li', { class: s.status }, h('b', { text: s.id }), h('i', { text: s.status }), h('span', { text: s.detail || '' })); })));
        var inv = r.report.steps.filter(function (s) { return s.id === 'inventory' && s.data; })[0];
        if (inv) rep.appendChild(h('table', { class: 'kv' }, Object.keys(inv.data.usage).map(function (k) { return h('tr', {}, h('td', { text: k }), h('td', { text: String(inv.data.usage[k]) })); })));
      }
      grid.appendChild(rep);
      var chk = h('section', { class: 'card' }, h('h2', { text: t('checks') }), h('ul', { class: 'steps' }, r.checks.map(function (c) { return h('li', { class: c.ok ? 'ok' : (c.optional ? 'skipped' : 'error') }, h('i', { text: c.ok ? 'ok' : (c.optional ? 'off' : '!') }), h('span', { text: t(c.id, { v: c.v || '' }) })); })));
      // ask for the probe files as a visitor would: only the web server can say whether the private folder and the protected files are closed
      var asked = [];
      function ask(id, url, name, done) {
        var li = h('li', { class: 'skipped', id: id }, h('i', { text: '…' }), h('span', { text: t(id + '_wait') }));
        chk.querySelector('ul').appendChild(li);
        asked.push(fetch(url, { cache: 'no-store', credentials: 'omit' }).then(function (x) { return x.text().then(function (body) { return x.status === 200 && body.trim().length === 24 && name.indexOf(body.trim()) > 0; }); })
          .catch(function () { return false; }).then(function (open) { done(li, open); }));
      }
      if (r.probe) ask('c_private', '../fileversions/' + r.probe, r.probe, function (li, open) {
        li.className = open ? 'error' : 'ok'; li.firstChild.textContent = open ? '!' : 'ok'; li.lastChild.textContent = t(open ? 'c_private_open' : 'c_private_ok');
      });
      if (r.filesProbe) ask('c_files', '../r/' + r.filesProbe.file, r.filesProbe.file, function (li, open) {
        var n = r.filesProbe.folders;
        li.className = !open ? 'ok' : n ? 'error' : 'skipped'; li.firstChild.textContent = !open ? 'ok' : n ? '!' : 'off';
        li.lastChild.textContent = t(!open ? 'c_files_ok' : n ? 'c_files_open' : 'c_files_open0', { n: n });
      });
      if (asked.length) Promise.all(asked).then(function () { api('probedone', null, {}); });
      var on = r.checks.some(function (c) { return c.toggle && c.ok; });
      if (S.boot.admin) chk.appendChild(h('p', {}, h('span', { text: t('shortUrls') + ': ' }), h('button', { text: on ? t('disable') : t('enable'), onclick: function () { api('cleanurls', null, { enable: !on }).then(function (x) { toast(x.message || x.error, !x.ok); S.view = 'system'; shell(); }); } })));
      var lay = r.layout || {}, resp = lay.mode === 'responsive';
      var layText = lay.mode === 'template' ? t('layTemplate') : resp ? t('layResponsive', { bp: (lay.breakpoint || 999) + 1 }) : lay.object ? t('layClassic') : t('layNone');
      var layLine = h('p', { id: 'layoutstate' }, h('span', { text: layText.charAt(0).toUpperCase() + layText.slice(1) + '. ' }));
      if (S.boot.admin && lay.object && lay.switchable) {
        layLine.appendChild(h('button', { id: 'layoutswitch', text: resp ? t('useClassic') : t('useResponsive'), onclick: function () { api('layout', null, { enable: !resp }).then(function (x) { toast(x.ok ? t('saved') : x.error, !x.ok); S.view = 'system'; shell(); }); } }));
        layLine.appendChild(document.createTextNode(' '));
        layLine.appendChild(h('a', { class: 'btn', href: './?edit=cssresponsive', text: t('editRules') }));
      }
      if (r.mail) chk.appendChild(postLine(r.mail));
      chk.appendChild(h('p', { class: 'muted', text: 'MariaDB/MySQL ' + r.server }));
      grid.appendChild(chk);
      var fitBox = h('div', { id: 'fitbox' });
      // -- notation of the texts
      var ngOn = S.boot.notation === 'ng', synStep = r.report ? r.report.steps.filter(function (x) { return x.id === 'syntax' && x.data; })[0] : null;
      var notLine = h('p', { id: 'notationstate' }, h('i', { class: 'badge ' + (ngOn ? 'home' : ''), text: ngOn ? 'NG' : t('notClassic') }), ' ', t(ngOn ? 'notNgText' : 'notClassicText'));
      var notCard = h('section', { class: 'card', id: 'notation' }, h('h2', { text: t('notation') }), notLine);
      if (synStep && synStep.data.remainder && synStep.data.remainder.length) notCard.appendChild(h('p', { class: 'muted', id: 'notationrest', text: t('notRest', { n: synStep.data.remainder.length, list: synStep.data.remainder.slice(0, 12).join(', ') }) }));
      if (S.boot.admin) notCard.appendChild(h('p', {}, h('button', { id: 'notationswitch', text: t(ngOn ? 'notUseClassic' : 'notUseNg'), onclick: function () {
        api('notation', null, { to: ngOn ? 'classic' : 'ng' }).then(function (x) { if (!x.ok) { toast(x.error, true); return; } location.href = './?view=system'; }); } }),
        ' ', h('a', { class: 'btn', href: 'https://github.com/u5cms/u5cmsng/blob/main/docs/ng/syntax.md', target: '_blank', rel: 'noopener', text: t('notHelp') })));
      grid.appendChild(notCard);
      grid.appendChild(h('section', { class: 'card', id: 'smallscreens' }, h('h2', { text: t('smallScreens') }), layLine,
        scriptReport(lay.script),
        h('p', {}, h('button', { id: 'fitcheck', text: t('fitCheck'), onclick: function () { (S.objects ? Promise.resolve() : loadList()).then(function () { checkAllPages(fitBox, 360); }); } }), document.createTextNode(' '),
          h('button', { id: 'fitchecktablet', text: t('fitCheckTablet'), onclick: function () { (S.objects ? Promise.resolve() : loadList()).then(function () { checkAllPages(fitBox, 820); }); } })),
        h('p', { class: 'muted', text: t('fitHelp') }), fitBox));
      if (S.boot.may.site) { var sit = h('section', { class: 'card', id: 'site' }); grid.appendChild(sit); siteCard(sit); }
      if (S.boot.may.backup) { var bak = h('section', { class: 'card', id: 'backups' }); grid.appendChild(bak); backupCard(bak); }
      if (S.boot.may.accounts) { var acc = h('section', { class: 'card wide', id: 'accounts' }); grid.appendChild(acc); accountsCard(acc); }
      if (S.boot.may.members) { var mem = h('section', { class: 'card wide', id: 'members' }); grid.appendChild(mem); membersCard(mem); }
      if (S.boot.may.log) { var act = h('section', { class: 'card wide', id: 'activity' }); grid.appendChild(act); activityCard(act); }
      if (S.boot.admin) { var set = h('section', { class: 'card wide', id: 'settings' }); grid.appendChild(set); settingsCard(set); }
      grid.appendChild(h('section', { class: 'card wide' }, h('h2', { text: t('tables') }), h('div', { class: 'tablewrap' }, h('table', { class: 'records' }, h('thead', {}, h('tr', {}, h('th', { text: 'Table' }), h('th', { text: 'Engine' }), h('th', { text: 'Collation' }), h('th', { text: 'Rows' }))),
        h('tbody', {}, r.tables.map(function (x) { return h('tr', {}, h('td', { text: x.name }), h('td', { text: x.engine }), h('td', { text: x.collation }), h('td', { text: String(x.n) })); }))))));
    });
  }
  function runUpdate() {
    var banner = document.getElementById('updatebanner'); banner.innerHTML = ''; banner.appendChild(h('span', { text: t('updateRunning') }));
    var frame = h('iframe', { src: '../u5admin/zr.php', style: 'display:none', sandbox: 'allow-same-origin allow-forms' });
    frame.onload = function () { setTimeout(function () { S.dirty = false; location.href = './'; }, 400); };
    document.body.appendChild(frame);
  }

  // ------------------------------------------------------------------ keys
  document.addEventListener('keydown', function (e) {
    var mod = e.ctrlKey || e.metaKey;
    if (mod && e.key.toLowerCase() === 's') { e.preventDefault(); if (S.view === 'editor') save(); }
    if (mod && e.key.toLowerCase() === 'k') { e.preventDefault(); quickOpen(); }
  });
  window.addEventListener('beforeunload', function (e) { if (S.dirty) { e.preventDefault(); e.returnValue = ''; } });

  // ------------------------------------------------------------------ start
  api('boot').then(function (r) {
    if (!r.ok) { app.textContent = r.error || 'u5CMS could not start.'; return; }
    S.boot = r;
    var first = langs()[0]; S.slot = first ? first.slot : 1;
    if (BOOT.lang) { var m = r.languages.filter(function (l) { return l.code === BOOT.lang && l.active; })[0]; if (m) S.slot = m.slot; }
    return api('list').then(function (l) {
      S.objects = l.ok ? l.objects : [];
      shell();
      if (/[?&]view=system(&|$)/.test(location.search)) { S.view = 'system'; shell(); try { history.replaceState(null, '', './'); } catch (e) {} }
      else if (BOOT.edit) openObject(BOOT.edit);
      else if (r.homepage) openObject(r.homepage);
    });
  });
})();
