/**
 * Story submissions from people who are not agents (2026-12-03).
 * Spec: The Ariel HQ/Platform/specs/story-submission-spec.md. Tara's decisions 3 Dec 2026: go; no introduction
 * fee; paying clients see an approved story for 14 days before Genres subscribers; the public form waits for
 * the lawyer's read of the agreement.
 *
 * POST {action:"story_submission", name, email, country, who, holds:[...], firmness, story, holding, link,
 *       shown_to, agree:true, website}
 *   website = honeypot. Refused with error "closed" unless Script property STORY_FORM_OPEN is "true"
 *   (so nothing can be submitted before Tara opens the form). Stores the row in tab StorySubmissions as New,
 *   emails Tara a review link, and emails the submitter a short receipt.
 * GET  ?action=story_review&t=TOKEN            -> page showing the submission with Approve / Decline buttons
 * GET  ?action=story_review&t=TOKEN&d=approve|decline&go=1 -> sets the status (two steps, so a mail scanner
 *   that opens links cannot approve anything)
 * GET  ?action=stories_approved&key=PUBLISH_SECRET -> approved stories for the daily distribution run, with NO
 *   name, email or token. audience = "clients" until genres_from, then "clients+genres".
 *
 * A submitter's name and contact details never leave this sheet except to Tara. Introductions go through
 * The Ariel only (see the spec), and are recorded in the intro_* columns.
 */
var STORY = {
  TAB: 'StorySubmissions',
  HEADERS: ['id', 'status', 'created_at', 'name', 'email', 'country', 'who', 'holds', 'firmness', 'story', 'holding',
    'link', 'shown_to', 'agreement', 'token', 'reviewed_at', 'clients_from', 'genres_from',
    'intro_requested_by', 'intro_requested_at', 'intro_answer', 'introduced_at', 'note'],
  HOLDS: { story: 'It is my story', people: 'I can reach the people', material: 'I hold material', rights: 'I hold the rights' },
  FIRM: ['Agreed in writing', 'Agreed in conversation', 'Not asked yet', 'It is mine, so nobody else needs to agree'],
  WHO: ['A journalist or writer', 'Part of the story', 'The holder of an archive or collection', 'Something else'],
  AGREEMENT: 'draft-2026-12-03',
  CLIENTS_FIRST_DAYS: 14,
  DAILY_CAP: 500,
  ROUTES: 'https://theariel.tv/get-your-idea-made/'
};

function storyPost_(action, b) {
  if (action === 'story_submission') return storySubmit_(b || {});
  return null;
}

function storyGet_(action, p) {
  if (action === 'stories_approved') return { json: storiesApproved_(p) };
  if (action === 'story_review') return { page: storyReview_(p) };
  return null;
}

function storyOpen_() {
  return String(PropertiesService.getScriptProperties().getProperty('STORY_FORM_OPEN') || '').toLowerCase() === 'true';
}

function storyClean_(v, max) { return String(v == null ? '' : v).replace(/\s+/g, ' ').trim().slice(0, max); }

function storyValidate_(b) {
  var email = String(b.email || '').trim().toLowerCase();
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email) || email.length > 254) return { error: 'invalid_email', message: 'Please check your email address.' };
  var name = storyClean_(b.name, 80);
  if (name.length < 2) return { error: 'name', message: 'Please tell us your name.' };
  var holds = (Array.isArray(b.holds) ? b.holds : String(b.holds || '').split(',')).map(function (h) { return String(h).trim(); })
    .filter(function (h, i, a) { return STORY.HOLDS.hasOwnProperty(h) && a.indexOf(h) === i; });
  if (!holds.length) return { error: 'holds', message: 'We can only take stories where you hold something a producer cannot get elsewhere. See ' + STORY.ROUTES + ' for other routes.' };
  var story = storyClean_(b.story, 900);
  if (story.length < 40) return { error: 'story', message: 'Please tell us the story in a few sentences.' };
  var holding = storyClean_(b.holding, 500);
  if (holding.length < 10) return { error: 'holding', message: 'Please say what you hold, in a sentence.' };
  if (!(b.agree === true || String(b.agree) === 'true')) return { error: 'agree', message: 'Please read and accept the submission agreement.' };
  var link = storyClean_(b.link, 300);
  if (link && !/^https?:\/\/[^\s]+$/i.test(link)) link = '';
  return { rec: { name: name, email: email, country: storyClean_(b.country, 60), who: STORY.WHO.indexOf(b.who) >= 0 ? b.who : '',
    holds: holds.join(', '), firmness: STORY.FIRM.indexOf(b.firmness) >= 0 ? b.firmness : '', story: story, holding: holding,
    link: link, shown_to: storyClean_(b.shown_to, 200) } };
}

