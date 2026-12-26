"""Transactional focus ledger. Store active intervals, never idle wall time."""
import ctypes, sqlite3, json, time, uuid
from datetime import datetime, date, timedelta
from collections import Counter

names='Operating Systems|Data Structures|Electrical Machines|Control Systems|Artificial Intelligence|Mathematics|Personal Projects|General Study'.split('|')
colors='d68c6a a3b18a e9b872 85b6bf bc9acf db9297 9ba8e0 d6bc98'.split()
modes=['Focus','Short break','Long break','Stopwatch']
def awake():
    t=ctypes.c_ulonglong()
    if not ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(t)):
        raise ctypes.WinError()
    return t.value/1e7

def level(x):
    n=1
    while x>=75+25*n:
        x-=75+25*n
        n+=1
    return n,x,75+25*n

def streak(days,today):
    prev=None
    best=current=bonus=0
    for d in sorted(days):
        current=current+1 if prev and (d-prev).days==1 else 1
        best=max(best,current)
        bonus+=50*(current%7==0)
        prev=d
    return (current if prev and (today-prev).days<=1 else 0),best,bonus

class Engine:
    def __init__(self,path):
        self.db=db=sqlite3.connect(path)
        db.executescript("""
        CREATE TABLE IF NOT EXISTS subjects(id INTEGER PRIMARY KEY,name TEXT UNIQUE COLLATE NOCASE,color TEXT,hidden INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS state(k TEXT PRIMARY KEY,v TEXT);
        CREATE TABLE IF NOT EXISTS spans(sid TEXT,start REAL,seconds REAL,subject INTEGER,task TEXT,done INTEGER,mode INTEGER);
        CREATE TABLE IF NOT EXISTS goals(day TEXT PRIMARY KEY);
        """)
        if not db.execute('select count(*) from subjects').fetchone()[0]:
            db.executemany('insert into subjects(name,color) values (?,?)',zip(names,['#'+c for c in colors]))
        self.p=dict(name='Varsh',minutes=[25,5,15],goal=120,auto=False,theme=0,style=1,size=100,opacity=94,snap=True,pos=None,
                    volumes=[0]*5,mute=False,keys=['Ctrl+Alt+'+x for x in ['Space','F','M','C']],presets={},accent=0,tray=True)
        self.p.update(self.get('prefs',{}))
        self.cycle=0
        self.subject=1
        self.task=''
        self.new(0)
        self.__dict__.update(self.get('timer',{}))
        self.running=False
        self.refresh()
        self.save()

    def get(self,k,default):
        row=self.db.execute('select v from state where k=?',(k,)).fetchone()
        return json.loads(row[0]) if row else default

    def save(self):
        timer={k:getattr(self,k) for k in 'cycle subject task mode sid elapsed limit'.split()}
        self.db.executemany('replace into state values (?,?)',[(k,json.dumps(v)) for k,v in [('prefs',self.p),('timer',timer),('progress',self.progress)]])
        self.db.commit()

    def new(self,m):
        self.mode=m
        self.sid=uuid.uuid4().hex
        self.elapsed=0.
        self.limit=self.p['minutes'][m]*60 if m<3 else 0
        self.running=False

    def start(self):
        self.anchor=awake()
        self.wall=time.time()
        self.running=True
        self.save()

    def value(self):
        v=self.elapsed+(awake()-self.anchor if self.running else 0)
        return min(self.limit,v) if self.limit else v

    def checkpoint(self,stop=False):
        if not self.running:return False
        now=awake()
        delta=now-self.anchor
        wall=time.time()
        if wall-self.wall-delta>3 and delta<10:
            self.wall=wall-delta
        end=self.limit>0 and delta>=self.limit-self.elapsed
        if end:delta=self.limit-self.elapsed
        if self.mode in (0,3) and delta>0:
            self.db.execute('insert into spans values(?,?,?,?,?,?,?)',(self.sid,self.wall,delta,self.subject,self.task,int(end),self.mode))
        self.elapsed+=delta
        self.anchor,self.wall=now,wall
        if end:self.advance(True)
        elif stop:self.running=False
        self.refresh()
        self.save()
        return end

    def advance(self,done=False):
        if self.mode==0 and done:self.cycle+=1
        self.new((2 if done and self.cycle%4==0 else 1) if self.mode==0 else (3 if self.mode==3 else 0))
        if done and self.p['auto']:self.start_after_transition()
    def start_after_transition(self):
        self.anchor,self.wall,self.running=awake(),time.time(),True

    def refresh(self):
        self.today=date.today()
        if not hasattr(self,'cursor'):
            self.days=Counter()
            self.completed=Counter()
            self.parts=[]
            self.cursor=0
        for rid,sid,t,s,sub,task,done,m in self.db.execute('select rowid,* from spans where rowid>? order by rowid',(self.cursor,)):
            self.cursor=rid
            while s>1e-7:
                dt=datetime.fromtimestamp(t)
                length=min(s,3600-dt.minute*60-dt.second-dt.microsecond/1e6)
                d=dt.date()
                self.days[d]+=length
                if self.parts and self.parts[-1][4]==sid and self.parts[-1][:2]==(d,dt.hour):
                    last=self.parts[-1]
                    self.parts[-1]=(d,dt.hour,sub,length+last[3],sid,task,m,last[-1])
                else:
                    self.parts.append((d,dt.hour,sub,length,sid,task,m,t))
                if done and length>=s:self.completed[d]+=1
                t+=length
                s-=length
        self.current,self.best,bonus=streak([d for d,v in self.days.items() if v>=60],self.today)
        d=self.today
        if self.days[d]+1e-6>=60*self.p['goal']:
            self.db.execute('insert or ignore into goals values(?)',(d.isoformat(),))
        self.goals=self.db.execute('select count(*) from goals').fetchone()[0]
        self.xp=int((sum(self.days.values())+1e-5)//60)+5*sum(self.completed.values())+25*self.goals+bonus
        self.lv,self.x,self.need=level(self.xp)
        self.progress=dict(level=self.lv,xp=self.xp,current=self.current,best=self.best,
                           badges=[self.xp>0,sum(self.completed.values())>=4,self.goals>0,self.best>=7,self.lv>=5])

