"""DATABASE LAYER. SQLite by default (free, zero setup). Set DATABASE_URL (e.g. free Supabase Postgres) and the same code
stores everything permanently in the cloud. Tables: users, logs (every game), skills (running skill averages),
friends, requests."""
import sqlite3, hashlib, secrets, datetime, os, threading

DB = "aspira.db"
URL = os.environ.get("DATABASE_URL", "")

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(uid TEXT PRIMARY KEY,name TEXT,email TEXT UNIQUE,pw TEXT,salt TEXT,age INT,gender TEXT,
 category TEXT,level TEXT,detail TEXT,interests TEXT DEFAULT '{}',xp INT DEFAULT 0,streak INT DEFAULT 0,last_day TEXT,visible INT DEFAULT 1);
CREATE TABLE IF NOT EXISTS logs(id INTEGER PRIMARY KEY AUTOINCREMENT,uid TEXT,game TEXT,skill TEXT,correct INT,total INT,secs REAL,diff INT,ts TEXT);
CREATE TABLE IF NOT EXISTS skills(uid TEXT,skill TEXT,ema REAL,n INT,PRIMARY KEY(uid,skill));
CREATE TABLE IF NOT EXISTS friends(uid TEXT,fid TEXT,PRIMARY KEY(uid,fid));
CREATE TABLE IF NOT EXISTS requests(id INTEGER PRIMARY KEY AUTOINCREMENT,uid TEXT,kind TEXT,name TEXT,field TEXT,descr TEXT,status TEXT DEFAULT 'Pending',ts TEXT);
CREATE INDEX IF NOT EXISTS ix_logs_uid ON logs(uid);
CREATE INDEX IF NOT EXISTS ix_logs_game_ts ON logs(game,ts);
CREATE INDEX IF NOT EXISTS ix_friends_uid ON friends(uid);
CREATE INDEX IF NOT EXISTS ix_users_xp ON users(xp)"""

def _pg(sql):
    """Translate our SQLite-style SQL to Postgres."""
    sql = sql.replace("?", "%s").replace("INTEGER PRIMARY KEY AUTOINCREMENT", "SERIAL PRIMARY KEY")
    if "INSERT OR IGNORE" in sql: sql = sql.replace("INSERT OR IGNORE", "INSERT") + " ON CONFLICT DO NOTHING"
    return sql

_pool = None
_slots = threading.BoundedSemaphore(5)   # at most 5 connections in use; other requests wait their turn

def _pg_conn():
    """Take a live connection from a small shared pool (opening one per query would be slow)."""
    global _pool
    import psycopg2.pool
    if _pool is None: _pool = psycopg2.pool.ThreadedConnectionPool(1, 5, URL)
    _slots.acquire()
    try:
        for _ in range(3):
            c = _pool.getconn()
            try:
                c.cursor().execute("SELECT 1"); c.rollback(); return c
            except Exception:
                _pool.putconn(c, close=True)
        raise RuntimeError("Could not connect to the database")
    except Exception:
        _slots.release(); raise

class _C:
    def __init__(self):
        self.pg = bool(URL)
        if self.pg:
            import psycopg2.extras
            self.raw = _pg_conn(); self.cur = self.raw.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        else:
            self.raw = sqlite3.connect(DB); self.raw.row_factory = sqlite3.Row; self.cur = self.raw.cursor()
    def execute(self, sql, p=()):
        self.cur.execute(_pg(sql) if self.pg else sql, tuple(p)); return self.cur
    def __enter__(self): return self
    def __exit__(self, et, ev, tb):
        self.raw.commit() if et is None else self.raw.rollback()
        if self.pg: _pool.putconn(self.raw); _slots.release()
        else: self.raw.close()

def conn(): return _C()

def init():
    with conn() as c:
        for s in SCHEMA.split(";"):
            if s.strip(): c.execute(s)

def _hash(pw, salt): return hashlib.pbkdf2_hmac("sha256", pw.encode(), salt.encode(), 100_000).hex()

def register(name, email, pw, age, gender, cat, level, detail):
    """Creates a user with a guaranteed-unique ID (checked in the database). Returns the ID, or None if email exists."""
    email, salt = email.lower().strip(), secrets.token_hex(8)
    with conn() as c:
        if c.execute("SELECT 1 FROM users WHERE email=?", (email,)).fetchone(): return None
        while True:
            uid = "AS-" + secrets.token_hex(4).upper()
            if not c.execute("SELECT 1 FROM users WHERE uid=?", (uid,)).fetchone(): break
        c.execute("INSERT INTO users(uid,name,email,pw,salt,age,gender,category,level,detail) VALUES(?,?,?,?,?,?,?,?,?,?)",
                  (uid, name, email, _hash(pw, salt), salt, age, gender, cat, level, detail))
    return uid

def login(email, pw):
    u = get_by_email(email)
    return u if u and _hash(pw, u["salt"]) == u["pw"] else None

def get_by_email(email):
    with conn() as c: return c.execute("SELECT * FROM users WHERE email=?", (email.lower().strip(),)).fetchone()

def get_user(uid):
    with conn() as c: return c.execute("SELECT * FROM users WHERE uid=?", (uid,)).fetchone()

def update_user(uid, **kw):
    with conn() as c:
        for k, v in kw.items():
            if k in {"category", "level", "detail", "interests", "visible"}: c.execute(f"UPDATE users SET {k}=? WHERE uid=?", (v, uid))

def delete_user(uid):
    with conn() as c:
        for t in ("logs", "skills", "requests"): c.execute(f"DELETE FROM {t} WHERE uid=?", (uid,))
        c.execute("DELETE FROM friends WHERE uid=? OR fid=?", (uid, uid)); c.execute("DELETE FROM users WHERE uid=?", (uid,))

def log_game(uid, game, skill, correct, total, secs, diff):
    """Stores the session AND updates the skill's running average (exponential moving average: recent play counts more)."""
    acc = correct / max(total, 1)
    with conn() as c:
        c.execute("INSERT INTO logs(uid,game,skill,correct,total,secs,diff,ts) VALUES(?,?,?,?,?,?,?,?)",
                  (uid, game, skill, correct, total, secs, diff, datetime.datetime.now().isoformat()))
        row = c.execute("SELECT ema,n FROM skills WHERE uid=? AND skill=?", (uid, skill)).fetchone()
        if row: c.execute("UPDATE skills SET ema=?,n=? WHERE uid=? AND skill=?", (.7 * row["ema"] + .3 * acc, row["n"] + 1, uid, skill))
        else: c.execute("INSERT INTO skills(uid,skill,ema,n) VALUES(?,?,?,?)", (uid, skill, acc, 1))

