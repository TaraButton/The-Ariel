#!/usr/bin/env python3
"""Build theariel.tv/production-companies/ (UK independent production companies that make documentary
and unscripted, and whether each takes outside ideas) from data/*.json.

  python3 _tools/production-companies/build.py      (run after _tools/literary-agents/build.py: it reuses that page's styles)

Rules: every line comes from the company's own site or a named broadcaster/trade page, with its URL.
Emails appear only where the company prints them (with source) and never for a company that says it
does not take outside ideas. Anything not confirmed on the checked date is flagged "To confirm".
"""
import html, json, re, sys
from pathlib import Path
from datetime import date

ROOT = Path(__file__).resolve().parents[2]
DATA = Path(__file__).resolve().parent / "data"
OUT = ROOT / "production-companies"
URL = "https://theariel.tv/production-companies/"
STATUS = {  # key: (filter label, badge text, css class)
    "yes": ("Open to ideas", "Says it welcomes ideas", "s-yes"),
    "conditional": ("Open to ideas", "Will talk about access and stories", "s-yes"),
    "agent": ("Through an agent", "Through an agent only", "s-agent"),
    "no": ("Does not take ideas", "Does not accept unsolicited ideas", "s-no"),
    "not_stated": ("No policy printed", "No policy printed on its site", "s-ns"),
}
FILTERS = [("open", "Open to ideas"), ("agent", "Through an agent"), ("ns", "No policy printed"), ("no", "Does not take ideas")]
FKEY = {"yes": "open", "conditional": "open", "agent": "agent", "no": "no", "not_stated": "ns"}

def e(s): return html.escape(str(s or ""), quote=True)
def dom(u):
    m = re.match(r"https?://(?:www\.)?([^/]+)", u or ""); return m.group(1) if m else "source"
def lab(u):
    m = re.match(r"https?://(?:www\.)?([^/]+)(/[^?#]*)?", u or "")
    if not m: return "source"
    path = (m.group(2) or "").strip("/")
    return m.group(1) + ("/" + path.split("/")[-1][:28] if path else "")
def nice(d):
    try:
        y, m, dd = [int(x) for x in str(d)[:10].split("-")]; return date(y, m, dd).strftime("%-d %B %Y")
    except Exception: return str(d or "")
def mdate(d):
    m = re.match(r"^(\d{4})-(\d{2})", str(d or ""))
    return date(int(m.group(1)), int(m.group(2)), 1).strftime("%b %Y") if m else str(d or "")
def names(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]

def load():
    groups = []
    for f in sorted(DATA.glob("*.json")):
        g = json.loads(f.read_text())
        for c in g.get("companies", []):
            if c.get("published_email") and not c.get("email_source_url"): sys.exit(f"{c['name']}: email without source")
            if c["ideas"]["status"] not in STATUS: sys.exit(f"{c['name']}: bad ideas status")
            if c["ideas"]["status"] != "not_stated" and not c["ideas"].get("url"): sys.exit(f"{c['name']}: ideas policy without source")
            if c["ideas"]["status"] == "no": c.pop("published_email", None)   # never print an email beside a "no ideas" policy
            c["development"] = [p for p in c.get("development") or [] if p.get("source")]
            c["recent"] = [r for r in c.get("recent") or [] if r.get("url")]
            blob = json.dumps(c, ensure_ascii=False)
            if "—" in blob or "–" in blob: sys.exit(f"{c['name']}: dash character in data")
        g["companies"] = [c for c in g.get("companies", []) if c.get("sources")]
        groups.append(g)
    return groups

