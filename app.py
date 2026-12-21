"""Flask/SQLite edition of Kriya. Academic prototype; do not collect real applicants' data."""
from pathlib import Path
from flask import Flask, request, jsonify, session, send_from_directory, render_template_string, abort
import os, json, secrets, sqlite3, hmac, hashlib, time
from werkzeug.security import check_password_hash, generate_password_hash
from engine import answer
BASE=Path(__file__).resolve().parent
app=Flask(__name__,static_folder=None)
app.config.update(MAX_CONTENT_LENGTH=2_000_000,SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE="Lax",SESSION_COOKIE_SECURE=os.environ.get("HTTPS")=="1")
DB = Path(os.environ.get("KRIYA_DB", "/tmp/kriya.sqlite3" if os.name == "posix" else BASE/"kriya.sqlite3"))
def connect():
    db=sqlite3.connect(DB,timeout=5)
    db.row_factory=sqlite3.Row
    return db
def initialize():
    with connect() as db:
        db.executescript("""PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS state(owner TEXT NOT NULL, key TEXT NOT NULL, value TEXT NOT NULL, PRIMARY KEY(owner,key));
        CREATE TABLE IF NOT EXISTS chats(id INTEGER PRIMARY KEY, owner TEXT, question TEXT, intent TEXT, matched INTEGER, created INTEGER);
        CREATE TABLE IF NOT EXISTS tickets(id TEXT PRIMARY KEY, owner TEXT NOT NULL, created INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS human_messages(id INTEGER PRIMARY KEY, ticket TEXT NOT NULL, role TEXT NOT NULL, message TEXT NOT NULL, created INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS secrets(key TEXT PRIMARY KEY, value TEXT NOT NULL);""")
        db.execute("INSERT OR IGNORE INTO secrets VALUES ('session',?)",(secrets.token_hex(32),))
        return db.execute("SELECT value FROM secrets WHERE key='session'").fetchone()[0]
app.secret_key=os.environ.get("SECRET_KEY") or initialize()
initialize()
def owner():
    if "owner" not in session: session["owner"]=secrets.token_hex(24)
    if "csrf" not in session: session["csrf"]=secrets.token_hex(24)
    return session["owner"]
def csrf():
    owner()
    if not hmac.compare_digest(request.headers.get("X-CSRF-Token",""),session["csrf"]):abort(403)
KEYS={"sessions","active","language","draft","applications"}
def response(payload,status=200):
    r=jsonify(payload);r.status_code=status;r.headers["Cache-Control"]="no-store";return r
@app.get("/")
def index():
    owner()
    text=(BASE/"web/index.html").read_text(encoding="utf-8").replace("<head>","<head><meta name=\"kriya-backend\" content=\"flask\">")
    return text
@app.get("/<path:path>")
def assets(path):
    if path.startswith("api/") or path.startswith("staff"): abort(404)
    return send_from_directory(BASE/"web",path)
@app.get("/api/state")
def read_state():
    who=owner()
    with connect() as db:
        rows=db.execute("SELECT key,value FROM state WHERE owner=?",(who,)).fetchall()
    return response({"csrf":session["csrf"],"data":{r["key"]:json.loads(r["value"]) for r in rows}})
@app.post("/api/state")
def write_state():
    csrf()
    data=request.get_json(silent=True)
    if not isinstance(data,dict) or data.get("key") not in KEYS:return response({"error":"Invalid state key"},400)
    key=data["key"]
    value=data.get("value")
    if key in {"sessions","applications"} and value is not None and (not isinstance(value,list) or len(value)>100):return response({"error":"Invalid saved records"},400)
    if key=="applications" and value is not None:
        for a in value:
            if not isinstance(a,dict) or not all(a.get(k) for k in ("name","email","phone","course","id","created","qualification","year")) or "@" not in str(a["email"]):return response({"error":"Invalid application"},400)
            try: valid=0<=float(a.get("marks"))<=100
            except (TypeError,ValueError): valid=False
            if not valid:return response({"error":"Invalid marks"},400)
    with connect() as db:
        if data.get("delete"):
            db.execute("DELETE FROM state WHERE owner=? AND key=?",(owner(),key))
        else:
            db.execute("INSERT INTO state VALUES(?,?,?) ON CONFLICT(owner,key) DO UPDATE SET value=excluded.value",(owner(),key,json.dumps(value,ensure_ascii=False)))
    return response({"ok":True})
@app.post("/api/chat")
def chat():
    csrf()
    data=request.get_json(silent=True)
    if not isinstance(data,dict) or not isinstance(data.get("question"),str) or not 0<len(data["question"].strip())<=800:return response({"error":"Question must be between 1 and 800 characters"},400)
    q=data["question"].strip()
    r=answer(q,data.get("context"),data.get("language","auto"))
    # For privacy log only detected intents, not the contents of enquiries.
    with connect() as db: db.execute("INSERT INTO chats(owner,question,intent,matched,created) VALUES(?,?,?,?,?)",(owner(),"",r["intent"],int(r["matched"]),int(time.time())))
    return response(r)