def skill_stats(uid):
    """{skill: (recent accuracy 0-1, sessions)} - reads a tiny table, not the whole history."""
    with conn() as c: return {r["skill"]: (r["ema"], r["n"]) for r in c.execute("SELECT skill,ema,n FROM skills WHERE uid=?", (uid,))}

def history(uid):
    with conn() as c:
        rows = c.execute("SELECT correct,total FROM logs WHERE uid=? ORDER BY id DESC LIMIT 100", (uid,)).fetchall()
    return [round(100 * r["correct"] / max(r["total"], 1)) for r in reversed(rows)]

def add_xp(uid, pts):
    u, today = get_user(uid), datetime.date.today()
    streak = u["streak"]
    if u["last_day"] != today.isoformat():
        streak = streak + 1 if u["last_day"] == (today - datetime.timedelta(days=1)).isoformat() else 1
    with conn() as c: c.execute("UPDATE users SET xp=xp+?,streak=?,last_day=? WHERE uid=?", (pts, streak, today.isoformat(), uid))

def add_friend(uid, fid):
    fid = fid.strip().upper(); f = get_user(fid)
    if not f or fid == uid: return None
    with conn() as c:
        c.execute("INSERT OR IGNORE INTO friends(uid,fid) VALUES(?,?)", (uid, fid)); c.execute("INSERT OR IGNORE INTO friends(uid,fid) VALUES(?,?)", (fid, uid))
    return f["name"]

def leaderboard(uid):
    with conn() as c:
        ids = [r["fid"] for r in c.execute("SELECT fid FROM friends WHERE uid=?", (uid,))] + [uid]
        q = ",".join("?" * len(ids))
        return [dict(r) for r in c.execute(f"SELECT uid,name,xp,streak FROM users WHERE uid IN ({q}) AND (visible=1 OR uid=?) ORDER BY xp DESC", ids + [uid])]

def daily_scores(uid, game):
    today = datetime.date.today().isoformat()
    with conn() as c:
        ids = [x["fid"] for x in c.execute("SELECT fid FROM friends WHERE uid=?", (uid,))] + [uid]
        q = ",".join("?" * len(ids))
        return [dict(r) for r in c.execute(
            f"SELECT u.name AS name, MAX(100.0*l.correct/l.total) AS score FROM logs l JOIN users u ON u.uid=l.uid WHERE l.game=? AND l.ts LIKE ? "
            f"AND l.uid IN ({q}) AND (u.visible=1 OR u.uid=?) GROUP BY l.uid, u.name ORDER BY score DESC", [game, today + "%"] + ids + [uid])]

def add_request(uid, kind, name, field, descr):
    with conn() as c: c.execute("INSERT INTO requests(uid,kind,name,field,descr,ts) VALUES(?,?,?,?,?,?)", (uid, kind, name, field, descr, datetime.datetime.now().isoformat()))

def list_requests(uid=None):
    with conn() as c:
        cur = c.execute("SELECT * FROM requests WHERE uid=? ORDER BY id DESC", (uid,)) if uid else c.execute("SELECT * FROM requests ORDER BY id DESC")
        return [dict(r) for r in cur]

def set_request_status(rid, status):
    with conn() as c: c.execute("UPDATE requests SET status=? WHERE id=?", (status, rid))

def export(uid):
    with conn() as c: return [dict(r) for r in c.execute("SELECT game,skill,correct,total,secs,diff,ts FROM logs WHERE uid=? ORDER BY id", (uid,))]

def export_all():
    with conn() as c: return [dict(r) for r in c.execute("SELECT uid,game,skill,correct,total,secs,diff,ts FROM logs ORDER BY id DESC LIMIT 5000")]

def analytics():
    """Aggregated data for the admin: users per category, average skill levels, most played games."""
    with conn() as c:
        users = [dict(r) for r in c.execute("SELECT category,COUNT(*) AS n FROM users GROUP BY category")]
        skills = [dict(r) for r in c.execute("SELECT skill,ROUND(AVG(ema)*100) AS avg_pct,SUM(n) AS sessions FROM skills GROUP BY skill ORDER BY sessions DESC")]
        top = [dict(r) for r in c.execute("SELECT game,COUNT(*) AS plays FROM logs GROUP BY game ORDER BY plays DESC LIMIT 10")]
    return users, skills, top

def count_users():
    with conn() as c: return c.execute("SELECT COUNT(*) AS n FROM users").fetchone()["n"]

def export_users():
    with conn() as c: return [dict(r) for r in c.execute("SELECT uid,name,email,age,gender,category,level,detail,xp,streak FROM users ORDER BY uid")]
