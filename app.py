"""MAIN APP: the screens users see. Run with:  streamlit run app.py"""
import os, json, time, datetime, urllib.parse
import streamlit as st
import secrets
import pandas as pd
import db, themes, games, gamelab, ai, dsa
from careers_data import CAREERS, EXAMS, TAGS, CBN

st.set_page_config(page_title="Aspira", page_icon="🌟", layout="wide")
try: db.URL = st.secrets.get("DATABASE_URL", "") or db.URL    # free cloud Postgres (optional)
except Exception: pass
db.init()
S = st.session_state
CATS = ["School Student", "College Student", "Working Professional"]
LEVELS = {CATS[0]: [f"Class {i}" for i in range(3, 13)],
          CATS[1]: ["Diploma", "Undergraduate", "Postgraduate", "Doctoral", "Professional course"],
          CATS[2]: ["Fresh graduate", "Employed", "Career switcher", "Entrepreneur", "Sports professional"]}

def admin_email():
    try: return st.secrets.get("ADMIN_EMAIL", "")
    except Exception: return os.environ.get("ADMIN_EMAIL", "")

def class_num(u):
    return int(u["level"].split()[1]) if u["category"] == CATS[0] else None

# ---------------- Login / Register ----------------
def google_on():
    try: return "auth" in st.secrets
    except Exception: return False

@st.cache_resource
def build_index():
    """Trie search index over careers, exams, fields, words and terms (built once, shared by all users)."""
    ix = dsa.SearchIndex()
    for c in CAREERS: ix.add(c["name"], ("Career", c["name"], c["desc"]))
    for e in EXAMS: ix.add(e["name"], ("Exam", e["name"], e["purpose"]))
    for d in gamelab.DOM.values():
        ix.add(d["name"], ("Field", d["name"], "games & study notes available"))
        for w in d["words"]: ix.add(w, ("Word", w, d["name"]))
        for t, m in gamelab._defs(d, 6): ix.add(t, ("Term", t, f"{m} ({d['name']})"))
    return ix

def max_users():
    """Early-access limit (default 100). Change it with the MAX_USERS secret."""
    try: return int(st.secrets.get("MAX_USERS", 100))
    except Exception: return int(os.environ.get("MAX_USERS", 100))

def waitlist_box(email=""):
    st.warning("All early-access spots are taken. Join the waiting list and we will email you when more open.")
    e = st.text_input("Your email", value=email, key="wl_e", placeholder="you@example.com")
    if st.button("Join the waiting list", key="wl_b") and e:
        db.add_request("waitlist", "Waitlist", e, "", "Early-access waiting list"); st.success("You're on the list. Thank you!")

def reg_fields(key, google=None):
    if db.count_users() >= max_users(): waitlist_box((google or {}).get("email", "")); return
    name = st.text_input("Your name", value=(google or {}).get("name", ""), placeholder="e.g. Priya Sharma", key=key + "n")
    if google: email = google["email"]; st.write(f"Signed in with Google as **{email}**")
    else: email = st.text_input("Email address", placeholder="you@example.com", key=key + "e")
    pw = None if google else st.text_input("Create a password", type="password", placeholder="At least 6 characters", key=key + "p")
    c1, c2 = st.columns(2)
    age = c1.number_input("Age", 5, 90, 15, key=key + "a")
    gender = c2.selectbox("Gender", ["Female", "Male", "Other", "Prefer not to say"], key=key + "g")
    names = {CATS[0]: "🎒 School student", CATS[1]: "🎓 College student", CATS[2]: "💼 Working professional"}
    cat = st.radio("I am a...", CATS, format_func=names.get, key=key + "c")
    level = st.selectbox({CATS[0]: "Class", CATS[1]: "Level of study", CATS[2]: "Current situation"}[cat], LEVELS[cat], key=key + "l")
    detail = ""
    if level in ("Class 11", "Class 12"): detail = st.selectbox("Stream", ["Medical", "Non-Medical", "Commerce", "Humanities"], key=key + "s")
    elif cat != CATS[0]: detail = st.text_input("Course or profession", placeholder="e.g. B.Tech Computer Science, Teacher", key=key + "d")
    if age < 13: st.info("Under 13? Please sign up together with a parent or guardian.")
    if st.button("Create my account", key=key + "b", width="stretch"):
        if not name or not email or (pw is not None and len(pw) < 6): st.error("Please fill in your name, email and a password of 6+ characters."); return
        uid = db.register(name, email, pw or secrets.token_hex(16), age, gender, cat, level, detail)
        if uid: S.uid = uid; st.rerun()
        else: st.error("This email is already registered. Please use the Log in tab.")

