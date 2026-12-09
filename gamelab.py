"""GAME LAB: procedurally generates games. 16 fields x 10 game types = 160 games, each with 10 levels and 3 lengths,
and every play uses fresh random content. Add a field = add one line to RAW; add a type = add one function."""
import random
from games import _pattern
r = random.randint

# key, emoji, name, colour, colour-psychology note, words, easy defs (ages ~8-13), advanced defs (ages ~14+, college, work)
RAW = [
 ("tech", "💻", "Technology", "#0e7490", "Cyan feels modern and logical.", "code,robot,laptop,network,python,browser,pixel,server",
  "CPU:the brain of a computer|Mouse:moves the pointer|Keyboard:used to type|Internet:connects computers worldwide",
  "Algorithm:step-by-step method to solve a problem|Firewall:blocks unwanted network traffic|Database:organised store of data|Bug:an error in a program"),
 ("science", "🔬", "Science", "#15803d", "Green suggests growth and curiosity.", "atom,cell,planet,energy,gravity,magnet,oxygen,fossil",
  "Gravity:pulls things down|Cell:smallest unit of life|Magnet:attracts iron|Evaporation:water turning into vapour",
  "Photosynthesis:plants making food from light|Catalyst:speeds up a reaction|Isotope:atom with a different number of neutrons|Hypothesis:testable explanation"),
 ("medical", "🩺", "Medicine & Health", "#0f766e", "Teal is calming and associated with healing.", "heart,lungs,vaccine,doctor,bone,nurse,vitamin,clinic",
  "Heart:pumps blood|Lungs:help us breathe|Vaccine:protects from disease|Bone:gives the body support",
  "Diagnosis:identifying a disease|Antibiotic:kills bacteria|Pathology:study of disease|Anaesthesia:prevents pain during surgery"),
 ("design", "🎨", "Art & Design", "#be185d", "Magenta feels playful and encourages ideas.", "colour,sketch,canvas,poster,pattern,clay,logo,brush",
  "Sketch:a quick drawing|Canvas:surface for painting|Logo:symbol of a brand|Palette:set of colours",
  "Typography:art of arranging type|Contrast:difference that makes things stand out|Wireframe:basic layout of a page|Perspective:showing depth on a flat surface"),
 ("sports", "🏅", "Sports", "#b91c1c", "Red signals energy and action.", "football,cricket,hockey,sprint,coach,medal,stamina,relay",
  "Coach:trains the players|Relay:team running race|Medal:prize for winners|Referee:enforces the rules",
  "Stamina:ability to keep going|Agility:quickness in changing direction|Tactics:planned moves in a game|Warm-up:prepares the body to avoid injury"),
 ("business", "💼", "Business", "#1e3a8a", "Navy signals professionalism and trust.", "profit,market,budget,brand,invoice,stock,client,startup",
  "Customer:buys things|Profit:money left after costs|Shop:place that sells goods|Price:cost of an item",
  "Revenue:total income from sales|Brand:identity customers recognise|Inventory:goods held for sale|Marketing:promoting products to buyers"),
 ("language", "📖", "Language & Media", "#0369a1", "Sky blue signals clarity and communication.", "story,poem,verb,reader,editor,headline,novel,grammar",
  "Noun:name of a thing|Verb:an action word|Story:tale with characters|Poem:writing in verses",
  "Metaphor:comparison without 'like' or 'as'|Editorial:opinion piece in a paper|Synonym:word with similar meaning|Narrator:voice telling the story"),
 ("leadership", "🧭", "Leadership", "#9a3412", "Warm brown-orange suggests confidence and warmth.", "team,goal,plan,vision,mentor,trust,teamwork,captain",
  "Team:group working together|Captain:leads a team|Goal:what you want to achieve|Sharing:letting others use things",
  "Delegation:handing tasks to others|Vision:clear picture of future goals|Empathy:understanding others' feelings|Accountability:owning your results"),
 ("law", "⚖️", "Law & Justice", "#3f3f46", "Slate grey suggests seriousness and fairness.", "judge,court,rights,lawyer,justice,verdict,rule,witness",
  "Judge:decides cases in court|Rule:says what is allowed|Rights:things every person is entitled to|Witness:person who saw an event",
  "Verdict:court's final decision|Plaintiff:person who files a case|Constitution:supreme law of a country|Contract:legally binding agreement"),
 ("finance", "💰", "Money & Finance", "#a16207", "Gold is linked with value and wealth.", "bank,saving,loan,interest,tax,budget,coin,account",
  "Bank:keeps money safe|Saving:keeping money for later|Coin:small metal money|Budget:plan for spending",
  "Interest:cost of borrowing or reward for saving|Inflation:general rise in prices|Dividend:share of company profit|Audit:official check of accounts"),
 ("defence", "🛡️", "Defence", "#3f6212", "Olive green suggests discipline and duty.", "army,navy,pilot,soldier,radar,border,parade,discipline",
  "Soldier:serves in the army|Pilot:flies aircraft|Border:line between countries|Parade:marching display",
  "Strategy:long-term military plan|Reconnaissance:gathering information about an area|Logistics:moving supplies and people|Cadet:trainee officer"),
 ("agri", "🌾", "Farming & Environment", "#4d7c0f", "Earthy green is linked with nature and calm.", "seed,farm,soil,harvest,river,forest,rain,tractor",
  "Seed:grows into a plant|Soil:where plants grow|Harvest:gathering crops|Tractor:farm machine",
  "Irrigation:supplying water to crops|Biodiversity:variety of life in an area|Fertiliser:adds nutrients to soil|Sustainability:meeting needs without harming the future"),
 ("psych", "🧠", "Psychology", "#7c3aed", "Purple is linked with imagination and the mind.", "mind,memory,emotion,habit,focus,sleep,dream,mood",
  "Emotion:a feeling like joy or fear|Memory:remembering things|Habit:something you do often|Focus:paying close attention",
  "Cognition:mental process of thinking|Motivation:reason for acting|Bias:unfair leaning in thinking|Therapy:treatment for mental health"),
 ("space", "🚀", "Space & Aviation", "#312e81", "Deep indigo evokes vastness and wonder.", "rocket,planet,pilot,orbit,galaxy,moon,runway,satellite",
  "Rocket:travels to space|Moon:orbits the Earth|Planet:large world circling a star|Runway:strip where planes land",
  "Orbit:path around a body in space|Thrust:force that pushes forward|Altitude:height above sea level|Satellite:object circling a planet"),
 ("cook", "🍳", "Food & Hospitality", "#c2410c", "Orange is linked with warmth and appetite.", "recipe,chef,oven,spice,menu,hotel,bakery,guest",
  "Chef:cooks professionally|Recipe:instructions to cook|Oven:bakes food|Menu:list of dishes",
  "Hygiene:keeping food safe and clean|Cuisine:style of cooking|Hospitality:welcoming and serving guests|Garnish:decoration on food"),
 ("gov", "🏛️", "Government & Civics", "#1d4ed8", "Blue signals trust and stability.", "vote,mayor,parliament,law,census,police,citizen,tax",
  "Citizen:member of a country|Vote:choose a leader|Mayor:head of a city|Police:keeps people safe",
  "Legislature:body that makes laws|Democracy:government by the people|Census:official population count|Bureaucracy:system of government offices"),
 ("history", "🏺", "History & Culture", "#92400e", "Brown evokes age and tradition.", "king,empire,battle,ancient,museum,treaty,fort,scroll",
  "King:ruler of a kingdom|Museum:place showing old objects|Fort:strong building for defence|Ancient:very old",
  "Dynasty:family that rules for generations|Treaty:formal agreement between countries|Archaeology:study of the past through remains|Colony:territory ruled by another country"),
 ("geography", "🗺️", "Geography & Travel", "#0284c7", "Ocean blue suggests exploration.", "desert,island,map,climate,mountain,ocean,continent,compass",
  "Map:drawing of an area|Island:land surrounded by water|Desert:very dry land|Mountain:very high land",
  "Latitude:distance north or south of the equator|Plateau:high flat land|Monsoon:seasonal wind bringing rain|Delta:land formed where a river meets the sea"),
 ("music", "🎵", "Music & Performing Arts", "#a21caf", "Fuchsia feels expressive and artistic.", "melody,rhythm,guitar,singer,piano,drum,concert,lyrics",
  "Singer:performs songs|Drum:instrument you hit|Piano:instrument with keys|Concert:live music show",
  "Tempo:speed of music|Harmony:notes sounding together|Octave:interval of eight notes|Composer:person who writes music"),
 ("construction", "🏗️", "Building & Construction", "#78716c", "Stone grey suggests strength and stability.", "bridge,cement,crane,brick,tower,blueprint,safety,mortar",
  "Brick:building block|Crane:lifts heavy things|Bridge:crosses a river or road|Cement:binds bricks together",
  "Foundation:base that supports a building|Blueprint:technical drawing of a plan|Load:weight a structure must carry|Surveying:measuring land"),
 ("transport", "🚆", "Transport & Automobiles", "#b45309", "Amber signals caution and movement.", "train,truck,engine,ship,traffic,fuel,cargo,highway",
  "Train:runs on rails|Ship:travels on water|Fuel:powers engines|Traffic:vehicles on roads",
  "Logistics:planning movement of goods|Cargo:goods carried by vehicles|Torque:turning force of an engine|Emission:gas released by vehicles"),
 ("education", "🎓", "Teaching & Education", "#2563eb", "Bright blue supports learning and focus.", "teacher,lesson,school,student,exam,library,homework,classroom",
  "Teacher:helps you learn|Lesson:a unit of teaching|Library:place with books|Exam:test of knowledge",
  "Curriculum:planned course of study|Pedagogy:method of teaching|Assessment:measuring learning|Literacy:ability to read and write"),
 ("fashion", "👗", "Fashion & Textiles", "#e11d48", "Rose red feels stylish and bold.", "fabric,stitch,dress,model,trend,tailor,cotton,fashion",
  "Tailor:sews clothes|Cotton:soft plant fabric|Dress:a piece of clothing|Stitch:one loop of thread",
  "Silhouette:overall shape of a garment|Textile:woven or knitted material|Couture:custom high fashion|Merchandising:planning how products are sold"),
 ("electronics", "🔌", "Electronics", "#0891b2", "Bright cyan feels technical and precise.", "circuit,battery,sensor,wire,chip,switch,screen,signal",
  "Battery:stores electric energy|Wire:carries electricity|Switch:turns a circuit on or off|Bulb:gives light",
  "Resistor:limits electric current|Transistor:tiny switch or amplifier|Voltage:electrical push in a circuit|Sensor:detects changes like heat or light"),
]
DOM = {k: dict(emoji=e, name=n, color=c, note=no, words=w.split(","), easy=ea, adv=ad) for k, e, n, c, no, w, ea, ad in RAW}
DOMS = list(DOM)
MECH = {"defmatch": "What Does It Mean?", "reverse": "Name That Term", "truefalse": "True or False?", "scramble": "Word Scramble",
        "memory": "Memory Flash", "number": "Number Quest", "sequence": "Pattern Path", "odd": "Odd One Out",
        "scenario": "Smart Choices", "ideas": "Idea Storm",
        "fillblank": "Missing Letter", "spellcheck": "Spell Check", "vowels": "Vowel Count", "backward": "Backwards Words",
        "compare": "Bigger or Smaller", "missingnum": "Missing Number", "estimate": "Quick Percent", "category": "Which Field?"}
