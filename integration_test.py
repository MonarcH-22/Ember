import sys,tempfile,sqlite3,os
sys.path.insert(0,os.getcwd())
from ember import *
from unittest.mock import patch
from PySide6.QtTest import QTest
app=QApplication([])
app.setStyleSheet(style)
app.setWindowIcon(QIcon(str(assets/'ember.ico')))
with tempfile.TemporaryDirectory() as f:
    folder=Path(f)
    h=Ember(folder/'main.sqlite')
    h.show()
    def click(s):
        b=next(b for b in h.scroll.widget().findChildren(QPushButton) if b.text()==s)
        b.click()
        QTest.qWait(50)
    h.page(3)
    click('Archive')
    assert h.subject.count()==7
    click('Restore')
    assert h.subject.count()==8
    h.page(4)
    for i in range(4):
        h.scroll.widget().findChildren(QComboBox)[0].setCurrentIndex(i)
        h.page(0)
        QTest.qWait(130)
        assert h.room.key[-1]==i
        h.page(4)
    h.e.p['volumes']=[1]*5
    h.mix()
    QTest.qWait(400)
    print('Audio',[(s.status(),s.isPlaying()) for s in h.sounds])
    h.e.p['mute']=True
    h.mix()
    h.page(0)
    h.toggle()
    QTest.qWait(1100)
    h.toggle()
    h.page(1)
    csv=folder/'export.csv'
    with patch.object(QFileDialog,'getSaveFileName',return_value=(str(csv),'')):click('Export CSV')
    print(csv.read_text(encoding='utf-8-sig'))
    assert h.subject.currentText() in csv.read_text()
    h.page(4)
    bak=folder/'copy.sqlite'
    h.warn=print
    with patch.object(QFileDialog,'getSaveFileName',return_value=(str(bak),'')):click('Back up')
    h.e.p['name']='Changed'
    h.e.save()
    with patch.object(QFileDialog,'getOpenFileName',return_value=(str(bak),'')),patch.object(QMessageBox,'question',return_value=QMessageBox.Yes):click('Restore backup')
    assert h.restored
    h.finish()
    new=Engine(folder/'main.sqlite')
    assert new.p['name']=='Varsh'
    new.db.close()
    print('Restore and integration tests passed')

