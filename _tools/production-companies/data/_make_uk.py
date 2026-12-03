#!/usr/bin/env python3
"""One-off helper that wrote data/01-uk.json on 3 Dec 2026 from each company's own site (read that day).
Edit 01-uk.json directly from now on; this file is kept as the record of where each line came from."""
import json
from pathlib import Path
C=[]
def co(name, site, what, base="", dev=(), ideas=("not_stated","",""), email=None, recent=(), src=(), genres=""):
    d={"name":name,"website":site,"base":base,"what_they_make":what,"genres":genres,
       "development":[{"name":n,"title":t,"source":u} for n,t,u in dev],
       "ideas":{"status":ideas[0],"text":ideas[1],"url":ideas[2]},
       "recent":[{"title":t,"desc":dsc,"url":u,**({"date":dt} if dt else {})} for t,dsc,u,dt in [(r+("",))[:4] if len(r)==3 else r for r in recent]],
       "sources":sorted(set(list(src)+[u for _,_,u in dev]+([ideas[2]] if ideas[2] else [])))}
    if email: d["published_email"],d["email_source_url"]=email
    C.append(d)
NO="no"; YES="yes"; COND="conditional"; AG="agent"; NS="not_stated"
co("72 Films","https://72films.com/","Documentary series and films on history, politics and big contemporary figures.",
   dev=[("Silke Abele","Head of Development","https://72films.com/team-members/")], email=("info@72films.com","https://72films.com/contact/"),
   recent=[("Beethoven: Rise of a Genius","BBC Two","https://www.bbc.co.uk/mediacentre/2026/bbc-arts-beethoven-rise-of-a-genius","2026-11"),("World War II: Behind Enemy Lines","","https://72films.com/productions/world-war-ii-behind-enemy-lines/"),("Megastorm","","https://72films.com/productions/megastorm/")],
   src=["https://72films.com/our-productions/"],genres="history politics documentary series")
co("Air TV","https://airtv.co.uk/","High-volume factual series for television and digital, including emergency services and heritage series.",
   email=("info@airtv.co.uk","https://airtv.co.uk/"),
   recent=[("The Big Cat Investigator","","https://airtv.co.uk/index.php/portfolio-items/the-big-cat-investigator-our-lives/"),("Bangers & Cash","","https://airtv.co.uk/index.php/portfolio-items/bangers-cash-2/"),("Yorkshire Air 999","","https://airtv.co.uk/index.php/portfolio-items/yorkshire-air-999/")],
   src=["https://airtv.co.uk/"],genres="factual series popular factual")
co("AMOS Pictures","https://www.amospictures.co.uk/","Feature-length documentaries told through the people directly involved. Founded by director Dan Reed.",base="London",
   recent=[("Terror on Bondi Beach","","https://www.amospictures.co.uk/"),("One Day in Southport","","https://www.amospictures.co.uk/"),("Leaving Neverland 2: Surviving Michael Jackson","","https://www.amospictures.co.uk/")],
   src=["https://www.amospictures.co.uk/"],genres="feature documentary current affairs")
co("Big Wave Productions","https://www.bigwavetv.com/","Science, wildlife, history and adventure documentaries.",
   dev=[("Emma Ross","Director of Natural History (development lead)","https://www.bigwavetv.com/the-team/")],
   recent=[("Sharks: Great White Gauntlet","National Geographic","https://www.bigwavetv.com/productions/sharks-reef-rivals-national-geographic-itv-studios-2/"),("Shark vs Giant Croc","National Geographic","https://www.bigwavetv.com/productions/shark-vs-giant-croc/"),("My Best Friend's An Animal, series 2","","https://www.bigwavetv.com/productions/my-best-friends-an-animal-series-2/")],
   src=["https://www.bigwavetv.com/"],genres="natural history wildlife science adventure")
co("Blast! Films","https://www.blastfilms.co.uk/","Documentary series and films for Netflix, BBC, Sky Documentaries, Channel 4, Nat Geo and Discovery.",base="London and Brighton",
   dev=[("Sharon Foley","Head of UK Development","https://www.blastfilms.co.uk/team/"),("Tanya Winston","Creative Director","https://www.blastfilms.co.uk/team/")],
   email=("blast@blastfilms.co.uk","https://www.blastfilms.co.uk/contact/"),
   recent=[("The Real Rooneys","","https://www.blastfilms.co.uk/project/the-real-rooneys/"),("Chilean Mine Rescue","","https://www.blastfilms.co.uk/project/chilean-mine-rescue-race-against-time/"),("Secrets of the Bayeux Tapestry","","https://www.blastfilms.co.uk/project/secrets-of-the-bayeux-tapestry/")],
   src=["https://www.blastfilms.co.uk/about/"],genres="documentary true crime history")
co("Blink Films","https://www.blinkfilmsuk.com/","Factual, documentaries, features, factual entertainment and drama-documentary.",base="London",
   dev=[("James Pope","Head of Development","https://www.blinkfilmsuk.com/people/"),("Lesley Davies","Development Executive","https://www.blinkfilmsuk.com/people/")],
   ideas=(NO,"Does not accept unsolicited scripts, programme ideas, pilots, formats, taster tapes or showreels, and says it will not read them.","https://www.blinkfilmsuk.com/contact/"),
   recent=[("Hitler's DNA: Blueprint of a Dictator","","https://www.blinkfilmsuk.com/productions/hitlers-dna-blueprint-of-a-dictator/"),("Operation Space Station","","https://www.blinkfilmsuk.com/productions/operation-space-station/"),("Fred and Rose West: A British Horror Story","","https://www.blinkfilmsuk.com/productions/fred-and-rose-west-a-british-horror-story/")],
   genres="history science true crime specialist factual")
