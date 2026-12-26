import tempfile,unittest,ctypes,sys,time
from unittest.mock import patch
from pathlib import Path
from datetime import date,timedelta,datetime
from ember import *
import engine
from PySide6.QtTest import QTest

class Ledger(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/'ledger.sqlite'
        self.e=Engine(self.path)
        self.t=100.
        self.p=patch.object(engine,'awake',lambda:self.t)
        self.p.start()
    def tearDown(self):
        self.p.stop()
        self.e.db.close()
        self.tmp.cleanup()
    def test_pause(self):
        e=self.e
        e.start()
        self.t+=30
        e.checkpoint(True)
        self.t+=999
        self.assertEqual(e.value(),30)
        e.start()
        self.t+=30
        e.checkpoint(True)
        e.new(0)
        e.refresh()
        self.assertEqual(e.xp,1)
        self.assertEqual(e.days[e.today],60)
    def test_cycles(self):
        e=self.e
        e.p.update(auto=True,goal=25)
        e.start()
        for i in range(4):
            self.t+=1500
            self.assertTrue(e.checkpoint())
            self.assertTrue(e.running)
            self.assertEqual(e.mode,2 if i==3 else 1)
            self.t+=e.limit
            e.checkpoint()
        self.assertEqual(e.xp,145)
        self.assertEqual(e.lv,2)
        self.assertEqual(e.completed[e.today],4)
    def test_recover(self):
        e=self.e
        e.new(3)
        e.start()
        self.t+=121
        e.checkpoint()
        e.db.close()
        self.e=Engine(self.path)
        self.assertFalse(self.e.running)
        self.assertEqual(self.e.value(),121)
        self.assertEqual(self.e.xp,2)
    def test_streak(self):
        d=date.today()
        days=[d-timedelta(days=i) for i in range(14)]
        self.assertEqual(engine.streak(days,d),(14,14,100))
        self.assertEqual(engine.streak(days,d+timedelta(days=2)),(0,14,100))
        self.assertEqual(engine.level(225),(3,0,150))
    def test_midnight(self):
        e=self.e
        e.start()
        e.wall=datetime.now().replace(hour=0,minute=0,second=0,microsecond=0).timestamp()-60
        self.t+=120
        e.checkpoint(True)
        self.assertEqual(e.days[e.today],60)
        self.assertEqual(e.days[e.today-timedelta(days=1)],60)

def desktop():
    app=QApplication([])
    app.setStyle('Fusion')
    app.setStyleSheet(style)
    app.setWindowIcon(QIcon(str(assets/'ember.ico')))
    with tempfile.TemporaryDirectory() as d:
        h=Ember(Path(d)/'test.db')
        h.show()
        h.floating()
        QTest.qWait(250)
        p=h.pill
        print('Hotkeys',h.keys.active)
        assert ctypes.windll.user32.GetWindowLongW(int(p.winId()),-20)&8
        for i in range(3):
            h.e.p['style']=i
            p.configure()
            p.hover=True
            p.sync()
            QTest.qWait(60)
            if '--capture' in sys.argv:p.grab().save('../../work/pill%d.png'%i)
        if '--capture' in sys.argv:h.grab().scaledToWidth(850,Qt.SmoothTransformation).save('../../work/focus.png')
        p.buttons[0].click()
        assert h.e.running and h.play.text()=='Pause'
        begin=awake()
        QTest.qWait(1100)
        h.toggle()
        assert abs(h.e.elapsed-(awake()-begin))<.15 and clock(h.e)=='24:59'
        p.buttons[1].click()
        assert h.e.value()==0
        h.showMinimized()
        h.toggle()
        QTest.qWait(1150)
        assert h.e.value()>1 and p.isVisible()
        h.toggle()
        p.move(-99999,-99999)
        p.clamp()
        assert any(s.availableGeometry().contains(p.frameGeometry()) for s in app.screens())
        p.passthrough(True)
        assert p.windowFlags()&Qt.WindowTransparentForInput
        p.passthrough(False)
        h.open()
        for i in [1,2,3,4,0]:
            h.page(i)
            QTest.qWait(60)
            if '--capture' in sys.argv:h.grab().scaledToWidth(760,Qt.SmoothTransformation).save('../../work/screen%d.png'%i)
        h.finish()
        h.hide()
        print('Windows integration checks passed')
if __name__=='__main__':
    unittest.main(exit=False,argv=['tests']).result.wasSuccessful() or sys.exit(1)
    desktop()
