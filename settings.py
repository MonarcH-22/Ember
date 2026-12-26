from views import *
import windows,sqlite3,shutil
from datetime import datetime
from engine import Engine

def subjects(host,l):
    e=host.e
    def edit(i=None,name='',color='#D68C6A'):
        dlg=QDialog(host)
        dlg.setWindowTitle('Subject')
        form=QFormLayout(dlg)
        field=QLineEdit(name)
        field.setMaxLength(50)
        def pick():
            nonlocal color
            c=QColorDialog.getColor(QColor(color),dlg)
            if c.isValid():
                color=c.name()
                tint.setStyleSheet('color:'+color)
        tint=button('Choose colour',pick)
        tint.setStyleSheet('color:'+color)
        form.addRow('Name',field)
        form.addRow(tint)
        form.addRow(button('Save',dlg.accept))
        if dlg.exec() and field.text().strip():
            try:
                v=(field.text().strip(),color)
                if i:e.db.execute('update subjects set name=?,color=? where id=?',(*v,i))
                else:e.db.execute('insert into subjects(name,color) values(?,?)',v)
                e.save()
                host.reload()
                host.page(3)
            except sqlite3.IntegrityError:host.warn('That subject already exists.')
    def archive(i,hidden):
        if not hidden and (host.subject.count()==1 or (i==e.subject and (e.running or e.elapsed))):
            return host.warn('Keep one active subject and finish the active session before archiving its subject.')
        e.db.execute('update subjects set hidden=? where id=?',(int(not hidden),i))
        e.save()
        host.reload()
        host.page(3)
    l.addLayout(row(label('Choose a subject before starting a session.'),None,button('+  New subject',edit)))
    for i,n,c,h in e.db.execute('select * from subjects order by hidden,id'):
        l.addLayout(row(label('●   '+n,16,c),None,button('Edit',lambda i=i,n=n,c=c:edit(i,n,c)),button('Restore' if h else 'Archive',lambda i=i,h=h:archive(i,h))))