co("Brook Lapping","https://brooklapping.com/","Current affairs and investigative documentaries for television and radio, known for access to world leaders. Part of Zinc Media.",base="London",
   ideas=(YES,"Its contact page says: \"We are always keen to hear new ideas for programmes. Feel free to drop us a line.\"","https://brooklapping.com/contact/"),
   email=("hello@zincmedia.com","https://brooklapping.com/contact/"),
   recent=[("Brexit: A Very British Civil War","","https://brooklapping.com/work/brexit-a-very-british-civil-war/"),("Clash of the Superpowers: America vs China","","https://brooklapping.com/work/clash-of-the-superpowers-america-vs-china/"),("Putin vs the West: At War","","https://brooklapping.com/work/putin-vs-the-west-at-war/")],
   src=["https://brooklapping.com/about/"],genres="current affairs politics investigative history")
co("Candour Productions","https://candour.tv/","Documentaries and factual series on social issues. Founded by Anna Hall.",
   dev=[("Anna Hall","Founder and Chief Creative Officer","https://candour.tv/team")],
   recent=[("Libby, Are You Home Yet?","BAFTA for Best Factual Series, 2023","https://candour.tv/about"),("The Push","Grierson for Best Documentary Series, 2024","https://candour.tv/about")],
   genres="documentary social issues true crime")
co("Cardiff Productions","https://www.cardiffproductions.co.uk/","Documentaries, specialist factual series, returnable formats and scripted, in English and Welsh.",base="Cardiff",
   dev=[("Cara Ludlow","Development Producer","https://www.cardiffproductions.co.uk/team/")],
   ideas=(COND,"Does not read unsolicited proposals. If you have a proposal to discuss, it asks you to email your name and CV or credits and request a meeting.","https://www.cardiffproductions.co.uk/contact/"),
   email=("contact@cardiffproductions.co.uk","https://www.cardiffproductions.co.uk/contact/"),
   recent=[("Gareth Southgate: Changing the Game for Young Men","BBC One","https://www.cardiffproductions.co.uk/"),("The Soldiers that Saved Britain","Channel 4","https://www.cardiffproductions.co.uk/"),("Whites Only: Ade's Extremist Adventure","Channel 4","https://www.cardiffproductions.co.uk/")],
   genres="documentary specialist factual welsh")
co("Chalkboard TV","https://www.chalkboardtv.com/","Documentaries, factual series, drama and quiz shows.",
   dev=[("James Mills","Development Producer","https://www.chalkboardtv.com/about"),("Tom Popay","Creative Director","https://www.chalkboardtv.com/about")],
   email=("info@chalkboardtv.com","https://www.chalkboardtv.com/"),
   recent=[("Sue Perkins: Lost in Alaska","","https://www.chalkboardtv.com/production/18734/sue-perkins-lost-in-alaska"),("Once Were Lions","","https://www.chalkboardtv.com/production/18395/once-were-lions"),("Babies 24/7: The Maternity Ward","","https://www.chalkboardtv.com/production/18218/babies-247-the-maternity-ward")],
   genres="factual documentary travel")
co("Chatterbox Media","https://chatterbox.media/","Factual and documentary series from a female-led company founded by Nav Raman and Ali Quirk.",
   dev=[("Nav Raman","CEO and Creative Director","https://chatterbox.media/people/"),("Ali Quirk","CEO and Creative Director","https://chatterbox.media/people/")],
   recent=[("Extraordinary Portraits","","https://chatterbox.media/content/extraordinary-portraits"),("The Fabulous Funeral Parlour","","https://chatterbox.media/content/fabulous-funeral-parlour"),("To Catch a Stalker","","https://chatterbox.media/content/stalked")],
   genres="factual documentary popular factual")
co("Crackit Productions","https://crackit.tv/","Popular factual series and documentaries, many with access to hospitals, police and institutions.",
   dev=[("Dan Gilbert","Head of Development","https://crackit.tv/people/")],
   ideas=(NO,"Its contact page says Crackit does not take unsolicited ideas.","https://crackit.tv/contact/"),
   recent=[("Cruising Paradise: Above and Below Deck","","https://crackit.tv/productions/cruising-paradise-above-and-below-deck/"),("Garden Makeovers from Hell","","https://crackit.tv/productions/garden-makeovers-from-hell/"),("A&E After Dark, series 5","","https://crackit.tv/productions/ae-after-dark-series-5/")],
   genres="popular factual access observational")
co("Curve Media","https://curvemedia.com/","Returning factual series, factual entertainment and documentaries.",
   dev=[("Iain Taylor","Director of Development","https://curvemedia.com/about/"),("Kelly Holt","Development Producer, Factual","https://curvemedia.com/about/")],
   recent=[("Chess Masters: The Endgame","","https://curvemedia.com/curve_productions/chess-masters-the-endgame/"),("On Thin Ice: Putin v Greenpeace","","https://curvemedia.com/curve_productions/on-thin-ice-putin-v-greenpeace/"),("Clean It, Fix It","BBC One","https://curvemedia.com/curve_productions/clean-it-fix-it-bbc-one-30x60/")],
   genres="factual entertainment returning series documentary")
co("Dorothy St Pictures","https://dorothystpictures.com/","Documentary films and series about culture, music and well-known figures. Founded by Julia Nottingham and backed by Sister.",base="London",
   dev=[("Katie Mokhtar-Elmes","Development Executive","https://dorothystpictures.com/team/"),("Amelia Lim","Development Producer","https://dorothystpictures.com/team/")],
   ideas=(NO,"Does not accept unsolicited scripts, concepts or similar materials and will not respond to or return submissions.","https://dorothystpictures.com/contact/"),
   recent=[("Raising Chelsea, series 2","","https://dorothystpictures.com/work/raising-chelsea-series-2/"),("Victoria Beckham","","https://dorothystpictures.com/work/victoria-beckham/"),("Pamela","","https://dorothystpictures.com/work/pamela/")],
   genres="documentary music culture celebrity")
