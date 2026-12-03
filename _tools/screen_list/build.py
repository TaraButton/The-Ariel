#!/usr/bin/env python3
"""Build /reviews/screen-list/ : every book starred for screen potential in the
London Review of Reviews editions on disk. Reads reviews/editions/*.json and
reviews/agents/lists.json only; invents nothing. Re-run after each new edition:
    python3 _tools/screen_list/build.py
"""
import json, glob, html, os, re, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
E = html.escape
FIC = ['Crime & thriller fiction', 'Literary fiction', 'Historical fiction', 'Other fiction']

def norm(s): return re.sub(r'[^a-z0-9]+', ' ', (s or '').lower()).strip()

eds = sorted(f for f in glob.glob(os.path.join(ROOT, 'reviews/editions/2*.json')))
books, order = {}, []
for f in eds:
    d = json.load(open(f, encoding='utf-8'))
    for b in d['books']:
        if not b.get('lead'): continue
        k = b.get('book_id') or norm(b['book'])
        if k not in books:
            books[k] = dict(b, ed=d['edition_id'], ed_label=d['date_label'], revs={})
            order.append(k)
        for r in b.get('reviews', []): books[k]['revs'][r['url']] = r
first, last = json.load(open(eds[0]))['date_label'], json.load(open(eds[-1]))['date_label']
if first.split(' ')[1:] == last.split(' ')[1:]: first = first.split(' ')[0]

avail = {}
try:
    for a in json.load(open(os.path.join(ROOT, 'reviews/agents/lists.json'), encoding='utf-8')):
        for t in a.get('titles', []):
            if t.get('status') == 'available':
                avail[(norm(t.get('book')), norm(t.get('author')))] = a.get('agency')
except Exception as ex:
    print('lists.json not read:', ex)

tpl = open(os.path.join(ROOT, 'reviews', os.path.basename(eds[-1]).replace('.json', '.html')), encoding='utf-8').read()
style = tpl[tpl.index('<style>'):tpl.index('</style>') + 8]
fonts = re.search(r'<link href="https://fonts.googleapis.com[^>]+>', tpl).group(0)
form = tpl[tpl.index('<div class="brr-card hero-form">'):]
form = form[:form.index('</form></div>') + len('</form></div>')]
form = form.replace('data-source="reviews-page"', 'data-source="screen-list"')

n = len(books)
title = f'The Screen List, autumn 2026: {n} new books with screen potential'
desc = (f'{n} books from the British review pages that we starred for screen potential, each with the reason why. '
        f'From the London Review of Reviews, {first} to {last}. Free from The Ariel.')
url = 'https://theariel.tv/reviews/screen-list/'

groups = {}
for k in order: groups.setdefault(books[k]['subject'], []).append(books[k])
subjects = sorted(groups, key=lambda s: (s in FIC, -len(groups[s]), s))
out, n_av = [], 0
for s in subjects:
    out.append(f'<section class="subject" id="{E(re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-"))}"><header><h2>{E(s)}</h2><span class="n">{len(groups[s])}</span></header><ol>')
    for b in sorted(groups[s], key=lambda b: -len(b['revs'])):
        revs = ', '.join(f'<a href="{E(r["url"])}" target="_blank" rel="noopener">{E(r["pub"])}</a>' + (f' <span class="sl-v">{E(r["verdict"])}</span>' if r.get('verdict') else '') for r in b['revs'].values())
        ag = avail.get((norm(b['book']), norm(b['author'])))
        badge = ''
        if ag:
            n_av += 1
            badge = f'<p class="sl-av">Screen rights listed as available by {E(ag)}</p>'
        out.append(f'<li class="book lead"><h3><span class="star" aria-hidden="true">&#9733;</span> <span>{E(b["book"])}</span> <span class="au">{E(b["author"])}</span></h3>'
                   f'<p class="line">{E(b["line"])}</p><p class="why"><strong>Why for screen:</strong> {E(b.get("why") or "")}</p>{badge}'
                   f'<div class="book-foot"><p class="revs">Reviewed in {revs}</p>'
                   f'<a class="check-rights" href="/reviews/{E(b["ed"])}.html#b-{E(b.get("book_id") or "")}">Check rights</a></div></li>')
    out.append('</ol></section>')

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="The Ariel">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="https://theariel.tv/link-card.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/ariel-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{fonts}
{style}
<style>
.sl-v{{font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--gold-deep,#6E5428);font-weight:700}}
.sl-av{{margin:.4rem 0 0;font-size:14px;font-weight:700;color:var(--gold-deep,#6E5428)}}
.book .why{{display:block !important;margin:.35rem 0 0}}
a.check-rights{{text-decoration:none;display:inline-block}}
.sl-next{{margin-top:48px;padding:28px;background:var(--ink,#1B1F3B);color:#fff}}
.sl-next h2{{color:#fff;margin-top:0}} .sl-next a.btn{{display:inline-block;margin-top:10px;padding:12px 22px;background:var(--gold,#B8965A);color:#1B1F3B;font-weight:700;text-decoration:none}}
</style>
</head>
<body>
<a class="skip" href="#edition">Skip to the list</a>
<header class="bar"><div class="bar-in"><a href="/">The Ariel</a><span><a class="bar-cta" href="/reviews/" style="margin-right:16px">This week&#8217;s Review</a><a class="bar-cta" href="/genres/">Ariel Genres</a></span></div></header>
<section class="hero" aria-labelledby="page-title"><div class="hero-in">
  <div class="hero-intro">
    <p class="free"><span class="free-badge">Free</span><span class="free-when">Autumn 2026 &middot; {E(first)} to {E(last)}</span></p>
    <h1 id="page-title">The Screen <em>List</em></h1>
    <p class="dek">Every week we read the book reviews in the British papers and star the titles that could work on screen. These are the {n} we starred this autumn, each with the reason why.</p>
    <ul class="promises">
      <li>{n} books, chosen from {len(eds)} weekly editions of the London Review of Reviews</li>
      <li>One line on the book, one line on why it could work for film or TV</li>
      <li>Check rights on any title: we ask the agent for you</li>
    </ul>
  </div>
  {form}
</div></section>
<main id="edition"><div class="wrap">
  <div class="edition-head"><h2>The starred books</h2><p class="meta">{n} books &middot; reviews published {E(first)} to {E(last)}</p></div>
{''.join(out)}
  <div class="sl-next"><h2>Want these every morning, in your genre?</h2><p>Ariel Genres is a daily email of stories with screen potential in the genres you develop, with rights-available titles sent to us directly by literary agents. Free for 30 days, no card.</p><a class="btn" href="/genres/?from=screen-list">Start a free month</a></div>
  <p class="note">The star is our own judgement of screen potential, not a statement about rights. Summaries are our own one-line descriptions. Rave, warm and mixed are the reviewer&#8217;s verdict where the review makes it clear. Use Check rights on any title and we will ask the rights holder.</p>
</div></main>
<footer>The Ariel &middot; Personalised story intelligence for screen &middot; <a href="/">theariel.tv</a> &middot; <a href="mailto:hello@theariel.tv">hello@theariel.tv</a></footer>
<script src="/reviews/signup.js"></script>
</body>
</html>
'''
assert '—' not in page
open(os.path.join(ROOT, 'reviews/screen-list/index.html'), 'w', encoding='utf-8').write(page)
print('built', n, 'books;', n_av, 'with rights listed available; subjects', len(subjects), '; editions', len(eds), first, '-', last)
