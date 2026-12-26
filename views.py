from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
from pathlib import Path
import math,time
from engine import modes
assets=Path(__file__).resolve().parent/'assets'
center=Qt.AlignCenter
cream='#F5E6D3'
accents=['#D68C6A','#A3B18A','#E9B872']
themes=['Rainy Evening','Cozy Fireplace','Midnight Library','Morning Sunshine']
def button(text,call,tip=''):
    b=QPushButton(text)
    b.setCursor(Qt.PointingHandCursor)
    b.clicked.connect(lambda:call())
    b.setToolTip(tip)
    return b
def row(*items):
    h=QHBoxLayout()
    for w in items:
        if w is None:h.addStretch()
        else:h.addWidget(w)
    return h
def label(text,size=14,color=cream):
    w=QLabel(text)
    w.setTextFormat(Qt.PlainText)
    w.setStyleSheet(f'font-size:{size}px;color:{color};background:transparent')
    return w
def clock(e):
    n=math.ceil(e.limit-e.value()) if e.limit else int(e.value())
    return (f'{n//3600}:' if n>=3600 else '')+f'{n//60%60:02}:{n%60:02}'
def duration(s):
    return f'{int(s)//3600}h {int(s)//60%60:02}m' if s>=3600 else f'{int(s)//60}m {int(s)%60:02}s'
def text(p,r,s,size,color=cream):
    f=QFont('Segoe UI')
    f.setPixelSize(size)
    p.setFont(f)
    p.setPen(QColor(color))
    p.drawText(r,center,s)
def box(p,x,y,w,h,r,c):
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(c))
    p.drawRoundedRect(QRectF(x,y,w,h),r,r)