function storySubmit_(b) {
  if (b.website) return { ok: true };  // honeypot
  if (!storyOpen_()) return { ok: false, error: 'closed', message: 'Story submissions are not open yet.' };
  var v = storyValidate_(b);
  if (v.error) return { ok: false, error: v.error, message: v.message };
  var rec = v.rec, lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    var sh = ensureTab_(SpreadsheetApp.getActiveSpreadsheet(), STORY.TAB, STORY.HEADERS);
    var now = new Date(), today = Utilities.formatDate(now, 'Europe/London', 'yyyy-MM-dd');
    var last = sh.getLastRow(), n = 0;
    if (last > 1) {
      var rows = sh.getRange(2, 1, last - 1, STORY.HEADERS.length).getValues();
      var cE = STORY.HEADERS.indexOf('email'), cS = STORY.HEADERS.indexOf('story'), cC = STORY.HEADERS.indexOf('created_at');
      for (var i = 0; i < rows.length; i++) {
        if (String(rows[i][cE]).toLowerCase() === rec.email && String(rows[i][cS]) === rec.story) return { ok: true, status: 'received' };  // double click
        var d = rows[i][cC]; if (d && Utilities.formatDate(new Date(d), 'Europe/London', 'yyyy-MM-dd') === today) n++;
      }
    }
    if (n >= STORY.DAILY_CAP) return { ok: false, error: 'busy', message: 'We have had a lot of stories today. Please try again tomorrow.' };
    rec.id = 'S' + Utilities.formatDate(now, 'Europe/London', 'yyMMdd') + '-' + Utilities.getUuid().slice(0, 5);
    rec.status = 'New'; rec.created_at = now; rec.agreement = STORY.AGREEMENT; rec.token = newToken_();
    // text only: a cell starting with = + - @ would be read as a formula
    sh.appendRow(STORY.HEADERS.map(function (h) { var x = rec[h]; return (typeof x === 'string' && /^[=+\-@]/.test(x)) ? "'" + x : (x === undefined ? '' : x); }));
  } finally {
    lock.releaseLock();
  }
  try {
    var url = webUrl_() + '?action=story_review&t=' + rec.token;
    GmailApp.sendEmail(CONFIG.ALERT_TO, '[Story offered] ' + rec.id + ' from ' + rec.name,
      ['Review and approve or decline: ' + url, '', 'From: ' + rec.name + ' <' + rec.email + '>' + (rec.country ? ', ' + rec.country : '') + (rec.who ? ' (' + rec.who + ')' : ''),
        'Holds: ' + rec.holds + (rec.firmness ? ' / ' + rec.firmness : ''), '', 'Story: ' + rec.story, '', 'What they hold: ' + rec.holding,
        rec.link ? 'Link: ' + rec.link : '', rec.shown_to ? 'Shown to: ' + rec.shown_to : '', '',
        'Nothing reaches a producer until you approve it. Approved stories go to paying clients first, then to Genres subscribers after ' + STORY.CLIENTS_FIRST_DAYS + ' days.'].join('\n'));
  } catch (e) { log_('error', 'story alert: ' + e); }
  try { storyReceipt_(rec); } catch (e2) { log_('error', 'story receipt: ' + e2); }
  return { ok: true, status: 'received', id: rec.id };
}

function storyReceipt_(rec) {
  var text = 'Hello ' + rec.name + ',\n\nThank you for telling us your story. We have it, and a person will read it.\n\n' +
    'What happens next: if it fits what a producer on The Ariel is looking for, producers will see a short description, never your name or contact details. ' +
    'If one of them asks to be introduced, we will ask you first, and nothing happens unless you say yes.\n\n' +
    'Most stories we receive do not lead to an introduction, and we may not be able to reply to every one. Your story stays yours, sending it is free, and you can withdraw it at any time by replying to this email.\n\nThe Ariel\nhttps://theariel.tv';
  var opts = { name: CONFIG.SENDER_NAME, replyTo: CONFIG.REPLY_TO };
  if (aliasOk_()) opts.from = CONFIG.FROM_ALIAS;
  GmailApp.sendEmail(rec.email, 'We have your story', text, opts);
}

