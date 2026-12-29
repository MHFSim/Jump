import subprocess
R=lambda f:open(f).read();s=R('src.html')
s=s.replace('/*SOUND*/',R('sound.js')).replace('/*LAN*/',R('lan.js')).replace('/*TEILE*/',''.join(R(f+'.js') for f in('paint','stil_b','play_h','scene_r','play_r','mix','plus','qr','bots'))).replace('/*MENUE*/',R('menu.js'))
for k in('/*SOUND*/','/*LAN*/','/*TEILE*/','/*MENUE*/'):assert k not in s,k
open('android/app/src/main/assets/index.html','w').write(s);open('index.html','w').write(s);print(len(s)//1024,'KB')