co("Dragonfly","https://www.dragonfly.tv/","Factual series and documentaries for the BBC, ITV, Channel 4, Discovery+ and Netflix. Part of Banijay since 2020.",base="London and Manchester",
   dev=[("Will Yearsley","Head of Development","https://www.dragonfly.tv/people/"),("Jess Waite","Development Executive, Dragonfly North","https://www.dragonfly.tv/people/")],
   recent=[("Kaleb: Off the Farm","","https://www.dragonfly.tv/work/kaleb-off-the-farm/"),("Escaping Idi Amin","","https://www.dragonfly.tv/work/escaping-idi-amin/"),("Cancer Detectives: Finding the Cure","","https://www.dragonfly.tv/work/cancer-detectives-finding-the-cure/")],
   genres="factual medical observational documentary")
co("DSP (Darlow Smithson Productions)","https://www.dsp.tv/","Popular factual, documentaries and specialist factual for UK, US and international broadcasters.",
   dev=[("Jessica Gomez","Head of Development","https://www.dsp.tv/about/")],
   recent=[("In Cold Blood","ITV","https://www.dsp.tv/about/")],
   genres="specialist factual documentary popular factual")
co("Emporium Productions","https://emporiumproductions.co.uk/","Popular factual series built on access to people and institutions.",
   dev=[("David Emerson","Creative Director","https://emporiumproductions.co.uk/team/")],
   email=("info@emporiumproductions.co.uk","https://emporiumproductions.co.uk/contact-us/"),
   recent=[("Richard E. Grant's Very Modern Odyssey","","https://emporiumproductions.co.uk/work/"),("Rich Holiday Poor Holiday, series 5 and 6","","https://emporiumproductions.co.uk/work/"),("Donal MacIntyre's Killer Evidence, series 2 and 3","","https://emporiumproductions.co.uk/work/")],
   genres="popular factual crime prisons access")
co("Erica Starling Productions","https://www.ericastarling.com/","Documentary films for television and cinema. Headed by director Alison Millar.",base="Belfast",
   dev=[("Alison Millar","Director, heads the company","https://www.ericastarling.com/about")],
   email=("info@ericastarling.com","https://www.ericastarling.com/"),
   recent=[("The Disappearance of Captain Nairac","BBC iPlayer","https://www.ericastarling.com/"),("Lyra","Channel 4","https://www.ericastarling.com/films"),("Lee Miller: A Life on the Frontline","BBC iPlayer","https://www.ericastarling.com/films")],
   genres="feature documentary arts northern ireland")
co("Expectation","https://www.expectationtv.com/","Factual, entertainment, scripted comedy and drama.",
   dev=[("Sarah Harris","Head of Development, Factual","https://www.expectationtv.com/our-team/"),("Colin Barr","Creative Director, Factual and Factual Drama","https://www.expectationtv.com/our-team/")],
   ideas=(NO,"Says it is unable to accept unsolicited scripts, programme formats or showreels.","https://www.expectationtv.com/contact/"),
   recent=[("The Swan","Factual","https://www.expectationtv.com/show/the-swan/"),("Murder 24/7","Factual","https://www.expectationtv.com/show/murder-24-7/"),("The Essex Murders: Who Killed Goldfinger","Factual","https://www.expectationtv.com/show/the-essex-murders-who-killed-goldfinger/")],
   genres="factual true crime entertainment")
co("Fine Point Films","https://finepointfilms.com/","Feature documentaries and scripted films. Led by producer Trevor Birney.",
   dev=[("Anna Callan","Development Executive","https://finepointfilms.com/team")],
   ideas=(AG,"Does not accept unsolicited scripts or treatments and takes material only through an agent. Unsolicited submissions are deleted unread.","https://finepointfilms.com/contact"),
   recent=[("The Slightest Touch","acquired by HBO Documentary Films","https://finepointfilms.com/"),("Saipan","","https://finepointfilms.com/team"),("Kneecap","","https://finepointfilms.com/team")],
   genres="feature documentary film northern ireland")
co("Firecracker Films","https://www.firecrackerfilms.com/","Popular factual series and documentaries. Part of Tinopolis.",base="London and Glasgow",
   dev=[("Tammy Hoyle","Creative Director","https://www.firecrackerfilms.com/people/")],
   ideas=(YES,"Its contact page says: \"Some of our most successful shows have come from ideas sent in by members of the public,\" and gives an email for ideas.","https://www.firecrackerfilms.com/contact/"),
   email=("info@firecrackerfilms.com","https://www.firecrackerfilms.com/contact/"),
   recent=[("The Kim Kardashian Diamond Heist","","https://www.firecrackerfilms.com/tv-production/the-kim-kardashian-diamond-heist/"),("The Young Midwives of Essex","","https://www.firecrackerfilms.com/tv-production/the-young-midwives-of-essex/"),("Limbs in the Loch: Catching a Killer","","https://www.firecrackerfilms.com/tv-production/limbs-in-the-loch-catching-a-killer/")],
   genres="popular factual documentary true crime")