MECHS = list(MECH)
MSKILL = {"number": "math", "sequence": "logic", "odd": "logic", "scenario": "decision", "ideas": "creativity", "memory": "memory",
          "fillblank": "language", "spellcheck": "language", "vowels": "language", "backward": "language",
          "compare": "math", "missingnum": "math", "estimate": "math"}
UNIQ = {k: [w for w in v["words"] if sum(w in x["words"] for x in DOM.values()) == 1] or v["words"] for k, v in DOM.items()}

def label(dom, mech): return f"{DOM[dom]['emoji']} {MECH[mech]} – {DOM[dom]['name']}"
def skill_of(dom, mech): return MSKILL.get(mech, dom)   # knowledge games train the field's own skill

def _defs(d, L):   # young: easy terms, older: advanced terms, middle levels: both (a bigger pool)
    s = d["easy"] if L <= 4 else d["adv"] if L >= 8 else d["easy"] + "|" + d["adv"]
    return [tuple(x.split(":", 1)) for x in s.split("|")]

SC = {0: [("You get stuck in a {n} activity. Best move?", "Try again or ask for help", ["Give up", "Hide", "Break things"]),
          ("A friend wins a {n} game. You should...", "Congratulate them", ["Complain", "Cheat next time", "Leave"])],
      1: [("In a {n} group project a teammate is struggling. You...", "Offer help and share tasks", ["Ignore them", "Do nothing", "Take all credit"]),
          ("You make a mistake in {n} work. Best response?", "Admit it and fix it", ["Hide it", "Blame others", "Quit"])],
      2: [("A {n} project is behind schedule. First step?", "Find the cause and re-plan", ["Ignore it", "Blame someone", "Add random deadlines"]),
          ("An unhappy client in {n} calls you. You...", "Listen, then solve the problem", ["Argue", "Avoid them", "Offer nothing"])]}

