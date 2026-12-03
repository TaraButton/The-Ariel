#!/usr/bin/env python3
"""Build the "share your story" form (story submissions from people who are not agents).

  python3 _tools/story-submissions/build.py             -> preview only: _tools/story-submissions/preview/index.html (not served by the site)
  python3 _tools/story-submissions/build.py --publish   -> writes /share-your-story/ on the site. DO NOT run with --publish until
                                                           (1) the lawyer has read the agreement and AGREEMENT_READ_BY_LAWYER below is True,
                                                           (2) Script property STORY_FORM_OPEN is "true" on the web app.
Spec: The Ariel HQ/Platform/specs/story-submission-spec.md. Backend: _tools/brr/apps-script/Stories.js.
The agreement text lives in The Ariel HQ/Business Strategy/Story_Submissions/; paste the lawyer-approved version into agreement.md here before publishing.
"""
import html, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
AGREEMENT_READ_BY_LAWYER = False
PUBLISH = "--publish" in sys.argv
def e(s): return html.escape(str(s or ""), quote=True)

HOLDS = [("story", "It is my story", ", or my family's, and I am willing to take part."),
         ("people", "I can reach the people.", " Someone at the centre of it has agreed to work with me."),
         ("material", "I hold material", " that has not been broadcast: an archive, footage, tapes, letters, files or photographs."),
         ("rights", "I hold the rights", " to an article or book I wrote.")]
FIRM = ["Agreed in writing", "Agreed in conversation", "Not asked yet", "It is mine, so nobody else needs to agree"]
WHO = ["A journalist or writer", "Part of the story", "The holder of an archive or collection", "Something else"]
COUNTRIES = ["United Kingdom", "United States", "Ireland", "Canada", "Australia", "Somewhere else"]