co("Firecrest Films","https://www.firecrestfilms.com/","Documentaries, series and current affairs for UK broadcasters and streamers.",
   dev=[("Iain Scollay","Creative Director","https://www.firecrestfilms.com/people")],
   email=("mail@firecrestfilms.com","https://www.firecrestfilms.com/films"),
   recent=[("Inside Murder Trial: Death of a Dog Walker","BBC Scotland","https://www.bbc.co.uk/mediacentre/2026/bbc-scotland-murder-trial-podcast","2026-11"),("Fire in the Suburbs","","https://www.firecrestfilms.com/films/fire-in-the-suburbs"),("Young, British and Trad Wife","BBC","https://www.firecrestfilms.com/films/young-british-and-trad-wife")],
   src=["https://www.firecrestfilms.com/about"],genres="documentary current affairs true crime scotland")
co("Grain Media","https://grainmedia.co.uk/","Documentary films and television with close access to their subjects. Co-founded by director Orlando von Einsiedel.",base="London",
   dev=[("Joe Fowler","Head of Development","https://grainmedia.co.uk/team"),("Chloe Leland","Creative Director","https://grainmedia.co.uk/team")],
   recent=[("The Cycle of Love","","https://grainmedia.co.uk/")],
   src=["https://grainmedia.co.uk/about"],genres="feature documentary social purpose")
co("Hardcash Productions","https://www.hardcashproductions.com/","Investigative documentaries and current affairs, including undercover films.",
   dev=[("Esella Hawkey","Creative Director","https://www.hardcashproductions.com/people-2/")],
   email=("hardcash@hardcashproductions.com","https://www.hardcashproductions.com/contact/"),
   recent=[("Undercover: A Year In Reform","","https://www.hardcashproductions.com/project/undercover-a-year-in-reform/"),("Grooming Gangs: Why Were We Ignored?","","https://www.hardcashproductions.com/project/grooming-gangs-why-were-we-ignored/"),("Hunting Britain's Parcel Thieves","","https://www.hardcashproductions.com/project/hunting-britains-parcel-thieves/")],
   src=["https://www.hardcashproductions.com/about/"],genres="investigative current affairs undercover")
co("ITN Productions","https://www.itn.co.uk/productions","Documentaries, current affairs, crime, access series and live programmes from the makers of ITV News, Channel 4 News and 5 News.",
   dev=[("Rubina Pabani","Head of Development","https://www.itn.co.uk/productions")],
   email=("rubina.pabani@itn.co.uk","https://www.itn.co.uk/productions"),
   genres="current affairs crime documentary access")
co("KEO Films","https://www.keofilms.com/","Documentaries, feature films and series with a social purpose. A Passion Pictures label.",
   dev=[("Will Anderson","Creative Director","https://www.keofilms.com/our-team/")],
   email=("keo@keofilms.com","https://www.keofilms.com/contact/"),
   recent=[("Once Upon A Time In Space","","https://www.keofilms.com/projects/once-upon-a-time-in-space/"),("Poison Water","","https://www.keofilms.com/projects/poison-water/"),("Bradley Walsh's Million Pound Shot","","https://www.keofilms.com/projects/bradley-walshs-million-pound-shot/")],
   src=["https://www.keofilms.com/about-us/","https://www.passion-pictures.com/about/"],genres="documentary social purpose series")
co("Lambent Productions","https://lambent.tv/","Access-led documentaries and factual series.",base="Brighton",
   dev=[("Alice Bennett-Leyh","Development Producer","https://lambent.tv/people/")],
   email=("info@lambent.tv","https://lambent.tv/"),
   recent=[("The Girl Who Sails With Her Breath","BBC One","https://lambent.tv/productions/"),("Devil in Disguise: The Murder of Ronald Platt","Channel 5","https://lambent.tv/productions/"),("Gucci: Sex, Money and Power","Paramount+","https://lambent.tv/productions/")],
   src=["https://lambent.tv/about/"],genres="documentary access true crime")
co("Lightbox","https://www.lightboxent.com/","Documentary features and series for streamers and broadcasters.",base="London and Los Angeles",
   dev=[("Gabby Peeters","VP and Head of Development, UK","https://www.lightboxent.com/media-company/"),("Ben Samuel","Creative Director, UK","https://www.lightboxent.com/media-company/")],
   ideas=(YES,"Its contact page has a \"Careers and ideas\" section: \"If you have an idea you would like to share with us, please email\" the UK office address.","https://www.lightboxent.com/contact/"),
   email=("info.uk@lightboxent.com","https://www.lightboxent.com/contact/"),
   recent=[("Clown Panic","","https://www.lightboxent.com/projects/clown-panic/"),("The Pet Cemetery Murders: A Ghost Story","","https://www.lightboxent.com/projects/the-pet-cemetery-murders-a-ghost-story/"),("Hurricane Katrina: Race Against Time","","https://www.lightboxent.com/projects/katrina/")],
   genres="feature documentary series true crime")
co("Lion Television","https://www.liontv.com/","Unscripted and children's series, history and current affairs. Part of All3Media.",base="London and Glasgow",
   dev=[("Pauline Boyle","Head of Development, Lion Scotland","https://www.liontv.com/our-people"),("Lizzie Bolton","Development Executive","https://www.liontv.com/our-people"),("Richard Bradley","Chief Creative Officer and Founder","https://www.liontv.com/our-people")],
   ideas=(COND,"Its contact page says: \"We happily discuss specialist access and fascinating stories from third parties but don't accept unsolicited scripts or television 'formats'.\"","https://www.liontv.com/contact-us"),
   email=("london@liontv.co.uk","https://www.liontv.com/contact-us"),
   recent=[("Invasion of the E-Bikes: Scourge of Our Streets?","","https://www.liontv.com/our-shows/invasion-of-the-e-bikes-scourge-of-our-streets"),("Rich Lives, Poor Lives, series 2","","https://www.liontv.com/our-shows/rich-lives-poor-lives-series-2"),("Hunting Britain's Fugitives: Dispatches","","https://www.liontv.com/our-shows/hunting-britains-fugitives-dispatches")],
   genres="history factual current affairs children's")
