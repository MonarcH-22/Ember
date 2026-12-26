import ctypes as ct,winreg,sys,subprocess
from ctypes import wintypes
from PySide6.QtCore import QAbstractNativeEventFilter,QTimer
from PySide6.QtGui import QKeySequence
from PySide6.QtWidgets import QApplication

user=ct.windll.user32
runkey=r'Software\Microsoft\Windows\CurrentVersion\Run'
def startup(on=None):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,runkey,0,winreg.KEY_READ if on is None else winreg.KEY_SET_VALUE) as k:
        try:
            if on is None:return bool(winreg.QueryValueEx(k,'Ember')[0])
            if on:winreg.SetValueEx(k,'Ember',0,winreg.REG_SZ,subprocess.list2cmdline([sys.executable]+([] if getattr(sys,'frozen',False) else [str(__import__('pathlib').Path(sys.argv[0]).resolve())])))
            else:winreg.DeleteValue(k,'Ember')
        except FileNotFoundError:return False

class Keys(QAbstractNativeEventFilter):
    def __init__(self,host):
        super().__init__()
        self.host=host
        self.active=set()
        QApplication.instance().installNativeEventFilter(self)
    def register(self,keys):
        for i in self.active:user.UnregisterHotKey(None,500+i)
        self.active.clear()
        errors=[]
        for i,key in enumerate(keys):
            parts=QKeySequence(key).toString().split('+')
            last=parts[-1]
            vk=32 if last=='Space' else ord(last) if len(last)==1 and last.isascii() and last.isalnum() else 0
            mods=sum(v for k,v in [('Ctrl',2),('Alt',1),('Shift',4),('Meta',8)] if k in parts)
            if vk and mods and user.RegisterHotKey(None,500+i,mods|0x4000,vk):self.active.add(i)
            else:errors.append(key or '(blank)')
        if 3 not in self.active:self.host.pill.passthrough(False)
        return errors
    def nativeEventFilter(self,typ,message):
        msg=wintypes.MSG.from_address(int(message))
        if msg.message==0x312 and msg.wParam-500 in self.active:
            h=self.host
            QTimer.singleShot(0,[h.toggle,h.floating,h.visibility,h.clickthrough][msg.wParam-500])
            return True,0
        return False,0