def _number(L, w):
    if L <= 3: a, b = r(2, 5 + 3 * L), r(2, 5 + 3 * L); return f"A {w} club has {a} members. {b} more join. How many now?", a + b
    if L <= 6: p, q = r(2, 10 + L), r(2, 9); return f"One {w} costs ₹{p}. What do {q} cost?", p * q
    if L <= 8: p, q = r(5, 40), r(2, 9); pay = p * q + r(1, 50); return f"You buy {q} {w} at ₹{p} each and pay ₹{pay}. Change?", pay - p * q
    n, pc = r(2, 20) * 20, random.choice([10, 20, 25, 50]); return f"A {w} bill is ₹{n} with {pc}% discount. You pay?", n - n * pc // 100

def make(dom, mech, L, n=5):
    """Returns (questions, show_text). Each question = (prompt, answer, options)."""
    d = DOM[dom]; defs = _defs(d, L)
    other = [x for k, v in DOM.items() if k != dom for x in _defs(v, L)]
    ow = [w for k, v in DOM.items() if k != dom for w in v["words"] if w not in d["words"]]
    k = 2 if L <= 5 else 3
    def mix(correct, pool): o = [correct] + random.sample(pool, k); random.shuffle(o); return o
    if mech == "memory":
        ws = random.sample(d["words"], min(8, 3 + L // 3))
        return [(f"{d['emoji']} Which word was in the list?", w, mix(w, ow)) for w in random.choices(ws, k=3)], ", ".join(ws)
    out = []
    out = []
    for _ in range(n * 2):
        t, m = random.choice(defs)
        if mech == "defmatch": q = (f"{d['emoji']} What does {t} mean?", m, mix(m, [x[1] for x in defs + other if x[1] != m]))
        elif mech == "reverse": q = (f"{d['emoji']} Which term means: {m}?", t, mix(t, [x[0] for x in defs + other if x[0] != t]))
        elif mech == "truefalse":
            ok = r(0, 1); shown = m if ok else random.choice([x[1] for x in other])
            q = (f"{d['emoji']} True or false? {t}: {shown}", "True" if ok else "False", ["True", "False"])
        elif mech == "scramble":
            w = random.choice(d["words"]); s = w
            while s == w: s = "".join(random.sample(w, len(w)))
            q = (f"Unscramble ({d['name']}): {s.upper()}", w, None)
        elif mech == "number": p, a = _number(L, random.choice(d["words"])); q = (p, str(a), None)
        elif mech == "sequence": p, a = _pattern(L); q = (f"{d['emoji']} {p}", str(a), None)
        elif mech == "odd":
            o = random.choice(ow); opts = random.sample(d["words"], 3) + [o]; random.shuffle(opts)
            q = (f"Which does NOT belong with {d['name']}?", o, opts)
        elif mech == "scenario":
            p, a, wrong = random.choice(SC[0 if L <= 4 else 1 if L <= 7 else 2]); o = [a] + wrong; random.shuffle(o)
            q = (p.format(n=d["name"]), a, o)
        elif mech == "fillblank":
            w = random.choice(d["words"]); i = r(1, len(w) - 2); c = w[i]
            o = list({c, *random.sample("abcdefghijklmnopqrstuvwxyz", 5)} - {c})[:3] + [c]; random.shuffle(o)
            q = (f"Missing letter ({d['name']}): {w[:i]}_{w[i + 1:]}", c, o)
        elif mech == "spellcheck":
            w = random.choice(d["words"]); i = r(0, len(w) - 2)
            t1 = w[:i] + w[i + 1] + w[i] + w[i + 2:]; t2 = w[:i] + w[i + 1:]
            o = list({w, t1, t2}); random.shuffle(o); q = ("Which is spelled correctly?", w, o)
        elif mech == "vowels": w = random.choice(d["words"]); q = (f"How many vowels (a,e,i,o,u) in '{w}'?", str(sum(ch in "aeiou" for ch in w)), None)
        elif mech == "backward": w = random.choice(d["words"]); q = (f"Type '{w}' backwards", w[::-1], None)
        elif mech == "compare":
            a, b = r(10 * L, 100 * L), r(10 * L, 100 * L + 5); b += a == b
            q = (f"{d['emoji']} Which number is {'larger' if r(0, 1) else 'smaller'}?", None, [str(a), str(b)])
            q = (q[0], str(max(a, b) if "larger" in q[0] else min(a, b)), q[2])
        elif mech == "missingnum":
            if L <= 6: a, b = r(2, 10 + 3 * L), r(2, 10 + 3 * L); q = (f"{a} + __ = {a + b}", str(b), None)
            else: a, b = r(2, 12), r(2, 12); q = (f"{a} × __ = {a * b}", str(b), None)
        elif mech == "estimate":
            n, pc = r(1, 10) * 20, random.choice([10, 20, 25, 50]); a = n * pc // 100
            o = list({a, a * 2, a + 5, max(1, a - 3)}); random.shuffle(o); q = (f"What is {pc}% of {n}?", str(a), [str(x) for x in o])
        elif mech == "category":
            w = random.choice(UNIQ[dom]); names = [v["name"] for k, v in DOM.items() if k != dom]
            o = [d["name"]] + random.sample(names, 3); random.shuffle(o); q = (f"Which field does '{w}' belong to?", d["name"], o)
        else: q = (f"Name as many ideas as you can about '{random.choice(d['words'])}' ({d['name']})", "", "CREATIVE")
        out.append(q)
    uniq, seen = [], set()                       # a hash set keeps questions in one game from repeating
    for q in out:
        if q[0] not in seen: seen.add(q[0]); uniq.append(q)
    while len(uniq) < n and out: uniq.append(random.choice(out))
    return uniq[:2 if mech == "ideas" else n], None