co("Love Productions","https://www.loveproductions.co.uk/","Feel-good formats and factual entertainment.",
   ideas=(NO,"Its contact page says it is unable to accept unsolicited ideas.","https://www.loveproductions.co.uk/contact/"),
   recent=[("The Piano","","https://www.loveproductions.co.uk/programmes/the-piano/"),("Our Welsh Chapel Dream","","https://www.loveproductions.co.uk/programmes/our-welsh-chapel-dream/"),("The Great British Sewing Bee","","https://www.loveproductions.co.uk/programmes/the-great-british-sewing-bee/")],
   genres="formats factual entertainment")
co("Mentorn Media","https://www.mentorn.tv/","Factual, factual entertainment, entertainment and current affairs. Part of Tinopolis.",base="London and Glasgow",
   ideas=(NO,"Under \"Got an idea?\" its contact page says Mentorn does not accept unsolicited format ideas.","https://www.mentorn.tv/contact/"),
   recent=[("Dinosaur with Stephen Fry","","https://www.mentorn.tv/"),("Traffic Cops","","https://www.mentorn.tv/programmes/programme-list/traffic-cops/"),("Secrets Of An ISIS Smartphone","","https://www.mentorn.tv/")],
   src=["https://www.mentorn.tv/about/"],genres="current affairs factual entertainment")
co("Middlechild and Northern Child","https://www.middlechild.tv/","Observational documentaries, factual formats and current affairs films. Part of the Family Tree group.",base="Brighton and Newcastle",
   dev=[("Oliver Smith","Head of Development","https://www.middlechild.tv/about")],
   email=("info@middlechild.tv","https://www.middlechild.tv/"),
   recent=[("Sin City: The Real Las Vegas","BBC Three","https://www.middlechild.tv/films/programmes"),("Claudia Winkleman: Behind the Fringe","Channel 5","https://www.middlechild.tv/films/programmes"),("The Facebook Honeytrap","Amazon Prime","https://www.middlechild.tv/films/programmes")],
   genres="observational documentary current affairs")
co("Minnow Films","https://minnowfilms.co.uk/","Documentaries, constructed factual and drama. Founded by Morgan Matthews.",
   dev=[("Hannah Demidowicz","Creative director of development","https://minnowfilms.co.uk/team/"),("Sophie Jones","Head of documentaries","https://minnowfilms.co.uk/team/"),("Chitsidzo Kurangwa","Senior development producer","https://minnowfilms.co.uk/team/")],
   email=("info@minnowfilms.co.uk","https://minnowfilms.co.uk/"),
   recent=[("Atomic People","","https://minnowfilms.co.uk/")],
   genres="documentary constructed factual drama")
co("MultiStory Media","https://multistory.tv/","Current affairs, documentaries, factual entertainment and drama. An ITV Studios label.",
   dev=[("Mike Blair","Creative Director, Factual Programming","https://multistory.tv/team/")],
   ideas=(NO,"Says that unless it specifically asks, it does not accept external programme ideas.","https://multistory.tv/contact-us/"),
   recent=[("I Fought The Law: The Ann Ming Story","","https://multistory.tv/factual/i-fought-the-law-the-ann-ming-story/"),("Brianna: A Mother's Story","","https://multistory.tv/factual/brianna-a-mothers-story/"),("Yorkshire's Poshest Hotel: Grantley Hall","","https://multistory.tv/factual/yorkshires-poshest-hotel-grantley-hall/")],
   src=["https://multistory.tv/about-us/"],genres="current affairs documentary factual entertainment")
co("Nutopia","https://nutopia.com/","Large-scale factual series for US and UK networks and streamers. Led by CEO Jane Root.",
   dev=[("Samantha Fernandes","EVP Development","https://nutopia.com/meet-the-team/"),("Simon Willgoss","Chief Creative Officer","https://nutopia.com/meet-the-team/")],
   ideas=(NO,"Its contact page says it does not accept unsolicited ideas or proposals.","https://nutopia.com/contact/"),
   recent=[("World War II with Tom Hanks","History and Sky History","https://nutopia.com/our-work/world-war-ii-with-tom-hanks/"),("Pole to Pole with Will Smith","Disney+ and Hulu","https://nutopia.com/our-work/pole-to-pole/"),("The White House","Fox Nation","https://nutopia.com/our-work/the-white-house/")],
   genres="history premium factual series")
co("October Films","https://octoberfilms.co.uk/","Documentaries, factual series and unscripted for UK, US and international broadcasters. Employee-owned.",base="London, New York and Los Angeles",
   dev=[("Matt Dewar","Head of Development, UK","https://octoberfilms.co.uk/about/"),("Jos Cushing","Head of Factual, UK","https://octoberfilms.co.uk/about/")],
   recent=[("This Land","CNN Originals","https://octoberfilms.co.uk/work/"),("Lost Women of Alaska","HBO Max and Investigation Discovery","https://octoberfilms.co.uk/work/"),("Emperor: Rise & Fall of a Dynasty","Channel 5","https://octoberfilms.co.uk/work/")],
   genres="documentary true crime history")
co("Optomen","https://www.optomen.com/","Factual entertainment, documentaries and specialist factual. Part of All3Media.",
   dev=[("Eliana Capitani","Director of Development and Executive Producer","https://www.optomen.com/people"),("Sarah Eglin","Head of Specialist Factual","https://www.optomen.com/people")],
   email=("otv@optomen.com","https://www.optomen.com/"),
   recent=[("Damilola: The Untold Story","","https://www.optomen.com/shows/damilola-taylor-the-last-24-hours"),("Tyson Fury","","https://www.optomen.com/shows/fury"),("Secret Lives of Gypsy Wives","Channel 4","https://www.optomen.com/shows/secret-lives-of-gypsy-wives")],
   genres="factual entertainment documentary food")
