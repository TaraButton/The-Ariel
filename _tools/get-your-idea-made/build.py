#!/usr/bin/env python3
"""Build theariel.tv/get-your-idea-made/ - "Which route is mine?": four questions lead to one of six routes
into production, each written out as indexable text with FAQ schema.

  python3 _tools/get-your-idea-made/build.py   (run after production-companies, commissioners and funders builders)

Also writes _tools/brr/apps-script/Routes.js (the same six checklists, for the "send me this route as a
checklist" email sent by commissionerList_ when the request carries a route). Edit ROUTES here, never there.
"""
import html, json, re, sys
from pathlib import Path
from datetime import date

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "get-your-idea-made"
URL = "https://theariel.tv/get-your-idea-made/"
S = "https://theariel.tv"
def e(s): return html.escape(str(s or ""), quote=True)

pc = [c for f in sorted((ROOT / "_tools/production-companies/data").glob("*.json")) for c in json.loads(f.read_text())["companies"]]
N_PC = len(pc)
OPEN = [c["name"] for c in pc if c["ideas"]["status"] == "yes"]
TALK = [c["name"] for c in pc if c["ideas"]["status"] == "conditional"]
N_NO = sum(1 for c in pc if c["ideas"]["status"] == "no")
comm = {json.loads(f.read_text())["broadcaster"]: json.loads(f.read_text()) for f in sorted((ROOT / "_tools/commissioners/data").glob("*.json"))}
N_COMM = sum(len(g["commissioners"]) for g in comm.values())
N_FUNDS = len(json.loads((ROOT / "documentary-funding/pages.json").read_text())) if (ROOT / "documentary-funding/pages.json").exists() else 0
def route_of(b, needle):
    for c in comm[b]["commissioners"]:
        if needle.lower() in (c.get("pitch_route") or "").lower(): return c.get("pitch_url") or ""
    sys.exit(f"commissioner data no longer supports the claim about {b}: {needle}")
# every claim below about a broadcaster is checked against our commissioners data at build time
BBC_U = route_of("BBC", "eligible production companies")
C4_U = route_of("Channel 4", "PACT-registered companies")
UKTV_U = route_of("UKTV", "independent production companies only")
NFX_U = route_of("Netflix", "does not take unsolicited pitches")
SKY_U = route_of("Sky", "Submit idea")
def names(xs):
    xs = list(xs); return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]