function storyReview_(p) {
  var sh = ensureTab_(SpreadsheetApp.getActiveSpreadsheet(), STORY.TAB, STORY.HEADERS);
  var row = findRow_(sh, STORY.HEADERS.indexOf('token') + 1, String(p.t || ''));
  if (!row) return { title: 'Link not recognised', body: '<p>This review link does not match a story submission.</p>' };
  var g = function (h) { return cell_(sh, row, h); };
  var d = String(p.d || '');
  if ((d === 'approve' || d === 'decline') && String(p.go) === '1') {
    var now = new Date(), upd = { status: d === 'approve' ? 'Approved' : 'Declined', reviewed_at: now };
    if (d === 'approve') {
      upd.clients_from = Utilities.formatDate(now, 'Europe/London', 'yyyy-MM-dd');
      upd.genres_from = Utilities.formatDate(new Date(now.getTime() + STORY.CLIENTS_FIRST_DAYS * 86400000), 'Europe/London', 'yyyy-MM-dd');
    }
    setCells_(sh, row, upd);
    return { title: d === 'approve' ? 'Approved' : 'Declined', body: '<p>' + esc_(String(g('id'))) + ' is now <strong>' + upd.status + '</strong>.' +
      (d === 'approve' ? ' Paying clients can be sent it from ' + upd.clients_from + ', Genres subscribers from ' + upd.genres_from + '.' : ' Nothing was sent to the submitter.') + '</p>' };
  }
  var base = webUrl_() + '?action=story_review&t=' + encodeURIComponent(String(p.t)) + '&go=1&d=';
  var line = function (k, v2) { return v2 ? '<p><strong>' + k + ':</strong> ' + esc_(String(v2)) + '</p>' : ''; };
  return { title: 'Story offered: ' + String(g('id')), body: '<p class="small">Status: ' + esc_(String(g('status'))) + '</p>' +
    line('From', g('name') + ' <' + g('email') + '>') + line('Country', g('country')) + line('They are', g('who')) + line('Holds', g('holds')) + line('How firm', g('firmness')) +
    line('Story', g('story')) + line('What they hold', g('holding')) + line('Link', g('link')) + line('Shown to', g('shown_to')) +
    '<p class="small">Before approving, check it is genuine, that nobody is defamed or put at risk, that no child or vulnerable person can be identified, and that the rights are not with an agent.</p>' +
    '<p><a class="btn" href="' + base + 'approve">Approve</a> &nbsp; <a href="' + base + 'decline">Decline</a></p>' };
}

function storiesApproved_(p) {
  var secret = PropertiesService.getScriptProperties().getProperty('PUBLISH_SECRET');
  if (!secret || String(p.key || '') !== secret) return { ok: false, error: 'forbidden' };
  var sh = ensureTab_(SpreadsheetApp.getActiveSpreadsheet(), STORY.TAB, STORY.HEADERS);
  var last = sh.getLastRow(), out = [];
  if (last > 1) {
    var today = Utilities.formatDate(new Date(), 'Europe/London', 'yyyy-MM-dd');
    var iso = function (x) { return x instanceof Date ? Utilities.formatDate(x, 'Europe/London', 'yyyy-MM-dd') : String(x || '').slice(0, 10); };
    sh.getRange(2, 1, last - 1, STORY.HEADERS.length).getValues().forEach(function (r) {
      var o = {}; STORY.HEADERS.forEach(function (h, i) { o[h] = r[i]; });
      if (String(o.status) !== 'Approved') return;
      var gf = iso(o.genres_from);
      out.push({ id: String(o.id), story: String(o.story), holding: String(o.holding), holds: String(o.holds), firmness: String(o.firmness),
        source_kind: o.who === 'A journalist or writer' ? 'Journalist' : (o.who === 'The holder of an archive or collection' ? 'Archive' : (o.who === 'Part of the story' ? 'First-hand' : '')),
        country: String(o.country), link: String(o.link), confirmed: iso(o.clients_from), genres_from: gf,
        audience: (gf && today >= gf) ? 'clients+genres' : 'clients' });
    });
  }
  return { ok: true, stories: out };
}