def card(region, c):
    st = c["ideas"]["status"]; _, badge, cls = STATUS[st]
    dev = "".join(f'<li><strong>{e(p["name"])}</strong>, {e(p["title"])}'
                  f'{(" <span class=flag>To confirm</span>") if p.get("confidence") == "check" else ""}</li>' for p in c["development"])
    recent = "".join(f'<li><a href="{e(r["url"])}" rel="noopener" target="_blank">{e(r["title"])}</a>'
                     f'{(" &middot; " + e(r["desc"])) if r.get("desc") else ""}{(" (" + e(mdate(r["date"])) + ")") if r.get("date") else ""}</li>' for r in c["recent"][:3])
    if st == "not_stated" and not c["ideas"].get("text"):
        pol = 'We found no statement about outside ideas on its site. <span class=flag>To confirm</span>'
    else:
        pol = e(c["ideas"]["text"]) + (f' <a href="{e(c["ideas"]["url"])}" rel="noopener" target="_blank">Read it on {e(dom(c["ideas"]["url"]))}</a>' if c["ideas"].get("url") else "")
    contact = ""
    if c.get("published_email"):
        contact = f'<a href="mailto:{e(c["published_email"])}">{e(c["published_email"])}</a> <span class=meta>(as published on {e(dom(c["email_source_url"]))})</span>'
    srcs = sorted({u for u in (c.get("sources") or [])})[:5]
    q = " ".join([c["name"], c.get("what_they_make", ""), c.get("genres", ""), c.get("base", "")] + [p["name"] for p in c["development"]] + [r["title"] for r in c["recent"]]).lower()
    return f'''<article class="card" data-r="{FKEY[st]}" data-q="{e(q)}">
  <div class="type">{e(region)}{(" &middot; " + e(c["base"])) if c.get("base") else ""}</div>
  <h3><a href="{e(c["website"])}" rel="noopener" target="_blank">{e(c["name"])}</a></h3>
  <p class="what">{e(c.get("what_they_make"))}</p>
  <div class="row"><span class="k">Outside ideas</span><span class="st {cls}">{e(badge)}</span><span class="pol">{pol}</span></div>
  {f'<div class="row"><span class="k">Who runs development</span><ul>{dev}</ul></div>' if dev else ""}
  {f'<div class="row"><span class="k">Contact</span><span>{contact}</span></div>' if contact else ""}
  {f'<div class="row"><span class="k">Recent work</span><ul>{recent}</ul></div>' if recent else ""}
  <p class="src">Sources: {" &middot; ".join(f'<a href="{e(u)}" rel="noopener" target="_blank">{e(lab(u))}</a>' for u in srcs)}</p>
</article>'''