def google_click():
    if google_on(): st.login("google")
    else: S.g_msg = True

def auth():
    st.markdown(themes.css(CATS[1]), unsafe_allow_html=True)
    g = None
    if google_on():
        try:
            if st.user.is_logged_in: g = {"email": st.user.email, "name": getattr(st.user, "name", "") or ""}
        except Exception: pass
    if g:
        u = db.get_by_email(g["email"])
        if u: S.uid = u["uid"]; st.rerun()
    left, right = st.columns([1.15, 1], gap="large")
    with left:
        st.markdown(themes.hero("Find a career that fits you.",
            "Play short games, discover your strengths and get a step-by-step plan. Made for students from Class 3 to 12, college students and working professionals.",
            ["Free to use", "No ads", f"{min(db.count_users(), max_users())} of {max_users()} early-access spots taken"],
            "<ul><li>🎮 Hundreds of quick games that show your real skills</li><li>🧭 Career matches that explain why they suit you</li>"
            "<li>🗺️ A roadmap that updates as you grow</li></ul>"), unsafe_allow_html=True)
    with right, st.container(border=True):
        st.markdown("## Aspira")
        st.caption("Understand yourself. Explore careers. Build your path.")
        if g: st.subheader("Almost done: tell us about you"); reg_fields("g", g); return
        st.button("Continue with Google", key="google_btn", on_click=google_click, width="stretch")
        if S.pop("g_msg", False): st.info("Google sign-in isn't switched on for this site yet. Please use your email below.")
        st.markdown("<div class='or'>or use your email</div>", unsafe_allow_html=True)
        t2, t1 = st.tabs(["Create account", "Log in"])
        with t1:
            e, p = st.text_input("Email address", placeholder="you@example.com", key="le"), st.text_input("Password", type="password", key="lp")
            if st.button("Log in", width="stretch"):
                u = db.login(e, p)
                if u: S.uid = u["uid"]; st.rerun()
                else: st.error("That email and password don't match.")
        with t2: reg_fields("r")

# ---------------- Onboarding ----------------
def onboarding(u):
    ob = S.setdefault("ob", {"step": 0}); s, n = ob["step"], 5
    SUBJ = ["Mathematics", "Science", "English", "Hindi", "Punjabi", "Sanskrit", "Social Science", "Computer Science", "Commerce", "Arts"]
    SPORTS = ["Cricket", "Football", "Athletics", "Badminton", "Kabaddi", "Hockey", "Chess", "Swimming", "Other"]
    st.markdown(themes.hero(f"Welcome, {u['name']}", "A few quick questions so Aspira can fit you. There are no right or wrong answers.",
                [f"Your ID: {u['uid']}", "About 2 minutes"]), unsafe_allow_html=True)
    st.markdown(themes.bar(100 * (s + 1) / n), unsafe_allow_html=True); st.caption(f"Step {s + 1} of {n}")
    prefs = ["Creative activities", "Logical challenges", "Both"]
    with st.container(border=True):
        if s == 0:
            st.subheader("What do you enjoy?"); st.caption("Tap as many as you like.")
            ob["tags"] = st.pills("Interests", list(TAGS), selection_mode="multi", default=ob.get("tags", []), label_visibility="collapsed") or []
        elif s == 1:
            st.subheader("Your subjects")
            ob["subs"] = st.pills("Favourite subjects", SUBJ, selection_mode="multi", default=ob.get("subs", [])) or []
            ob["hard"] = st.pills("Subjects you find difficult", SUBJ, selection_mode="multi", default=ob.get("hard", [])) or []
        elif s == 2:
            st.subheader("Your style")
            ob["pref"] = st.radio("You prefer...", prefs, index=prefs.index(ob.get("pref", "Both")), horizontal=True)
            ob["free"] = st.text_input("What do you do in your free time?", value=ob.get("free", ""), placeholder="e.g. drawing, cricket, coding, reading")
        elif s == 3:
            st.subheader("Sports and fitness"); st.caption("Optional. This is self-reported.")
            ob["sports"] = st.pills("Sports you play", SPORTS, selection_mode="multi", default=ob.get("sports", [])) or []
            if ob["sports"]:
                ob["freq"] = st.select_slider("How often do you play?", ["Rarely", "Monthly", "Weekly", "Daily"], value=ob.get("freq", "Weekly"))
                ob["fit"] = st.select_slider("Your fitness (your own view)", ["Low", "Average", "Good", "Excellent"], value=ob.get("fit", "Average"))
        else:
            st.subheader("Any career in mind?")
            ob["goal_text"] = st.text_input("Career idea", value=ob.get("goal_text", ""), placeholder="e.g. doctor, game designer, or leave blank if unsure")
    c1, c2, _ = st.columns([1, 1, 3])
    if s > 0 and c1.button("← Back"): ob["step"] -= 1; st.rerun()
    if s < n - 1:
        if c2.button("Next →"): ob["step"] += 1; st.rerun()
    elif c2.button("Finish ✓"):
        tags = [TAGS[t] for t in ob.get("tags", [])]
        if ob.get("sports"): tags.append("sports")
        data = dict(tags=sorted(set(tags)), subjects=ob.get("subs", []), hard=ob.get("hard", []), pref=ob.get("pref", "Both"), free=ob.get("free", ""),
                    sports=ob.get("sports", []), freq=ob.get("freq", ""), fitness_self_reported=ob.get("fit", ""), goal_text=ob.get("goal_text", ""), goal="")
        db.update_user(u["uid"], interests=json.dumps(data)); S.pop("ob"); st.rerun()

