"""AI LAYER: career matching (rule-based, free, no key needed) + optional Gemini chatbot (free key)."""
import json, os
import dsa
import requests
import streamlit as st
from careers_data import CAREERS, EXAMS

TAGSKILL = {"science": "science", "medical": "medical", "tech": "tech", "business": "business", "sports": "sports",
            "language": "language", "art": "design", "leadership": "leadership", "law": "law", "finance": "finance",
            "defence": "defence", "agri": "agri", "psych": "psych", "space": "space", "cook": "cook", "gov": "gov",
            "history": "history", "geography": "geography", "music": "music", "construction": "construction",
            "transport": "transport", "education": "education", "fashion": "fashion", "electronics": "electronics"}
STREAM = {"Medical": ["medical", "science"], "Non-Medical": ["tech", "science", "logic"], "Commerce": ["business", "finance"],
          "Humanities": ["language", "law", "psych", "gov", "history"]}

def skills_for(c):
    """Skills a career needs: the listed ones plus ones implied by its tags."""
    s = dict(c["skills"])
    for t in c["tags"]:
        if t in TAGSKILL: s.setdefault(TAGSKILL[t], .6)
    return s

def recommend(user, stats, k=None):
    """Score every career using interests (50%) and measured game skills (50%). Returns best first."""
    tags = set(json.loads(user["interests"] or "{}").get("tags", [])) | set(STREAM.get(user["detail"] or "", []))  # Class 11/12 stream
    skill = {s: v[0] for s, v in stats.items()}
    out = []
    for c in CAREERS:
        sk = skills_for(c)
        t = len(tags & set(c["tags"])) / len(c["tags"])
        s = sum(min(skill.get(k, .5) / req, 1) for k, req in sk.items()) / len(sk)
        gaps = [k for k, req in sk.items() if k in skill and skill[k] < req]
        why = []
        if tags & set(c["tags"]): why.append("matches your interests: " + ", ".join(sorted(tags & set(c["tags"]))))
        strong = [k for k, req in sk.items() if k in skill and skill[k] >= req]
        if strong: why.append("your game results are strong in " + ", ".join(strong))
        out.append(dict(career=c, score=round((.5 * t + .5 * s) * 100), why=why or ["needs more data from you"], gaps=gaps))
    return dsa.top_k(out, k, lambda x: x["score"]) if k else sorted(out, key=lambda x: -x["score"])

def _key():
    try: return st.secrets["GEMINI_API_KEY"]
    except Exception: return os.environ.get("GEMINI_API_KEY", "")

def chat(user, stats, history, msg):
    """Answer a question. Uses Gemini if a key is set, otherwise a simple rule-based fallback."""
    top = recommend(user, stats, 3)
    ctx = (f"User: {user['name']}, {user['category']}, {user['level']} {user['detail'] or ''}. "
           f"Interests: {user['interests']}. Skill accuracy: { {k: round(v[0], 2) for k, v in stats.items()} }. "
           f"Top provisional matches: {[t['career']['name'] for t in top]}.")
    key = _key()
    if key:
        try:
            model = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
            contents = [{"role": "user" if h["role"] == "user" else "model", "parts": [{"text": h["content"]}]} for h in history]
            contents.append({"role": "user", "parts": [{"text": msg}]})
            system = ("You are a friendly career counsellor for Indian students and professionals. Be concise, honest, "
                      "say recommendations are provisional, and match the user's age/level. " + ctx)
            r = requests.post(url, json={"system_instruction": {"parts": [{"text": system}]}, "contents": contents}, timeout=30)
            return r.json()["candidates"][0]["content"]["parts"][0]["text"]
        except Exception:
            pass
    m = msg.lower()
    for c in CAREERS:
        if c["name"].lower().split(" /")[0] in m:
            return (f"**{c['name']}** – {c['desc']}\n\nQualification: {c['quals']}\n\nExams: {', '.join(c['exams']) or 'varies'}\n\n"
                    "Steps: " + " → ".join(c["steps"]))
    if "exam" in m:
        return "Popular exams: " + ", ".join(e["name"] for e in EXAMS) + ". Open the Exams page for eligibility."
    return ("Your provisional top matches: " + ", ".join(t["career"]["name"] for t in top) +
            ". Ask about a career by name (e.g. 'Doctor') or about exams. For open-ended questions, the site owner can add a free Gemini key.")
