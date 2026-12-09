"""GAME ENGINE: 12 games, 10 difficulty levels (1 per class), question banks, colour psychology per game."""
import random
r = random.randint

LABELS = {"math": "🔢 Number Ninja", "pattern": "🧩 Pattern Detective", "memory": "🧠 Memory Flash", "word": "🔤 Word Scramble",
          "odd": "👀 Odd One Out", "creative": "💡 Idea Storm", "science": "🔬 Science Lab", "english": "📖 Word Wizard",
          "sports": "🏅 Sports Arena", "tech": "💻 Tech Quest", "business": "💼 Business Boss", "strategy": "♟ Strategy Master"}
GAMES = list(LABELS)
# which skill each game measures (feeds the career matching)
SKILL = {"math": "math", "pattern": "logic", "memory": "memory", "word": "language", "odd": "logic", "creative": "creativity",
         "science": "science", "english": "language", "sports": "sports", "tech": "tech", "business": "business", "strategy": "logic"}
SK2G = {"math": "math", "logic": "strategy", "memory": "memory", "language": "english", "creativity": "creative",
        "science": "science", "sports": "sports", "tech": "tech", "business": "business"}
# colour + psychological reasoning (general colour-psychology associations; real effects are modest)
COLORS = {"math": ("#1d4ed8", "Blue is linked with calm focus and trust – helpful for number work."),
          "pattern": ("#7c3aed", "Purple is linked with imagination and abstract thinking."),
          "memory": ("#0f766e", "Teal is calming; a relaxed state supports recall."),
          "word": ("#c2410c", "Orange is linked with communication and energy."),
          "odd": ("#a16207", "Warm amber draws attention – good for observation tasks."),
          "creative": ("#be185d", "Magenta/pink feels playful and encourages free ideas."),
          "science": ("#15803d", "Green suggests growth and curiosity."),
          "english": ("#0369a1", "Sky blue signals clarity, good for language tasks."),
          "sports": ("#b91c1c", "Red signals energy and action."),
          "tech": ("#0e7490", "Cyan feels modern and logical."),
          "business": ("#1e3a8a", "Navy signals professionalism and trust."),
          "strategy": ("#4338ca", "Indigo supports deep thinking and planning.")}

def level(category, cnum):
    """Difficulty level 1-10. Class 3 -> 1 ... Class 12 -> 10 (each class separate)."""
    return max(1, min(10, cnum - 2)) if category == "School Student" else (8 if category == "College Student" else 9)

def adapt(base, stat):
    if not stat: return base
    return max(1, min(10, base + (1 if stat[0] >= .8 else -1 if stat[0] < .4 else 0)))

def _math(L):
    if L <= 2: a, b = r(1, 4 + 3 * L), r(1, 4 + 3 * L); return f"{a} + {b} = ?", a + b
    if L <= 4:
        a, b = r(10, 99), r(10, 99); return (f"{a} + {b} = ?", a + b) if r(0, 1) else (f"{a + b} − {b} = ?", a)
    if L <= 6: a, b = r(2, L + 6), r(2, 12); return f"{a} × {b} = ?", a * b
    if L <= 8: a, b, c = r(2, 15), r(2, 15), r(1, 60); return f"{a} × {b} + {c} = ?", a * b + c
    if L == 9: a, b, c, e = r(5, 20), r(5, 20), r(2, 15), r(2, 15); return f"{a} × {b} − {c} × {e} = ?", a * b - c * e
    p, n = r(1, 9) * 5, r(1, 20) * 20; return f"{p}% of {n} = ?", p * n // 100

def _pattern(L):
    d, s, step = (L + 1) // 2, r(1, 10), r(2, 3 + L)
    if d <= 2: q = [s + step * i for i in range(6)]
    elif d == 3: m = r(2, 3); q = [s * m ** i for i in range(6)]
    elif d == 4:
        b = r(1, 6); q = [s]
        for i in range(5): q.append(q[-1] + (step if i % 2 == 0 else b))
    else:
        q = [s, s + step]
        for _ in range(4): q.append(q[-1] + q[-2])
    return ", ".join(map(str, q[:5])) + ", __ ?", q[5]