ROUTES = {
 "production-company": {
  "title": "Take it to a production company",
  "short": "A production company develops your idea and pitches it to broadcasters for you.",
  "who": "You have a story, access or an archive, and few or no broadcast credits of your own.",
  "body": [
   "This is how most documentary and unscripted ideas get made. Broadcasters and streamers mostly commission production companies, not individuals, so the company becomes your partner: it develops the idea, attaches an experienced team and takes it to a commissioner.",
   f"What a company wants from you is the thing it cannot get elsewhere: access to the people or the place, an archive, or a story nobody else has. Of the {N_PC} UK companies in our directory, {names(OPEN)} print an invitation to send ideas, {names(TALK)} say they will talk about access and stories, and {N_NO} say they do not take unsolicited ideas, so check each policy first."],
  "steps": ["Write the story in three sentences: what happens, why now, and what you hold that nobody else does (access, archive or rights).",
            "Get your access in writing, even an email from the person or organisation saying they will work with you.",
            "Open the production company directory and filter for companies that say they are open to ideas.",
            "Read each company's own policy before you write. If it says no unsolicited ideas, do not send one.",
            "Send a short email to one or two companies whose recent work is close to your story. Lead with the access.",
            "Do not send a full treatment until a company asks for one. Keep a dated copy of everything you send."],
  "links": [("Production company directory", "/production-companies/")]},
 "commissioner": {
  "title": "Pitch a commissioner",
  "short": "If you already run a production company or have broadcast credits, go to the commissioning editor for your genre.",
  "who": "You are a producer or director with broadcast credits, or you have a production company behind you.",
  "body": [
   "Commissioners buy from production companies. The BBC takes ideas through its PiCoS system from eligible production companies, Channel 4 uses its 4ideas portal for PACT-registered companies with relevant experience, and UKTV takes proposals from independent production companies only. Netflix does not take unsolicited pitches and works through agents and production companies.",
   f"If that is you, the job is to find the right named person. Our commissioners list covers {N_COMM} UK and US commissioners in factual and documentary, with what each has commissioned recently and the official way to pitch their team."],
  "steps": ["Find the commissioning editor for your genre on the commissioners list and read what they have bought in the last year.",
            "Check the official pitch route for that broadcaster: a portal, a departmental email or a named editor.",
            "Read any open brief for the slot you are aiming at.",
            "Write one or two paragraphs: the story, the access, the format and the team.",
            "Pitch one commissioner at a broadcaster at a time, as Channel 4's own guidance asks.",
            "Sign up to Who's Buying What to see new commissions and briefs each week."],
  "links": [("UK and US commissioners", "/commissioners/"), ("Who's Buying What", "/commissioners/whos-buying-what/")]},
 "funding": {
  "title": "Apply for documentary funding",
  "short": "Feature documentaries are often built from grants and funds before any broadcaster is involved.",
  "who": "You are making a feature documentary, or a film a broadcaster is unlikely to pay for in full.",
  "body": [
   "A single documentary film is usually financed in pieces: development grants, production funds, broadcasters and sales companies. Funds publish who can apply, at what stage and by when, so you can check your eligibility before you write a word.",
   f"Our funding directory lists {N_FUNDS} documentary funds with their rules and deadlines, and the funding and buyers finder matches your film against them and against commissioners in one go."],
  "steps": ["Decide what stage you are at: development, production, post-production or impact.",
            "Use the funding and buyers finder to see which funds your film is eligible for where you live.",
            "Read each fund's own guidelines in full before you apply. Eligibility rules are strict.",
            "Put the deadlines in your calendar and work back from the earliest.",
            "Prepare the standard materials: a synopsis, a treatment, a budget and a sample of footage if you have one.",
            "Many funds ask for a producer or production company to be attached. If you have neither, look at the production company route too."],
  "links": [("Documentary funding directory", "/documentary-funding/"), ("Find funding and buyers", "/find-funding-and-buyers/")]},
 "agent": {
  "title": "Get an agent",
  "short": "If you make programmes for a living, an agent can open doors that are closed to direct approaches.",
  "who": "You are a director, producer, showrunner or presenter with credits, looking for representation.",
  "body": [
   "Some production companies only look at material that comes through an agent, and streamers such as Netflix work through agents and production companies. An agent represents you and your career, not a single idea, so this route suits people who already have work to show.",
   "Our Talent Agency Database lists UK and US agencies for unscripted and documentary talent, with named agents and how each agency says to approach it."],
  "steps": ["Put your credits and a showreel or links to finished work in one place.",
            "Open the Talent Agency Database and find agencies that represent people doing your job.",
            "Read each agency's submissions policy. Many take new clients by referral only.",
            "Ask a producer or executive you have worked with for an introduction. A referral is the usual way in.",
            "Approach a small number of agents with a short note and your best single piece of work."],
  "links": [("Talent Agency Database", "/talent-agencies/")]},
 "rights": {
  "title": "Sell or option the rights",
  "short": "If the story is a book, an article or a life story you control, the rights are what a producer buys.",
  "who": "You are an author, a journalist, or the person who holds the rights to a book, an article or a life story.",
  "body": [
   "Producers option the right to adapt a book or an article, and they do it through whoever controls the screen rights: usually the author's literary agent or the publisher. If you are the author, your agent is the person to ask. If you are the subject of the story, your agreement to take part is what you bring.",
   "Our literary agents page lists the UK and US agencies and dramatic rights agents who sell film and TV rights. Agents can also list rights-available titles with The Ariel, which matches each one to producers whose taste it fits."],
  "steps": ["Find out who controls the film and TV rights: you, your literary agent or your publisher. Check your contract.",
            "If you have an agent, tell them you want the screen rights put in front of producers.",
            "If you do not, look at the literary agents page for agencies with a film and TV department.",
            "Write one page on why the story works on screen: the characters, the world and what makes it timely.",
            "Ask your agent to list the title with The Ariel so it reaches producers looking for stories like it."],
  "links": [("Literary agents who sell film and TV rights", "/literary-agents/"), ("Agents: list your titles", "/#agents")]},
 "make-it": {
  "title": "Make it yourself first",
  "short": "If you have nothing to show yet, the fastest way in is to make something small that proves the story.",
  "who": "You have an idea and the will to make it, but no exclusive access, rights or credits yet.",
  "body": [
   "An idea on its own is hard to sell, because a company may already have something similar and nothing ties the story to you. What changes that is proof: a short film, a few minutes of footage with the main character, a podcast episode or a published article.",
   "Once you have access in writing or something to show, the other routes open up: a production company has a reason to meet you, and funds for short films and development will consider you."],
  "steps": ["Secure the one thing that makes the story yours: a person, a place or an archive that has agreed to work with you.",
            "Make the smallest thing that shows it: a taster of two or three minutes, a short film, a podcast episode or an article.",
            "Look at the funding directory for development grants and funds for short films that are open to first-time filmmakers.",
            "Show it to people who make documentaries and ask what would make it a series or a film.",
            "When you have access in writing and something to show, take it to a production company."],
  "links": [("Documentary funding directory", "/documentary-funding/"), ("Production company directory", "/production-companies/")]},
}
ORDER = ["production-company", "commissioner", "funding", "agent", "rights", "make-it"]

