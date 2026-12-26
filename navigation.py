"""Animated app navigation anchored to the Ember header."""
from PySide6.QtCore import Qt,QEvent,QTimer,QVariantAnimation,QEasingCurve,QSize
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication,QFrame,QPushButton,QVBoxLayout,QWidget
from views import assets,navicon

class Navigation(QWidget):
    def __init__(self, host, pages):
        super().__init__(host)
        self.host=host
        self.pages=pages
        self.setFixedSize(232,60)
        self.trigger=QPushButton(self)
        self.trigger.setObjectName('menuTrigger')
        self.trigger.setGeometry(8,6,218,48)
        self.trigger.setIcon(QIcon(str(assets/'ember.ico')))
        self.trigger.setIconSize(QSize(32,32))
        self.trigger.setCursor(Qt.PointingHandCursor)
        self.trigger.setMouseTracking(True)
        self.setMouseTracking(True)
        self.trigger.setAccessibleName('Open navigation')
        self.trigger.clicked.connect(self.activate)
        self.panel=QFrame(host)
        self.panel.setObjectName('menuSurface')
        self.panel.setAttribute(Qt.WA_StyledBackground)
        self.panel.setFixedWidth(218)
        self.panel.hide()
        # Clip a fixed-size list so items stay aligned during the reveal.
        body=QWidget(self.panel)
        body.setObjectName('menuBody')
        layout=QVBoxLayout(body)
        layout.setContentsMargins(7,7,7,7)
        layout.setSpacing(3)
        self.buttons=[]
        for i,name in enumerate(pages):
            item=QPushButton(navicon(i),'   '+name,body)
            item.setObjectName('nav')
            item.setIconSize(QSize(20,20))
            item.setFixedHeight(42)
            item.setCursor(Qt.PointingHandCursor)
            item.setCheckable(True)
            item.clicked.connect(lambda checked=False,i=i:self.choose(i))
            self.buttons.append(item)
            layout.addWidget(item)
        self.full_height=14+42*len(pages)+3*(len(pages)-1)
        body.setGeometry(0,0,218,self.full_height)
        self.panel.setFixedHeight(0)
        self.animation=QVariantAnimation(self)
        self.animation.valueChanged.connect(self.panel.setFixedHeight)
        self.animation.setEasingCurve(QEasingCurve.OutCubic)
        self.animation.finished.connect(self.settled)
        self.close_timer=QTimer(self)
        self.close_timer.setSingleShot(True)
        self.close_timer.setInterval(280)
        self.close_timer.timeout.connect(lambda:self.reveal(False))
        self.opened=False
        self.latched=False
        self.current=0
        QApplication.instance().installEventFilter(self)

    def select(self,index):
        self.current=index
        for i,item in enumerate(self.buttons):
            item.setChecked(i==index)
        self.trigger.setText('  Ember   /   '+self.pages[index]+'   ⌄')

    def reveal(self,opened):
        self.close_timer.stop()
        if not opened:self.latched=False
        if opened==self.opened:return
        self.opened=opened
        self.animation.stop()
        if opened:
            self.panel.move(self.mapTo(self.host,self.trigger.geometry().bottomLeft()).x(),
                            self.mapTo(self.host,self.trigger.geometry().bottomLeft()).y()+2)
            self.panel.show()
            self.panel.raise_()
        self.animation.setStartValue(self.panel.height())
        self.animation.setEndValue(self.full_height if opened else 0)
        self.animation.setDuration(210 if opened else 145)


        self.animation.start()

    def settled(self):
        if not self.opened:self.panel.hide()

    def activate(self):
        if self.latched:self.reveal(False)
        else:
            self.latched=True
            self.reveal(True)

    def choose(self,index):
        self.host.page(index)
        self.trigger.setFocus(Qt.OtherFocusReason)
        self.reveal(False)

    def eventFilter(self,widget,event):
        if not isinstance(widget,QWidget):return False
        kind=event.type()
        inside=widget in (self,self.panel) or self.isAncestorOf(widget) or self.panel.isAncestorOf(widget)
        if kind in (QEvent.Enter,QEvent.MouseMove) and inside:
            self.close_timer.stop()
            if widget in (self,self.trigger):self.reveal(True)
        elif kind==QEvent.Leave and widget in (self,self.panel) and not self.latched:
            self.close_timer.start()
        elif kind==QEvent.MouseButtonPress and self.opened and not inside:self.reveal(False)
        elif kind==QEvent.WindowDeactivate and widget==self.host:self.reveal(False)
        elif kind==QEvent.KeyPress:
            key=event.key()
            if self.opened and key==Qt.Key_Escape:
                self.reveal(False)
                self.trigger.setFocus()
                return True
            if inside and key in (Qt.Key_Down,Qt.Key_Up):
                self.latched=True
                self.reveal(True)
                i=self.buttons.index(widget) if widget in self.buttons else self.current
                if widget in self.buttons:i=(i+(1 if key==Qt.Key_Down else -1))%len(self.buttons)
                self.buttons[i].setFocus()
                return True
            if widget is self.trigger and key in (Qt.Key_Return,Qt.Key_Enter):
                self.activate()
                return True
        return False