# ---------------- Pages ----------------
def go(page): S.menu = page

def page_home(u, stats):
    sessions = sum(v[1] for v in stats.values()); lvl, into = u["xp"] // 100 + 1, u["xp"] % 100
    st.markdown(themes.hero(f"Welcome back, {u['name']}", "Small steps every day build a clear picture of your strengths.",
                [f"Level {lvl}", f"🔥 {u['streak']}-day streak", f"{u['xp']} XP"]), unsafe_allow_html=True)
    od = datetime.date.today().toordinal()
    dd, dm = gamelab.DOMS[od % len(gamelab.DOMS)], gamelab.MECHS[od % len(gamelab.MECHS)]
    a, b = st.columns(2)
    with a.container(border=True):
        st.markdown("#### Today's challenge"); st.write(gamelab.label(dd, dm))
        st.caption("The same challenge for you and your friends today. Finish it for bonus XP.")
        st.button("▶ Play now", on_click=go, args=("🎮 Games",), key="h_play")
    with b.container(border=True):
        if sessions < 3:
            st.markdown("#### Unlock your career matches")
            st.markdown(themes.bar(100 * sessions / 3), unsafe_allow_html=True)
            st.caption(f"{sessions} of 3 game sessions done. Any games count.")
            st.button("🎮 Play a game", on_click=go, args=("🎮 Games",), key="h_g")
        else:
            st.markdown("#### Your career matches are ready"); st.caption("They get sharper the more you play.")
            st.button("🎯 See my matches", on_click=go, args=("🎯 Careers",), key="h_m")
    st.markdown(f"**{100 - into} XP to reach level {lvl + 1}**"); st.markdown(themes.bar(into), unsafe_allow_html=True)
    badges = [x for ok, x in [(sessions >= 1, "🌱 First game"), (sessions >= 10, "🎮 10 sessions"), (u["streak"] >= 3, "🔥 3-day streak"),
                              (u["streak"] >= 7, "🏆 7-day streak"), (u["xp"] >= 100, "⭐ 100 XP"), (u["xp"] >= 500, "💎 500 XP"),
                              (len(stats) >= 5, "🌈 All-rounder"), (any(v[0] >= .8 and v[1] >= 2 for v in stats.values()), "🧠 Sharp mind")] if ok]
    st.markdown("".join(f"<span class='badge'>{x}</span>" for x in badges) or "<span class='badge'>Play a game to earn your first badge</span>", unsafe_allow_html=True)
    if stats:
        st.subheader("Your skills")
        st.markdown("".join(f"<div class='skill'><span>{k.title()}</span>{themes.bar(v[0] * 100)}<b>{round(v[0] * 100)}%</b></div>"
                            for k, v in sorted(stats.items(), key=lambda kv: -kv[1][0])), unsafe_allow_html=True)
        h = db.history(u["uid"])
        if len(h) > 1: st.subheader("Progress over time"); st.caption("Percent correct in each session"); st.line_chart(h)
    st.caption("Interests changed? Update them in Profile > Redo onboarding questions.")