def _memory(L):
    return "Type the sequence you saw (no spaces)", "".join(str(r(0, 9)) for _ in range(2 + L // 2))

WORDS = [["cat", "dog", "sun", "book"], ["apple", "chair", "green", "plant"], ["planet", "school", "friend", "bridge"],
         ["science", "journey", "balance", "network"], ["algorithm", "discipline", "knowledge", "strategic"]]
def _word(L):
    w = random.choice(WORDS[(L - 1) // 2]); s = w
    while s == w: s = "".join(random.sample(w, len(w)))
    return f"Unscramble: {s.upper()}", w

EM = [["🐶", "🐱", "🐰", "🐼", "🦁"], ["🍎", "🍌", "🍇", "🍓", "🍊"], ["🚗", "🚌", "🚲", "✈️", "🚂"], ["⚽", "🏏", "🏀", "🎾", "🏐"]]
def _odd(L):
    if L <= 5:
        a, b = random.sample(EM, 2); o = random.choice(b); opts = random.sample(a, 3) + [o]
    else:
        k = r(2, 7); opts = [str(k * r(1, 12)) for _ in range(3)]; o = str(k * r(1, 12) + 1); opts += [o]
    random.shuffle(opts)
    return "Which one does NOT belong with the others?", o, opts

CREATIVE = ["a paper cup", "a brick", "a newspaper", "a shoe", "a bottle", "a spoon"]

BANK = {
 "science": [[("Which planet do we live on?", ["Mars", "Earth", "Venus"], "Earth"), ("What do plants need to make food?", ["Sunlight", "Plastic", "Sand"], "Sunlight"), ("Water freezes into...", ["Steam", "Ice", "Smoke"], "Ice")],
             [("The force pulling things to Earth is...", ["Magnetism", "Gravity", "Friction"], "Gravity"), ("Which gas do we breathe in to live?", ["Oxygen", "Helium", "Nitrogen"], "Oxygen"), ("The basic unit of life is the...", ["Atom", "Cell", "Organ"], "Cell")],
             [("Chemical symbol of sodium?", ["So", "Na", "S"], "Na"), ("Unit of electric current?", ["Volt", "Ampere", "Ohm"], "Ampere"), ("Powerhouse of the cell?", ["Nucleus", "Mitochondria", "Ribosome"], "Mitochondria")]],
 "english": [[("I ___ a boy.", ["am", "are", "is"], "am"), ("Opposite of 'big'?", ["Small", "Tall", "Wide"], "Small"), ("Which is a noun?", ["Run", "Table", "Quickly"], "Table")],
             [("Past tense of 'go'?", ["Goed", "Went", "Gone"], "Went"), ("A word meaning 'happy'?", ["Joyful", "Gloomy", "Angry"], "Joyful"), ("Which is an adjective?", ["Beautiful", "Sing", "Under"], "Beautiful")],
             [("Synonym of 'abundant'?", ["Scarce", "Plentiful", "Tiny"], "Plentiful"), ("'Break the ice' means...", ["Start a conversation", "Damage something", "Feel cold"], "Start a conversation"), ("Neither of them ___ ready.", ["are", "is", "were"], "is")]],
 "sports": [[("Players in a cricket team?", ["9", "11", "15"], "11"), ("Which sport uses a racket?", ["Badminton", "Football", "Kabaddi"], "Badminton"), ("Running races belong to...", ["Athletics", "Chess", "Painting"], "Athletics")],
            [("Olympics are held every...", ["2 years", "4 years", "6 years"], "4 years"), ("Kabaddi originated in...", ["India", "Brazil", "Japan"], "India"), ("Players on field per football team?", ["9", "11", "13"], "11")],
            [("Purpose of a warm-up?", ["Prevent injury", "Gain weight", "Rest"], "Prevent injury"), ("A marathon is about...", ["42 km", "10 km", "100 km"], "42 km"), ("Best way to build stamina?", ["Regular cardio", "Skipping meals", "Only stretching"], "Regular cardio")]],
 "tech": [[("Which device do we type on?", ["Keyboard", "Speaker", "Printer"], "Keyboard"), ("We move the pointer with a...", ["Mouse", "Monitor", "Cable"], "Mouse"), ("The 'brain' of a computer is the...", ["CPU", "Screen", "Mouse"], "CPU")],
          [("Computers use which number system inside?", ["Binary", "Roman", "Decimal only"], "Binary"), ("WWW stands for...", ["World Wide Web", "Wide World Window", "Web World Wire"], "World Wide Web"), ("Which is a programming language?", ["Python", "Photoshop", "Chrome"], "Python")],
          [("Binary 101 equals...", ["3", "5", "7"], "5"), ("Which structure is first-in-first-out?", ["Queue", "Stack", "Tree"], "Queue"), ("HTTP is used for...", ["Web communication", "Printing", "Charging"], "Web communication")]],
 "business": [[("Money kept for later is...", ["Savings", "Homework", "Rain"], "Savings"), ("A shop sells things to...", ["Customers", "Planets", "Trees"], "Customers"), ("Which is a need?", ["Food", "Toy car", "Candy"], "Food")],
              [("Selling price minus cost price =", ["Profit", "Tax", "Loan"], "Profit"), ("A bank pays you ___ on savings.", ["Interest", "Rent", "Fine"], "Interest"), ("Advertising is used to...", ["Promote products", "Cook food", "Repair roads"], "Promote products")],
              [("GDP measures...", ["Economic output", "Rainfall", "Population age"], "Economic output"), ("A balance sheet shows...", ["Assets and liabilities", "Staff holidays", "Sales calls"], "Assets and liabilities"), ("SWOT's 'O' stands for...", ["Opportunities", "Orders", "Offices"], "Opportunities")]],
 "strategy": [[("red, blue, red, blue, ... next?", ["Red", "Green", "Yellow"], "Red"), ("2 apples + 3 more = ?", ["4", "5", "6"], "5"), ("Before crossing a road you should...", ["Look both ways", "Run", "Close eyes"], "Look both ways")],
              [("3 tasks due today. Smartest first step?", ["Do the most urgent", "Sleep", "Pick randomly"], "Do the most urgent"), ("Train leaves 9:00, takes 2h30. Arrival?", ["11:30", "12:00", "11:00"], "11:30"), ("All cats are animals; Tom is a cat. Tom is...", ["An animal", "A plant", "A car"], "An animal")],
              [("A project is late. Best response?", ["Re-plan and prioritise", "Ignore it", "Blame others"], "Re-plan and prioritise"), ("Chess: controlling the centre helps because...", ["More piece mobility", "It's a rule", "Pieces get faster"], "More piece mobility"), ("30% discount on ₹200 gives...", ["₹140", "₹170", "₹60"], "₹140")]],
}

def make(game, L, n=5):
    """Returns list of (prompt, answer, options). options: None=typed, list=multiple choice, 'CREATIVE'=free ideas."""
    if game in BANK:
        band = 0 if L <= 4 else 1 if L <= 7 else 2
        pool = BANK[game][band] + BANK[game][1 if band == 2 else band + 1]
        return [(q, a, random.sample(o, len(o))) for q, o, a in random.sample(pool, min(n, len(pool)))]
    if game == "creative":
        return [(f"Name as many uses as you can for {x}", "", "CREATIVE") for x in random.sample(CREATIVE, 2)]
    if game == "odd": return [_odd(L) for _ in range(n)]
    f = {"math": _math, "pattern": _pattern, "memory": _memory, "word": _word}[game]
    out = []
    for _ in range(3 if game == "memory" else n):
        p, a = f(L); out.append((p, str(a), None))
    return out