def main():
    if PUBLISH and not AGREEMENT_READ_BY_LAWYER: sys.exit("Refusing to publish: the agreement has not been read by a lawyer (AGREEMENT_READ_BY_LAWYER is False).")
    if PUBLISH and not (HERE / "agreement.md").exists(): sys.exit("Refusing to publish: agreement.md (the lawyer-approved text) is missing.")
    endpoint = json.loads((ROOT / "_tools/brr/config.json").read_text())["endpoint"]
    style = re.search(r"<style>(.*?)</style>", (ROOT / "literary-agents" / "index.html").read_text(), re.S).group(1)
    J = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
    extra = """
.narrow{max-width:760px}
.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:22px 0} .steps div{background:var(--paper);border:1px solid var(--line);border-radius:6px;padding:14px 16px;font-size:15px}
.steps b{display:block;font-family:'Cormorant Garamond',serif;font-size:24px;color:var(--gold-deep)}
form.sf{background:var(--paper);border:1px solid var(--line);border-radius:6px;padding:22px 24px;margin-bottom:28px}
.sf label,.sf legend{font-weight:900;display:block;margin:18px 0 6px;padding:0} .sf fieldset{border:0;padding:0;margin:0} .hint{font-weight:400;color:var(--muted);font-size:15px;display:block}
.sf input[type=text],.sf input[type=email],.sf input[type=url],.sf select,.sf textarea{width:100%;min-height:48px;padding:10px 14px;border:1px solid var(--line);border-radius:4px;font:inherit;font-size:16px;background:#FFF}
.sf textarea{min-height:130px} .sf .tick{display:flex;gap:10px;align-items:flex-start;font-weight:400;margin:8px 0} .sf .tick input{margin-top:6px;width:18px;height:18px;flex:none}
.opt{color:var(--muted);font-weight:400;font-size:14px} .sf button{margin-top:22px;min-height:52px;width:100%;border:0;border-radius:4px;background:var(--gold);color:var(--ink);font:inherit;font-weight:900;font-size:17px;cursor:pointer}
.agree{background:var(--tint);border-radius:6px;padding:14px 16px;margin-top:20px;font-size:15px} .agree ul{margin:6px 0 0;padding-left:20px}
.sf .hp{position:absolute;left:-9999px} .sf .msg{min-height:1.2em;margin:12px 0 0;font-weight:700} .sf .msg.err{color:var(--warn)} .sf .msg.ok{color:#1F4D1A}
.count{float:right;font-weight:400;color:var(--muted);font-size:14px}
.preview{background:var(--warn);color:#FFF;text-align:center;font-weight:900;padding:10px 14px;font-size:15px}
@media(max-width:640px){.steps{grid-template-columns:1fr}}
"""
    opt = lambda xs, first: f'<option value="">{first}</option>' + "".join(f"<option>{e(x)}</option>" for x in xs)
    page = f'''<!DOCTYPE html>
<html lang="en"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>Share a Story for Film or Television | The Ariel</title>
<meta name="description" content="Have a true story, access or an archive that should be on screen? Tell The Ariel in a few lines. If it fits what a producer is looking for, we ask you before we introduce you. Free.">
<link rel="canonical" href="https://theariel.tv/share-your-story/">{"" if PUBLISH else '<meta name="robots" content="noindex">'}
<link rel="icon" href="/ariel-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Lato:wght@400;700;900&display=swap" rel="stylesheet">
<style>{style}{extra}</style></head><body>
{"" if PUBLISH else '<div class="preview">PREVIEW. Not on the site. Submissions are refused until the form is opened.</div>'}
<header class="bar"><div class="wrap"><a href="/">The Ariel</a><span><a class="cta" href="/get-your-idea-made/">Which route is mine?</a> &nbsp; <a class="cta" href="/production-companies/">Production companies</a></span></div></header>
<section class="hero"><div class="wrap narrow">
  <span class="badge">Free</span>
  <h1>Have a story that should be on screen?</h1>
  <p class="dek">Tell us what happened and what you hold: the people, the place or the material. If it fits what a producer on The Ariel is looking for, we will ask you before we introduce you. Our producers include BAFTA and Emmy award winners.</p>
</div></section>
<main class="wrap narrow">
<div class="steps"><div><b>1</b>You tell us the story in a few lines. No treatment, no attachments.</div><div><b>2</b>We read it. If it fits, producers see a short description, never your name.</div><div><b>3</b>A producer asks to meet you. We ask you first. You decide.</div></div>
<form class="sf" id="sf" novalidate>
<fieldset><legend>What do you hold? <span class="hint">Tick all that apply. We can only take stories with at least one. If you have none yet, <a href="/get-your-idea-made/">see which route fits you</a>.</span></legend>
{"".join(f'<label class="tick"><input type="checkbox" name="holds" value="{k}"> <span><b>{e(b)}</b>{e(rest)}</span></label>' for k, b, rest in HOLDS)}</fieldset>
<label for="st">The story <span class="count" id="wc">0 / 100 words</span><span class="hint">What happened, to whom, and why it matters now.</span></label><textarea id="st" name="story" maxlength="900" required></textarea>
<label for="ac">What you hold, in a sentence or two <span class="hint">For example: "40 hours of unseen home video" or "the family have agreed to be filmed".</span></label><textarea id="ac" name="holding" maxlength="500" style="min-height:84px" required></textarea>
<label for="fm">How firm is it?</label><select id="fm" name="firmness">{opt(FIRM, "Choose one")}</select>
<label for="nm">Your name</label><input type="text" id="nm" name="name" autocomplete="name" maxlength="80" required>
<label for="em">Email</label><input type="email" id="em" name="email" autocomplete="email" required>
<label for="co">Country</label><select id="co" name="country">{"".join(f"<option>{e(c)}</option>" for c in COUNTRIES)}</select>
<label for="wh">I am <span class="opt">(optional)</span></label><select id="wh" name="who">{opt(WHO, "Choose one")}</select>
<label for="ln">A link <span class="opt">(optional: an article, a clip or a website)</span></label><input type="url" id="ln" name="link" placeholder="https://" maxlength="300">
<label for="sh">Have you shown this to anyone in television? <span class="opt">(optional)</span></label><input type="text" id="sh" name="shown_to" placeholder="No / Yes, to ..." maxlength="200">
<input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<div class="agree"><b>Before you send, the short version of our agreement:</b><ul>
<li>Your story stays yours. We only describe it to producers.</li><li>We cannot promise to keep it confidential, so do not send secrets.</li>
<li>Similar ideas may already exist. A programme like yours does not mean yours was used.</li><li>The Ariel only introduces. It is free, and nothing happens without your yes.</li></ul>
<label class="tick" style="margin-top:12px"><input type="checkbox" name="agree" id="ag"> <span>I have read and agree to the <a href="agreement/" target="_blank" rel="noopener">submission agreement</a>, and I am 18 or over.</span></label></div>
<button type="submit">Send my story</button><p id="msg" class="msg" role="status"></p>
</form>
</main>
<footer>The Ariel &middot; Personalised story intelligence for screen &middot; <a href="/">theariel.tv</a> &middot; <a href="/get-your-idea-made/">Get your idea made</a> &middot; <a href="/production-companies/">Production companies</a></footer>
<script>
(function(){{var EP={J(endpoint)},f=document.getElementById('sf'),msg=document.getElementById('msg'),st=document.getElementById('st'),wc=document.getElementById('wc');
function words(s){{s=s.trim();return s?s.split(/\\s+/).length:0;}}
st.addEventListener('input',function(){{var n=words(st.value);wc.textContent=n+' / 100 words';wc.style.color=n>100?'#8A2F3A':'';}});
function fail(t,el){{msg.textContent=t;msg.className='msg err';if(el)el.focus();}}
f.addEventListener('submit',function(ev){{ev.preventDefault();
  var holds=[].slice.call(f.querySelectorAll('input[name=holds]:checked')).map(function(x){{return x.value;}});
  if(!holds.length)return fail('Please tick at least one thing you hold.',f.querySelector('input[name=holds]'));
  if(words(st.value)<8)return fail('Please tell us the story in a few sentences.',st);
  if(words(st.value)>100)return fail('Please keep the story to 100 words.',st);
  if(f.holding.value.trim().length<10)return fail('Please say what you hold, in a sentence.',f.holding);
  if(f.name.value.trim().length<2)return fail('Please tell us your name.',f.name);
  if(!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]{{2,}}$/.test(f.email.value.trim()))return fail('Please check your email address.',f.email);
  if(!document.getElementById('ag').checked)return fail('Please read and accept the submission agreement.',document.getElementById('ag'));
  var btn=f.querySelector('button');btn.disabled=true;btn.textContent='Sending...';msg.textContent='';
  fetch(EP,{{method:'POST',headers:{{'Content-Type':'text/plain;charset=utf-8'}},body:JSON.stringify({{action:'story_submission',name:f.name.value,email:f.email.value,country:f.country.value,who:f.who.value,holds:holds,firmness:f.firmness.value,story:st.value,holding:f.holding.value,link:f.link.value,shown_to:f.shown_to.value,agree:true,website:f.website.value}})}})
  .then(function(r){{return r.json();}}).then(function(d){{if(!d||!d.ok)throw new Error(d&&d.message||'failed');f.reset();wc.textContent='0 / 100 words';msg.textContent='Thank you. We have your story and a person will read it. Check your inbox for a receipt.';msg.className='msg ok';}})
  .catch(function(err){{fail((err&&err.message&&err.message!=='failed'&&err.message.indexOf('fetch')<0)?err.message:'That did not go through. Please try again, or email hello@theariel.tv.');}})
  .then(function(){{btn.disabled=false;btn.textContent='Send my story';}});}});}})();
</script></body></html>'''
    if "—" in page.replace(style, "") or "–" in page.replace(style, ""): sys.exit("dash character in page copy")
    out = (ROOT / "share-your-story") if PUBLISH else (HERE / "preview")
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(page, encoding="utf-8")
    print(("PUBLISHED" if PUBLISH else "preview") + f" -> {out/'index.html'}")

if __name__ == "__main__":
    main()