FAQ = [
 ("How do I get a documentary idea made?",
  "There are six main routes: take it to a production company, pitch a commissioner, apply for documentary funding, get an agent, sell or option the rights, or make something small yourself first. Which one fits depends on whether it is a series or a film, whether you hold access or rights, and what credits you have. Most ideas from people outside television are made by taking them to an independent production company."),
 ("Can I pitch my idea straight to the BBC, Channel 4 or Netflix?",
  "Not usually as an individual. The BBC takes ideas through its PiCoS system from eligible production companies, Channel 4's 4ideas portal is for PACT-registered companies with relevant experience, and Netflix says it does not take unsolicited pitches and works through agents and production companies. Sky does publish a team inbox for documentary ideas. The practical answer for most people is to partner with a production company that already pitches to these broadcasters."),
 ("I have access to an amazing story. Who do I take it to?",
  f"A production company that makes that kind of programme. Access is what companies cannot get on their own, and some say so: {names(TALK)} say they will talk about access and stories even though they do not read unsolicited proposals, and {names(OPEN)} invite ideas on their own sites. Get the access confirmed in writing first."),
 ("Do I need a production company to make a documentary?",
  "For television, nearly always: broadcasters commission companies, not individuals. For an independent feature documentary you can start alone with grants and development funds, though many funds ask for a producer or company to be attached before they pay out."),
 ("How do I sell the film or TV rights to my book or article?",
  "Through whoever controls the screen rights, usually your literary agent or your publisher. Producers pay for an option, which is the exclusive right to develop the adaptation for a set period. Our literary agents page lists agencies with film and TV departments."),
 ("How do I stop someone taking my idea?",
  "You cannot own an idea on its own, and most companies will not sign a confidentiality agreement before hearing one. What you can hold is the access, the rights and your own written work. Agree access in writing, keep dated copies of what you send, and only send detail when a company asks for it. This is general information, not legal advice."),
]

