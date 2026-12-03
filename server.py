"""Small, single-instance classroom web service. No student accounts."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs
import base64, hashlib, hmac, io, json, os, re, secrets, socket, sqlite3, time, mimetypes
import qrcode
from PIL import Image
ROOT=Path(__file__).resolve().parent
PORT=int(os.getenv('PORT','8000'))
PUBLIC=os.getenv('PUBLIC_URL',os.getenv('RENDER_EXTERNAL_URL','')).rstrip('/')
PASSWORD=os.getenv('TEACHER_PASSWORD') or secrets.token_urlsafe(12)
if (os.getenv('RENDER') or PUBLIC.startswith('https://')) and not os.getenv('TEACHER_PASSWORD'):
    raise SystemExit('Set TEACHER_PASSWORD in the hosting environment before starting.')
DB=Path(os.getenv('DB_PATH',str(ROOT/'classroom.sqlite3')))
ID=re.compile(r'[0-9a-f]{32}\Z')
INTENTS={'Programme title','Programme dates','Application deadline','Early bird offer','HKU building'}
TOOLS={'Scale','Contrast','Position / white space'}
TTL=8*3600

def db():
    c=sqlite3.connect(DB,timeout=15); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON');return c
with db() as c:
    c.executescript('''CREATE TABLE IF NOT EXISTS rooms(id TEXT PRIMARY KEY, admin TEXT NOT NULL, created INTEGER NOT NULL, locked INTEGER NOT NULL DEFAULT 0);
    CREATE TABLE IF NOT EXISTS posters(room TEXT REFERENCES rooms(id) ON DELETE CASCADE, id TEXT NOT NULL, name TEXT NOT NULL, intent TEXT NOT NULL, png BLOB NOT NULL, updated INTEGER NOT NULL, PRIMARY KEY(room,id));
    CREATE TABLE IF NOT EXISTS reviews(room TEXT NOT NULL, poster TEXT NOT NULL, reviewer TEXT NOT NULL, noticed TEXT NOT NULL, techniques TEXT NOT NULL, clear INTEGER NOT NULL, suggestion TEXT NOT NULL, updated INTEGER NOT NULL, PRIMARY KEY(room,poster,reviewer), FOREIGN KEY(room,poster) REFERENCES posters(room,id) ON DELETE CASCADE);''')

def token():return secrets.token_hex(16)
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def now():return int(time.time())
def clean(c):c.execute('DELETE FROM rooms WHERE created < ?', (now()-TTL,))
def ident(s):return isinstance(s,str) and bool(ID.fullmatch(s))
def lan_ip():
    try:
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:s.connect(('8.8.8.8',80));return s.getsockname()[0]
    except OSError:return '127.0.0.1'
def qr_svg(url):
    qr=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,border=4);qr.add_data(url);qr.make(fit=True);m=qr.get_matrix();n=len(m)
    d=''.join(f'M{x} {y}h1v1h-1z' for y,row in enumerate(m) for x,v in enumerate(row) if v)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n} {n}" shape-rendering="crispEdges"><rect width="{n}" height="{n}" fill="white"/><path d="{d}" fill="black"/></svg>'.encode()
class Bad(Exception):
    def __init__(self,msg,code=400): self.msg=msg;self.code=code
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def send(self,b,typ,status=200):
        self.send_response(status);self.send_header('Content-Type',typ);self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer');self.send_header('X-Frame-Options','DENY');self.end_headers();self.wfile.write(b)
    def j(self,o,status=200):self.send(json.dumps(o,ensure_ascii=False).encode(),'application/json; charset=utf-8',status)
    def room(self,c,r):
        if not ident(r):raise Bad('Invalid classroom link.',404)
        row=c.execute('SELECT * FROM rooms WHERE id=? AND created>=?',(r,now()-TTL)).fetchone()
        if not row:raise Bad('Classroom expired or not found. Ask your teacher for a new QR code.',404)
        return row
    def admin(self,row):
        if not hmac.compare_digest(row['admin'],digest(self.headers.get('X-Teacher-Token',''))):raise Bad('Teacher access required.',403)
    def base(self):return PUBLIC or f'http://{lan_ip()}:{PORT}'
    def do_GET(self):
        try:
            u=urlparse(self.path); p=u.path;q=parse_qs(u.query);r=q.get('room',[''])[0]
            files={'/':'index.html','/index.html':'index.html','/student':'student.html','/student.html':'student.html','/gallery':'gallery.html','/gallery.html':'gallery.html','/styles.css':'styles.css','/gallery.js':'gallery.js','/lesson.js':'lesson.js'}
            if p in files:self.send((ROOT/files[p]).read_bytes(),mimetypes.guess_type(files[p])[0]+'; charset=utf-8');return
            if p.startswith('/assets/') and p[8:] in {'title.png','building.png','reference.jpg','campus_concept.png'}:
                f=ROOT/p.lstrip('/');self.send(f.read_bytes(),mimetypes.guess_type(f)[0]);return
            if p=='/health':self.j({'ok':True});return
            if p=='/api/room' or p=='/qr.svg' or p=='/api/gallery' or p=='/api/poster':
                with db() as c:
                    row=self.room(c,r)
                    if p=='/api/room':self.j({'join':self.base()+'/student?room='+r,'locked':bool(row['locked'])});return
                    if p=='/qr.svg':self.send(qr_svg(self.base()+'/student?room='+r),'image/svg+xml');return
                    if p=='/api/poster':
                        i=q.get('id',[''])[0]; x=c.execute('SELECT png FROM posters WHERE room=? AND id=?',(r,i)).fetchone()
                        if not x:raise Bad('Poster not found.',404)
                        self.send(x['png'],'image/png');return
                    teacher=hmac.compare_digest(row['admin'],digest(self.headers.get('X-Teacher-Token','')))
                    posters=[]
                    for a in c.execute('SELECT id,name,intent,updated FROM posters WHERE room=? ORDER BY updated DESC,id',(r,)):
                        v=dict(a)
                        if not teacher:v.pop('intent')
                        v['reviews']=[dict(b) for b in c.execute('SELECT noticed,techniques,clear,suggestion FROM reviews WHERE room=? AND poster=? ORDER BY updated DESC',(r,a['id']))];posters.append(v)
                    self.j({'posters':posters,'locked':bool(row['locked'])});return
            raise Bad('Not found.',404)
        except Bad as e:self.j({'error':e.msg},e.code)
        except (BrokenPipeError,ConnectionResetError):pass
    def do_POST(self):
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=4_500_000:raise Bad('Invalid request size.',413)
            if not self.headers.get('Content-Type','').startswith('application/json'):raise Bad('JSON required.',415)
            a=json.loads(self.rfile.read(n));p=urlparse(self.path).path
            if not isinstance(a,dict):raise Bad('Invalid request.')
            if p=='/api/create':
                if not hmac.compare_digest(str(a.get('password','')),PASSWORD):raise Bad('Incorrect teacher password.',403)
                with db() as c:
                    c.execute('BEGIN IMMEDIATE');clean(c)
                    if c.execute('SELECT count(*) FROM rooms').fetchone()[0]>=30:raise Bad('Too many active classrooms.',429)
                    r,t=token(),token();c.execute('INSERT INTO rooms(id,admin,created) VALUES(?,?,?)',(r,digest(t),now()))
                self.j({'room':r,'token':t,'join':self.base()+'/student?room='+r});return
            with db() as c:
                c.execute('BEGIN IMMEDIATE');r=a.get('room');row=self.room(c,r)
                if p in ('/api/lock','/api/delete','/api/remove'):
                    self.admin(row)
                    if p=='/api/lock':c.execute('UPDATE rooms SET locked=? WHERE id=?',(int(bool(a.get('locked'))),r))
                    elif p=='/api/delete':c.execute('DELETE FROM rooms WHERE id=?',(r,))
                    else:c.execute('DELETE FROM posters WHERE room=? AND id=?',(r,a.get('poster','')))
                elif p=='/api/submit':
                    if row['locked']:raise Bad('Submissions are closed. Ask your teacher to reopen them.',409)
                    client=a.get('client');name=a.get('name');intent=a.get('intent');raw=a.get('png')
                    if not ident(client) or not isinstance(name,str) or not 1<=len(name.strip())<=40 or intent not in INTENTS or not isinstance(raw,str) or not raw.startswith('data:image/png;base64,'):raise Bad('Invalid poster submission.')
                    i=digest(client)[:32]
                    if not c.execute('SELECT 1 FROM posters WHERE room=? AND id=?',(r,i)).fetchone() and c.execute('SELECT count(*) FROM posters WHERE room=?',(r,)).fetchone()[0]>=60:raise Bad('Class gallery is full.',429)
                    try:
                        b=base64.b64decode(raw.split(',',1)[1],validate=True)
                        with Image.open(io.BytesIO(b)) as im:
                            if im.format!='PNG' or im.size!=(1000,836):raise ValueError()
                            im.load();out=io.BytesIO();im.convert('RGB').save(out,format='PNG');b=out.getvalue()
                    except Exception:raise Bad('Invalid poster image.')
                    c.execute('INSERT INTO posters VALUES(?,?,?,?,?,?) ON CONFLICT(room,id) DO UPDATE SET name=excluded.name,intent=excluded.intent,png=excluded.png,updated=excluded.updated',(r,i,name.strip(),intent,b,time.time_ns()//1_000_000))
                elif p=='/api/review':
                    i=a.get('poster');reviewer=a.get('reviewer');noticed=a.get('noticed');tools=a.get('techniques');clear=a.get('clear');suggest=a.get('suggestion')
                    if not ident(i) or not ident(reviewer) or noticed not in INTENTS|{'Other / unclear'} or not isinstance(tools,list) or not 1<=len(tools)<=3 or any(x not in TOOLS for x in tools) or not isinstance(clear,bool) or not isinstance(suggest,str) or not 1<=len(suggest.strip())<=240:raise Bad('Complete all review fields.')
                    if not c.execute('SELECT 1 FROM posters WHERE room=? AND id=?',(r,i)).fetchone():raise Bad('Poster not found.',404)
                    k=digest(reviewer)[:32]
                    if not c.execute('SELECT 1 FROM reviews WHERE room=? AND poster=? AND reviewer=?',(r,i,k)).fetchone() and c.execute('SELECT count(*) FROM reviews WHERE room=?',(r,)).fetchone()[0]>=240:raise Bad('Review limit reached.',429)
                    c.execute('INSERT INTO reviews VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(room,poster,reviewer) DO UPDATE SET noticed=excluded.noticed,techniques=excluded.techniques,clear=excluded.clear,suggestion=excluded.suggestion,updated=excluded.updated',(r,i,k,noticed,', '.join(dict.fromkeys(tools)),int(clear),suggest.strip(),now()))
                else:raise Bad('Not found.',404)
            self.j({'ok':True})
        except Bad as e:self.j({'error':e.msg},e.code)
        except (TypeError,ValueError,KeyError,AttributeError):self.j({'error':'Invalid request.'},400)
        except sqlite3.Error:self.j({'error':'Storage busy. Please retry.'},503)
        except (BrokenPipeError,ConnectionResetError):pass
if __name__=='__main__':
    print(f'Poster Lab: http://localhost:{PORT}',flush=True)
    if not os.getenv('TEACHER_PASSWORD'):print('Local teacher password: '+PASSWORD,flush=True)
    ThreadingHTTPServer(('0.0.0.0',PORT),Handler).serve_forever()
