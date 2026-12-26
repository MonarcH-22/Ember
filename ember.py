"""Ember – Focus Companion. All state changes occur on the GUI thread."""
import logging,os,sys,tempfile,traceback
from datetime import date,timedelta
from PySide6.QtMultimedia import QSoundEffect
from views import *
from engine import Engine,awake
import reports,settings,windows
from navigation import Navigation

style="""
QWidget {background:#201C1A;color:#F5E6D3;font:15px "Segoe UI"}
QLabel,QCheckBox {background:transparent}
QPushButton,QComboBox,QLineEdit,QSpinBox,QDateEdit,QKeySequenceEdit {background:#302925;padding:9px 13px;border:1px solid #43372f;border-radius:10px}
QPushButton:hover,QPushButton:checked {background:#49362d;color:#f5ca9e}
QPushButton:disabled,QComboBox:disabled,QLineEdit:disabled {color:#af9e90}
QWidget#toolbar {background:#241e1c;border-bottom:1px solid #45372e}
QPushButton#menuTrigger {text-align:left;background:#302622;color:#f2cead;font-weight:600;border:1px solid #584034;border-radius:13px;padding:4px 10px}
QPushButton#menuTrigger:hover,QPushButton#menuTrigger:focus {border-color:#bf8c68}
QFrame#menuSurface {background:#302722;border:1px solid #725340;border-radius:12px}
QWidget#menuBody {background:transparent}
QPushButton#nav:focus {border:1px solid #ad856c}
QPushButton#nav {text-align:left;padding:13px 14px;border:none;background:transparent}
QPushButton#nav:checked,QPushButton#nav:hover {background:#402f29}
QSpinBox::up-button,QSpinBox::down-button {width:20px;background:#594337;border-radius:3px}
QSpinBox::up-arrow {image:none;border-left:4px solid transparent;border-right:4px solid transparent;border-bottom:5px solid #f5e6d3;width:0;height:0}
QSpinBox::down-arrow {image:none;border-left:4px solid transparent;border-right:4px solid transparent;border-top:5px solid #f5e6d3;width:0;height:0}
QPushButton#start {background:#D68C6A;color:#241815;font:bold 17px "Segoe UI";border-radius:20px;padding:11px 32px}
QPushButton#start:hover {background:#edaa84}
QProgressBar {background:#413630;border:none;border-radius:4px}
QProgressBar::chunk {background:#A3B18A;border-radius:4px}
QScrollArea,QTableWidget {border:none}
QTableWidget {gridline-color:#453a34}
QHeaderView::section {padding:6px;background:#382f29;border:none}
QScrollBar:vertical {width:10px;background:#201c1a}
QScrollBar::handle:vertical {background:#55473f;border-radius:4px;min-height:24px}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {height:0}
QMenu::item {padding:8px 22px}
QMenu::item:selected {background:#534037}
QToolTip {background:#302925;color:#f5e6d3;padding:5px}
"""
class Ember(QWidget):
    def __init__(self,path):
        super().__init__()
        self.path=path
        self.e=e=Engine(path)
        self.restored=False
        self.dates=(date.today()-timedelta(days=29),date.today())
        self.setWindowTitle('Ember – Focus Companion')
        self.resize(1100,760)
        self.setMinimumSize(910,630)
        root=QVBoxLayout(self)
        root.setContentsMargins(0,0,0,0)
        root.setSpacing(0)
        header=QWidget()
        header.setObjectName('toolbar')
        header.setFixedHeight(64)
        root.addWidget(header)
        tools=QHBoxLayout(header)
        tools.setContentsMargins(8,0,18,0)
        tools.setSpacing(14)
        self.pages=['Focus','Statistics','Progress','Subjects','Settings']
        self.navigation=Navigation(self,self.pages)
        tools.addWidget(self.navigation)
        tools.addStretch()
        self.person=label('',15)
        self.goal=label('',12,'#cdb9a8')
        self.meter=reports.bar(0,1,accents[1])
        self.meter.setFixedSize(108,4)
        tools.addWidget(self.person)
        summary=QVBoxLayout()
        summary.setSpacing(3)
        summary.addStretch()
        summary.addWidget(self.goal)
        summary.addWidget(self.meter)
        summary.addStretch()
        tools.addLayout(summary)
        tools.addWidget(button('Float timer',self.floating,'Show or hide the floating timer'))
        self.stack=QStackedWidget()
        root.addWidget(self.stack)
        self.room=Room(self)
        self.stack.addWidget(self.room)
        self.scroll=QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.stack.addWidget(self.scroll)
        main=QVBoxLayout(self.room)
        main.setSpacing(14)
        main.addStretch(2)
        self.mode=QComboBox()
        self.mode.addItems(modes)
        self.mode.activated.connect(self.change)
        self.dial=Dial(e)
        self.subject=QComboBox()
        self.subject.setFixedWidth(226)
        self.reload()
        self.subject.currentIndexChanged.connect(self.details)
        self.task=QLineEdit(e.task)
        self.task.setFixedWidth(198)
        self.task.setMaxLength(140)
        self.task.setPlaceholderText('Optional task')
        self.task.textEdited.connect(self.details)
        self.play=button('Start',self.toggle)
        self.play.setObjectName('start')
        self.play.setMinimumWidth(156)
        self.skip=button('Skip',self.next)
        main.addWidget(self.mode,0,center)
        main.addWidget(self.dial,0,center)
        main.addLayout(row(None,self.subject,self.task,None))
        main.addLayout(row(None,button('Reset',self.reset),self.play,self.skip,None))
        main.addStretch(4)
        self.pill=Pill(self)
        self.sounds=[]
        for i in range(6):
            sound=QSoundEffect(self)
            sound.setLoopCount(1 if i==5 else QSoundEffect.Infinite.value)
            sound.setSource(QUrl.fromLocalFile(str(assets/f'{i}.wav')))
            self.sounds.append(sound)
        self.mix()
        self.tray=QSystemTrayIcon(self.windowIcon(),self)
        self.menu=QMenu(self)
        for name,fn in [('Open Ember',self.open),('Start / pause',self.toggle),('Floating timer',self.floating),('Disable click-through',lambda:self.pill.passthrough(False)),('Quit',QApplication.quit)]:
            self.menu.addAction(name,fn)
        self.tray.setContextMenu(self.menu)
        self.tray.activated.connect(lambda why:self.open() if why==QSystemTrayIcon.Trigger else None)
        self.tray.show()
        self.keys=windows.Keys(self)
        errors=self.keys.register(e.p['keys'])
        if errors:self.tray.showMessage('Shortcuts unavailable','Change in Settings  ·  '+', '.join(errors))
        self.page(0)
        self.sync()
        self.timer=QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.setTimerType(Qt.PreciseTimer)
        self.timer.start(16)
        self.last=0
        self.reportTime=awake()
        QApplication.instance().aboutToQuit.connect(self.finish)
    def mix(self):
        q=self.e.p
        for sound,v in zip(self.sounds,q['volumes']+[65]):
            sound.setVolume(0 if q['mute'] else v/100)
            if sound==self.sounds[-1]:continue
            if v and not q['mute']:
                if not sound.isPlaying():sound.play()
            else:sound.stop()
    def reload(self):
        self.subject.blockSignals(True)
        self.subject.clear()
        for i,n,c in self.e.db.execute('select id,name,color from subjects where hidden=0'):
            pic=QPixmap(12,12)
            pic.fill(QColor(c))
            self.subject.addItem(QIcon(pic),n,i)
        self.subject.setCurrentIndex(max(0,self.subject.findData(self.e.subject)))
        self.subject.blockSignals(False)
        self.e.subject=self.subject.currentData()
        self.e.save()
    def details(self,*args):
        self.e.subject=self.subject.currentData()
        self.e.task=self.task.text()
        self.e.save()
    def page(self,i):
        self.index=i
        self.navigation.select(i)
        self.stack.setCurrentIndex(int(bool(i)))
        if i in (1,2) and self.e.running:self.commit()
        if i:
            pane=QWidget()
            l=QVBoxLayout(pane)
            l.setContentsMargins(38,29,38,40)
            l.setSpacing(17)
            l.addWidget(label(self.pages[i],30))
            [reports.stats,reports.progress,settings.subjects,settings.settings][i-1](self,l)
            l.addStretch()
            self.scroll.setWidget(pane)
            self.scroll.verticalScrollBar().setValue(0)
    def warn(self,s):QMessageBox.information(self,'Ember',s)
    def sync(self):
        e=self.e
        self.mode.setCurrentIndex(e.mode)
        self.play.setText('Pause' if e.running else 'Resume' if e.elapsed else 'Start')
        self.skip.setText('Finish' if e.mode==3 else 'Skip')
        for w in [self.subject,self.task,self.mode]:w.setEnabled(not (e.running or e.elapsed))
        self.person.setText(self.person.fontMetrics().elidedText(e.p['name'],Qt.ElideRight,154))
        self.goal.setText(f"{int(e.days[e.today]//60)} / {e.p['goal']} min today")
        self.meter.setValue(min(1000,int(e.days[e.today]*1000/(60*e.p['goal']))))
        self.dial.update()
        self.pill.sync()
    def toggle(self):
        if self.e.running:self.commit(True)
        else:self.e.start()
        self.sync()
    def change(self,i):
        self.e.new(i)
        self.e.save()
        self.sync()
    def reset(self):
        if not self.commit(True):self.change(self.e.mode)
    def next(self):
        if not self.commit(True):
            self.e.advance()
            self.e.save()
            self.sync()
    def commit(self,stop=False):
        e=self.e
        old,lv=e.mode,e.lv
        done=e.checkpoint(stop)
        if done:
            if not e.p['mute']:self.sounds[-1].play()
            self.tray.showMessage(modes[old]+' complete',modes[e.mode]+(' started' if e.running else ' is ready'))
        if e.lv>lv:
            self.toast=label(f'  ✦  Level {e.lv}  ',24,accents[2])
            self.toast.setParent(self)
            self.toast.setStyleSheet('background:#392c22;color:#e9b872;border-radius:12px;padding:12px;font-size:22px')
            self.toast.adjustSize()
            self.toast.move(self.width()-self.toast.width()-20,20)
            effect=QGraphicsOpacityEffect(self.toast)
            self.toast.setGraphicsEffect(effect)
            a=QPropertyAnimation(effect,b'opacity',self.toast)
            a.setDuration(3000)
            a.setStartValue(0.)
            a.setKeyValueAt(.2,1.)
            a.setKeyValueAt(.8,1.)
            a.setEndValue(0.)
            a.finished.connect(self.toast.deleteLater)
            self.toast.show()
            a.start()
        self.sync()
        return done
    def tick(self):
        visible=self.isVisible() and not self.isMinimized()
        e=self.e
        if e.running and (awake()-e.anchor>=5 or e.limit and e.value()>=e.limit):self.commit()
        now=awake()
        if now-self.last>=1:
            self.last=now
            if date.today()!=e.today:e.refresh();e.save();self.sync()
            if self.pill.isVisible() and self.pill.drag is None:self.pill.clamp()
            if visible and self.index==2 and now-self.reportTime>10:
                pos=self.scroll.verticalScrollBar().value()
                self.page(2)
                self.scroll.verticalScrollBar().setValue(pos)
                self.reportTime=now
            self.tray.setToolTip('Ember   ·   '+modes[e.mode]+'   '+clock(e))
        if visible and self.index==0:
            self.room.animate()
            if e.running and now-getattr(self,'last_dial',0)>=.10:
                self.dial.update()
                self.last_dial=now
        if self.pill.isVisible() and e.running:
            value=clock(e)
            if self.pill.reveal or value!=getattr(self,'last_float_value',None):
                self.pill.update()
                self.last_float_value=value
        interval=16 if visible and self.index==0 else 200 if e.running else 900
        if self.timer.interval()!=interval:self.timer.setInterval(interval)
    def floating(self):
        self.pill.clamp()
        self.pill.setVisible(not self.pill.isVisible())
    def clickthrough(self):
        if 3 not in self.keys.active:return self.warn('Assign an available click-through shortcut first.')
        self.pill.show()
        self.pill.passthrough(not self.pill.through)
        self.tray.showMessage('Click-through '+('on' if self.pill.through else 'off'),'Toggle with '+self.e.p['keys'][3])
    def open(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()
    def visibility(self):
        if self.isVisible() and not self.isMinimized() and QSystemTrayIcon.isSystemTrayAvailable():self.hide()
        else:self.open()
    def changeEvent(self,event):
        if event.type()==QEvent.WindowStateChange and self.isMinimized() and self.e.p['tray'] and QSystemTrayIcon.isSystemTrayAvailable():QTimer.singleShot(0,self.hide)
        super().changeEvent(event)
    def closeEvent(self,event):
        QApplication.quit()
    def finish(self):
        self.timer.stop()
        if not self.restored:
            self.e.checkpoint(True)
            self.e.save()
        self.e.db.close()
        self.keys.register([])
        self.tray.hide()
        self.pill.hide()

def run():
    app=QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setApplicationName('Ember')
    app.setWindowIcon(QIcon(str(assets/'ember.ico')))
    app.setStyle('Fusion')
    app.setStyleSheet(style)
    smoke='--smoke-test' in sys.argv
    temp=tempfile.TemporaryDirectory() if smoke else None
    folder=Path(temp.name) if smoke else Path(os.environ['LOCALAPPDATA'])/'Ember'
    folder.mkdir(exist_ok=True)
    lock=QLockFile(str(folder/'instance.lock'))
    lock.setStaleLockTime(0)
    if not lock.tryLock(50):
        QMessageBox.information(None,'Ember','Ember is already running. Open it from the system tray.')
        return 0
    logging.basicConfig(filename=str(folder/'ember.log'),level=logging.WARNING)
    errors=[]
    def report(cls,err,tb):
        logging.error('Application error',exc_info=(cls,err,tb))
        errors.append(str(err))
        if smoke and sys.stderr:traceback.print_exception(cls,err,tb)
        else:QMessageBox.warning(None,'Ember',str(err))
    sys.excepthook=report
    host=Ember(folder/'focus.sqlite')
    host.show()
    if smoke:
        def test():
            try:
                assert not host.room.art.isNull()
                host.floating()
                host.toggle()
                for i in [1,2,3,4,0]:host.page(i)
                host.e.limit=1
            except Exception:report(*sys.exc_info())
            QTimer.singleShot(2600,app.quit)
        QTimer.singleShot(100,test)

    rc=app.exec()
    logging.shutdown()
    lock.unlock()
    if smoke:
        temp.cleanup()
        return int(bool(errors) or host.e.mode!=1)
    return rc
if __name__=='__main__':sys.exit(run())



