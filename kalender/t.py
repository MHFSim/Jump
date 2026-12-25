from lib import *
import lib,glob
init('app.klar.galerie'); install('KlarGalerie.apk','-g'); install('KlarWecker.apk','-g'); sh('mkdir -p /sdcard/DCIM/Camera')
for f in glob.glob('*.jpg')+glob.glob('*.mp4'): sp.run(['adb','push',f,'/sdcard/DCIM/Camera/'],capture_output=True)
sh('content call --uri content://media --method scan_volume --arg external_primary'); time.sleep(6); start(w=5); shot('01')
for n,s in ((1,5),(2,77),(3,501)): monkey(n,s,1500); sh('am force-stop '+lib.P); start(w=3)
shot('02'); init('app.klar.wecker'); start(w=4)
for n,s in ((4,5),(5,77)): monkey(n,s,1500)
shot('03'); end()