def navicon(i):
    img=QPixmap(48,48)
    img.fill(Qt.transparent)
    p=QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(QPen(QColor('#e2bea1'),3,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
    if i==0:
        p.drawEllipse(5,5,38,38)
        p.drawPolyline(QPolygon([QPoint(24,13),QPoint(24,24),QPoint(32,29)]))
    elif i==1:
        for x,y in [(9,27),(23,8),(37,17)]:p.drawRoundedRect(x-3,y,6,41-y,2,2)
    elif i==2:
        p.drawPolygon(QPolygon([QPoint(x,y) for x,y in [(24,3),(30,17),(44,23),(30,29),(24,44),(18,29),(4,23),(18,17)]]))
    elif i==3:
        p.drawRoundedRect(5,8,38,32,4,4)
        p.drawLine(24,8,24,40)
    else:
        for y,x in [(11,16),(24,33),(37,20)]:
            p.drawLine(5,y,x-4,y)
            p.drawLine(x+4,y,43,y)
            p.drawEllipse(x-4,y-4,8,8)
    p.end()
    return QIcon(img)

class Room(QWidget):
    def __init__(self,host):
        super().__init__()
        self.host=host
        self.art=QPixmap(str(assets/'rooms.png'))
        self.key=None
    def animate(self):
        w,h=self.width(),self.height()
        # Only the rainy pane, motes beside the lamp and sleeping cat move.
        dirty=QRegion(QRect(int(w*.68)-4,0,int(w*.14)+10,h))
        dirty+=QRect(int(w*.24)-12,int(h*.895)-56,105,66)
        if self.host.e.p['theme']==0:
            dirty+=QRect(0,0,int(w*.11)+4,int(h*.82)+14)
        self.update(dirty)
    def paintEvent(self,event):
        p=QPainter(self)
        w,h=self.width(),self.height()
        e=self.host.e
        i=e.p['theme']
        key=(w,h,i)
        if key!=self.key:
            self.bg=self.art.copy(i%2*768+2,i//2*512+2,764,508).scaled(w,h,Qt.IgnoreAspectRatio,Qt.SmoothTransformation)
            self.key=key
        p.drawPixmap(0,0,self.bg)
        p.setRenderHint(QPainter.Antialiasing)
        t=time.monotonic()
        if i==0:
            p.setPen(QColor(150,182,220,62))
            for j in range(40):
                x=int(w*(.017+.091*((j*37)%41)/41))
                y=int((j*137+t*(135+j%7*15))%(h*.82))
                p.drawLine(x,y,x-1,y+11)
        for j in range(24):
            x=w*(.68+.14*((j*137)%101)/101)+3*math.sin(t*.37+j)
            y=(h*j*.381-t*4)%h
            box(p,x,y,2,2,1,QColor(254,214,153,int(54+42*math.sin(j+t))))
        p.translate(w*.24,h*.895)
        p.scale(.85,.85)
        fur=['#b9764c','#d4ab78','#beb4a5'][min(2,e.lv//5)]
        box(p,-9,-5,106,11,5,'#231915')
        box(p,20,-34+2*math.sin(t*2),69,35-2*math.sin(t*2),17,fur)
        for x in (0,26):
            p.setBrush(QColor(fur))
            p.drawPolygon(QPolygon([QPoint(x,-16),QPoint(x+2,-37),QPoint(x+18,-22)]))
        box(p,0,-28,44,29,14,fur)
        box(p,30,-9,51,11,5,'#e6bb90')
        p.setPen(QPen(QColor('#482b25'),2))
        for x in (8,26):p.drawArc(x,-20,10,9,180*16,180*16)
        p.drawLine(20,-9,23,-9)
        text(p,QRect(-10,-58+int(3*math.sin(t)),20,20),'z',15,'#b69680')
        p.end()

class Dial(QWidget):
    def __init__(self,e):
        super().__init__()
        self.e=e
        self.setFixedSize(286,286)
    def paintEvent(self,event):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        e=self.e
        c=accents[e.p['accent']]
        gradient=QRadialGradient(120,78,215)
        gradient.setColorAt(0,QColor(66,46,43,222))
        gradient.setColorAt(1,QColor(22,18,22,236))
        p.setPen(Qt.NoPen)
        p.setBrush(gradient)
        p.drawEllipse(QRectF(4,4,278,278))
        r=QRectF(8,8,270,270)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor('#61483d'),1.3))
        p.drawEllipse(r)
        p.save()
        p.translate(143,143)
        for mark in range(60):
            major=mark%5==0
            p.setPen(QPen(QColor('#c7a389' if major else '#695246'),1.5 if major else 1))
            p.drawLine(0,-125,0,-118 if major else -122)
            p.rotate(6)
        p.restore()
        v=e.value()/e.limit if e.limit else e.value()%60/60
        p.setPen(QPen(QColor(c),3,Qt.SolidLine,Qt.RoundCap))
        p.drawArc(r,90*16,-int(5760*v))
        angle=v*2*math.pi
        x,y=143+135*math.sin(angle),143-135*math.cos(angle)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(c))
        p.drawEllipse(QPointF(x,y),4,4)
        text(p,QRect(0,55,286,38),'  '.join(modes[e.mode].upper()),13,c)
        s=clock(e)
        text(p,QRect(0,87,286,96),s,68 if len(s)<6 else 45)
        text(p,QRect(0,191,286,30),f'{e.completed[e.today]}  completed today',14,'#ceb9a5')
        p.end()

class Pill(QWidget):
    def __init__(self,host):
        super().__init__(None,Qt.Tool|Qt.FramelessWindowHint|Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.host=host
        self.hover=False
        self.drag=None
        self.through=False
        self.buttons=[button(s,f,h) for s,f,h in [('▶',host.toggle,'Start or pause'),('↺',host.reset,'Reset'),('↗',host.open,'Show Ember')]]
        for b in self.buttons:
            b.setParent(self)
            b.setStyleSheet('QPushButton{border:none;padding:0;background:transparent;font:16px "Segoe UI Symbol"} QPushButton:hover{background:#61463b}')
        self.reveal=0.
        self.motion=QVariantAnimation(self)
        self.motion.setEasingCurve(QEasingCurve.OutCubic)
        self.motion.valueChanged.connect(self.frame)
        self.cursor_pos=QCursor.pos()
        self.activity=time.monotonic()
        self.watch=QTimer(self)
        self.watch.setInterval(70)
        self.watch.timeout.connect(self.poll)
        self.configure()
        QApplication.instance().screenRemoved.connect(lambda *_:QTimer.singleShot(200,self.clamp))
        QApplication.instance().screenAdded.connect(lambda *_:self.clamp())
    def configure(self):
        q=self.host.e.p
        self.scale=q['size']/100
        self.styleid=q['style']
        self.diameter=[128,150,180][self.styleid]
        side=round(self.diameter*self.scale)
        self.setFixedSize(side,side)
        if q['pos']:self.move(*q['pos'])
        else:self.move(QApplication.primaryScreen().availableGeometry().topRight()-QPoint(self.width()+24,-28))
        self.clamp()
        self.sync()
    def clamp(self):
        r=self.frameGeometry()
        screen=max(QApplication.screens(),key=lambda s:max(0,s.availableGeometry().intersected(r).width())*max(0,s.availableGeometry().intersected(r).height()))
        g=screen.availableGeometry()
        def coord(n,a,b):
            if self.host.e.p['snap']:
                if abs(n-a)<14:return a
                if abs(n-b)<14:return b
            return max(a,min(b,n))
        self.move(coord(self.x(),g.left(),g.right()-self.width()+1),coord(self.y(),g.top(),g.bottom()-self.height()+1))
        self.host.e.p['pos']=[self.x(),self.y()]
    def passthrough(self,on):
        visible=self.isVisible()
        self.through=on
        self.setWindowFlag(Qt.WindowTransparentForInput,on)
        if visible:self.show()
        self.set_reveal(False)
        self.sync()
    def showEvent(self,event):
        self.watch.start()
        self.activity=time.monotonic()
        super().showEvent(event)
    def hideEvent(self,event):
        self.watch.stop()
        self.motion.stop()
        self.hover=False
        self.frame(0.)
        super().hideEvent(event)
    def poll(self):
        pos=QCursor.pos()
        now=time.monotonic()
        if pos!=self.cursor_pos:
            self.cursor_pos=pos
            self.activity=now
        local=self.mapFromGlobal(pos)-self.rect().center()
        inside=local.x()**2+local.y()**2<(self.width()/2)**2
        self.set_reveal(not self.through and inside and (self.drag is not None or now-self.activity<1.6))
    def set_reveal(self,on):
        if on==self.hover:return
        self.hover=on
        self.motion.stop()
        self.motion.setStartValue(self.reveal)
        self.motion.setEndValue(float(on))
        self.motion.setDuration(170 if on else 350)
        self.motion.start()
    def frame(self,value):
        self.reveal=float(value)
        for b in self.buttons:b.setVisible(self.reveal>.72)
        self.update()
    def sync(self):
        self.buttons[0].setText('Ⅱ' if self.host.e.running else '▶')
        size=round(28*self.scale)
        for i,b in enumerate(self.buttons):
            b.setGeometry(round(self.width()/2+(i-1)*size-size/2),round(self.height()*.62),size,size)
            b.setVisible(self.reveal>.72)
        self.update()
    def enterEvent(self,event):
        self.activity=time.monotonic()
        self.poll()
    def leaveEvent(self,event):
        if self.drag is None:self.set_reveal(False)
    def mousePressEvent(self,event):self.drag=event.globalPosition().toPoint()-self.pos()
    def mouseMoveEvent(self,event):
        if self.drag is not None:self.move(event.globalPosition().toPoint()-self.drag)
    def mouseReleaseEvent(self,event):
        self.drag=None
        self.clamp()
        self.host.e.save()
    def mouseDoubleClickEvent(self,event):
        self.drag=None
        self.host.open()
    def paintEvent(self,event):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        s=self.scale
        p.scale(s,s)
        w,h=round(self.width()/s),round(self.height()/s)
        e=self.host.e
        c=accents[e.p['accent']] if e.mode in (0,3) else '#a3b18a'
        p.setOpacity(self.reveal*e.p['opacity']/100)
        gradient=QLinearGradient(0,0,w,h)
        gradient.setColorAt(0,QColor('#493530'))
        gradient.setColorAt(1,QColor('#201c23'))
        p.setPen(QPen(QColor('#936e55'),1))
        p.setBrush(gradient)
        p.drawEllipse(QRectF(2,2,w-4,h-4))
        if self.styleid>0:
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(QColor('#57443d'),2))
            ring=QRectF(8,8,w-16,h-16)
            p.drawEllipse(ring)
            p.setPen(QPen(QColor(c),2,Qt.SolidLine,Qt.RoundCap))
            progress=e.value()/e.limit if e.limit else e.value()%60/60
            p.drawArc(ring,90*16,-round(progress*5760))
        if self.styleid==2:
            name=self.host.subject.currentText() if e.mode in (0,3) else modes[e.mode]
            text(p,QRectF(19,h*.20,w-38,24),p.fontMetrics().elidedText(name,Qt.ElideRight,w-45),12,c)
        p.setOpacity(1.)
        value=clock(e)
        font=QFont('Segoe UI')
        font.setWeight(QFont.DemiBold)
        font.setPixelSize(min(38,int((w-24)/(len(value)*.64))))
        digits=QPainterPath()
        digits.addText(0,0,font,value)
        bounds=digits.boundingRect()
        digits.translate(w/2-bounds.center().x(),h/2-bounds.center().y())
        p.setPen(QPen(QColor(27,20,22,240),2.4,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
        p.setBrush(QColor(cream))
        p.drawPath(digits)
        p.fillPath(digits,QColor(cream))
        p.end()