co("Outline Productions","https://www.outlineproductions.co.uk/","Factual series on property, food and lifestyle, and documentaries.",
   ideas=(NO,"Does not accept unsolicited scripts, programme ideas, pilots, formats, taster tapes or showreels, and says it will not read them.","https://www.outlineproductions.co.uk/contact"),
   recent=[("Remarkable Places To Eat, series 3","Channel 4","https://www.outlineproductions.co.uk/productions/remarkable-places-to-eat-series-3"),("Sarah Beeny vs Cancer","Channel 4","https://www.outlineproductions.co.uk/productions/sarah-beeny-vs-cancer"),("Sarah Beeny's New Country Lives","Channel 4","https://www.outlineproductions.co.uk/productions/sarah-beenys-new-country-lives")],
   genres="lifestyle property food factual")
co("Passion Pictures","https://www.passion-pictures.com/","Feature documentaries and documentary series (Passion Docs), natural history (Passion Planet) and KEO Films.",
   dev=[("Jess Bird","Head of Development","https://www.passion-pictures.com/people/"),("Hamish Fergusson","Creative Director, Passion Docs","https://www.passion-pictures.com/about/")],
   ideas=(NO,"Its policy is not to accept unsolicited creative materials. Anything sent is deleted unread, and it says it owes no duty of confidentiality for material sent against that policy.","https://www.passion-pictures.com/"),
   recent=[("McCartney: The Hunt for the Lost Bass","","https://www.passion-pictures.com/projects/mccartney-the-hunt-for-the-lost-bass/"),("Elizabeth Taylor: Rebel Superstar","","https://www.passion-pictures.com/projects/elizabeth-taylor-rebel-superstar/"),("Devil in the Family: The Fall of Ruby Franke","","https://www.passion-pictures.com/projects/devil-in-the-family-the-fall-of-ruby-franke/")],
   genres="feature documentary natural history music")
co("Plimsoll Productions","https://plimsollstudios.com/","Natural history, adventure, live events and entertainment. Now trading as Plimsoll Studios.",
   dev=[("Becky Morrison","Head of Development","https://plimsollstudios.com/team/")],
   ideas=(NO,"Its contact page says it does not accept unsolicited ideas or proposals.","https://plimsollstudios.com/contact/"),
   recent=[("Pompeii: Out of Time with Tom Hiddleston","National Geographic","https://plimsollstudios.com/shows/pompeii-out-of-time-with-tom-hiddleston/"),("Secret Garden","BBC","https://plimsollstudios.com/shows/secret-garden/"),("Skyscraper Live","Netflix","https://plimsollstudios.com/shows/skyscraper-live/")],
   genres="natural history adventure live")
co("Raw","https://www.raw.co.uk/","Documentaries, feature films and series, from true crime to travel.",base="London",
   dev=[("Rebecca North","Head of Documentaries","https://www.raw.co.uk/people"),("Ed Phillips","Development Executive","https://www.raw.co.uk/people"),("Dimitri Doganis","Chief Creative Officer and Founder","https://www.raw.co.uk/people")],
   ideas=(NO,"Says: \"We don't accept unsolicited programme ideas, so please don't send us any.\"","https://www.raw.co.uk/contact-us"),
   recent=[("Trainwreck","","https://www.raw.co.uk/about-us"),("The Tinder Swindler","","https://www.raw.co.uk/about-us"),("Stanley Tucci: Searching For Italy","","https://www.raw.co.uk/about-us")],
   genres="documentary true crime feature film")
co("Ricochet","https://www.ricochet.co.uk/","Factual and entertainment series for broadcasters and streamers.",base="Brighton and Glasgow",
   dev=[("Lucy Bacon","Head of Development","https://www.ricochet.co.uk/people")],
   email=("generalenquiries@ricochet.co.uk","https://www.ricochet.co.uk/contact"),
   recent=[("The Repair Shop Beyond The Barn","","https://www.ricochet.co.uk/program/2548/the-repair-shop-beyond-the-barn"),("The Bidding Room, series 8","","https://www.ricochet.co.uk/program/2547/the-bidding-room-series-8"),("Guz Khan's Custom Cars","","https://www.ricochet.co.uk/program/2529/guz-khans-custom-cars")],
   src=["https://www.ricochet.co.uk/whatwedo"],genres="factual entertainment lifestyle")
co("Rogan Productions","https://www.roganproductions.co.uk/","Documentary films and series for global audiences. Founded by James and Soleta Rogan.",base="London, Glasgow and Johannesburg",
   dev=[("Alice Lee","Senior Development Executive","https://www.roganproductions.co.uk/meet-the-team"),("Jenny Popplewell","Head of Factual, London","https://www.roganproductions.co.uk/about-rogan")],
   ideas=(NS,"Its contact page rules out unsolicited drama submissions. It says nothing either way about documentary ideas.","https://www.roganproductions.co.uk/contact"),
   recent=[("Grenfell Uncovered","","https://www.roganproductions.co.uk/films/grenfell-uncovered"),("Bowie: The Final Act","","https://www.roganproductions.co.uk/films/bowie-the-final-act"),("Our Scottish Hotel","","https://www.roganproductions.co.uk/films/our-scottish-hotel")],
   genres="feature documentary music history")