def settings(host,l):
    e=host.e
    q=e.p
    def choice(title,items,i,fn):
        w=QComboBox()
        w.addItems(items)
        w.setCurrentIndex(i)
        w.currentIndexChanged.connect(fn)
        l.addLayout(row(label(title),None,w))
        return w
    def check(title,val,fn):
        b=QCheckBox(title)
        b.setChecked(val)
        b.toggled.connect(fn)
        l.addWidget(b)
    def spin(n,lo=1,hi=1440):
        b=QSpinBox()
        b.setRange(lo,hi)
        b.setValue(n)
        return b
    def pref(k,v):
        q[k]=v
        host.pill.configure()
        e.save()
        host.sync()
    field=QLineEdit(q['name'])
    field.setMaxLength(24)
    field.editingFinished.connect(lambda:pref('name',field.text().strip() or 'Varsh'))
    l.addLayout(row(label('Display name'),None,field))
    choice('Study room',themes,q['theme'],lambda i:pref('theme',i))
    l.addWidget(label('Timer   ·   minutes',20,accents[2]))
    boxes=[spin(n) for n in q['minutes']]
    for name,b in zip(modes,boxes):l.addLayout(row(label(name),None,b))
    goal=spin(q['goal'])
    l.addLayout(row(label('Daily goal'),None,goal))
    def save():
        q['minutes']=[b.value() for b in boxes]
        q['goal']=goal.value()
        if not e.running and not e.elapsed:e.new(e.mode)
        e.refresh()
        e.save()
        host.sync()
        status.setText('Saved. Active timers keep their original duration.')
    def preset():
        n,ok=QInputDialog.getText(host,'New preset','Preset name')
        if ok and n.strip():
            q['presets'][n.strip()]=[b.value() for b in boxes]
            e.save()
            presets.clear()
            presets.addItems(q['presets'].keys())
            presets.setCurrentText(n.strip())
    def load():
        for b,n in zip(boxes,q['presets'].get(presets.currentText(),[])):b.setValue(n)
        if presets.count():save()
    presets=QComboBox()
    presets.addItems(q['presets'].keys())
    status=label('',13,accents[1])
    l.addLayout(row(button('Apply times',save),button('Save preset',preset),presets,button('Use preset',load)))
    l.addWidget(status)
    check('Automatically start the next session',q['auto'],lambda v:pref('auto',v))
    l.addWidget(label('Floating timer',20,accents[2]))
    choice('Style',['Minimal','Compact','Detailed'],q['style'],lambda i:pref('style',i))
    for title,k,lo,hi in [('Size','size',80,175),('Circle opacity','opacity',30,100)]:
        b=spin(q[k],lo,hi)
        b.setSuffix(' %')
        b.valueChanged.connect(lambda v,k=k:pref(k,v))
        l.addLayout(row(label(title),None,b))
    check('Snap to screen edges',q['snap'],lambda v:pref('snap',v))
    l.addWidget(button('Toggle click-through  ·  '+q['keys'][3],host.clickthrough))
    l.addWidget(label('Sound mixer',20,accents[2]))
    def volume(i,v):
        if i==5:q['mute']=v
        else:q['volumes'][i]=v
        host.mix()
        e.save()
    check('Mute all sounds',q['mute'],lambda v:volume(5,v))
    for i,n in enumerate(['Rain','Fireplace','Coffee shop','Forest','Brown noise']):
        s=QSlider(Qt.Horizontal)
        s.setRange(0,100)
        s.setValue(q['volumes'][i])
        s.valueChanged.connect(lambda v,i=i:volume(i,v))
        l.addLayout(row(label(n),s))
    l.addWidget(label('Windows',20,accents[2]))
    check('Minimize to tray',q['tray'],lambda v:pref('tray',v))
    try:
        check('Start with Windows',windows.startup(),windows.startup)
    except OSError:
        l.addWidget(label('Startup settings are restricted by Windows.'))
    if len(host.keys.active)<4:
        l.addWidget(label('Unavailable  ·  '+', '.join(k for i,k in enumerate(q['keys']) if i not in host.keys.active),14,accents[0]))
    fields=[]
    for name,key in zip(['Start / pause','Floating timer','Main window','Click-through'],q['keys']):
        k=QKeySequenceEdit(QKeySequence(key))
        k.setMaximumSequenceLength(1)
        fields.append(k)
        l.addLayout(row(label(name),None,k))
    def apply():
        keys=[k.keySequence().toString() for k in fields]
        errors=host.keys.register(keys)
        if errors:
            host.keys.register(q['keys'])
            return host.warn('Unavailable shortcuts  ·  '+', '.join(errors)+'\nUse a modifier and a letter, digit or Space.')
        pref('keys',keys)
        host.page(4)
    l.addWidget(button('Apply shortcuts',apply))
    l.addWidget(label('Local data',20,accents[2]))
    def backup():
        path=QFileDialog.getSaveFileName(host,'Backup','Ember-backup.sqlite','SQLite (*.sqlite)')[0]
        if path and Path(path).resolve()!=host.path.resolve():
            e.checkpoint()
            e.save()
            dest=sqlite3.connect(path)
            try:e.db.backup(dest)
            finally:dest.close()
            host.warn('Backup saved.')
    def restore():
        path=QFileDialog.getOpenFileName(host,'Restore','','SQLite (*.sqlite *.db)')[0]
        if not path or Path(path).resolve()==host.path.resolve():return
        if QMessageBox.question(host,'Restore','Replace current data and exit? A safety copy will be kept. Open Ember again after restoring.')!=QMessageBox.Yes:return
        source=sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True)
        try:
            if source.execute('pragma integrity_check').fetchone()[0]!='ok':raise ValueError()
            for table in ['subjects','spans','state','goals']:
                if source.execute('pragma table_info('+table+')').fetchall()!=e.db.execute('pragma table_info('+table+')').fetchall():raise ValueError()
            tmp=host.path.with_name('restore.tmp')
            dest=sqlite3.connect(tmp)
            source.backup(dest)
            dest.close()
            test=Engine(tmp)
            test.db.close()
        except Exception:return host.warn('This file could not be validated as an Ember backup.')
        finally:source.close()
        e.checkpoint(True)
        e.save()
        safety=sqlite3.connect(host.path.with_name(datetime.now().strftime('before-restore-%Y%m%d-%H%M%S.sqlite')))
        e.db.backup(safety)
        safety.close()
        validated=sqlite3.connect(tmp)
        validated.backup(e.db)
        validated.close()
        host.restored=True
        QApplication.quit()
    l.addLayout(row(button('Back up',backup),button('Restore backup',restore)))


