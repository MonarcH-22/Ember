import csv,calendar
from datetime import timedelta,date,datetime
from collections import Counter
from views import *

def bar(n,total,c):
    b=QProgressBar()
    b.setRange(0,1000)
    b.setValue(min(1000,round(1000*n/max(1,total))))
    b.setTextVisible(False)
    b.setStyleSheet('QProgressBar::chunk{border-radius:4px;background:'+c+'}')
    b.setFixedHeight(9)
    return b

class Bars(QWidget):
    def __init__(self,data,tags,c):
        super().__init__()
        self.data,self.tags,self.c=data,tags,c
        self.setFixedHeight(133)
        self.setMouseTracking(True)
    def mouseMoveEvent(self,event):
        i=min(len(self.tags)-1,int(event.position().x()*len(self.tags)/self.width()))
        QToolTip.showText(event.globalPosition().toPoint(),str(self.tags[i])+'  ·  '+duration(self.data[i]))
    def paintEvent(self,event):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w=self.width()/len(self.tags)
        for i,v in enumerate(self.data):
            h=86*v/max(1,max(self.data))
            box(p,i*w+w*.2,104-h,w*.6,max(2,h),3,self.c if v else '#51433c')
            text(p,QRectF(i*w,107,w,22),str(self.tags[i]),12)
            if len(self.tags)==7 and v:text(p,QRectF(i*w,84-h,w,19),duration(v),11)
        p.end()