co("Sandpaper Films","https://sandpaperfilms.com/","Documentary films and series for the UK and US, streamers and cinema.",
   dev=[("Bill Mostyn","Development Executive","https://sandpaperfilms.com/people/")],
   email=("info@sandpaperfilms.com","https://sandpaperfilms.com/about/"),
   recent=[("Stacey Dooley: Death in the Barracks","BBC, 2026","https://sandpaperfilms.com/productions/stacey-dooley-death-in-the-barracks-working-title/"),("Groomed: The Truth Behind The Lie","Sky, 2026","https://sandpaperfilms.com/productions/groomed-the-truth-behind-the-lie/")],
   genres="feature documentary series")
co("Silverback Films","https://silverbackfilms.tv/","Natural history series and films. Part of All3Media.",base="Bristol",
   dev=[("Huw Cordey","Named Chief Creative Officer in the November 2026 leadership announcement","https://silverbackfilms.tv/silverback-films-announces-new-leadership-team/")],
   email=("info@silverbackfilms.tv","https://silverbackfilms.tv/contact-us/"),
   recent=[("Dolphins: My Close Encounters","","https://silverbackfilms.tv/shows/dolphins-my-close-encounters"),("Wolf","","https://silverbackfilms.tv/shows/wolf"),("A Gorilla Story","","https://silverbackfilms.tv/shows/a-gorilla-story")],
   src=["https://silverbackfilms.tv/about-silverback-films/"],genres="natural history wildlife")
co("Story Films","https://storyfilms.tv/","Documentaries and factual drama. Founded by David Nath and Peter Beard.",
   ideas=(NS,"Its contact page rules out unsolicited drama submissions and gives an email for all other enquiries. It says nothing either way about documentary ideas.","https://storyfilms.tv/contact/"),
   email=("info@storyfilms.tv","https://storyfilms.tv/contact/"),
   recent=[("Madeleine McCann: The Case that Broke Britain","","https://storyfilms.tv/projects/madeleine-mccann-the-case-that-broke-britain/"),("To Catch A Copper","","https://storyfilms.tv/projects/to-catch-a-copper/"),("Love You To Death","","https://storyfilms.tv/projects/love-you-to-death/")],
   src=["https://storyfilms.tv/about/"],genres="documentary factual drama true crime")
co("Summer Films","https://summerfilms.co.uk/","Documentaries and current affairs. Founded by executive producer Lucy Hillman.",
   dev=[("Rose Walton","Head of Development","https://summerfilms.co.uk/people"),("Lucy Hillman","Creative Director","https://summerfilms.co.uk/people")],
   recent=[("Excluded at Seven","","https://summerfilms.co.uk/people"),("One Night of Ecstasy","","https://summerfilms.co.uk/people"),("Holidays Unpacked","","https://summerfilms.co.uk/people")],
   genres="documentary current affairs")
co("Swan Films","https://www.swanfilms.tv/","Arts, history and social documentaries.",
   dev=[("Neil Crombie","Co-Founder and Creative Director","https://www.swanfilms.tv/about-us/people")],
   ideas=(NO,"Its contact page says: \"we do not accept unsolicited ideas for programmes\".","https://www.swanfilms.tv/contact-us"),
   recent=[("Grayson Perry Has Seen the Future","","https://www.swanfilms.tv/production-detail/grayson-perry-has-seen-the-future"),("The Mitford Sisters","","https://www.swanfilms.tv/production-detail/the-mitford-sisters"),("Miners' Strike 1984: The Battle for Britain","","https://www.swanfilms.tv/production-detail/miners-strike-1984-the-battle-for-britain")],
   genres="arts history documentary")
co("The Garden","https://www.thegarden.tv/","Factual series and documentaries, including long-running access series.",base="London and Manchester",
   dev=[("Michael Philo","Director of Development","https://www.thegarden.tv/people"),("Nic Brown","Creative Director","https://www.thegarden.tv/people")],
   ideas=(NO,"Its contact page says: \"We do not accept unsolicited programme ideas so please don't send us any.\"","https://www.thegarden.tv/contact"),
   recent=[("The Wargame","","https://www.thegarden.tv/productions/the-wargame"),("Critical: Between Life and Death","","https://www.thegarden.tv/productions/critical-between-life-and-death"),("Apocalypse","","https://www.thegarden.tv/productions/apocalypse")],
   genres="access observational documentary factual")
co("Tigerlily Productions","https://www.tigerlilyproductions.com/","Feature documentaries, television documentaries and fiction films.",base="London and Glasgow",
   ideas=(NO,"Its site says: \"We do not accept any unsolicited material\".","https://www.tigerlilyproductions.com/"),
   recent=[("Pauline Black: A 2 Tone Story","","https://www.tigerlilyproductions.com/film2"),("Undercover: Exposing the Far Right","","https://www.tigerlilyproductions.com/film2"),("Spacewoman","","https://www.tigerlilyproductions.com/film2")],
   genres="feature documentary film")
co("Title Role Productions","https://www.titlerole.co.uk/","True crime, popular factual and travel series.",
   dev=[("Lizzie Gill","Development Executive","https://www.titlerole.co.uk/about-us")],
   email=("info@titlerole.co.uk","https://www.titlerole.co.uk/"),
   recent=[("WhatsApp Obsession: The Murder of Stephanie Hansen","","https://www.titlerole.co.uk/portfolio-collections/my-portfolio/whatsapp-obsession"),("The Plot to Kill Holly Willoughby","","https://www.titlerole.co.uk/portfolio-collections/my-portfolio/the-plot-to-kill-holly-willoughby"),("Britain's Worst Weather Disasters","","https://www.titlerole.co.uk/portfolio-collections/my-portfolio/britains-deadliest-weather")],
   genres="true crime popular factual")