@app.route("/api/support",methods=["GET","POST"])
def support():
    who=owner()
    with connect() as db:
        ticket=db.execute("SELECT id FROM tickets WHERE owner=? ORDER BY created DESC LIMIT 1",(who,)).fetchone()
        if request.method=="POST":
            csrf()
            d=request.get_json(silent=True) or {};message=str(d.get("message","")).strip()
            if not 0<len(message)<=1000:return response({"error":"Enter a message up to 1000 characters."},400)
            if ticket is None:
                tid=secrets.token_hex(8);db.execute("INSERT INTO tickets VALUES (?,?,?)",(tid,who,int(time.time())))
            else:tid=ticket["id"]
            db.execute("INSERT INTO human_messages(ticket,role,message,created) VALUES(?,?,?,?)",(tid,"student",message,int(time.time())))
        elif ticket is None:return response({"messages":[]})
        else:tid=ticket["id"]
        rows=db.execute("SELECT role,message,created FROM human_messages WHERE ticket=? ORDER BY id LIMIT 300",(tid,)).fetchall()
    return response({"ticket":tid,"messages":[dict(r) for r in rows]})
STAFF=os.environ.get("KRIYA_STAFF_PASSWORD")
STAFF_HASH=generate_password_hash(STAFF) if STAFF else None
@app.route("/staff",methods=["GET","POST"])
def staff():
    owner()
    if request.method=="POST":
        if not hmac.compare_digest(request.form.get("csrf",""),session["csrf"]):abort(403)
        if STAFF_HASH and check_password_hash(STAFF_HASH,request.form.get("password","")):session["staff"]=True
        else:return "Invalid password or staff access not configured.",403
    if not session.get("staff"):
        return render_template_string('<!doctype html><meta name="viewport" content="width=device-width"><title>Staff sign-in</title><link rel="stylesheet" href="/style.css"><main><section class="content-panel page"><h2>Staff support desk</h2><form method="post"><input type="hidden" name="csrf" value="{{csrf}}"><label>Password<input name="password" type="password" required></label><button class="primary">Sign in</button></form><p>Set KRIYA_STAFF_PASSWORD before running Flask.</p></section></main>',csrf=session["csrf"])
    return render_template_string('<!doctype html><meta name="viewport" content="width=device-width"><title>Kriya staff desk</title><link rel="stylesheet" href="/style.css"><main><section class="content-panel page"><h2>Staff support desk</h2><p>Academic practice: select a student conversation and respond.</p><p id="stats"></p><div id="tickets"></div><div id="thread" class="result"></div><form id="reply"><label>Reply<input id="message" maxlength="1000" required></label><button class="primary">Send reply</button></form><button id="logout" class="secondary">Sign out</button></section></main><script src="/staff.js" defer></script>',csrf=session["csrf"])
@app.get("/staff.js")
def staff_script():return send_from_directory(BASE/"web","staff.js")
@app.route("/api/staff",methods=["GET","POST"])
def staff_api():
    if not session.get("staff"):abort(403)
    who=owner()
    if request.method=="POST":csrf()
    d=request.get_json(silent=True) or {}
    if d.get("logout"):session.pop("staff",None);return response({"ok":True})
    with connect() as db:
        if request.method=="POST":
            tid=d.get("ticket");msg=d.get("message")
            if not isinstance(tid,str) or not isinstance(msg,str) or not 0<len(msg.strip())<=1000 or not db.execute("SELECT 1 FROM tickets WHERE id=?",(tid,)).fetchone():return response({"error":"Invalid message or ticket"},400)
            db.execute("INSERT INTO human_messages(ticket,role,message,created) VALUES(?,?,?,?)",(tid,"staff",msg.strip(),int(time.time())))
        tickets=db.execute("SELECT id,created FROM tickets ORDER BY created DESC LIMIT 100").fetchall()
        threads={t["id"]:[dict(r) for r in db.execute("SELECT role,message,created FROM human_messages WHERE ticket=? ORDER BY id LIMIT 300",(t["id"],))] for t in tickets}
        stats=db.execute("SELECT COUNT(*) total,COALESCE(SUM(matched),0) matched FROM chats").fetchone()
    return response({"csrf":session["csrf"],"tickets":[dict(t) for t in tickets],"threads":threads,"stats":dict(stats)})
@app.errorhandler(403)
def no_access(_):return response({"error":"Access denied or expired session."},403)
@app.errorhandler(413)
def too_large(_):return response({"error":"Request too large."},413)
if __name__=="__main__":
    app.run(host="127.0.0.1",port=5000,debug=False)