def main():
    groups = load()
    allc = [c for g in groups for c in g["companies"]]
    n = len(allc); n_dev = sum(len(c["development"]) for c in allc)
    checked = max((g.get("checked", "") for g in groups), default="")
    by = lambda s: [c["name"] for c in allc if c["ideas"]["status"] == s]
    yes, cond, agent, no, ns = by("yes"), by("conditional"), by("agent"), by("no"), by("not_stated")
    secs = []
    for g in groups:
        r = g.get("region", "UK")
        secs.append(f'<h2 class="region-h">{"United Kingdom" if r == "UK" else "United States"} <span class="n">{len(g["companies"])} companies</span></h2><div class="grid">' + "".join(card(r, c) for c in g["companies"]) + "</div>")
    desc = (f"{n} UK independent production companies that make documentary and unscripted television: what each makes, who runs development, "
            f"and whether it takes outside ideas. {len(yes) + len(cond)} say they will hear ideas or stories, {len(no)} say they will not. Every line sourced. Free.")
    pick = lambda nm: next(c for c in allc if c["name"] == nm)
    qa = []
    qa.append(("Which UK production companies accept documentary ideas?",
               f"Of the {n} companies we checked on {nice(checked)}, {names(yes)} print an invitation to send ideas on their own sites. "
               f"{names(cond)} do not read unsolicited proposals but say they will talk: Lion Television about specialist access and stories, Cardiff Productions if you email your credits and ask for a meeting. "
               f"{names(agent)} take submissions only through an agent. {len(no)} say they do not accept unsolicited ideas, and {len(ns)} print no policy either way."))
    qa.append(("How do I pitch a documentary idea to a production company?",
               "Read the company's own policy first: each entry here links to it. Where a company is open, write a short email that says what the story is, why it matters now, and above all what you hold that nobody else does: access to the people or the place, an archive, or the rights to a book or a life story. "
               "Lion Television's policy shows what companies want to hear about: specialist access and fascinating stories, not finished scripts or formats. Cardiff Productions asks for your name and credits and a request to meet. "
               "Where a company prints no policy, a two-line note to its general address asking whether it would like to hear a story is the polite way in."))
    qa.append(("Will a production company sign an NDA, and how do I protect my idea?",
               "Usually not. Several policies say why: the company may already be developing something similar. Passion Pictures says it owes no duty of confidentiality for material sent against its policy, and Blink Films, Windfall Films and MultiStory Media warn that an idea sent in may match one they already have. "
               "An idea on its own is hard to protect, so protect what you can: keep a dated written treatment, and hold on to the thing that makes the story yours, such as exclusive access agreed in writing or an option on the underlying rights. This is general information, not legal advice."))
    qa.append(("Do I need an agent to get a documentary made?",
               f"No, but it depends on the company. {names(agent)} say they only look at submissions that come through an agent. Most companies here say nothing about agents, and {names(yes)} invite ideas directly. "
               "If you are a director or producer looking for representation, see our Talent Agency Database. If your story is a book, the rights are usually sold by a literary agent: see our list of literary agents who sell film and TV rights."))
    qa.append(("What does a production company do with an idea?",
               "Broadcasters and streamers rarely commission the public directly. An independent production company develops the idea, attaches a team, and pitches it to a commissioner. That is why the person named under \"Who runs development\" on each entry matters: they decide what the company takes to broadcasters."))
    faq_html = "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in qa)
    faq_ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}, ensure_ascii=False).replace("</", "<\\/")
    la = (ROOT / "literary-agents" / "index.html").read_text()
    style = re.search(r"<style>(.*?)</style>", la, re.S).group(1)
    extra = """
.st{display:inline-block;font-size:12px;font-weight:900;letter-spacing:.06em;text-transform:uppercase;border-radius:2px;padding:2px 8px;margin:2px 0 6px}
.s-yes{background:#DDEBD9;color:#1F4D1A}.s-agent{background:#E4E7F2;color:#1B1F3B}.s-no{background:#F1DADC;color:#6E1F28}.s-ns{background:#EFEAE0;color:#454D60}
.pol{display:block}
.tools button{padding:0 14px;font-size:15px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:24px}
@media (max-width:820px){.two{grid-template-columns:1fr}.cta-box{display:block}.cta-box>div+div{margin-top:22px}}
"""
    page = f'''<!DOCTYPE html>
<html lang="en"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>UK Documentary and Unscripted Production Companies: Who Takes Ideas ({date.today().year}) | The Ariel</title>
<meta name="description" content="{e(desc)}"><link rel="canonical" href="{URL}">
<meta property="og:type" content="website"><meta property="og:site_name" content="The Ariel"><meta property="og:title" content="UK documentary and unscripted production companies: who takes ideas">
<meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{URL}"><meta property="og:image" content="https://theariel.tv/link-card.png">
<meta name="twitter:card" content="summary_large_image"><link rel="icon" href="/ariel-icon.png">
<script type="application/ld+json">{faq_ld}</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Lato:wght@400;700;900&display=swap" rel="stylesheet">
<style>{style}{extra}</style></head><body>
<header class="bar"><div class="wrap"><a href="/">The Ariel</a><span><a class="cta" href="/get-your-idea-made/">Which route is mine?</a> &nbsp; <a class="cta" href="/commissioners/">Commissioners</a> &nbsp; <a class="cta" href="/talent-agencies/">Talent agencies</a></span></div></header>
<section class="hero"><div class="wrap">
  <span class="badge">Free</span>
  <h1>Production companies for documentary and unscripted</h1>
  <p class="dek">Most documentary and unscripted ideas reach the screen through an independent production company. Here are {n} in the UK: what each makes, who runs development ({n_dev} named people), and what each says about ideas from outside. Checked on each company&#8217;s own site, {e(nice(checked))}.</p>
</div></section>
<div class="tools"><div class="wrap">
  <button type="button" data-r="all" aria-pressed="true">All {n}</button>{"".join(f'<button type="button" data-r="{k}" aria-pressed="false">{e(lbl)} ({sum(1 for c in allc if FKEY[c["ideas"]["status"]] == k)})</button>' for k, lbl in FILTERS)}
  <input type="search" id="q" placeholder="Search companies, genres, people, shows" aria-label="Search">
</div></div>
<main class="wrap">
{"".join(secs)}
<section class="cta-box"><div><h2>Have a story, access or an archive?</h2><p>Not sure whether a production company is the right door? Answer four questions and see which of six routes fits your idea, with the next step for each.</p><p style="margin-top:12px"><a class="btn" href="/get-your-idea-made/?from=production-companies">Which route is mine?</a></p></div>
<div><h2>Producers: stories before they are pitched</h2><p>Ariel Genres emails you stories with screen potential in your genre each day, plus rights-available titles sent to us directly by literary agents.</p><p style="margin-top:12px"><a class="btn" href="/genres/?from=production-companies">Start a free month</a></p></div></section>
<section class="note faq"><h2 style="font-family:'Cormorant Garamond',Georgia,serif;font-size:32px;margin:0 0 6px">Quick answers</h2>{faq_html}</section>
<div class="note"><p><strong>How we built this.</strong> Every line was read on the company&#8217;s own website on {e(nice(checked))}, or on a broadcaster&#8217;s press page where the link says so. We quote each company&#8217;s policy on outside ideas and link to it. Where a site says nothing, we say so and mark it &#8220;To confirm&#8221;. We print an email only where the company prints it, and never beside a policy that says no.</p>
<p><strong>Production companies: is your entry right?</strong> To correct it, or to add your company, email <a href="mailto:hello@theariel.tv?subject=Production%20companies%20page">hello@theariel.tv</a>. Please respect each company&#8217;s policy: a company that says it does not take unsolicited ideas means it.</p></div>
</main>
<footer>The Ariel &middot; Personalised story intelligence for screen &middot; <a href="/">theariel.tv</a> &middot; <a href="/get-your-idea-made/">Get your idea made</a> &middot; <a href="/commissioners/">UK &amp; US commissioners</a> &middot; <a href="/documentary-funding/">Documentary funding</a> &middot; <a href="/talent-agencies/">Talent agencies</a> &middot; <a href="/literary-agents/">Literary agents</a></footer>
<script>
(function(){{var rg='all',q=document.getElementById('q'),cards=[].slice.call(document.querySelectorAll('.card'));
function apply(){{var t=(q.value||'').trim().toLowerCase();cards.forEach(function(c){{c.hidden=!((rg==='all'||c.dataset.r===rg)&&(!t||c.dataset.q.indexOf(t)>-1));}});}}
document.querySelectorAll('.tools button').forEach(function(b){{b.addEventListener('click',function(){{rg=b.dataset.r;document.querySelectorAll('.tools button').forEach(function(x){{x.setAttribute('aria-pressed',x===b);}});apply();}});}});
q.addEventListener('input',apply);}})();
</script></body></html>'''
    for bad in ("—", "–"):
        if bad in page.replace(style, ""): sys.exit("dash character in page copy")
    OUT.mkdir(exist_ok=True)
    (OUT / "index.html").write_text(page, encoding="utf-8")
    print(f"built {n} companies, {n_dev} development people -> {OUT/'index.html'}")

if __name__ == "__main__":
    main()