co("True North","https://www.truenorth.tv/","Factual series, documentaries, true crime and lifestyle. Describes itself as the biggest factual indie in the North of England.",base="North of England",
   dev=[("Emily Ryder","Head of Development","https://www.truenorth.tv/people/"),("Katy Thorogood","Chief Creative Officer","https://www.truenorth.tv/people/")],
   email=("info@truenorth.tv","https://www.truenorth.tv/"),
   recent=[("Top Guns: Inside the RAF, series 3","","https://www.truenorth.tv/work/top-guns-inside-the-raf/top-guns-inside-the-raf-series-3/"),("Forensics: Catching the Killer, series 6","","https://www.truenorth.tv/"),("A New Life In The Sun, series 11","","https://www.truenorth.tv/")],
   genres="factual true crime lifestyle documentary")
co("True Vision","https://www.truevisiontv.com/","Documentaries on human rights and social issues, often told through children's stories, for the BBC, Channel 4 and HBO.",
   dev=[("Frank MacDonald","Director of Development","https://www.truevisiontv.com/about"),("Mark Roberts","Creative Director","https://www.truevisiontv.com/about")],
   email=("hello@truevisiontv.com","https://www.truevisiontv.com/contact"),
   recent=[("Controlled: Can I Trust My Partner?","","https://www.truevisiontv.com/films/controlled"),("Born Poor","","https://www.truevisiontv.com/films/born-poor"),("The Covid Contracts: Follow the Money","","https://www.truevisiontv.com/films/covid-contracts-follow-the-money")],
   genres="human rights social issues documentary")
co("Two Rivers Media","https://www.tworiversmedia.co.uk/","Documentaries, history and factual series for Scottish, UK and international broadcasters.",base="Glasgow",
   dev=[("Ben Nisbet","Development Producer","https://www.tworiversmedia.co.uk/team")],
   ideas=(AG,"Says it cannot accept unsolicited scripts or ideas and only considers submissions through a literary, TV or film agent.","https://www.tworiversmedia.co.uk/contact"),
   recent=[("Boris Johnson: Into Ukraine's Kill Zone","","https://www.tworiversmedia.co.uk/our-work-1"),("Dolly: The World's Most Famous Sheep","","https://www.tworiversmedia.co.uk/our-work-1"),("Britain's Murder Map with Vicky McClure and Jonny Owen","","https://www.tworiversmedia.co.uk/our-work-1")],
   src=["https://www.tworiversmedia.co.uk/about"],genres="history documentary scotland")
co("Voltage TV","https://voltage.tv/","Factual series, documentaries and formats.",base="London",
   dev=[("Helen Docherty","Director of Development","https://voltage.tv/people/"),("Ariane Howie","Head of Development","https://voltage.tv/people/")],
   email=("info@voltage.tv","https://voltage.tv/"),
   recent=[("Empire with David Olusoga","BBC iPlayer","https://voltage.tv/"),("Amanda & Alan's Greek Job","BBC iPlayer","https://voltage.tv/"),("The Secret Life of Trees","Channel 5","https://voltage.tv/")],
   genres="factual history formats")
co("Waddell Media","https://www.waddellmedia.com/","Lifestyle formats, documentaries and specialist factual for UK, Irish and international broadcasters.",base="Northern Ireland",
   dev=[("David Cumming","Managing Editor (works on series development)","https://www.waddellmedia.com/about"),("Jannine Waddell","Managing Director","https://www.waddellmedia.com/about")],
   recent=[("Escape to Florida, series 2","Channel 4","https://www.channel4.com/press/news/sunshine-success-waddell-media-channel-4-orders-more-escape-florida","2026-11"),("We Built a Zoo","","https://www.waddellmedia.com/show/We-Built-a-Zoo"),("At Your Service","","https://www.waddellmedia.com/show/At-Your-Service")],
   genres="lifestyle specialist factual northern ireland")
co("Wall to Wall","https://www.walltowall.co.uk/","Factual series, history and drama. Part of Warner Bros. TV Production UK.",
   dev=[("Gavin Rota","Director of Development","https://www.walltowall.co.uk/people"),("Emily Smith","Creative Director, UK","https://www.walltowall.co.uk/people")],
   ideas=(AG,"Its contact page says it does not accept programme pitches through its inbox: \"Please reach out via agent for any submissions.\"","https://www.walltowall.co.uk/contact"),
   recent=[("Buried with Michael Sheen","","https://www.walltowall.co.uk/"),("L.S Lowry: The Unheard Tapes","","https://www.walltowall.co.uk/"),("Lucy Worsley's Victorian Murder Club","","https://www.walltowall.co.uk/")],
   genres="history genealogy factual drama")
co("Windfall Films","https://windfallfilms.com/","Science and engineering, history, natural history and documentary series.",
   dev=[("Leesa Rumley","Director of Development","https://windfallfilms.com/people"),("Dan Kendall","Creative Director","https://windfallfilms.com/people")],
   ideas=(NO,"Does not accept unsolicited scripts, programme formats or showreels, and says its policy is not to read unsolicited ideas sent through the website.","https://windfallfilms.com/contact"),
   recent=[("AI: Probably Nothing to Worry About","","https://windfallfilms.com/"),("WWII: Secrets From Above, series 4","","https://windfallfilms.com/"),("Lost Treasures of Ancient Greece","","https://windfallfilms.com/")],
   genres="science engineering history natural history")
C.sort(key=lambda d: d["name"].lower().replace("the ",""))
out={"region":"UK","checked":"2026-12-03","note":"Every line read on the company's own site on the checked date unless the source URL is a broadcaster press page.","companies":C}
Path(__file__).with_name("01-uk.json").write_text(json.dumps(out,indent=1,ensure_ascii=False))
print(len(C),"companies")
import collections; print(collections.Counter(d["ideas"]["status"] for d in C))