def stats(host,l):
    e=host.e
    d=e.today
    monday=d-timedelta(days=d.weekday())
    first=d.replace(day=1)
    for title,n in [('Today',e.days[d]),('This week',sum(v for k,v in e.days.items() if monday<=k<=d)),('This month',sum(v for k,v in e.days.items() if first<=k<=d)),('Lifetime',sum(e.days.values()))]:
        l.addLayout(row(label(title,16),None,label(duration(n),17,accents[2])))
    l.addWidget(label('This week  ·  focus time',19))
    l.addWidget(Bars([e.days[monday+timedelta(days=i)] for i in range(7)],list(calendar.day_abbr),accents[0]))
    l.addWidget(label(first.strftime('%B %Y')+'  ·  daily activity',19))
    grid=QGridLayout()
    for i in range(calendar.monthrange(d.year,d.month)[1]):
        v=e.days[first+timedelta(days=i)]
        cell=label(str(i+1),13)
        cell.setAlignment(center)
        cell.setFixedHeight(29)
        cell.setToolTip(duration(v))
        cell.setStyleSheet('border-radius:5px;background:'+(['#302925','#554037','#805442','#aa664d','#ca8059'][0 if not v else min(4,1+int(v/1800))]))
        grid.addWidget(cell,(i+first.weekday())//7,(i+first.weekday())%7)
    l.addLayout(grid)
    a=QDateEdit(QDate(host.dates[0]))
    b=QDateEdit(QDate(host.dates[1]))
    for w in (a,b):
        w.setCalendarPopup(True)
        w.setDisplayFormat('dd MMM yyyy')
    def apply():
        if a.date()>b.date():return host.warn('Choose the earlier date first.')
        host.dates=(a.date().toPython(),b.date().toPython())
        host.page(1)
    data={}
    hours=Counter()
    subjects=Counter()
    names={i:(n,c) for i,n,c in e.db.execute('select id,name,color from subjects')}
    for day,h,sub,s,sid,task,m,t in e.parts:
        if host.dates[0]<=day<=host.dates[1]:
            hours[h]+=s
            subjects[sub]+=s
            rec=data.setdefault(sid,[datetime.fromtimestamp(t).strftime('%Y-%m-%d %H:%M'),names[sub][0],task,modes[m],0.])
            rec[4]+=s
    records=[x[:4]+[round(x[4],2)] for x in reversed(list(data.values()))]
    headers=['Start','Subject','Task','Mode','Seconds']
    def export():
        path=QFileDialog.getSaveFileName(host,'Export selection','Ember.csv','CSV (*.csv)')[0]
        if path:
            with open(path,'w',newline='',encoding='utf-8-sig') as f:
                writer=csv.writer(f)
                writer.writerow(headers)
                for rec in records:
                    writer.writerow(["'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v for v in rec])
    l.addWidget(label('Explore a date range',22))
    l.addLayout(row(a,label('to'),b,button('Apply',apply),None,button('Export CSV',export)))
    total=sum(subjects.values())
    count=sum(v for k,v in e.completed.items() if host.dates[0]<=k<=host.dates[1])
    l.addWidget(label(f'{duration(total)} studied     ·     {count} completed     ·     {duration(total/max(1,len(records)))} average'))
    for sub,v in subjects.most_common():
        n,c=names[sub]
        l.addLayout(row(label(n,14,c),None,label(f'{duration(v)}    {v/total:.0%}')))
        l.addWidget(bar(v,total,c))
    l.addWidget(label('Focus by hour',18))
    l.addWidget(Bars([hours[i] for i in range(24)],list(range(24)),accents[1]))
    l.addWidget(label('Session history',18))
    table=QTableWidget(len(records),5)
    table.setHorizontalHeaderLabels(headers[:-1]+['Duration'])
    table.setEditTriggers(QAbstractItemView.NoEditTriggers)
    table.verticalHeader().hide()
    table.setMinimumHeight(235)
    for i,rec in enumerate(records):
        for j,v in enumerate(rec[:-1]+[duration(rec[-1])]):table.setItem(i,j,QTableWidgetItem(v))
    table.resizeColumnsToContents()
    table.horizontalHeader().setStretchLastSection(True)
    l.addWidget(table)
    if not records:l.addWidget(label('No focus time in this date range.'))

def progress(host,l):
    e=host.e
    rank=next(r for k,r in [(100,'Monarch'),(70,'S Rank'),(50,'A Rank'),(35,'B Rank'),(20,'C Rank'),(10,'D Rank'),(1,'E Rank')] if e.lv>=k)
    l.addLayout(row(label(f'Level {e.lv}    ·    {rank}',26,accents[2]),None,label(f'{e.xp} XP total')))
    b=bar(0,1,accents[2])
    l.addWidget(b)
    anim=QPropertyAnimation(b,b'value',b)
    anim.setDuration(850)
    anim.setStartValue(0)
    anim.setEndValue(round(1000*e.x/e.need))
    anim.start()
    l.addWidget(label(f'{e.x} / {e.need} XP     ·     {e.need-e.x} to the next level'))
    l.addWidget(label('Today’s quests',20))
    for name,n,goal in [('Focus minutes',int(e.days[e.today]/60),e.p['goal']),('Finish a set',e.completed[e.today],4),('Study for ten minutes',int(e.days[e.today]/60),10)]:
        l.addLayout(row(label(name),None,label('✓ Done' if n>=goal else f'{n} / {goal}')))
        l.addWidget(bar(n,goal,accents[1]))
    l.addWidget(label('Personal records',20))
    l.addWidget(label(f'{e.current} day streak    ·    {e.best} longest    ·    {duration(max(e.days.values(),default=0))} best day'))
    l.addWidget(label('Badges',20))
    for ok,n in zip(e.progress['badges'],['First spark  ·  1 XP','Steady paws  ·  4 Pomodoros','Goal keeper  ·  hit a daily goal','Seven suns  ·  one week streak','Old friend  ·  level 5']):
        l.addWidget(label(('◆   ' if ok else '◇   ')+n,15,accents[2] if ok else '#ab9889'))
    l.addWidget(label('Companion & accents',20))
    l.addWidget(label('Mochi   ·   '+['Ginger kitten','Honey tabby','Silver companion'][min(2,e.lv//5)]+'     ·     New coats at levels 5 and 10'))
    for i,(name,lv) in enumerate(zip(['Terracotta','Sage','Gold'],[1,3,7])):
        def setcolor(i=i):
            e.p['accent']=i
            e.save()
            host.page(2)
        btn=button(name+('   ✓' if e.p['accent']==i else '' if e.lv>=lv else f'   ·   Level {lv}'),setcolor)
        btn.setEnabled(e.lv>=lv)
        l.addWidget(btn)