def render_q(key, p, o):
    if o == "CREATIVE": return st.text_input(p + " (ideas separated by commas)", key=key)
    if o: return st.radio(p, o, index=None, key=key)
    return st.text_input(p, key=key)

def grade(a, c, o):
    """Returns (points, max). Creative answers score by number of distinct ideas (max 5)."""
    if o == "CREATIVE": return min(5, len({x.strip().lower() for x in (a or "").split(",") if x.strip()})), 5
    return int((a or "").strip().replace(" ", "").lower() == c.replace(" ", "").lower()), 1

def spec(key):
    """Describe a game (classic or Game Lab) in one uniform way."""
    if key.startswith("lab:"):
        _, dom, mech = key.split(":"); d = gamelab.DOM[dom]
        return dict(label=gamelab.label(dom, mech), skill=gamelab.skill_of(dom, mech), color=d["color"], note=d["note"],
                    make=lambda L, n: gamelab.make(dom, mech, L, n))
    col, note = games.COLORS[key]
    return dict(label=games.LABELS[key], skill=games.SKILL[key], color=col, note=note,
                make=lambda L, n: (games.make(key, L, n), "SEQ" if key == "memory" else None))

def skill_qs(s, L):
    return games.make(games.SK2G[s], L, 2) if s in ("math", "logic") else gamelab.make(s, "defmatch", L, 2)[0]

