/* The Ariel - agency rights pages. One script for four views, picked by <body data-view>:
 *   catalogue  /rights/<slug>/          (also the enquiry page when ?t=ID)
 *   edit       /rights/<slug>/edit/?k=  (the agency's private page)
 *   guide      /rights/<slug>/guide/    (print-ready rights guide; ?k= shows the draft before going public)
 * Data comes from the Review of Reviews Apps Script (Agencies.js). 10 Nov 2026.
 * 26 Nov 2026: every title on a page is the agency's private BACKLIST (inventory, no rights status shown);
 * the RIGHTS CATALOGUE is the selection they curate from it (in_guide === true). Producers only see the catalogue. */
(function () {
  'use strict';
  var ENDPOINT = 'https://script.google.com/macros/s/AKfycbz2LY8eW--gMExOT-SkEgxytey5bBdULHkRTsjokCtukJJqQViFYG4PmiUPZQx0ENCqAw/exec';
  var SITE = 'https://theariel.tv/rights/';
  var body = document.body, VIEW = body.getAttribute('data-view'), SLUG = body.getAttribute('data-slug');
  var Q = new URLSearchParams(location.search);
  var K = Q.get('k') || '';
  var app = document.getElementById('app');

  var STATUS = {
    available: { label: 'Available', long: 'Film/TV rights available' },
    optioned: { label: 'Under option', long: 'Under option' },
    produced: { label: 'Adapted', long: 'Previously adapted' },
    not_available: { label: 'Not available', long: 'Not available' },
    check: { label: 'To check', long: 'Rights to be confirmed' },
    unconfirmed: { label: 'To confirm', long: 'Rights to be confirmed by the agency' }
  };
  /* Outside the agency's private page, nothing reads "Available" until the agency has confirmed it. */
  function eff(t) { return t.confirmed === false ? 'unconfirmed' : t.status; }
  var SECTION_ORDER = ['Fiction', 'Non-fiction', "Children's & YA", 'Backlist & Estates'];
  var FORMS = ['Fiction', 'Non-fiction', "Children's", 'Young adult'];
  var STAGES = ['Published', 'Forthcoming', 'On submission', 'Proposal'];
  var MATERIAL = ['', 'Finished copies', 'Proofs', 'Edited manuscript', 'Unedited manuscript', 'Proposal', 'Sample chapters'];

  /* ───────── helpers ───────── */
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function $(sel, el) { return (el || document).querySelector(sel); }
  function $$(sel, el) { return Array.prototype.slice.call((el || document).querySelectorAll(sel)); }
  function get(params) {
    return fetch(ENDPOINT + '?' + new URLSearchParams(params).toString()).then(function (r) { return r.json(); });
  }
  function post(payload) {
    return fetch(ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(payload) }).then(function (r) { return r.json(); });
  }
  function surname(a) {
    a = String(a || '').replace(/^the estate of\s+/i, '').replace(/\s*\(.*\)$/, '').trim();
    var p = a.split(/\s+/); return (p[p.length - 1] || '').toLowerCase();
  }
  function sectionOf(t) {
    if (t.section) return t.section;
    if (t.form === "Children's" || t.form === 'Young adult') return "Children's & YA";
    return t.form === 'Non-fiction' ? 'Non-fiction' : 'Fiction';
  }
  /* Some agencies represent other agencies' lists (Catapult handles CMM's screen rights). */
  function viaOf(t, ag) { return t.via_agency || (ag && (ag.short || ag.name)) || ''; }
  function vias(titles, ag) { var o = []; titles.forEach(function (t) { var v = viaOf(t, ag); if (o.indexOf(v) < 0) o.push(v); }); return o.length > 1 ? o : []; }
  function inCat(t) { return t.in_guide === true; }
  function storyHtml(t, cls) { return t.story ? '<p class="' + (cls || 'story') + '">' + esc(t.story) + '</p>' : ''; }
  function seriesText(t) { return t.series ? t.series + (t.series_no ? ' #' + t.series_no : '') : ''; }
  function yearNum(t) { var m = /(\d{4})/.exec(t.pub_date || t.year || ''); return m ? +m[1] : 0; }
  function sorter(kind) {
    return function (a, b) {
      if (kind === 'date') return (yearNum(b) - yearNum(a)) || surname(a.author).localeCompare(surname(b.author));
      if (kind === 'title') return a.title.replace(/^(the|a|an)\s+/i, '').localeCompare(b.title.replace(/^(the|a|an)\s+/i, ''));
      if (kind === 'recent') return String(b.updated_at || '').localeCompare(String(a.updated_at || ''));
      return surname(a.author).localeCompare(surname(b.author)) || a.title.localeCompare(b.title);
    };
  }
  function when(t) {
    if (t.stage && t.stage !== 'Published') return t.stage + (t.pub_date || t.year ? ', ' + (t.pub_date || t.year) : '');
    return t.pub_date || t.year || '';
  }
  function lapseText(t) {
    if (t.status !== 'optioned') return '';
    var s = t.optioned_to && (VIEW === 'edit' || t.show_optioned_to) ? 'to ' + t.optioned_to : '';
    if (t.option_lapse) {
      var d = new Date(t.option_lapse);
      s += (s ? '; ' : '') + 'lapses ' + (isNaN(d) ? t.option_lapse : d.toLocaleDateString('en-GB', { month: 'short', year: 'numeric' }));
    }
    return s;
  }
  function chip(st) { return '<span class="chip st-' + esc(st) + '">' + esc((STATUS[st] || STATUS.check).label) + '</span>'; }
  var IMG = {};
  function coverSrc(t) {
    var c = t.cover || '';
    if (/^img:/.test(c)) return IMG[c.slice(4)] || '';
    return /^https:\/\//.test(c) ? c : '';
  }
  function coverHtml(t, cls) {
    var src = coverSrc(t);
    if (src) return '<img class="' + (cls || 'cv') + '" src="' + esc(src) + '" alt="Cover of ' + esc(t.title) + '" loading="lazy" referrerpolicy="no-referrer">';
    return '<div class="ph ' + (cls || '') + '" aria-hidden="true"><span class="t">' + esc(t.title) + '</span><span class="a">' + esc(t.author) + '</span></div>';
  }
  function loadImages(slug, items) {
    var ids = [];
    items.forEach(function (x) { var c = typeof x === 'string' ? x : x.cover; if (/^img:/.test(c || '') && !IMG[c.slice(4)]) ids.push(c.slice(4)); });
    if (!ids.length) return Promise.resolve();
    var chunks = [];
    for (var i = 0; i < ids.length; i += 20) chunks.push(ids.slice(i, i + 20));
    return Promise.all(chunks.map(function (c) {
      return get({ action: 'agency_imgs', slug: slug, ids: c.join(',') }).then(function (r) { if (r.ok) Object.keys(r.images).forEach(function (k) { IMG[k] = r.images[k]; }); }).catch(function () {});
    }));
  }
  function toast(msg) {
    var t = document.createElement('div'); t.className = 'toast'; t.setAttribute('role', 'status'); t.textContent = msg;
    document.body.appendChild(t); setTimeout(function () { t.remove(); }, 3200);
  }
  function enquireUrl(id, via) { return SITE + SLUG + '/?t=' + encodeURIComponent(id) + (via ? '&via=' + via : ''); }
  function qrSvg(text, cell) {
    if (!window.qrcode) return '';
    var q = window.qrcode(0, 'M'); q.addData(text); q.make();
    return q.createSvgTag({ cellSize: cell || 3, margin: 1, scalable: true });
  }
  function fairsHtml(fairs, cls) {
    return (fairs || []).filter(function (f) { return f.fair; }).map(function (f) {
      return '<div class="' + cls + '"><b>' + esc(f.fair) + (f.dates ? ' &middot; ' + esc(f.dates) : '') + '</b>' + esc(f.where || '') + (f.who ? '<br><span>' + esc(f.who) + '</span>' : '') + '</div>';
    }).join('');
  }
  var ICON = {
    check: '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12.5l5 5L20 6.5"/></svg>',
    doc: '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 3H6a1 1 0 0 0-1 1v16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V8z"/><path d="M14 3v5h5M9 13h6M9 17h6"/></svg>',
    share: '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="M8.6 13.5l6.8 4M15.4 6.5l-6.8 4"/></svg>',
    mail: '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="1"/><path d="M3 7l9 6 9-6"/></svg>'
  };

  /* ───────── enquiry form (modal on the catalogue, full page on ?t=) ───────── */
  function enquiryForm(t, agency, via) {
    return '<form class="enq-form" novalidate>' +
      '<input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">' +
      '<div class="row2"><div class="field"><label for="en-n">Your name</label><input id="en-n" name="name" autocomplete="name" required></div>' +
      '<div class="field"><label for="en-e">Email</label><input id="en-e" name="email" type="email" autocomplete="email" required></div></div>' +
      '<div class="row2"><div class="field"><label for="en-c">Company</label><input id="en-c" name="company" autocomplete="organization"></div>' +
      '<div class="field"><label for="en-r">Role</label><input id="en-r" name="role" placeholder="Producer, development exec"></div></div>' +
      '<div class="field"><label for="en-m">What interests you? <span style="text-transform:none;font-weight:400">(optional)</span></label><textarea id="en-m" name="message" placeholder="A line or two about you and why this title"></textarea></div>' +
      '<p class="hint" style="font-size:14px;color:var(--muted);margin:0 0 12px">We’ll introduce you by email to ' + esc(agency.contact_name || 'the agency') + (agency.contact_name ? ' at ' + esc(agency.name) : '') +
      '. The conversation is then between you and the agency.</p>' +
      '<button class="btn dark" type="submit">' + ICON.mail + 'Introduce me</button> <span class="msg" role="status" style="margin-left:8px;color:var(--no)"></span>' +
      '</form>';
  }
  function wireEnquiry(root, t, agency, via, onDone) {
    var f = $('.enq-form', root);
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var d = Object.fromEntries(new FormData(f).entries());
      var msg = $('.msg', f), btn = $('button[type=submit]', f);
      if (!d.name || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(d.email || '')) { msg.textContent = 'Please add your name and email.'; return; }
      btn.disabled = true; msg.style.color = 'var(--muted)'; msg.textContent = 'Sending…';
      post(Object.assign({ action: 'agency_enquire', slug: SLUG, id: t.id, via: via }, d)).then(function (r) {
        if (!r.ok) { btn.disabled = false; msg.style.color = 'var(--no)'; msg.textContent = r.message || 'Sorry, that did not send. Please try again.'; return; }
        f.outerHTML = '<div class="done"><div class="gk">Done</div><h3>Check your inbox</h3><p>We’ve introduced you to ' + esc(r.contact_name || agency.contact_name || 'the agency') +
          ' at ' + esc(r.agency || agency.name) + ' about <b>' + esc(t.title) + '</b>. Reply to that email to carry on the conversation.</p></div>';
        if (onDone) onDone();
      }).catch(function () { btn.disabled = false; msg.style.color = 'var(--no)'; msg.textContent = 'Network problem. Please try again.'; });
    });
  }

  function enquiryPage(id, via) {
    app.innerHTML = '<div class="loading">Loading…</div>';
    get({ action: 'agency_title', slug: SLUG, id: id }).then(function (r) {
      if (!r.ok && r.error === 'off') { app.innerHTML = '<div class="gate"><h1>' + esc(r.agency.name) + '</h1><p>Enquiries through this link are closed. Please contact the agency directly' + (r.agency.site ? ' via <a href="' + esc(r.agency.site) + '">their website</a>' : '') + '.</p></div>'; return; }
      if (!r.ok) { app.innerHTML = '<div class="gate"><h1>Title not found</h1><p>That title is no longer listed. Please contact the agency directly.</p></div>'; return; }
      var t = r.title, ag = r.agency;
      document.title = t.title + ' - screen rights enquiry | ' + ag.name;
      return loadImages(SLUG, [t]).then(function () {
        var lapse = lapseText(t);
        app.innerHTML = '<div class="wrap"><article class="enq"><div class="top">' + coverHtml(t, '') +
          '<div><div class="kicker" style="color:var(--gold-light);font-size:12px;font-weight:900;letter-spacing:.14em;text-transform:uppercase">' + esc(ag.name) + ' &middot; Screen rights enquiry</div>' +
          '<h1>' + esc(t.title) + '</h1><div style="color:#E9E5DD">' + esc(t.author) + (when(t) ? ' &middot; ' + esc(when(t)) : '') + '</div>' +
          '<div style="margin-top:8px">' + chip(eff(t)) + (lapse ? ' <span style="font-size:13px;color:#E9E5DD">' + esc(lapse) + '</span>' : '') + '</div></div></div>' +
          '<div class="dlg-b">' + storyHtml(t) + (t.pitch ? '<p style="margin-top:0">' + esc(t.pitch) + '</p>' : '') + (t.credentials ? '<p style="color:var(--muted);font-style:italic">' + esc(t.credentials) + '</p>' : '') +
          enquiryForm(t, ag, via) + '</div></article>' +
          (ag.visibility !== 'private' ? '<p style="text-align:center"><a href="./">See every title from ' + esc(ag.name) + '</a></p>' : '') + '</div>';
        wireEnquiry(app, t, ag, via);
      });
    }).catch(function () { app.innerHTML = '<div class="gate"><h1>Sorry</h1><p>We could not load that page. Please try again in a moment.</p></div>'; });
  }

  /* ───────── catalogue ───────── */
  function catalogue() {
    if (Q.get('t')) return enquiryPage(Q.get('t'), Q.get('via') || 'web');
    var pw = '';
    try { pw = sessionStorage.getItem('ariel-pw-' + SLUG) || ''; } catch (e) {}
    load();
    function load() {
      app.innerHTML = '<div class="loading">Loading the list…</div>';
      get({ action: 'agency_public', slug: SLUG, pw: pw }).then(function (r) {
        if (!r.ok && (r.error === 'password' || r.error === 'wrong_password')) return gate(r);
        if (!r.ok) {
          app.innerHTML = '<div class="gate"><h1>' + esc(r.name || 'This list') + '</h1><p>' + (r.error === 'off' ? 'This rights list is not available. Please contact the agency directly.' : 'This rights list is private. If you were sent a guide, use the Enquire link next to any title, or contact the agency directly.') + '</p></div>';
          return;
        }
        try { if (pw) sessionStorage.setItem('ariel-pw-' + SLUG, pw); } catch (e) {}
        loadImages(SLUG, r.titles.concat([{ cover: r.agency.cover_image || '' }, { cover: r.agency.logo || '' }])).then(function () { renderCatalogue(r.agency, r.titles); });
      }).catch(function () { app.innerHTML = '<div class="gate"><h1>Sorry</h1><p>We could not load this list. Please try again.</p></div>'; });
    }
    function gate(r) {
      app.innerHTML = '<form class="gate"><h1>' + esc(r.name) + '</h1><p>This rights list is password protected.</p>' +
        '<div class="field"><label for="pw">Password</label><input id="pw" type="password" autocomplete="current-password" required></div>' +
        (r.error === 'wrong_password' ? '<p style="color:var(--no)">That password did not work.</p>' : '') +
        '<button class="btn dark" type="submit">Open the list</button></form>';
      $('form', app).addEventListener('submit', function (e) { e.preventDefault(); pw = $('#pw').value; load(); });
      $('#pw').focus();
    }
  }

  function renderCatalogue(ag, titles) {
    document.title = ag.name + ' - ' + (ag.guide_title || 'Film & TV Rights') + ' | The Ariel';
    if (ag.accent) document.documentElement.style.setProperty('--accent', ag.accent);
    var latest = titles.reduce(function (m, t) { return t.updated_at > m ? t.updated_at : m; }, '');
    var state = { q: '', sort: ag.guide_sort || 'author', f: 'all' };
    var highlights = titles.filter(function (t) { return t.status === 'optioned' || t.status === 'produced'; });
    var V = vias(titles, ag);
    app.innerHTML =
      '<section class="hero" style="background:var(--accent)"><div class="wrap">' +
      '<div class="kicker">' + esc(ag.guide_title || 'Film & TV Rights') + (ag.season ? ' &middot; ' + esc(ag.season) : '') + '</div>' +
      (coverSrc({ cover: ag.logo || '' }) ? '<img src="' + esc(coverSrc({ cover: ag.logo })) + '" alt="' + esc(ag.name) + '" style="max-height:64px;max-width:240px;background:#FFF;padding:8px;border-radius:4px;margin:10px 0 4px">' : '') +
      '<h1>' + esc(ag.name) + '</h1>' + (ag.intro ? '<p>' + esc(ag.intro) + '</p>' : '<p>Titles available for film and television adaptation. Ask about any title and we’ll introduce you to the agency.</p>') +
      '<div class="meta">' + titles.length + ' titles' + (latest ? ' &middot; updated ' + new Date(latest).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' }) : '') +
      (ag.contact_name ? ' &middot; Film &amp; TV: ' + esc(ag.contact_name) : '') + '</div>' +
      (ag.fairs && ag.fairs.length ? '<div class="fairs">' + fairsHtml(ag.fairs, 'fair') + '</div>' : '') +
      '<div class="ed-actions"><a class="btn primary" href="guide/' + (location.search.indexOf('pw') >= 0 ? '' : '') + '">' + ICON.doc + 'Rights guide (PDF)</a></div>' +
      '</div></section>' +
      '<div class="tools"><div class="wrap">' +
      '<input type="search" id="q" placeholder="Search titles and authors" aria-label="Search titles and authors">' +
      '<label class="sr" for="sort">Sort</label><select id="sort"><option value="author">Author A to Z</option><option value="date">Newest first</option><option value="title">Title A to Z</option></select>' +
      '<div class="chips" role="group" aria-label="Filter">' +
      [['all', 'All'], ['Fiction', 'Fiction'], ['Non-fiction', 'Non-fiction'], ["Children's & YA", "Children's & YA"], ['available', 'Available now']].map(function (x) {
        return '<button type="button" class="fchip" data-f="' + esc(x[0]) + '" aria-pressed="' + (x[0] === 'all') + '">' + esc(x[1]) + '</button>';
      }).concat(V.map(function (v) { return '<button type="button" class="fchip" data-f="via:' + esc(v) + '" aria-pressed="false">' + esc(v) + '</button>'; })).join('') + '</div><span class="count" id="count" aria-live="polite"></span></div></div>' +
      '<main class="wrap" id="list"></main>' +
      '<dialog id="dlg" aria-labelledby="dlg-title"></dialog>';
    $('#sort').value = state.sort;
    function draw() {
      var q = state.q.toLowerCase();
      var list = titles.filter(function (t) {
        if (q && (t.title + ' ' + t.author + ' ' + (t.pitch || '') + ' ' + (t.genre || '')).toLowerCase().indexOf(q) < 0) return false;
        if (state.f === 'available') return eff(t) === 'available';
        if (state.f.indexOf('via:') === 0) return viaOf(t, ag) === state.f.slice(4);
        if (state.f !== 'all') return sectionOf(t) === state.f || (state.f === 'Fiction' && sectionOf(t) === 'Backlist & Estates' && t.form === 'Fiction') || (state.f === 'Non-fiction' && sectionOf(t) === 'Backlist & Estates' && t.form === 'Non-fiction');
        return true;
      }).sort(sorter(state.sort));
      $('#count').textContent = list.length + ' of ' + titles.length;
      var html = '';
      if (!q && state.f === 'all' && highlights.length) {
        html += '<h2 class="section-h">Under option &amp; adapted<span class="n">' + highlights.length + '</span></h2><div class="grid">' + highlights.map(card).join('') + '</div>';
      }
      html += '<h2 class="section-h">' + (state.f === 'all' ? 'All titles' : esc(state.f === 'available' ? 'Available now' : state.f.replace(/^via:/, ''))) + '<span class="n">' + list.length + '</span></h2>';
      html += list.length ? '<div class="grid">' + list.map(card).join('') + '</div>' : '<p>No titles match.</p>';
      $('#list').innerHTML = html;
    }
    function card(t) {
      var lapse = lapseText(t);
      return '<article class="card">' + coverHtml(t, 'cv') + '<div class="body">' +
        '<div>' + chip(eff(t)) + (t.genre ? ' <span class="count">' + esc(t.genre) + '</span>' : '') + '</div>' +
        '<h3>' + esc(t.title) + '</h3><div class="by">' + esc(t.author) + (when(t) ? ' &middot; ' + esc(when(t)) : '') + '</div>' +
        (seriesText(t) || t.aka || V.length ? '<div class="count">' + [seriesText(t), t.aka ? 'also published as ' + t.aka : '', V.length ? 'via ' + viaOf(t, ag) : ''].filter(Boolean).map(esc).join(' &middot; ') + '</div>' : '') +
        (lapse ? '<div class="count">' + esc(lapse) + '</div>' : '') + storyHtml(t) +
        (t.pitch ? '<p class="pitch">' + esc(t.pitch.length > 260 ? t.pitch.slice(0, 250) + '…' : t.pitch) + '</p>' : '') +
        (t.credentials ? '<p class="cred">' + esc(t.credentials) + '</p>' : '') +
        '<div class="act"><button class="btn small" type="button" data-enq="' + esc(t.id) + '">' + ICON.mail + 'Enquire</button></div></div></article>';
    }
    $('#q').addEventListener('input', function (e) { state.q = e.target.value; draw(); });
    $('#sort').addEventListener('change', function (e) { state.sort = e.target.value; draw(); });
    $$('.fchip').forEach(function (b) { b.addEventListener('click', function () { state.f = b.dataset.f; $$('.fchip').forEach(function (x) { x.setAttribute('aria-pressed', x === b); }); draw(); }); });
    $('#list').addEventListener('click', function (e) {
      var b = e.target.closest('[data-enq]'); if (!b) return;
      var t = titles.filter(function (x) { return x.id === b.dataset.enq; })[0];
      var dlg = $('#dlg');
      dlg.innerHTML = '<div class="dlg-h"><div class="k">Screen rights enquiry</div><h2 id="dlg-title">' + esc(t.title) + '</h2><div>' + esc(t.author) + '</div></div>' +
        '<div class="dlg-b">' + enquiryForm(t, ag, 'catalogue') + '<p style="text-align:right;margin:10px 0 0"><button class="btn ghost" type="button" data-close>Close</button></p></div>';
      wireEnquiry(dlg, t, ag, 'catalogue');
      $('[data-close]', dlg).addEventListener('click', function () { dlg.close(); });
      dlg.showModal();
    });
    draw();
  }

  /* ───────── editor (private) ───────── */
  function editor() {
    if (!K) { app.innerHTML = '<div class="gate"><h1>Private page</h1><p>Please use the link from your email.</p></div>'; return; }
    app.innerHTML = '<div class="loading">Loading your list…</div>';
    get({ action: 'agency_get', slug: SLUG, k: K }).then(function (r) {
      if (!r.ok) { app.innerHTML = '<div class="gate"><h1>Link not recognised</h1><p>Please use the latest link from your email, or write to <a href="mailto:tara@theariel.tv">tara@theariel.tv</a>.</p></div>'; return; }
      var covers = r.titles.map(function (t) { return t.cover || ''; }).concat([r.agency.cover_image || '', r.agency.logo || '']);
      return loadImages(SLUG, covers).then(function () { Editor(r.agency, r.titles, r.enquiries || []); });
    }).catch(function () { app.innerHTML = '<div class="gate"><h1>Sorry</h1><p>We could not load your page. Please refresh.</p></div>'; });
  }

  function Editor(ag, titles, enquiries) {
    document.title = ag.name + ' - your backlist and rights catalogue | The Ariel';
    var byId = {}; titles.forEach(function (t) { byId[t.id] = t; });
    var pending = {}, pendingAgency = null, timer = null, catAdd = {}, catRemove = {};
    var state = { tab: 'cat', cat: { q: '', sort: 'author', f: 'all' }, back: { q: '', sort: 'author', f: 'all' } };
    var startedWith = titles.filter(inCat).length;
    var recentFrom = new Date().getFullYear() - 2;
    function isRecent(t) { return (t.stage && t.stage !== 'Published') || yearNum(t) >= recentFrom; }
    var guideUrl = '../guide/?k=' + encodeURIComponent(K);
    function authorDocUrl(a) { return guideUrl + '&author=' + encodeURIComponent(a); }
    var EV = vias(titles, ag);
    var publicUrl = SITE + SLUG + '/';

    app.innerHTML =
      '<section class="hero ed-hero"><div class="wrap">' +
      '<div class="kicker">Private &middot; only you can see this page</div>' +
      '<h1>' + esc(ag.name) + ': your backlist and rights catalogue</h1>' +
      '<p>We’ve built your <b>backlist</b> from your website so you don’t have to start from scratch. It’s your working list, and only you see it. ' +
      'Your <b>rights catalogue</b> is the selection you choose from it, and it’s the only part producers ever see. ' +
      (startedWith ? 'We’ve started it with your most recent titles: add or take away any title in one click. ' : 'Add any title to it in one click. ') +
      'Your rights guide, with an Enquire link and QR code for every title, builds itself from your catalogue.</p>' +
      '<div class="stats" id="stats"></div>' +
      '<div class="ed-actions">' +
      '<button class="btn primary" type="button" id="confirm-all">' + ICON.check + '<span>My catalogue is correct: confirm it</span></button>' +
      '<a class="btn" href="' + esc(guideUrl) + '" target="_blank" rel="noopener">' + ICON.doc + 'Rights guide (PDF)</a>' +
      '<button class="btn" type="button" data-goto="share">' + ICON.share + 'Share settings</button>' +
      '<button class="btn" type="button" id="export">' + ICON.doc + 'Download spreadsheet</button>' +
      '<span class="save-state" id="save" role="status" style="color:#E9E5DD"></span></div>' +
      '<p class="meta" style="margin-top:16px">Free for agencies. Your page is private unless you choose otherwise. Anything you add that isn’t public, like unpublished titles, option dates and notes, is never shared.</p></div></section>' +
      '<div class="wrap"><div class="tabs" role="tablist">' +
      [['cat', 'Rights catalogue'], ['back', 'Backlist'], ['add', 'Add titles'], ['guide', 'Guide & book fairs'], ['enq', 'Enquiries' + (enquiries.length ? ' (' + enquiries.length + ')' : '')], ['share', 'Sharing']].map(function (x) {
        return '<button class="tab" role="tab" type="button" id="tab-' + x[0] + '" aria-controls="p-' + x[0] + '" aria-selected="' + (x[0] === 'cat') + '" data-tab="' + x[0] + '">' + x[1] + '</button>';
      }).join('') + '</div>' +
      '<div class="panel" role="tabpanel" id="p-cat" aria-labelledby="tab-cat"></div>' +
      '<div class="panel" role="tabpanel" id="p-back" aria-labelledby="tab-back" hidden></div>' +
      '<div class="panel" role="tabpanel" id="p-add" aria-labelledby="tab-add" hidden></div>' +
      '<div class="panel" role="tabpanel" id="p-guide" aria-labelledby="tab-guide" hidden></div>' +
      '<div class="panel" role="tabpanel" id="p-enq" aria-labelledby="tab-enq" hidden></div>' +
      '<div class="panel" role="tabpanel" id="p-share" aria-labelledby="tab-share" hidden></div></div>' +
      '<input type="file" id="file" accept="image/jpeg,image/png,image/webp" hidden>' +
      '<footer class="site" style="margin-top:40px">Only you see your backlist. Producers only ever see your rights catalogue. If a producer’s brief matches a title on your backlist, we ask you first. The Ariel matches the story topline to producers. When a producer is a match and rights are available, we introduce them to you by email. We never pass on manuscripts or take part in negotiations. &middot; <a href="mailto:tara@theariel.tv">tara@theariel.tv</a></footer>';

    function stats() {
      var c = { all: titles.length, cat: 0, unconf: 0 };
      titles.forEach(function (t) { if (inCat(t)) { c.cat++; if (!t.confirmed) c.unconf++; } });
      $('#stats').innerHTML = [['all', 'On your backlist'], ['cat', 'In your catalogue'], ['unconf', 'Catalogue titles to confirm']].map(function (x) {
        return '<div class="stat"><b>' + (c[x[0]] || 0) + '</b><span>' + x[1] + '</span></div>';
      }).join('');
      var b = $('#confirm-all');
      b.disabled = !c.unconf;
      b.querySelector('span').textContent = c.unconf ? 'My catalogue is correct: confirm ' + (c.unconf === 1 ? 'it' : 'all ' + c.unconf) : (c.cat ? 'Catalogue confirmed' : 'Nothing to confirm yet');
      $('#tab-cat').textContent = 'Rights catalogue (' + c.cat + ')';
      $('#tab-back').textContent = 'Backlist (' + c.all + ')';
    }

    /* saving */
    function setSave(text, cls) { var s = $('#save'); s.textContent = text; s.className = 'save-state ' + (cls || ''); s.style.color = cls === 'err' ? '#F5B8BF' : '#E9E5DD'; }
    function queue(t) { pending[t.id] = t._tmp ? Object.assign({}, t, { id: '' }) : t; schedule(); }
    function queueAgency(fields) { pendingAgency = Object.assign(pendingAgency || {}, fields); schedule(); }
    function schedule() { setSave('Saving…'); clearTimeout(timer); timer = setTimeout(flush, 900); }
    function flush(extra) {
      var list = Object.keys(pending).map(function (id) { var t = Object.assign({}, pending[id]); return t; });
      var payload = Object.assign({ action: 'agency_save', slug: SLUG, k: K, titles: list }, extra || {});
      if (pendingAgency) payload.agency = pendingAgency;
      if (Object.keys(catAdd).length || Object.keys(catRemove).length) payload.catalogue = { add: Object.keys(catAdd), remove: Object.keys(catRemove) };
      pending = {}; pendingAgency = null; catAdd = {}; catRemove = {};
      return post(payload).then(function (r) {
        if (!r.ok) { setSave(r.message || 'Not saved. Please try again.', 'err'); return r; }
        (r.added || []).forEach(function (a) {
          var tmp = titles.filter(function (t) { return t._tmp && t.title === a.title && !t.id_set; })[0];
          if (tmp) { delete byId[tmp.id]; tmp.id = a.id; tmp.id_set = true; delete tmp._tmp; byId[a.id] = tmp; }
        });
        setSave('All changes saved', 'ok');
        return r;
      }).catch(function () { setSave('Offline: changes not saved yet', 'err'); });
    }
    window.addEventListener('beforeunload', function (e) { if (Object.keys(pending).length || pendingAgency || Object.keys(catAdd).length || Object.keys(catRemove).length) { flush(); e.preventDefault(); e.returnValue = ''; } });
    /* Quick add / back to backlist. One click, nothing asked; a quick-added title stays "To confirm". */
    function setCat(list, on) {
      var n = 0;
      list.forEach(function (t) {
        if (inCat(t) === on) return;
        t.in_guide = on; n++;
        if (t._tmp) { pending[t.id] = Object.assign({}, t, { id: '' }); return; }
        if (on) { catAdd[t.id] = 1; delete catRemove[t.id]; } else { catRemove[t.id] = 1; delete catAdd[t.id]; }
      });
      if (n) { schedule(); stats(); redraw(); }
      return n;
    }
    function redraw() { if (state.tab === 'cat' || state.tab === 'back') rows(); }

    /* tabs */
    function showTab(name) {
      state.tab = name;
      $$('.tab').forEach(function (b) { b.setAttribute('aria-selected', b.dataset.tab === name); });
      $$('.panel').forEach(function (p) { p.hidden = p.id !== 'p-' + name; });
      $$('.rowsbox').forEach(function (b) { b.innerHTML = ''; });
      ({ cat: drawTitles, back: drawTitles, add: drawAdd, guide: drawGuide, enq: drawEnq, share: drawShare })[name]();
    }
    $$('.tab').forEach(function (b) { b.addEventListener('click', function () { showTab(b.dataset.tab); }); });
    $$('[data-goto]').forEach(function (b) { b.addEventListener('click', function () { showTab(b.dataset.goto); $('.tabs').scrollIntoView({ behavior: 'smooth' }); }); });

    $('#confirm-all').addEventListener('click', function () {
      var list = titles.filter(function (t) { return inCat(t) && !t.confirmed; }), n = list.length;
      list.forEach(function (t) { t.confirmed = true; });
      setSave('Saving…');
      flush({ confirm_catalogue: true }).then(function (r) { if (r && r.ok) { toast(n + (n === 1 ? ' title' : ' titles') + ' confirmed. Thank you!'); stats(); redraw(); } });
    });

    /* rights catalogue and backlist tabs (one renderer, two modes) */
    function drawTitles() {
      var mode = state.tab, p = $('#p-' + mode), st = state[mode];
      if (!p.dataset.ready) {
        p.dataset.ready = '1';
        var chips = mode === 'cat' ?
          [['all', 'All'], ['unconf', 'To confirm'], ['available', 'Available'], ['optioned', 'Under option'], ['produced', 'Adapted'], ['check', 'To check'], ['not_available', 'Not available']] :
          [['all', 'All'], ['out', 'Not in my catalogue'], ['in', 'In my catalogue'], ['recent', 'Last two years']];
        p.innerHTML = '<p class="tab-intro">' + (mode === 'cat' ?
            '<b>This is what producers see</b>, in your rights guide and, if you choose to share it, your online catalogue. Set each title’s rights and add a line of its story so far.' :
            '<b>Only you see this.</b> It’s everything we found on your website, with no rights status attached. Add any title to your rights catalogue in one click.') + '</p>' +
          '<div class="tools" style="margin:0 -16px;padding-inline:16px"><div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">' +
          '<input type="search" class="eq" placeholder="' + (mode === 'cat' ? 'Search your catalogue' : 'Search your backlist: title or author') + '" aria-label="' + (mode === 'cat' ? 'Search your catalogue' : 'Search your backlist') + '">' +
          '<label class="sr" for="esort-' + mode + '">Sort</label><select class="esort" id="esort-' + mode + '"><option value="author">Author A to Z</option><option value="date">Publication date, newest</option><option value="title">Title A to Z</option><option value="recent">Recently changed</option></select>' +
          '<div class="chips" role="group" aria-label="Show">' + chips.concat(EV.map(function (v) { return ['via:' + v, v]; })).map(function (x) {
            return '<button type="button" class="fchip" data-f="' + esc(x[0]) + '" aria-pressed="' + (x[0] === 'all') + '">' + esc(x[1]) + '</button>';
          }).join('') + '</div><span class="count ecount" aria-live="polite"></span></div>' +
          (mode === 'back' ? '<div class="bulk"><button type="button" class="btn small dark" data-bulk="shown"></button><button type="button" class="btn small" data-bulk="recent"></button>' +
            '<span class="count">Tip: search an author, then add everything shown.</span></div>' : '') + '</div>' +
          '<div class="rowsbox" style="margin-top:14px"></div>';
        $('.eq', p).addEventListener('input', function (e) { st.q = e.target.value; rows(); });
        $('.esort', p).addEventListener('change', function (e) { st.sort = e.target.value; rows(); });
        $$('.fchip', p).forEach(function (b) { b.addEventListener('click', function () { st.f = b.dataset.f; $$('.fchip', p).forEach(function (x) { x.setAttribute('aria-pressed', x === b); }); rows(); }); });
        var box = $('.rowsbox', p);
        box.addEventListener('change', onRowChange);
        box.addEventListener('input', onRowInput);
        box.addEventListener('click', onRowClick);
        $$('[data-bulk]', p).forEach(function (b) {
          b.addEventListener('click', function () {
            var list = (b.dataset.bulk === 'shown' ? listFor('back') : titles.filter(isRecent)).filter(function (t) { return !inCat(t); });
            var n = setCat(list, true);
            if (n) toast(n + (n === 1 ? ' title' : ' titles') + ' added to your rights catalogue');
          });
        });
      }
      rows();
    }
    function listFor(mode) {
      var st = state[mode], q = st.q.toLowerCase();
      return titles.filter(function (t) {
        if (mode === 'cat' && !inCat(t)) return false;
        if (q && (t.title + ' ' + t.author + ' ' + (t.series || '')).toLowerCase().indexOf(q) < 0) return false;
        if (st.f === 'all') return true;
        if (st.f.indexOf('via:') === 0) return viaOf(t, ag) === st.f.slice(4);
        if (st.f === 'unconf') return !t.confirmed;
        if (st.f === 'in') return inCat(t);
        if (st.f === 'out') return !inCat(t);
        if (st.f === 'recent') return isRecent(t);
        return t.status === st.f;
      }).sort(sorter(st.sort));
    }
    function rows() {
      var mode = state.tab, p = $('#p-' + mode), list = listFor(mode);
      var total = mode === 'cat' ? titles.filter(inCat).length : titles.length;
      $('.ecount', p).textContent = list.length + ' of ' + total;
      if (mode === 'back') {
        var shownOut = list.filter(function (t) { return !inCat(t); }).length, recentOut = titles.filter(function (t) { return isRecent(t) && !inCat(t); }).length;
        var all = state.back.f === 'all' && !state.back.q;
        var bs = $('[data-bulk=shown]', p), br = $('[data-bulk=recent]', p);
        bs.textContent = shownOut ? (all ? 'Add all ' + shownOut + ' to my catalogue' : 'Add the ' + shownOut + ' shown to my catalogue') : (all ? 'Everything is in your catalogue' : 'All of these are in your catalogue');
        bs.disabled = !shownOut;
        br.textContent = recentOut ? 'Add the last two years (' + recentOut + ')' : 'Last two years: all added';
        br.disabled = !recentOut;
      }
      var shown = list.slice(0, 400);
      $('.rowsbox', p).innerHTML = (shown.length ? shown.map(rowHtml).join('') :
        (mode === 'cat' && !total ? '<div class="box"><h2>Your catalogue is empty</h2><p class="lead">Choose the titles you want producers to see. One click each, or add them all.</p><button type="button" class="btn dark" data-act="goto-back">Choose from your backlist</button></div>' : '<p>No titles match.</p>')) +
        (list.length > 400 ? '<p class="count">Showing the first 400. Use search to find others.</p>' : '');
    }
    function opt(v, cur, label) { return '<option value="' + esc(v) + '"' + (v === cur ? ' selected' : '') + '>' + esc(label || v || '-') + '</option>'; }
    function rowHtml(t) {
      var id = esc(t.id), cat = state.tab === 'cat';
      var sub = [t.author, when(t), t.form, seriesText(t), t.via_agency ? 'via ' + t.via_agency : ''].filter(Boolean).map(esc).join(' &middot; ');
      var hiddenStatus = cat && (t.status === 'check' || t.status === 'not_available');
      var head = '<article class="trow' + (cat && !t.confirmed ? ' unconf' : '') + (!cat && inCat(t) ? ' incat' : '') + '" data-id="' + id + '">' +
        '<div class="main"><button type="button" class="thumb' + (coverSrc(t) ? '' : ' ph') + '" data-act="cover" aria-label="Change cover for ' + esc(t.title) + '">' +
        (coverSrc(t) ? '<img class="thumb" src="' + esc(coverSrc(t)) + '" alt="" referrerpolicy="no-referrer">' : '<span class="t">Add cover</span>') + '</button>' +
        '<div><h3>' + esc(t.title) + '</h3><div class="sub">' + sub + '</div>' +
        (t.credentials ? '<div class="sub" style="font-style:italic">' + esc(t.credentials) + '</div>' : '');
      if (!cat) {
        return head + '</div><div class="ctl">' +
          (inCat(t) ? '<span class="incat-l">' + ICON.check + 'In your catalogue</span><button class="btn small ghost" type="button" data-act="uncat" aria-label="Take ' + esc(t.title) + ' out of your catalogue">Take out</button>' :
            '<button class="btn small dark" type="button" data-act="cat" aria-label="Add ' + esc(t.title) + ' to your rights catalogue">+ Quick add</button>') +
          '<button class="btn small" type="button" data-act="more" aria-expanded="false">Details</button></div></div><div class="more"></div></article>';
      }
      return head +
        (!t.confirmed ? '<div class="flag">Rights pre-filled by The Ariel from your website: please confirm' + (t.cover_auto ? '; cover found automatically' : '') + (/^Blurb:/.test(t.agent_note || '') ? '; blurb is the publisher’s description, word for word' : '') + '</div>' : '') +
        (hiddenStatus ? '<div class="flag" style="color:var(--no)">Not shown to producers until its rights are set to available, under option or adapted</div>' : '') + '</div>' +
        '<div class="ctl"><label class="sr" for="st-' + id + '">Film/TV rights for ' + esc(t.title) + '</label>' +
        '<select class="status" id="st-' + id + '" data-k="status">' + ['available', 'optioned', 'produced', 'not_available', 'check'].map(function (s) { return opt(s, t.status, STATUS[s].long); }).join('') + '</select>' +
        (!t.confirmed ? '<button class="btn small primary" type="button" data-act="confirm">' + ICON.check + 'Confirm</button>' : '') +
        '<button class="btn small" type="button" data-act="more" aria-expanded="false">Details</button>' +
        '<button class="btn small ghost" type="button" data-act="uncat" aria-label="Move ' + esc(t.title) + ' back to your backlist">Back to backlist</button></div></div>' +
        '<div class="opt"><div class="field" style="flex:1 1 320px"><label for="sy-' + id + '">The story so far <span style="text-transform:none;font-weight:400">(optional, in your words; shown with the title)</span></label>' +
        '<input id="sy-' + id + '" data-k="story" maxlength="400" value="' + esc(t.story || '') + '" placeholder="e.g. Adapted by the BBC in 1986; rights back with the estate since 2024"></div></div>' +
        (t.status === 'optioned' ? '<div class="opt"><div class="field"><label for="ol-' + id + '">Option lapses <span style="text-transform:none;font-weight:400">(recommended)</span></label><input type="date" id="ol-' + id + '" data-k="option_lapse" value="' + esc(t.option_lapse || '') + '"></div>' +
          '<div class="field"><label for="ot-' + id + '">Optioned to</label><input id="ot-' + id + '" data-k="optioned_to" value="' + esc(t.optioned_to || '') + '" placeholder="Production company (optional)"></div>' +
          '<label class="chk" style="margin-bottom:10px"><input type="checkbox" data-k="show_optioned_to"' + (t.show_optioned_to ? ' checked' : '') + '> Show who holds the option in my guide and catalogue</label></div>' : '') +
        '<div class="more"></div></article>';
    }
    function moreHtml(t) {
      var id = esc(t.id);
      function f(k, label, ph, type) { return '<div class="field"><label for="' + k + '-' + id + '">' + label + '</label><input id="' + k + '-' + id + '" data-k="' + k + '" value="' + esc(t[k] || '') + '"' + (ph ? ' placeholder="' + esc(ph) + '"' : '') + (type ? ' type="' + type + '"' : '') + '></div>'; }
      return '<div class="grid2">' + f('title', 'Title') + f('author', 'Author') + '</div>' +
        '<div class="field"><label for="pi-' + id + '">Pitch (a line or two producers will read first)</label><textarea id="pi-' + id + '" data-k="pitch" placeholder="The story in two sentences: who, what, and why it would work on screen">' + esc(t.pitch || '') + '</textarea></div>' +
        '<div class="grid2">' +
        '<div class="field"><label for="fo-' + id + '">Form</label><select id="fo-' + id + '" data-k="form">' + FORMS.map(function (x) { return opt(x, t.form); }).join('') + '</select></div>' +
        '<div class="field"><label for="sg-' + id + '">Stage</label><select id="sg-' + id + '" data-k="stage">' + STAGES.map(function (x) { return opt(x, t.stage || 'Published'); }).join('') + '</select></div>' +
        f('pub_date', 'Publication date', 'e.g. March 2027') + f('genre', 'Genre', 'e.g. Crime & thriller') +
        f('uk_pub', 'UK publisher', 'e.g. HarperCollins, Spring 2027') + f('us_pub', 'US publisher') +
        '<div class="field"><label for="ma-' + id + '">Material available</label><select id="ma-' + id + '" data-k="material">' + MATERIAL.map(function (x) { return opt(x, t.material || ''); }).join('') + '</select></div>' +
        f('length', 'Length', 'e.g. 90,000 words') + f('agent', 'Agent') + f('screen_agent', 'Film/TV agent') +
        f('series', 'Series', 'e.g. Dandy Gilver') + f('series_no', 'Number in series', 'e.g. 3') +
        f('aka', 'Also published as', 'Earlier or overseas title') + f('via_agency', 'Via agency', 'If you handle it for another agency, e.g. CMM') + '</div>' +
        '<div class="field"><label for="cr-' + id + '">Awards, sales and press (one line)</label><input id="cr-' + id + '" data-k="credentials" value="' + esc(t.credentials || '') + '"></div>' +
        '<div class="field"><label for="pr-' + id + '">Praise <span style="text-transform:none;font-weight:400">(one per line: quote - who)</span></label><textarea id="pr-' + id + '" data-k="praise_text">' + esc((t.praise || []).map(function (p) { return p.quote + (p.by ? ' - ' + p.by : ''); }).join('\n')) + '</textarea></div>' +
        '<div class="field"><label for="bi-' + id + '">About the author</label><textarea id="bi-' + id + '" data-k="bio">' + esc(t.bio || '') + '</textarea></div>' +
        '<div class="field"><label for="no-' + id + '">Private note (only you see this)</label><input id="no-' + id + '" data-k="agent_note" value="' + esc(t.agent_note || '') + '"></div>' +
        '<div style="display:flex;gap:18px;flex-wrap:wrap;align-items:center">' +
        (state.tab === 'cat' ? '<label class="chk"><input type="checkbox" data-k="highlight"' + (t.highlight ? ' checked' : '') + '> Feature at the front of the guide</label>' :
          (titles.filter(function (x) { return x.author === t.author && !inCat(x); }).length > 1 ? '<button type="button" class="btn small dark" data-act="cat-author">+ Add everything by ' + esc(t.author) + '</button>' : '')) +
        '<button type="button" class="btn small" data-act="cover">Change cover</button>' +
        (/^https/.test(t.cover || '') || /^img:/.test(t.cover || '') ? '<button type="button" class="btn small ghost" data-act="nocover">Remove cover</button>' : '') +
        '<a class="btn small ghost" href="' + esc(enquireUrl(t.id, 'web')) + '" target="_blank" rel="noopener">Preview enquiry page</a>' +
        '<a class="btn small ghost" href="' + esc(authorDocUrl(t.author)) + '" target="_blank" rel="noopener">' + esc(t.author) + ': rights summary</a>' +
        '<button type="button" class="btn small ghost" data-act="delete" style="color:var(--no)">Remove title</button></div>';
    }
    function rowOf(el) { var r = el.closest('.trow'); return r ? byId[r.dataset.id] : null; }
    function setField(t, k, v) {
      if (k === 'praise_text') {
        t.praise = String(v).split('\n').map(function (l) { var m = /^(.*?)(?:\s+[-–]\s+([^-–]+))?$/.exec(l.trim()); return m && m[1] ? { quote: m[1].replace(/^["“']|["”']$/g, ''), by: m[2] || '' } : null; }).filter(Boolean);
      } else t[k] = v;
      if (k === 'status' || k === 'option_lapse' || k === 'optioned_to') t.confirmed = true;
      queue(t);
    }
    function onRowChange(e) {
      var el = e.target, t = rowOf(el), k = el.dataset.k; if (!t || !k) return;
      setField(t, k, el.type === 'checkbox' ? el.checked : el.value);
      if (k === 'status') {
        var row = el.closest('.trow'), open = row.classList.contains('open');
        row.outerHTML = rowHtml(t);
        if (open) { var nr = $('.trow[data-id="' + t.id + '"]'); nr.classList.add('open'); $('.more', nr).innerHTML = moreHtml(t); }
        stats();
        if (t.status === 'optioned') { var li = $('#ol-' + t.id); if (li) li.focus(); }
      }
    }
    function onRowInput(e) {
      var el = e.target, t = rowOf(el), k = el.dataset.k; if (!t || !k || el.tagName === 'SELECT' || el.type === 'checkbox') return;
      setField(t, k, el.value);
      if (k === 'title' || k === 'author') { var r = el.closest('.trow'); $('h3', r).textContent = t.title; }
    }
    var coverTarget = null;
    function onRowClick(e) {
      var b = e.target.closest('[data-act]'); if (!b) return;
      if (b.dataset.act === 'goto-back') { showTab('back'); return; }
      var t = rowOf(b), row = b.closest('.trow');
      if (b.dataset.act === 'cat') { setCat([t], true); toast('Added to your rights catalogue'); }
      else if (b.dataset.act === 'uncat') { setCat([t], false); toast(state.tab === 'cat' ? 'Moved back to your backlist' : 'Taken out of your catalogue'); }
      else if (b.dataset.act === 'cat-author') {
        var n = setCat(titles.filter(function (x) { return x.author === t.author; }), true);
        toast(n + (n === 1 ? ' title' : ' titles') + ' by ' + t.author + ' added to your rights catalogue');
      }
      else if (b.dataset.act === 'confirm') { t.confirmed = true; queue(t); stats(); row.outerHTML = rowHtml(t); }
      else if (b.dataset.act === 'more') {
        var open = row.classList.toggle('open'); b.setAttribute('aria-expanded', open);
        if (open) { $('.more', row).innerHTML = moreHtml(t); var first = $('.more textarea', row); if (first) first.focus(); }
      } else if (b.dataset.act === 'cover') { coverTarget = t; $('#file').click(); }
      else if (b.dataset.act === 'nocover') { t.cover = ''; t.cover_auto = false; queue(t); row.outerHTML = rowHtml(t); }
      else if (b.dataset.act === 'delete') {
        if (!window.confirm('Remove “' + t.title + '” from your list?')) return;
        titles.splice(titles.indexOf(t), 1); delete byId[t.id];
        delete catAdd[t.id]; delete catRemove[t.id];
        setSave('Saving…'); flush({ deletes: [t.id] }); row.remove(); stats();
      }
    }

    /* image upload (resized in the browser, stored by The Ariel) */
    function resize(file, maxW) {
      return new Promise(function (res, rej) {
        var img = new Image(), url = URL.createObjectURL(file);
        img.onload = function () {
          var w = Math.min(maxW, img.width), h = Math.round(img.height * w / img.width);
          var c = document.createElement('canvas'); c.width = w; c.height = h;
          c.getContext('2d').drawImage(img, 0, 0, w, h);
          var q = 0.84, d = c.toDataURL('image/jpeg', q);
          while (d.length > 520000 && q > 0.4) { q -= 0.08; d = c.toDataURL('image/jpeg', q); }
          URL.revokeObjectURL(url); res(d);
        };
        img.onerror = function () { rej(new Error('bad image')); };
        img.src = url;
      });
    }
    function upload(file, maxW) {
      setSave('Uploading image…');
      return resize(file, maxW).then(function (data) {
        return post({ action: 'agency_upload', slug: SLUG, k: K, data: data }).then(function (r) {
          if (!r.ok) { setSave(r.message || 'Upload failed', 'err'); throw new Error('upload'); }
          IMG[r.ref.slice(4)] = data; return r.ref;
        });
      });
    }
    var guideCoverPick = false, logoPick = false;
    $('#file').addEventListener('change', function (e) {
      var file = e.target.files[0]; e.target.value = ''; if (!file) return;
      if (logoPick) {
        logoPick = false;
        upload(file, 600).then(function (ref) { ag.logo = ref; queueAgency({ logo: ref }); drawGuide(); toast('Logo updated'); }).catch(function () {});
        return;
      }
      if (guideCoverPick) {
        guideCoverPick = false;
        upload(file, 1240).then(function (ref) { ag.cover_image = ref; queueAgency({ cover_image: ref }); drawGuide(); toast('Guide cover updated'); }).catch(function () {});
        return;
      }
      var t = coverTarget; if (!t) return;
      upload(file, 600).then(function (ref) {
        t.cover = ref; t.cover_auto = false; setField(t, 'cover', ref);
        var row = $('.trow[data-id="' + t.id + '"]'); if (row) { var open = row.classList.contains('open'); row.outerHTML = rowHtml(t); if (open) { var nr = $('.trow[data-id="' + t.id + '"]'); nr.classList.add('open'); $('.more', nr).innerHTML = moreHtml(t); } }
        toast('Cover updated');
      }).catch(function () {});
    });

    /* add tab */
    function drawAdd() {
      var p = $('#p-add');
      var todo = (ag.authors_to_add || []).filter(function (x) { return !x.done; });
      p.innerHTML =
        '<div class="box"><h2>Add a title</h2><p class="lead">Include forthcoming books, titles on submission and proposals: producers often want to be first. Titles you add go straight into your rights catalogue.</p>' +
        '<form id="addf"><div class="grid2">' +
        '<div class="field"><label for="a-t">Title</label><input id="a-t" name="title" required></div>' +
        '<div class="field"><label for="a-a">Author</label><input id="a-a" name="author" required></div>' +
        '<div class="field"><label for="a-s">Stage</label><select id="a-s" name="stage">' + STAGES.map(function (x) { return opt(x, 'Published'); }).join('') + '</select></div>' +
        '<div class="field"><label for="a-d">Publication date</label><input id="a-d" name="pub_date" placeholder="e.g. Spring 2027"></div>' +
        '<div class="field"><label for="a-f">Form</label><select id="a-f" name="form">' + FORMS.map(function (x) { return opt(x, 'Fiction'); }).join('') + '</select></div>' +
        '<div class="field"><label for="a-r">Film/TV rights</label><select id="a-r" name="status">' + ['available', 'optioned', 'produced', 'not_available'].map(function (s) { return opt(s, 'available', STATUS[s].long); }).join('') + '</select></div></div>' +
        '<div class="field"><label for="a-p">Pitch</label><textarea id="a-p" name="pitch" placeholder="The story in two sentences"></textarea></div>' +
        '<button class="btn dark" type="submit">Add title</button></form></div>' +
        '<div class="box"><h2>Paste a list</h2><p class="lead">Copy rows straight from a spreadsheet or your last rights guide: one title per line, as <b>Title, Author, Year</b> (tabs work too).</p>' +
        '<div class="field"><label for="bulk">Titles</label><textarea id="bulk" style="min-height:140px" placeholder="The Lake, Catherine Cooper, 2026&#10;A New Book, Author Name, 2027"></textarea></div>' +
        '<button class="btn dark" type="button" id="bulk-go">Add these titles</button> <span class="count" id="bulk-n"></span></div>' +
        (todo.length ? '<div class="box"><h2>Authors we couldn’t read</h2><p class="lead">Your website wouldn’t let us read these ' + todo.length + ' author pages. Add their titles here, or just reply to our email and we’ll do it for you.</p>' +
          '<div class="authors-add">' + todo.map(function (x) { return '<button type="button" class="btn small" data-author="' + esc(x.name) + '"><span>' + esc(x.name) + '</span><span aria-hidden="true">+</span></button>'; }).join('') + '</div></div>' : '');
      $('#addf').addEventListener('submit', function (e) {
        e.preventDefault();
        var d = Object.fromEntries(new FormData(e.target).entries());
        if (!d.title.trim() || !d.author.trim()) return;
        addTitles([d]); e.target.reset(); toast('Added “' + d.title + '”');
        $('#a-t').focus();
      });
      $('#bulk').addEventListener('input', function () { $('#bulk-n').textContent = parseBulk($('#bulk').value).length + ' titles found'; });
      $('#bulk-go').addEventListener('click', function () {
        var list = parseBulk($('#bulk').value); if (!list.length) return;
        addTitles(list); $('#bulk').value = ''; $('#bulk-n').textContent = ''; toast(list.length + ' titles added');
      });
      $$('[data-author]', p).forEach(function (b) {
        b.addEventListener('click', function () { $('#a-a').value = b.dataset.author; $('#a-t').focus(); $('#addf').scrollIntoView({ behavior: 'smooth', block: 'center' }); });
      });
    }
    function parseBulk(txt) {
      return String(txt || '').split('\n').map(function (l) {
        var parts = l.indexOf('\t') >= 0 ? l.split('\t') : l.split(/,\s*/);
        parts = parts.map(function (s) { return s.trim(); });
        if (!parts[0]) return null;
        var year = parts.filter(function (s) { return /^\d{4}$/.test(s); })[0] || '';
        var rest = parts.filter(function (s) { return s !== year; });
        return { title: rest[0], author: rest[1] || '', year: year };
      }).filter(function (x) { return x && x.title; });
    }
    function addTitles(list) {
      list.forEach(function (d) {
        var t = Object.assign({ status: 'available', form: 'Fiction', in_guide: true, confirmed: true, added_by: 'agency', stage: 'Published' }, d);
        t.id = 'tmp' + Math.random().toString(36).slice(2, 9); t._tmp = true; t.updated_at = new Date().toISOString();
        titles.push(t); byId[t.id] = t; pending[t.id] = Object.assign({}, t, { id: '' });
        (ag.authors_to_add || []).forEach(function (x) { if (x.name === t.author) x.done = true; });
      });
      queueAgency({ authors_to_add: ag.authors_to_add || [] });
      stats(); drawAdd();
    }

    /* guide & fairs tab */
    function drawGuide() {
      var p = $('#p-guide');
      var fairs = ag.fairs && ag.fairs.length ? ag.fairs : [{ fair: '', dates: '', where: '', who: '' }];
      var coverPrev = coverSrc({ cover: ag.cover_image || '' });
      p.innerHTML =
        '<div class="box"><h2>Your rights guide</h2><p class="lead">Built from your rights catalogue, always up to date. Every title gets an <b>Enquire</b> button and a QR code, so a producer reading it on screen or on paper can reach you in one step.</p>' +
        '<div class="grid2"><div class="field"><label for="g-t">Guide title</label><input id="g-t" data-a="guide_title" value="' + esc(ag.guide_title || 'Film & TV Rights Guide') + '"></div>' +
        '<div class="field"><label for="g-s">Season</label><input id="g-s" data-a="season" value="' + esc(ag.season || '') + '" placeholder="e.g. London Book Fair 2027"></div></div>' +
        '<div class="field"><label for="g-i">Welcome line (optional)</label><textarea id="g-i" data-a="intro" placeholder="A sentence about your list for producers">' + esc(ag.intro || '') + '</textarea></div>' +
        '<div class="grid2"><div class="field"><label for="g-o">Order titles by</label><select id="g-o" data-a="guide_sort">' + opt('author', ag.guide_sort || 'author', 'Author A to Z') + opt('date', ag.guide_sort, 'Publication date, newest first') + opt('title', ag.guide_sort, 'Title A to Z') + '</select></div>' +
        '<div class="field"><label for="g-c">Brand colour</label><input id="g-c" type="color" data-a="accent" value="' + esc(ag.accent || '#1B1F3B') + '" style="min-height:44px;padding:4px"></div></div>' +
        '<div class="field"><label for="g-sc">Full pages for</label><select id="g-sc" data-a="guide_scope">' + opt('frontlist', ag.guide_scope || 'frontlist', 'New, forthcoming and featured titles; the rest as a short list (recommended)') + opt('all', ag.guide_scope, 'Every title') + '</select>' +
        '<span class="hint">Tick “Feature at the front of the guide” on any title to give it a full page.</span></div>' +
        '<div class="field"><span class="lbl">Your logo</span><div style="display:flex;gap:14px;align-items:center;flex-wrap:wrap">' +
        (coverSrc({ cover: ag.logo || '' }) ? '<img src="' + esc(coverSrc({ cover: ag.logo })) + '" alt="Your logo" style="max-height:48px;max-width:200px;border:1px solid var(--line);padding:4px;background:#FFF">' : '<span class="hint" style="font-size:14px;color:var(--muted)">Shown on your guide’s cover and your catalogue.</span>') +
        '<button type="button" class="btn small" id="g-logo">' + (ag.logo ? 'Change logo' : 'Upload your logo') + '</button></div></div>' +
        '<div class="field"><span class="lbl">Cover</span><div style="display:flex;gap:14px;align-items:center;flex-wrap:wrap">' +
        (coverPrev ? '<img src="' + esc(coverPrev) + '" alt="Your guide cover" style="width:90px;aspect-ratio:210/297;object-fit:cover;border:1px solid var(--line)">' : '<span class="hint" style="font-size:14px;color:var(--muted)">No cover uploaded: we design one from your book jackets.</span>') +
        '<button type="button" class="btn small" id="g-cover">' + (coverPrev ? 'Change cover' : 'Upload your own cover') + '</button>' +
        (coverPrev ? '<button type="button" class="btn small ghost" id="g-nocover">Use our designed cover</button>' : '') + '</div></div>' +
        '<a class="btn primary" href="' + esc(guideUrl) + '" target="_blank" rel="noopener">' + ICON.doc + 'Open and download the guide</a></div>' +
        (function () {
          var au = {}; titles.forEach(function (t) { if (t.author) au[t.author] = (au[t.author] || 0) + 1; });
          var names = Object.keys(au).filter(function (a) { return au[a] > 1; }).sort(function (a, b) { return surname(a).localeCompare(surname(b)); });
          return names.length ? '<div class="box"><h2>One author at a time</h2><p class="lead">A rights summary for one author, built from your backlist: every title in series order, earlier titles, and where each one stands. It’s yours to send to a producer or an estate; nobody else can open it.</p>' +
            '<div style="columns:2 220px;font-size:14px;line-height:1.9">' + names.map(function (a) { return '<a href="' + esc(authorDocUrl(a)) + '" target="_blank" rel="noopener">' + esc(a) + '</a> <span class="count">' + au[a] + '</span>'; }).join('<br>') + '</div></div>' : '';
        })() +
        '<div class="box"><h2>Where to find you at the fairs</h2><p class="lead">Shown on your guide’s cover and your catalogue page.</p><div id="fairs">' +
        fairs.map(fairRow).join('') + '</div><button type="button" class="btn small" id="fair-add">Add another fair</button></div>' +
        '<div class="box"><h2>Contact for enquiries</h2><p class="lead">Producer introductions go to this person, from tara@theariel.tv.</p><div class="grid2">' +
        '<div class="field"><label for="c-n">Name</label><input id="c-n" data-a="contact_name" value="' + esc(ag.contact_name || '') + '"></div>' +
        '<div class="field"><label for="c-r">Role</label><input id="c-r" data-a="contact_role" value="' + esc(ag.contact_role || '') + '"></div>' +
        '<div class="field"><label for="c-e">Email</label><input id="c-e" type="email" data-a="contact_email" value="' + esc(ag.contact_email || '') + '"></div>' +
        '<div class="field"><label for="c-c">Also copy (optional)</label><input id="c-c" type="email" data-a="cc_email" value="' + esc(ag.cc_email || '') + '"></div></div></div>';
      $$('[data-a]', p).forEach(function (el) {
        el.addEventListener(el.tagName === 'SELECT' || el.type === 'color' ? 'change' : 'input', function () { ag[el.dataset.a] = el.value; var o = {}; o[el.dataset.a] = el.value; queueAgency(o); });
      });
      $('#g-cover').addEventListener('click', function () { guideCoverPick = true; $('#file').click(); });
      $('#g-logo').addEventListener('click', function () { logoPick = true; $('#file').click(); });
      if ($('#g-nocover')) $('#g-nocover').addEventListener('click', function () { ag.cover_image = ''; queueAgency({ cover_image: '' }); drawGuide(); });
      $('#fair-add').addEventListener('click', function () { $('#fairs').insertAdjacentHTML('beforeend', fairRow({}, $$('.fair-row').length)); });
      $('#fairs').addEventListener('input', saveFairs);
      $('#fairs').addEventListener('click', function (e) { var b = e.target.closest('[data-rmfair]'); if (b) { b.closest('.fair-row').remove(); saveFairs(); } });
    }
    function fairRow(f, i) {
      i = i || 0; var n = Math.random().toString(36).slice(2, 7);
      return '<div class="fair-row">' +
        '<div class="field"><label for="ff-' + n + '">Fair</label><input id="ff-' + n + '" data-f="fair" value="' + esc(f.fair || '') + '" placeholder="London Book Fair" list="fairlist"></div>' +
        '<div class="field"><label for="fd-' + n + '">Dates</label><input id="fd-' + n + '" data-f="dates" value="' + esc(f.dates || '') + '" placeholder="10-12 March 2027"></div>' +
        '<div class="field"><label for="fw-' + n + '">Stand / table</label><input id="fw-' + n + '" data-f="where" value="' + esc(f.where || '') + '" placeholder="Rights Centre, table 12C"></div>' +
        '<div class="field"><label for="fp-' + n + '">Who’s there</label><input id="fp-' + n + '" data-f="who" value="' + esc(f.who || '') + '" placeholder="Lucy Fawcett (film/TV)"></div>' +
        '<button type="button" class="btn small ghost" data-rmfair aria-label="Remove this fair">Remove</button></div>' +
        (i === 0 && !document.getElementById('fairlist') ? '<datalist id="fairlist"><option value="London Book Fair"><option value="Frankfurt Book Fair"><option value="Bologna Children’s Book Fair"><option value="Berlinale Books at Berlinale"><option value="Frankfurt Book Fair: Frankfurt Studio"><option value="Sharjah International Book Fair"></datalist>' : '');
    }
    function saveFairs() {
      ag.fairs = $$('.fair-row').map(function (r) { var o = {}; $$('[data-f]', r).forEach(function (el) { o[el.dataset.f] = el.value; }); return o; }).filter(function (o) { return o.fair || o.where; });
      queueAgency({ fairs: ag.fairs });
    }

    /* share tab */
    function drawShare() {
      var p = $('#p-share');
      var vis = ag.visibility || 'private';
      p.innerHTML = '<div class="box"><h2>Who can see your rights catalogue?</h2><p class="lead">Your backlist stays private whichever you choose. Your rights guide PDF always works: its Enquire links and QR codes open a page for that one title.</p>' +
        [['private', 'Private', 'Only you. The Ariel matches your titles to producers’ briefs and introduces a producer to you when one fits.'],
         ['password', 'Password protected', 'Send the link and password to the producers and scouts you choose.'],
         ['public', 'Public link', 'Anyone with the link can browse your rights catalogue: use it as your online rights list.']].map(function (x) {
          return '<label class="radio"><input type="radio" name="vis" value="' + x[0] + '"' + (vis === x[0] ? ' checked' : '') + '><span><b>' + x[1] + '</b>' + x[2] + '</span></label>';
        }).join('') +
        '<div id="pwbox" class="field" style="margin-top:10px"' + (vis === 'password' ? '' : ' hidden') + '><label for="pw1">Password' + (ag.has_password ? ' (leave blank to keep the current one)' : '') + '</label>' +
        '<div class="linkbox"><input id="pw1" type="text" autocomplete="off" placeholder="Choose a password"><button class="btn small dark" type="button" id="pw-save">Save password</button></div></div>' +
        '<p class="save-state" id="vis-msg" role="status"></p></div>' +
        '<div class="box"><h2>Your links</h2>' +
        '<div class="field"><span class="lbl">Catalogue</span><div class="linkbox"><input readonly value="' + esc(publicUrl) + '" aria-label="Catalogue link"><button class="btn small" type="button" data-copy="' + esc(publicUrl) + '">Copy</button><a class="btn small" href="' + esc(publicUrl) + '" target="_blank" rel="noopener">Open</a></div></div>' +
        '<div class="field"><span class="lbl">Rights guide</span><div class="linkbox"><input readonly value="' + esc(publicUrl + 'guide/') + '" aria-label="Guide link"><button class="btn small" type="button" data-copy="' + esc(publicUrl + 'guide/') + '">Copy</button></div>' +
        '<span class="hint">Opens for anyone when your list is public, or with the password.</span></div>' +
        '<div class="field"><span class="lbl">QR code for your catalogue</span><div style="display:flex;gap:16px;align-items:center;flex-wrap:wrap"><div id="cat-qr" style="width:140px;background:#FFF;padding:6px;border:1px solid var(--line)"></div>' +
        '<span class="hint" style="max-width:420px">Put it on your stand at the fair, on a postcard or in an email signature. Right-click to save the image.</span></div></div>' +
        '<p style="font-size:14px;color:var(--muted);margin:0">This page’s private link is your key: please don’t forward it outside your agency.</p></div>';
      ensureQR().then(function () { $('#cat-qr').innerHTML = qrSvg(publicUrl, 4); });
      $$('input[name=vis]', p).forEach(function (r) {
        r.addEventListener('change', function () {
          $('#pwbox').hidden = r.value !== 'password';
          if (r.value === 'password' && !ag.has_password) { $('#pw1').focus(); $('#vis-msg').textContent = 'Choose a password, then save it.'; return; }
          setVis(r.value);
        });
      });
      $('#pw-save').addEventListener('click', function () {
        var pw = $('#pw1').value.trim();
        if (!pw && !ag.has_password) { $('#vis-msg').textContent = 'Please type a password.'; return; }
        setVis('password', pw);
      });
      $$('[data-copy]', p).forEach(function (b) { b.addEventListener('click', function () { navigator.clipboard.writeText(b.dataset.copy).then(function () { toast('Link copied'); }); }); });
    }

    /* enquiries tab: only real introductions made to this agency */
    function drawEnq() {
      var p = $('#p-enq');
      p.innerHTML = '<div class="box"><h2>Enquiries</h2><p class="lead">Every producer we’ve introduced to you through your list, guide or QR codes. You were copied on each introduction.</p>' +
        (enquiries.length ? enquiries.map(function (q) {
          return '<div style="border-top:1px solid var(--line);padding:12px 0"><b>' + esc(q.title) + '</b> <span class="count">' + esc(new Date(q.time).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' })) + ' &middot; via ' + esc(q.via === 'qr' ? 'QR code' : q.via === 'pdf' ? 'your guide' : 'your catalogue') + '</span><br>' +
            esc(q.name) + (q.role ? ', ' + esc(q.role) : '') + (q.company ? ', ' + esc(q.company) : '') + ' &middot; <a href="mailto:' + esc(q.email) + '">' + esc(q.email) + '</a>' +
            (q.message ? '<br><i>“' + esc(q.message) + '”</i>' : '') + '</div>';
        }).join('') : '<p>None yet. When a producer asks about a title, you’ll see it here and get the introduction by email.</p>') + '</div>';
    }

    /* spreadsheet export (opens in Excel, Numbers or Google Sheets) */
    $('#export').addEventListener('click', function () {
      var cols = [['title', 'Title'], ['author', 'Author'], ['form', 'Form'], ['genre', 'Genre'], ['stage', 'Stage'], ['pub_date', 'Publication date'], ['year', 'Year'],
        ['status', 'Film/TV rights'], ['confirmed', 'Confirmed'], ['option_lapse', 'Option lapses'], ['optioned_to', 'Optioned to'], ['uk_pub', 'UK publisher'], ['us_pub', 'US publisher'],
        ['material', 'Material'], ['length', 'Length'], ['agent', 'Agent'], ['screen_agent', 'Film/TV agent'], ['rights_sold', 'Rights sold'], ['credentials', 'Awards and sales'],
        ['story', 'The story so far'], ['pitch', 'Pitch / blurb'], ['bio', 'About the author'], ['agent_note', 'Private note'], ['in_guide', 'In rights catalogue'], ['highlight', 'Featured']];
      function cell(v) { v = v == null ? '' : typeof v === 'boolean' ? (v ? 'Yes' : 'No') : String(v); return '"' + v.replace(/"/g, '""') + '"'; }
      var rows = [cols.map(function (c) { return cell(c[1]); }).join(',')].concat(titles.slice().sort(sorter('author')).map(function (t) {
        return cols.map(function (c) { return cell(c[0] === 'status' ? STATUS[t.status].long : c[0] === 'confirmed' ? t.confirmed !== false : c[0] === 'in_guide' ? inCat(t) : t[c[0]]); }).join(',');
      }));
      var blob = new Blob(['\ufeff' + rows.join('\r\n')], { type: 'text/csv;charset=utf-8' });
      var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = SLUG + '-backlist.csv'; document.body.appendChild(a); a.click(); a.remove();
    });
    function setVis(v, pw) {
      $('#vis-msg').textContent = 'Saving…';
      var a = { visibility: v }; if (pw) a.password = pw;
      post({ action: 'agency_save', slug: SLUG, k: K, agency: a, titles: [] }).then(function (r) {
        if (!r.ok) { $('#vis-msg').textContent = r.message || 'Not saved.'; return; }
        ag.visibility = v; if (pw) ag.has_password = true;
        $('#vis-msg').textContent = v === 'private' ? 'Your catalogue is private.' : v === 'public' ? 'Your catalogue is live at the link below.' : v === 'off' ? 'Switched off. Your catalogue, guide and enquiry links are closed.' : 'Password saved. Your catalogue needs it to open.';
        if (pw) $('#pw1').value = '';
      });
    }

    stats();
    showTab(startedWith ? 'cat' : 'back');
  }

  /* ───────── print guide ───────── */
  function ensureQR() {
    if (window.qrcode) return Promise.resolve();
    return new Promise(function (res) {
      var s = document.createElement('script');
      s.src = 'https://cdnjs.cloudflare.com/ajax/libs/qrcode-generator/1.4.4/qrcode.min.js';
      s.onload = res; s.onerror = res; document.head.appendChild(s);
    });
  }

  function guide() {
    app.innerHTML = '<div class="loading">Building your guide…</div>';
    var pw = Q.get('pw') || '';
    try { pw = pw || sessionStorage.getItem('ariel-pw-' + SLUG) || ''; } catch (e) {}
    var req = K ? get({ action: 'agency_get', slug: SLUG, k: K }) : get({ action: 'agency_public', slug: SLUG, pw: pw });
    Promise.all([req, ensureQR()]).then(function (res) {
      var r = res[0];
      if (!r.ok) {
        app.innerHTML = '<div class="gate"><h1>' + esc(r.name || 'Rights guide') + '</h1><p>' + (r.error === 'password' || r.error === 'wrong_password' ? 'This guide is password protected. <a href="../">Open the catalogue</a> and enter the password first.' : 'This guide is private.') + '</p></div>';
        return;
      }
      var AU = Q.get('author') || '';
      /* ?author= is a one-author rights summary: every title, series order, whatever its status. */
      var titles = r.titles.filter(function (t) { return AU ? t.author === AU : inCat(t) && ['available', 'optioned', 'produced'].indexOf(t.status) >= 0; });
      if (Q.get('via')) titles = titles.filter(function (t) { return viaOf(t, r.agency) === Q.get('via'); });
      if (AU && !titles.length) { app.innerHTML = '<div class="gate"><h1>' + esc(AU) + '</h1><p>No titles found for this author.</p></div>'; return; }
      return loadImages(SLUG, titles.concat([{ cover: r.agency.cover_image || '' }])).then(function () { renderGuide(r.agency, titles, r.titles, AU); });
    }).catch(function () { app.innerHTML = '<div class="gate"><h1>Sorry</h1><p>We could not build the guide. Please refresh.</p></div>'; });
  }

  function renderGuide(ag, titles, all, AU) {
    var name = ag.name, gt = AU ? AU + ': film & TV rights' : (ag.guide_title || 'Film & TV Rights Guide');
    var V = AU ? [] : vias(titles, ag);
    document.title = name + ' - ' + gt + (ag.season ? ' - ' + ag.season : '');
    if (ag.accent) document.documentElement.style.setProperty('--accent', ag.accent);
    var unconfirmed = titles.some(function (t) { return t.confirmed === false; });
    var st = document.createElement('style');
    st.textContent = '@page{@bottom-left{content:"' + (name + '  ·  ' + gt + (ag.season ? ', ' + ag.season : '')).replace(/"/g, '') + '";font:9px Lato,Arial,sans-serif;color:#4A5165;padding-left:16mm}' +
      (unconfirmed ? '@bottom-center{content:"DRAFT: rights not yet confirmed";font:bold 9px Lato,Arial,sans-serif;color:#8A2F3A;letter-spacing:.08em}' : '') +
      '@bottom-right{content:counter(page);font:9px Lato,Arial,sans-serif;color:#4A5165;padding-right:16mm}}';
    document.head.appendChild(st);
    var sort = AU ? function (a, b) {
      return (a.series || '~').localeCompare(b.series || '~') || ((+a.series_no || 999) - (+b.series_no || 999)) || (all.indexOf(a) - all.indexOf(b));
    } : sorter(ag.guide_sort || 'author');
    var thisYear = new Date().getFullYear();
    function isFront(t) {
      if (AU || ag.guide_scope === 'all') return true;
      return !!t.highlight || (t.stage && t.stage !== 'Published') || yearNum(t) >= thisYear - 3;
    }
    var highlights = AU ? [] : titles.filter(function (t) { return t.status === 'optioned' || t.status === 'produced'; }).sort(sort);
    var front = titles.filter(isFront), back = titles.filter(function (t) { return !isFront(t); });
    function keyOf(t) {
      if (AU) return t.series ? t.series + ' series' : 'Other titles';
      return V.length ? viaOf(t, ag) + ': ' + sectionOf(t) : sectionOf(t);
    }
    function groupBy(list) { var g = {}; list.forEach(function (t) { var s = keyOf(t); (g[s] = g[s] || []).push(t); }); return g; }
    function orderOf(g) {
      if (AU) return Object.keys(g).sort(function (a, b) { return (a === 'Other titles') - (b === 'Other titles') || a.localeCompare(b); });
      if (V.length) return Object.keys(g).sort(function (a, b) {
        var va = V.indexOf(a.split(': ')[0]), vb = V.indexOf(b.split(': ')[0]);
        var own = ag.short || ag.name;
        return ((a.indexOf(own + ': ') !== 0) - (b.indexOf(own + ': ') !== 0)) || (va - vb) || (SECTION_ORDER.indexOf(a.split(': ')[1]) - SECTION_ORDER.indexOf(b.split(': ')[1]));
      });
      return SECTION_ORDER.concat(Object.keys(g).filter(function (s) { return SECTION_ORDER.indexOf(s) < 0; })).filter(function (s) { return g[s]; });
    }
    var fg = groupBy(front), fo = orderOf(fg), bg = groupBy(back), bo = orderOf(bg);
    var latest = (all || titles).reduce(function (m, t) { return t.updated_at > m ? t.updated_at : m; }, '');
    var upd = latest ? new Date(latest).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' }) : '';
    var withCovers = front.concat(highlights, titles).filter(function (t) { return coverSrc(t); });
    var hero = withCovers.filter(function (t, i, a) { return a.indexOf(t) === i; }).slice(0, 10);
    var coverImg = coverSrc({ cover: ag.cover_image || '' }), logo = coverSrc({ cover: ag.logo || '' });
    var catUrl = SITE + SLUG + '/';
    var fairs = (ag.fairs || []).filter(function (f) { return f.fair; });
    var stamp = unconfirmed ? '<div class="draft-stamp">Draft &middot; rights not yet confirmed by ' + esc(name) + '</div>' : '';

    var html = '<div class="sheet">';
    html += '<section class="pg gcover">' + (coverImg ? stamp + '<img class="full" src="' + esc(coverImg) + '" alt="' + esc(name) + ' ' + esc(gt) + '">' :
      '<div class="in">' + stamp + (logo ? '<img class="logo" src="' + esc(logo) + '" alt="' + esc(name) + '">' : '') +
      (AU ? '<div class="gt">Film &amp; TV rights</div><div class="season">' + esc(ag.season || '') + '</div><div class="rule"></div><div class="ag">' + esc(AU) + '</div><div class="season" style="margin-top:4mm">' + esc(name) + '</div>' :
      '<div class="gt">' + esc(gt) + '</div><div class="season">' + esc(ag.season || '') + '</div><div class="rule"></div><div class="ag">' + esc(name) + '</div>') +
      (hero.length ? '<div class="covers">' + hero.map(function (t) { return '<img src="' + esc(coverSrc(t)) + '" alt="" referrerpolicy="no-referrer">'; }).join('') + '</div>' : '') +
      '<div class="foot"><div>' + (ag.contact_name ? '<b>' + esc(ag.contact_name) + '</b>' + (ag.contact_role ? ', ' + esc(ag.contact_role) : '') + '<br>' : '') + (ag.contact_email ? esc(ag.contact_email) + '<br>' : '') + esc(ag.site || '').replace(/^https?:\/\//, '') + '</div>' +
      '<div style="text-align:right">' + fairs.map(function (f) { return '<b>' + esc(f.fair) + '</b>' + (f.where ? ': ' + esc(f.where) : ''); }).join('<br>') + '</div></div></div>') + '</section>';
    html += '<section class="pg" id="contents"><div class="gk">' + esc(gt) + (ag.season ? ' &middot; ' + esc(ag.season) : '') + '</div><h1 class="gh">' + esc(AU || name) + '</h1>' +
      (ag.intro ? '<p style="font-size:14px;max-width:150mm">' + esc(ag.intro) + '</p>' : '') +
      '<ul class="toc">' + (highlights.length ? '<li><a href="#s-highlights">Under option &amp; adapted</a><span>' + highlights.length + '</span></li>' : '') +
      fo.map(function (s, i) { return '<li><a href="#s-' + i + '">' + esc(s) + '</a><span>' + fg[s].length + (fg[s].length === 1 ? ' title' : ' titles') + '</span></li>'; }).join('') +
      (back.length ? '<li><a href="#s-list">' + (front.length ? 'The full list' : 'All titles') + '</a><span>' + back.length + (back.length === 1 ? ' title' : ' titles') + '</span></li>' : '') +
      (AU ? '' : '<li><a href="#s-index">Index of authors</a><span></span></li>') + '<li><a href="#s-contact">Contact</a><span></span></li></ul>' +
      '<div class="howto"><div><h3>Interested in a title?</h3><p>Click <b>Enquire</b> next to it, or scan its QR code with your phone camera, and you’ll be introduced to ' + esc(ag.contact_name || name) + ' by email.</p>' +
      '<p style="margin:0">The live list, always up to date: <a href="' + esc(catUrl) + '">' + esc(catUrl.replace('https://', '')) + '</a></p></div>' +
      '<div class="qr" style="width:28mm">' + qrSvg(catUrl, 3) + '</div></div>' +
      (fairs.length ? '<h2 class="gh" style="font-size:26px;margin-top:10mm">Find us at the fairs</h2><div class="gfairs">' + fairsHtml(fairs, 'gfair') + '</div>' : '') +
      '<p class="draft">' + (upd ? 'Updated ' + esc(upd) + '. ' : '') + (unconfirmed ? '<b style="color:var(--no)">Draft:</b> titles marked “To confirm” have not yet been checked by ' + esc(name) + '.' : 'Rights information is supplied by ' + esc(name) + '.') + '</p></section>';
    if (highlights.length) {
      html += '<section class="pg flow" id="s-highlights"><div class="gk">Track record</div><h2 class="gh">Under option &amp; adapted</h2><div class="hl-grid">' + highlights.map(function (t) {
        return '<div class="hl">' + coverHtml(t, '') + '<b>' + esc(t.title) + '</b>' + esc(t.author) + '<br><span style="color:var(--gold-deep)">' + esc(STATUS[eff(t)].long) + (lapseText(t) ? ' ' + esc(lapseText(t)) : '') + '</span>' + (t.story ? '<br>' + esc(t.story) : '') + (t.credentials ? '<br>' + esc(t.credentials) : '') + '</div>';
      }).join('') + '</div></section>';
    }
    /* Short sections (one or two titles) share a page with the next short section instead of each taking a page. */
    function isShort(k) { return k >= 0 && k < fo.length && fg[fo[k]].length <= 2; }
    fo.forEach(function (s, i) {
      html += '<section class="pg flow' + (isShort(i) && isShort(i + 1) ? ' runon' : '') + (isShort(i) && isShort(i - 1) ? ' cont' : '') + '" id="s-' + i + '"><div class="gk">' + esc(name) + '</div><h2 class="gh" style="font-size:46px;border-bottom:3px solid var(--gold);padding-bottom:4mm">' + esc(s) + '</h2>' +
        '<div class="slimgrid">' + fg[s].sort(sort).map(entry).join('') + '</div></section>';
    });
    if (back.length) {
      html += '<section class="pg flow" id="s-list"><div class="gk">' + esc(name) + '</div><h2 class="gh" style="font-size:40px;border-bottom:3px solid var(--gold);padding-bottom:4mm">' + (front.length ? 'The full list' : 'All titles') + '</h2>' +
        '<p style="font-size:11.5px;color:var(--muted);margin:0 0 4mm">Every title can be enquired about: click it, or ask ' + esc(ag.contact_name || name) + '. Covers and blurbs for all of these are in the live list.</p>' +
        bo.map(function (s) {
          return '<h3 class="lh">' + esc(s) + '</h3><table class="ltab"><tbody>' + bg[s].sort(sort).map(function (t) {
            var l = lapseText(t);
            return '<tr id="t-' + esc(t.id) + '"><td class="lt"><a href="' + esc(enquireUrl(t.id, 'pdf')) + '">' + esc(t.title) + '</a></td><td>' + esc(t.author) + '</td><td>' + esc(when(t)) + '</td><td>' + chip(eff(t)) + (l ? ' <span class="count">' + esc(l) + '</span>' : '') + (t.story ? '<br><span class="count">' + esc(t.story) + '</span>' : '') + '</td></tr>';
          }).join('') + '</tbody></table>';
        }).join('') + '</section>';
    }
    var authors = {};
    titles.forEach(function (t) { (authors[t.author] = authors[t.author] || []).push(t); });
    if (!AU) html += '<section class="pg flow" id="s-index"><h2 class="gh">Index of authors</h2><div class="idx">' + Object.keys(authors).sort(function (a, b) { return surname(a).localeCompare(surname(b)); }).map(function (a) {
      return '<p><b>' + esc(a) + '</b>: ' + authors[a].map(function (t) { return '<a href="#t-' + esc(t.id) + '">' + esc(t.title) + '</a>'; }).join(', ') + '</p>';
    }).join('') + '</div></section>';
    html += '<section class="pg back" id="s-contact"><div style="padding:26mm 20mm 0">' + (logo ? '<img class="logo" src="' + esc(logo) + '" alt="">' : '') + '<div class="gk" style="color:var(--gold-light)">Contact</div><h2 class="gh" style="font-size:52px">' + esc(name) + '</h2>' +
      '<p style="font-size:15px;line-height:1.7">' + (ag.contact_name ? '<b>' + esc(ag.contact_name) + '</b>' + (ag.contact_role ? ', ' + esc(ag.contact_role) : '') + '<br>' : '') +
      (ag.contact_email ? '<a href="mailto:' + esc(ag.contact_email) + '">' + esc(ag.contact_email) + '</a><br>' : '') + (ag.phone ? esc(ag.phone) + '<br>' : '') + (ag.address ? esc(ag.address) + '<br>' : '') +
      (ag.site ? '<a href="' + esc(ag.site) + '">' + esc(ag.site.replace(/^https?:\/\//, '')) + '</a>' : '') + '</p>' +
      (fairs.length ? '<p style="font-size:14px">' + fairs.map(function (f) { return '<b>' + esc(f.fair) + '</b>' + (f.dates ? ', ' + esc(f.dates) : '') + (f.where ? ': ' + esc(f.where) : '') + (f.who ? ' (' + esc(f.who) + ')' : ''); }).join('<br>') + '</p>' : '') + '</div>' +
      '<div style="padding:0 20mm 22mm;display:flex;justify-content:space-between;align-items:flex-end;gap:10mm"><div style="font-size:12px;color:#D8D3C8;max-width:110mm">The live list, always up to date:<br><a href="' + esc(catUrl) + '">' + esc(catUrl.replace('https://', '')) + '</a>' +
      '<br><br><span style="font-size:10px;color:#AFAAB8">Made with The Ariel. Enquire links introduce you to the agency by email.</span></div>' +
      '<div class="qrbig">' + qrSvg(catUrl, 4) + '</div></div></section>';
    html += '</div>';

    app.innerHTML = '<div class="guide-ui"><div class="wrap"><p><b>' + esc(name) + '</b> &middot; ' + titles.length + ' titles' + (unconfirmed ? ' &middot; <b style="color:#F5B8BF">draft: not yet confirmed</b>' : '') + '</p>' +
      '<span><button class="btn primary small" type="button" id="dl">' + ICON.doc + 'Download PDF</button>' + (K ? ' <a class="btn small" href="../edit/?k=' + encodeURIComponent(K) + '">Back to your page</a>' : ' <a class="btn small" href="../">Catalogue</a>') + '</span></div>' +
      '<div class="wrap no-print" style="padding-top:6px"><p style="font-size:13px;color:#CFCBD9">In the print window choose <b>Save as PDF</b>. Every Enquire button stays clickable in the saved file.</p></div></div>' + html;
    $('#dl').addEventListener('click', function () { window.print(); });

    function entry(t) {
      var facts = [];
      function fact(k, v) { if (v) facts.push('<dt>' + k + '</dt><dd>' + esc(v) + '</dd>'); }
      fact('Published', when(t)); fact('Series', seriesText(t)); fact('Also published as', t.aka); if (V.length) fact('Via', t.via_agency); fact('Genre', t.genre); fact('UK', t.uk_pub); fact('US', t.us_pub); fact('Material', t.material); fact('Length', t.length);
      fact('Agent', t.agent); fact('Film/TV agent', t.screen_agent); fact('Rights sold', t.rights_sold);
      fact('Film/TV', STATUS[eff(t)].long.replace('Film/TV rights available', 'Available') + (lapseText(t) ? ', ' + lapseText(t) : ''));
      var url = enquireUrl(t.id, 'pdf'), qurl = enquireUrl(t.id, 'qr');
      var slim = !t.pitch && !(t.praise || []).length && !t.bio;
      return '<article class="entry' + (slim ? ' slim' : '') + '" id="t-' + esc(t.id) + '"><div>' + coverHtml(t, 'cvr') + '</div><div>' +
        '<div class="gk">' + esc(t.genre || t.form || '') + '</div><h3>' + esc(t.title) + '</h3><div class="au">' + esc(t.author) + '</div>' + storyHtml(t) +
        (t.pitch ? '<p class="pitch">' + esc(t.pitch.length > 1100 ? t.pitch.slice(0, 1100).replace(/\s+\S*$/, '') + '…' : t.pitch) + '</p>' : '') +
        (t.credentials ? '<p class="cred">' + esc(t.credentials) + '</p>' : '') +
        ((t.praise || []).length ? '<p class="praise">' + t.praise.slice(0, 3).map(function (p) { return '<q>' + esc(p.quote) + '</q>' + (p.by ? ' <b>' + esc(p.by) + '</b>' : ''); }).join('<br>') + '</p>' : '') +
        '<dl class="facts">' + facts.join('') + '</dl>' +
        (t.bio ? '<p class="pitch" style="font-size:10.5px;color:var(--muted)">' + esc(t.bio) + '</p>' : '') + '</div>' +
        '<div class="side"><div class="qr">' + qrSvg(qurl, 2) + '</div>Scan to enquire<a class="enq-btn" href="' + esc(url) + '">Enquire</a><div class="stc">' + chip(eff(t)) + '</div></div></article>';
    }
  }

  if (VIEW === 'catalogue') catalogue();
  else if (VIEW === 'edit') editor();
  else if (VIEW === 'guide') guide();
})();