def main():
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    J = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
    endpoint = json.loads((ROOT / "_tools/brr/config.json").read_text())["endpoint"]
    style = re.search(r"<style>(.*?)</style>", (ROOT / "literary-agents" / "index.html").read_text(), re.S).group(1)
    desc = ("Have a documentary or unscripted idea? Answer four questions and see which of six routes into production fits: production companies, commissioners, "
            "documentary funding, agents, selling the rights, or making it yourself first. Free, no login.")
    routes_html = "".join(
        f'<section class="route" id="{k}"><h3>{i}. {e(r["title"])}</h3><p class="who"><strong>Best if:</strong> {e(r["who"])}</p>'
        + "".join(f"<p>{e(p)}</p>" for p in r["body"])
        + '<p class="k" style="margin-top:14px">What to do</p><ol>' + "".join(f"<li>{e(s)}</li>" for s in r["steps"]) + "</ol>"
        + '<p class="go">' + " &nbsp; ".join(f'<a class="btn2" href="{e(u)}">{e(t)}</a>' for t, u in r["links"]) + "</p></section>"
        for i, (k, r) in enumerate(((k, ROUTES[k]) for k in ORDER), 1))
    js_routes = {k: {"t": r["title"], "s": r["short"], "steps": r["steps"], "links": r["links"]} for k, r in ROUTES.items()}
    extra = """
.tool{background:var(--paper);border:1px solid var(--line);border-radius:6px;padding:22px 24px;margin-top:22px}
.tool h2,.sec-h{font-family:'Cormorant Garamond',Georgia,serif;font-size:34px;margin:0 0 4px;line-height:1.1}
.sec-h{margin:38px 0 6px;font-size:40px}
fieldset{border:0;padding:0;margin:20px 0 0} legend{font-weight:900;font-size:17px;padding:0;margin-bottom:8px}
.opts{display:flex;flex-wrap:wrap;gap:8px}
.opts label{display:inline-flex;align-items:center;min-height:44px;padding:8px 16px;border:2px solid var(--ink);border-radius:4px;background:var(--paper);font-weight:700;cursor:pointer;font-size:16px}
.opts input{position:absolute;opacity:0;width:1px;height:1px}
.opts input:checked+span{color:#FFF} .opts label:has(input:checked){background:var(--ink);color:#FFF}
.opts label:has(input:focus-visible){outline:3px solid var(--gold);outline-offset:2px}
#result{margin-top:24px;border-top:3px solid var(--gold);padding-top:18px}
#result h3{font-family:'Cormorant Garamond',Georgia,serif;font-size:32px;margin:2px 0 6px;line-height:1.1}
#result ol,.route ol{padding-left:22px;margin:6px 0} #result li,.route li{margin:6px 0}
.also{background:var(--tint);border-radius:6px;padding:12px 16px;margin-top:14px;font-size:16px}
.btn2{display:inline-block;background:var(--ink);color:#FFF;font-weight:900;text-decoration:none;padding:11px 16px;border-radius:4px;margin:6px 0}
.route{background:var(--paper);border:1px solid var(--line);border-radius:6px;padding:20px 24px;margin-top:16px}
.route h3{font-family:'Cormorant Garamond',Georgia,serif;font-size:30px;margin:0 0 6px;line-height:1.15} .route .who{color:var(--muted)}
.send{background:var(--ink);color:#FFF;border-radius:6px;padding:18px 20px;margin-top:18px}
.send h4{font-family:'Cormorant Garamond',Georgia,serif;font-size:26px;margin:0 0 4px} .send p{margin:0 0 10px;color:#E9E5DD;font-size:15px}
.send form{display:flex;gap:10px;flex-wrap:wrap} .send input[type=email]{flex:1;min-width:220px;min-height:48px;padding:8px 14px;border:0;border-radius:4px;font:inherit;font-size:16px}
.send button{min-height:48px;padding:0 20px;border:0;border-radius:4px;background:var(--gold);color:var(--ink);font:inherit;font-weight:900;cursor:pointer}
.send .chk{display:flex;gap:8px;align-items:flex-start;font-size:14px;color:#E9E5DD;flex-basis:100%} .send .hp{position:absolute;left:-9999px}
.send .msg{flex-basis:100%;min-height:1em;font-size:14px;margin:0} .send .msg.err{color:#F3B3B9} .send .msg.ok{color:var(--gold-light)}
.jump{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 0;padding:0;list-style:none} .jump a{display:inline-block;padding:6px 12px;border:1px solid var(--line);border-radius:999px;background:var(--paper);text-decoration:none;font-size:15px;font-weight:700}
"""
    page = f'''<!DOCTYPE html>
<html lang="en"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>How to Get a Documentary or TV Idea Made: Which Route Is Yours? | The Ariel</title>
<meta name="description" content="{e(desc)}"><link rel="canonical" href="{URL}">
<meta property="og:type" content="website"><meta property="og:site_name" content="The Ariel"><meta property="og:title" content="Get your idea made: which route is yours?">
<meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{URL}"><meta property="og:image" content="https://theariel.tv/link-card.png">
<meta name="twitter:card" content="summary_large_image"><link rel="icon" href="/ariel-icon.png">
<script type="application/ld+json">{J(faq_ld)}</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Lato:wght@400;700;900&display=swap" rel="stylesheet">
<style>{style}{extra}</style></head><body>
<header class="bar"><div class="wrap"><a href="/">The Ariel</a><span><a class="cta" href="/production-companies/">Production companies</a> &nbsp; <a class="cta" href="/commissioners/">Commissioners</a> &nbsp; <a class="cta" href="/documentary-funding/">Funding</a></span></div></header>
<section class="hero"><div class="wrap">
  <span class="badge">Free</span>
  <h1>Get your idea made: which route is yours?</h1>
  <p class="dek">There are six ways a documentary or unscripted idea reaches the screen. Answer four questions and see which one fits you, what to do next and who to talk to. No login.</p>
</div></section>
<main class="wrap">
<section class="tool" aria-labelledby="th"><h2 id="th">Four questions</h2>
<form id="rf" novalidate>
<fieldset><legend>1. What is it?</legend><div class="opts">
 <label><input type="radio" name="form" value="series"><span>A series</span></label>
 <label><input type="radio" name="form" value="film"><span>A one-off or feature film</span></label>
 <label><input type="radio" name="form" value="unsure"><span>Not sure yet</span></label></div></fieldset>
<fieldset><legend>2. What do you hold that nobody else does?</legend><div class="opts">
 <label><input type="radio" name="hold" value="access"><span>Access to the people, place or archive</span></label>
 <label><input type="radio" name="hold" value="rights"><span>Rights to a book, article or life story</span></label>
 <label><input type="radio" name="hold" value="none"><span>Nothing exclusive yet</span></label></div></fieldset>
<fieldset><legend>3. What have you made before?</legend><div class="opts">
 <label><input type="radio" name="credits" value="none"><span>Nothing for screen</span></label>
 <label><input type="radio" name="credits" value="some"><span>Shorts, online films or journalism</span></label>
 <label><input type="radio" name="credits" value="broadcast"><span>Broadcast credits as producer or director</span></label></div></fieldset>
<fieldset><legend>4. Where are you based?</legend><div class="opts">
 <label><input type="radio" name="where" value="UK"><span>UK</span></label>
 <label><input type="radio" name="where" value="US"><span>US</span></label>
 <label><input type="radio" name="where" value="other"><span>Somewhere else</span></label></div></fieldset>
</form>
<div id="result" hidden aria-live="polite"></div>
<noscript><p style="margin-top:16px">The questions need JavaScript. All six routes are written out below.</p></noscript>
</section>

<h2 class="sec-h" id="routes">The six routes into production</h2>
<p style="margin:0">Each route in full, with the first steps to take.</p>
<ul class="jump">{"".join(f'<li><a href="#{k}">{e(ROUTES[k]["title"])}</a></li>' for k in ORDER)}</ul>
{routes_html}
<section class="note faq"><h2 style="font-family:'Cormorant Garamond',Georgia,serif;font-size:32px;margin:0 0 6px">Quick answers</h2>{"".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in FAQ)}</section>
<div class="note"><p><strong>Where this comes from.</strong> What we say about each broadcaster and company is taken from its own published guidance, which we link from our <a href="/commissioners/">commissioners list</a> and <a href="/production-companies/">production company directory</a>: for example the <a href="{e(BBC_U)}" rel="noopener" target="_blank">BBC</a>, <a href="{e(C4_U)}" rel="noopener" target="_blank">Channel 4</a>, <a href="{e(UKTV_U)}" rel="noopener" target="_blank">UKTV</a>, <a href="{e(SKY_U)}" rel="noopener" target="_blank">Sky</a> and <a href="{e(NFX_U)}" rel="noopener" target="_blank">Netflix</a> pages on how they take ideas. It is a starting point, not advice: always read a company&#8217;s or funder&#8217;s own rules before you approach them.</p>
<p><strong>Producers:</strong> Ariel Genres emails you stories with screen potential in your genre each day. <a href="/genres/?from=get-your-idea-made">Start a free month</a>.</p></div>
</main>
<footer>The Ariel &middot; Personalised story intelligence for screen &middot; <a href="/">theariel.tv</a> &middot; <a href="/production-companies/">Production companies</a> &middot; <a href="/commissioners/">UK &amp; US commissioners</a> &middot; <a href="/documentary-funding/">Documentary funding</a> &middot; <a href="/talent-agencies/">Talent agencies</a> &middot; <a href="/literary-agents/">Literary agents</a></footer>
<script>
(function(){{
var R={J(js_routes)},EP={J(endpoint)},f=document.getElementById('rf'),out=document.getElementById('result');
function esc(s){{return String(s).replace(/[&<>"]/g,function(c){{return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c];}});}}
function val(n){{var x=f.querySelector('input[name="'+n+'"]:checked');return x?x.value:'';}}
function pick(a){{ // returns [main route, also consider]
  if(a.hold==='rights') return ['rights', a.credits==='broadcast'?'commissioner':'production-company'];
  if(a.credits==='broadcast'&&a.hold==='none') return ['agent', a.form==='film'?'funding':'commissioner'];
  if(a.credits==='broadcast') return a.form==='film'?['funding','commissioner']:['commissioner','agent'];
  if(a.hold==='access') return (a.form==='film'&&a.credits==='some')?['funding','production-company']:['production-company', a.form==='film'?'funding':'make-it'];
  if(a.credits==='some') return a.form==='film'?['funding','make-it']:['production-company','make-it'];
  return ['make-it','production-company'];
}}
function show(){{
  var a={{form:val('form'),hold:val('hold'),credits:val('credits'),where:val('where')}};
  if(!a.form||!a.hold||!a.credits||!a.where){{out.hidden=true;return;}}
  var p=pick(a),m=R[p[0]],o=R[p[1]],note='';
  if(a.where!=='UK'&&(p[0]==='production-company'||p[1]==='production-company')) note='<p class="also">Our production company directory covers the UK so far. Many of the companies on it work with US and international broadcasters, and a US list is on the way.</p>';
  if(a.where==='other'&&p[0]==='funding') note+='<p class="also">Funding rules depend on where you live. The funding finder lets you choose your country.</p>';
  out.innerHTML='<p class="k">Your route</p><h3>'+esc(m.t)+'</h3><p>'+esc(m.s)+'</p><ol>'+m.steps.map(function(s){{return '<li>'+esc(s)+'</li>';}}).join('')+'</ol><p>'+
    m.links.map(function(l){{return '<a class="btn2" href="'+esc(l[1])+'">'+esc(l[0])+'</a>';}}).join(' &nbsp; ')+'</p>'+
    '<p class="also"><strong>Also worth a look:</strong> <a href="#'+p[1]+'">'+esc(o.t)+'</a>. '+esc(o.s)+'</p>'+note+
    '<div class="send"><h4>Send me this route as a checklist</h4><p>We will email you these steps with the links, so you can work through them.</p>'+
    '<form id="sf" novalidate><input type="email" name="email" autocomplete="email" required placeholder="you@example.com" aria-label="Email">'+
    '<input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true"><button type="submit">Email me the checklist</button>'+
    '<label class="chk"><input type="checkbox" id="wt"> <span>Also send me Who&#8217;s Buying What each Friday: new commissions and funding rounds. Unsubscribe any time.</span></label>'+
    '<p id="msg" class="msg" role="status"></p></form></div>';
  out.hidden=false;
  var sf=document.getElementById('sf'),msg=document.getElementById('msg');
  sf.addEventListener('submit',function(ev){{ev.preventDefault();var em=sf.email.value.trim();
    if(!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]{{2,}}$/.test(em)){{msg.textContent='Please check your email address.';msg.className='msg err';sf.email.focus();return;}}
    var btn=sf.querySelector('button');btn.disabled=true;btn.textContent='Sending...';msg.textContent='';
    fetch(EP,{{method:'POST',headers:{{'Content-Type':'text/plain;charset=utf-8'}},body:JSON.stringify({{action:'commissioner_list',email:em,name:'',company:'',role:'',watch:document.getElementById('wt').checked,website:sf.website.value,source:'get-your-idea-made',route:p[0],
      idea:'Route finder: '+a.form+' / holds '+a.hold+' / credits '+a.credits+' / '+a.where+' -> '+p[0]}})}})
    .then(function(r){{return r.json();}}).then(function(d){{if(!d||!d.ok)throw new Error(d&&d.message||'failed');msg.textContent='Sent. Check your inbox (and spam, just in case).';msg.className='msg ok';sf.reset();}})
    .catch(function(err){{msg.textContent=(err&&err.message&&err.message!=='failed'&&err.message.indexOf('fetch')<0)?err.message:'That did not go through. Please try again, or email hello@theariel.tv.';msg.className='msg err';}})
    .then(function(){{btn.disabled=false;btn.textContent='Email me the checklist';}});}});
}}
f.addEventListener('change',show);
}})();
</script></body></html>'''
    body_copy = page.replace(style, "")
    for bad in ("—", "–"):
        if bad in body_copy: sys.exit("dash character in page copy")
    OUT.mkdir(exist_ok=True)
    (OUT / "index.html").write_text(page, encoding="utf-8")
    gs = {k: {"title": r["title"], "short": r["short"], "steps": r["steps"], "links": [[t, (u if u.startswith("http") else S + u)] for t, u in r["links"]]} for k, r in ROUTES.items()}
    (ROOT / "_tools/brr/apps-script/Routes.js").write_text(
        "/** GENERATED by _tools/get-your-idea-made/build.py - do not edit here.\n * The six \"routes into production\" checklists emailed from theariel.tv/get-your-idea-made/ (see commissionerList_ in Commissioners.js). */\n"
        "var ROUTE_PAGE = '" + URL + "';\nvar ROUTE_CHECKLISTS = " + json.dumps(gs, indent=1, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"built route finder -> {OUT/'index.html'} and Routes.js ({len(gs)} routes)")

if __name__ == "__main__":
    main()