def page_games(u, stats):
    st.title("Games & Daily Challenge")
    base = games.level(u["category"], class_num(u) or 0)
    od = datetime.date.today().toordinal()
    dd, dm = gamelab.DOMS[od % len(gamelab.DOMS)], gamelab.MECHS[od % len(gamelab.MECHS)]
    daily = f"lab:{dd}:{dm}"
    total = len(gamelab.DOMS) * len(gamelab.MECHS)
    st.info(f"🎯 Daily challenge: **{gamelab.label(dd, dm)}**  ·  {total} Game Lab games × 10 levels × 3 lengths "
            f"= {total * 30:,}+ variations (new random content every play) + 12 classics")
    kind = st.radio("Library", [f"🎲 Game Lab ({total} games)", "🕹 Classic (12 games)"], horizontal=True)
    if kind.startswith("🕹"):
        key = st.selectbox("Pick a game", games.GAMES, format_func=games.LABELS.get)
    else:
        tags = json.loads(u["interests"] or "{}").get("tags", [])
        fav = [ai.TAGSKILL[t] for t in tags if t in ai.TAGSKILL]
        doms = sorted(gamelab.DOMS, key=lambda x: x not in fav)
        dom = st.selectbox("Field (⭐ = matches your interests)", doms,
                           format_func=lambda x: ("⭐ " if x in fav else "") + gamelab.DOM[x]["emoji"] + " " + gamelab.DOM[x]["name"])
        mech = st.selectbox("Game type", gamelab.MECHS, format_func=gamelab.MECH.get)
        key = f"lab:{dom}:{mech}"
    n = int(st.select_slider("Length", ["Quick (3)", "Standard (5)", "Marathon (10)"], value="Standard (5)").split("(")[1][:-1])
    sp = spec(key)
    st.markdown(f"<style>h1,h2,h3{{color:{sp['color']} !important}}.stButton>button,.stFormSubmitButton>button{{background:{sp['color']}}}"
                f"[data-testid='stForm']{{border:2px solid {sp['color']};border-radius:16px}}</style>", unsafe_allow_html=True)
    st.markdown(f"<div class='gamecard' style='border-left:8px solid {sp['color']}'><b>{sp['label']}</b><span>{sp['note']}</span></div>", unsafe_allow_html=True)
    g = S.get("game")
    if g and g["name"] != key: S.pop("game"); g = None
    if not g:
        L = games.adapt(base, stats.get(sp["skill"]))
        st.write(f"Level {L}/10 " + "⭐" * ((L + 1) // 2) + "  (matched to your class/level and adapts to how you play)")
        if st.button("▶ Start"):
            qs, show = sp["make"](L, n)
            S.game = dict(name=key, qs=qs, show=show, diff=L, t0=time.time(), shown=show is None, skill=sp["skill"]); st.rerun()
        return
    if not g["shown"]:
        st.write("Watch carefully, then answer from memory.")
        if st.button("👀 Show it"):
            ph = st.empty()
            if g["show"] == "SEQ":
                for i, (_, a, _o) in enumerate(g["qs"]):
                    ph.markdown(f"## Sequence {i + 1}:  `{a}`"); time.sleep(1.2 + .5 * len(a)); ph.empty(); time.sleep(.4)
            else:
                ph.markdown(f"## {g['show']}"); time.sleep(3 + 1.2 * len(g["show"].split(","))); ph.empty()
            g["shown"], g["t0"] = True, time.time(); st.rerun()
        return
    with st.form("gf"):
        ans = [render_q(f"a{i}", p, o) for i, (p, _, o) in enumerate(g["qs"])]
        ok = st.form_submit_button("Submit")
    if ok:
        res = [grade(a, c, o) for a, (_, c, o) in zip(ans, g["qs"])]
        got, tot = sum(x for x, _ in res), sum(y for _, y in res)
        db.log_game(u["uid"], g["name"], g["skill"], got, tot, time.time() - g["t0"], g["diff"])
        db.add_xp(u["uid"], int(50 * got / tot) + (5 if got == tot else 0) + (10 if g["name"] == daily else 0))
        S.pop("game")
        st.success(f"Score: {got}/{tot}. XP added!")
        if got == tot: st.balloons()
        with st.expander("See answers"):
            for (p, c, o) in g["qs"]:
                if o != "CREATIVE": st.write(f"{p} → **{c}**")
        st.caption("Press Start again or pick another game – the content is new every time.")

def page_test(u, stats):
    st.title("Career-specific test")
    if sum(v[1] for v in stats.values()) < 3:
        st.warning("Unlocks after 3 game sessions – detailed tests need an initial profile first."); return
    top = [r["career"]["name"] for r in ai.recommend(u, stats)]
    name = st.selectbox("Career to test (best matches first)", top)
    c = CBN[name]
    skills = [s for s in ai.skills_for(c) if s in ("math", "logic") or s in gamelab.DOM][:4] or ["logic"]
    st.write("Skills tested: " + ", ".join(skills))
    L = games.level(u["category"], class_num(u) or 0)
    if st.button("Start test"):
        S.test = dict(c=name, qs=[(s, *q) for s in skills for q in skill_qs(s, L)])
    t = S.get("test")
    if t and t["c"] == name:
        with st.form("tf"):
            ans = [render_q(f"t{i}", q[1], q[3]) for i, q in enumerate(t["qs"])]
            ok = st.form_submit_button("Submit test")
        if ok:
            tally = {}
            for a, (s, p, c_, o) in zip(ans, t["qs"]):
                g_, m_ = grade(a, c_, o); x = tally.setdefault(s, [0, 0]); x[0] += g_; x[1] += m_
            for s, (g_, m_) in tally.items(): db.log_game(u["uid"], "career_test", s, g_, m_, 0, L)
            db.add_xp(u["uid"], 20); S.pop("test")
            for s, (g_, m_) in tally.items():
                pct = round(100 * g_ / m_)
                st.write(f"{'✅ Strong' if pct >= 70 else '⚠ Needs work'} – **{s}**: {pct}%")
                if pct < 70:
                    q = urllib.parse.quote(f"{name} {s} basics")
                    st.markdown(f"  Improve: [YouTube](https://www.youtube.com/results?search_query={q}) · [Wikipedia](https://en.wikipedia.org/wiki/Special:Search?search={q})")
            st.caption("One test is a snapshot, not a verdict. Retake after practising.")

def page_careers(u, stats):
    st.title("Career Matches")
    q = st.text_input("🔎 Search careers, exams, fields & terms (type the first letters)")
    if q:
        hits = build_index().search(q)
        for kind, name, info in hits: st.write(f"**{name}** · {kind} – {info}")
        if not hits: st.warning("Not found. Add it via ➕ Request and we can add it to the knowledge base.")
    sessions = sum(v[1] for v in stats.values())
    if sessions < 3:
        st.warning("These matches are provisional. Play at least 3 game sessions for better ones; one score never decides a career.")
    else:
        st.caption("Still provisional – matches update as you improve.")
    for r in ai.recommend(u, stats, 5):
        c = r["career"]
        with st.expander(f"{c['name']} – {r['score']}% match"):
            st.markdown(themes.bar(r["score"]), unsafe_allow_html=True)
            st.write(c["desc"]); st.write("**Why:** " + "; ".join(r["why"]))
            if r["gaps"]: st.write("**Needs more practice:** " + ", ".join(r["gaps"]))
            st.write(f"**Qualification:** {c['quals']}  \n**Exams:** {', '.join(c['exams']) or 'varies'}")
    st.subheader("Explore any career")
    pick = st.selectbox("Career", [c["name"] for c in CAREERS])
    c = CBN[pick]
    st.write(f"**{c['field']}** – {c['desc']}  \n**Qualification:** {c['quals']}")
    if st.button("⭐ Make this my goal"):
        d = json.loads(u["interests"]); d["goal"] = pick; db.update_user(u["uid"], interests=json.dumps(d)); st.success("Goal saved. See Roadmap.")
    st.subheader("Compare two careers")
    names = [c["name"] for c in CAREERS]; k1, k2 = st.columns(2)
    ca, cb = k1.selectbox("Career A", names, key="ca"), k2.selectbox("Career B", names, index=1, key="cb")
    row = lambda c: [c["field"], c["quals"], ", ".join(c["exams"]) or "varies", ", ".join(ai.skills_for(c)), str(len(c["steps"]))]
    st.table({"": ["Field", "Qualification", "Exams", "Key skills", "Roadmap steps"], ca: row(CBN[ca]), cb + " ": row(CBN[cb])})
    ap = [r for r in db.list_requests() if r["status"] == "Approved"]
    if ap:
        st.subheader("Added by users")
        for r in ap: st.write(f"- **{r['name']}** ({r['kind']}): {r['descr']}")
    st.caption("Can't find your dream career? Use the **Request** page.")

def page_roadmap(u, stats):
    st.title("Your Roadmap")
    d = json.loads(u["interests"]); names = [c["name"] for c in CAREERS]
    pick = st.selectbox("Goal career", names, index=names.index(d["goal"]) if d.get("goal") in names else 0)
    c = CBN[pick]
    st.caption(f"Starting point: {u['category']} – {u['level']} {u['detail'] or ''}")
    for i, s in enumerate(c["steps"], 1): st.markdown(f"**{i}.** {s}")
    st.write(f"**Exams:** {', '.join(c['exams']) or 'none'}")
    gaps = [k for k, req in ai.skills_for(c).items() if k in stats and stats[k][0] < req]
    st.subheader("Free learning resources")
    for topic in (gaps or list(ai.skills_for(c))) + [pick]:
        q = urllib.parse.quote(f"{pick} {topic} tutorial")
        st.markdown(f"- {topic.title()}: [YouTube](https://www.youtube.com/results?search_query={q}) · "
                    f"[Wikipedia](https://en.wikipedia.org/wiki/Special:Search?search={urllib.parse.quote(topic + ' ' + pick)})")

def page_learn(u, stats):
    st.title("Learn and improve")
    L = games.level(u["category"], class_num(u) or 0)
    weak = [k for k, v in stats.items() if v[0] < .7]
    st.write("**Your weaker areas:** " + (", ".join(weak) or "none yet – play more games to find them!"))
    fields = [k for k in weak if k in gamelab.DOM] or list(gamelab.DOM)
    pick = st.selectbox("Study notes for", fields, format_func=lambda k: gamelab.DOM[k]["emoji"] + " " + gamelab.DOM[k]["name"])
    for t, m in gamelab._defs(gamelab.DOM[pick], L): st.markdown(f"- **{t}** – {m}")
    q = urllib.parse.quote(gamelab.DOM[pick]["name"] + " basics")
    st.markdown(f"[YouTube](https://www.youtube.com/results?search_query={q}) · [Wikipedia](https://en.wikipedia.org/wiki/Special:Search?search={q}) · "
                f"[Khan Academy](https://www.khanacademy.org/search?page_search_query={q})")
    st.caption("Notes match your level. Play this field's games to test yourself.")

def page_exams(u):
    st.title("Competitive Exams")
    cn = class_num(u)
    for e in EXAMS:
        ok = (cn is not None and e["school_min"] is not None and cn >= e["school_min"]) if cn else (e["college"] if u["category"] == CATS[1] else e["pro"])
        if ok:
            with st.expander(e["name"]):
                st.write(f"**Purpose:** {e['purpose']}  \n**Eligibility:** {e['eligibility']}  \n**Pattern:** {e['pattern']}")
                st.write(f"[Official site]({e['site']})" if e["site"] else "Search for the official site.")
    st.caption("Always verify dates and eligibility on the official website – they change.")

def page_friends(u):
    st.title("Friends & Leaderboard")
    fid = st.text_input("Add a friend by their User ID")
    if st.button("Add friend"):
        n = db.add_friend(u["uid"], fid); st.success(f"Connected with {n}!") if n else st.error("No such User ID.")
    st.subheader("Leaderboard (friends only)")
    st.dataframe(db.leaderboard(u["uid"]), hide_index=True, width="stretch")
    od = datetime.date.today().toordinal()
    daily = f"lab:{gamelab.DOMS[od % len(gamelab.DOMS)]}:{gamelab.MECHS[od % len(gamelab.MECHS)]}"
    st.subheader("Today's friendly battle")
    st.caption("Same daily challenge for everyone: " + gamelab.label(*daily.split(":")[1:]))
    st.dataframe(db.daily_scores(u["uid"], daily), hide_index=True, width="stretch")
    v = st.toggle("Show me on friends' leaderboards", value=bool(u["visible"]))
    if v != bool(u["visible"]): db.update_user(u["uid"], visible=int(v)); st.rerun()
    st.caption("Friends-only: nobody can see you unless you share your ID. Never share personal details.")

def page_chat(u, stats):
    st.title("Career chat")
    S.setdefault("chat", [])
    for m in S.chat:
        with st.chat_message(m["role"]): st.write(m["content"])
    if msg := st.chat_input("Ask about careers, exams, subjects..."):
        with st.chat_message("user"): st.write(msg)
        reply = ai.chat(u, stats, S.chat, msg)
        S.chat += [{"role": "user", "content": msg}, {"role": "assistant", "content": reply}]
        with st.chat_message("assistant"): st.write(reply)

def page_request(u):
    st.title("Can't find what you're looking for?")
    kind = st.selectbox("Type", ["Subject", "Career", "Course", "Skill", "Competitive exam", "Sport / other", "Other field"])
    name, field = st.text_input("Name"), st.selectbox("Related category", CATS)
    descr = st.text_area("Short description")
    if st.button("Submit request") and name:
        db.add_request(u["uid"], kind, name, field, descr); st.success("Request submitted! You can track its status below.")
    st.markdown("Or email us: [request by email](mailto:" + (admin_email() or "your-email@example.com") + "?subject=Missing%20item%20request)")
    st.dataframe(db.list_requests(u["uid"]), hide_index=True)

def page_profile(u):
    st.title("Profile & Preferences")
    st.write(f"**{u['name']}** · ID **{u['uid']}** · {u['email']}")
    cat = st.selectbox("Category", CATS, index=CATS.index(u["category"]))
    lv = LEVELS[cat]
    level = st.selectbox("Level", lv, index=lv.index(u["level"]) if u["level"] in lv else 0)
    detail = st.text_input("Stream / course / profession", u["detail"] or "")
    if st.button("Save (the whole site restyles)"):
        db.update_user(u["uid"], category=cat, level=level, detail=detail); st.rerun()
    if st.button("Redo onboarding questions"): db.update_user(u["uid"], interests="{}"); st.rerun()
    st.download_button("⬇ Download my data (CSV)", pd.DataFrame(db.export(u["uid"])).to_csv(index=False), "my_data.csv")
    if st.button("Log out"):
        S.clear()
        try:
            if st.user.is_logged_in: st.logout()
        except Exception: pass
        st.rerun()
    with st.expander("Delete my account"):
        if st.checkbox("I understand this permanently deletes all my data") and st.button("Delete everything"):
            db.delete_user(u["uid"]); S.clear(); st.rerun()

def page_admin():
    st.title("Admin")
    users, sk, top = db.analytics()
    st.write(f"Registered users: **{db.count_users()} / {max_users()}**")
    st.download_button("⬇ Export users (CSV)", pd.DataFrame(db.export_users()).to_csv(index=False), "users.csv")
    st.subheader("Users by category"); st.bar_chart({r["category"]: r["n"] for r in users})
    st.subheader("Average skill level (%) and sessions"); st.dataframe(sk, hide_index=True)
    st.subheader("Most played games"); st.dataframe(top, hide_index=True)
    st.download_button("⬇ Export game logs (CSV)", pd.DataFrame(db.export_all()).to_csv(index=False), "logs.csv")
    st.subheader("Requests")
    for r in db.list_requests():
        with st.expander(f"#{r['id']} {r['kind']}: {r['name']} [{r['status']}]"):
            st.write(r["descr"]); st.caption(f"By {r['uid']} · {r['field']}")
            c1, c2 = st.columns(2)
            if c1.button("Approve", key=f"ap{r['id']}"): db.set_request_status(r["id"], "Approved"); st.rerun()
            if c2.button("Reject", key=f"rj{r['id']}"): db.set_request_status(r["id"], "Rejected"); st.rerun()
    st.caption("Approved items appear under 'Added by our community'. Add them to careers_data.py for full roadmaps.")

# ---------------- Privacy page (link it from Google's consent screen: YOUR-APP-URL/?page=privacy) ----------------
if st.query_params.get("page") == "privacy":
    st.markdown(themes.css(CATS[1]), unsafe_allow_html=True)
    st.title("Aspira – Privacy Policy")
    st.caption("Last updated: December 2026")
    st.markdown(f"""
**What we collect.** Your name, email address, age, gender, class/course/profession, your interests, your game results and scores, the friend IDs you add, and any requests you send us. If you sign in with Google we receive your name and email from Google. We never see your Google password.

**Why.** To personalise career suggestions, show your progress, and run friends-only leaderboards.

**Who can see it.** Your own data is visible to you. Friends you connect with can see your name, XP and daily scores unless you switch your visibility off in Profile. We do not sell your data and we show no ads.

**Where it is stored.** In a cloud database (Supabase) and the app runs on Streamlit Community Cloud. The site owner can view stored data only to run and improve the service.

**Children.** Users under 13 should sign up together with a parent or guardian. Please do not share personal details with other users.

**Your choices.** In Profile you can download your data as a file or delete your account and all your data at any time.

**Please note.** Career suggestions are guidance to explore, not guarantees or decisions. Always check exam and admission details on official websites.

**Contact.** {admin_email() or "the site owner"}
""")
    st.stop()

# ---------------- Router ----------------
if "uid" not in S: auth(); st.stop()
u = db.get_user(S.uid)
if not u: S.clear(); st.rerun()
st.markdown(themes.css(u["category"], class_num(u)), unsafe_allow_html=True)
if (u["interests"] or "{}") == "{}": onboarding(u); st.stop()
stats = db.skill_stats(u["uid"])
pages = ["🏠 Home", "🎮 Games", "🎯 Careers", "🎓 Career Test", "📚 Learn", "🗺 Roadmap", "📝 Exams", "👥 Friends", "🤖 Chatbot", "➕ Request", "⚙ Profile"]
if admin_email() and u["email"] == admin_email().lower(): pages.append("🛠 Admin")
dl = (u["detail"] or "").lower()
icon = ("⚙" if "non-medical" in dl else "🩺" if any(k in dl for k in ("medic", "mbbs", "pharm", "bio", "nurs")) else
        "💻" if any(k in dl for k in ("comput", "tech", "bca", "software", "data")) else
        "📊" if any(k in dl for k in ("manage", "mba", "commerce", "bba", "business", "account")) else "🌟")
st.sidebar.title(f"{icon} Aspira")
page = st.sidebar.radio("Menu", pages, key="menu")
st.sidebar.caption("Matches are suggestions to explore, not decisions. Check exam details on official websites.")
{"🏠 Home": lambda: page_home(u, stats), "🎮 Games": lambda: page_games(u, stats), "🎯 Careers": lambda: page_careers(u, stats), "🎓 Career Test": lambda: page_test(u, stats), "📚 Learn": lambda: page_learn(u, stats),
 "🗺 Roadmap": lambda: page_roadmap(u, stats), "📝 Exams": lambda: page_exams(u), "👥 Friends": lambda: page_friends(u),
 "🤖 Chatbot": lambda: page_chat(u, stats), "➕ Request": lambda: page_request(u), "⚙ Profile": lambda: page_profile(u),
 "🛠 Admin": page_admin}[page]()
