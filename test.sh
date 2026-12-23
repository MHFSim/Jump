mkdir -p out; rm -f out/*; P=app.klar.launcher
s(){ sleep ${2:-2}; adb exec-out screencap -p > out/$1.png; echo "$1 pid=$(adb shell pidof $P) top=$(adb shell dumpsys activity activities | grep -m1 topResumedActivity)" >> out/log.txt; }
sw(){ adb shell input swipe $*; }
sheet(){ adb shell am start -n $P/.Settings --es page "$1" >/dev/null; }
adb wait-for-device; adb shell settings put secure immersive_mode_confirmations confirmed
adb install KlarLauncher.apk > out/install.txt 2>&1
adb shell cmd role add-role-holder android.app.role.HOME $P >> out/install.txt 2>&1
adb shell cmd package set-home-activity $P/.Home >> out/install.txt 2>&1
adb logcat -c
adb shell input keyevent 3; s 01_welcome 8
adb shell input keyevent 4; s 02_home 2
sw 540 1500 540 500 250; s 03_drawer 3
sw 850 1300 200 1310 150; s 04_cat 2
adb shell input keyevent 4; sleep 1; adb shell input keyevent 3; sleep 1
sw 540 1250 540 1251 900; s 05_homemenu 2
adb shell input keyevent 4; sleep 1
# App gedrueckt halten (erste App unter der Suche)
adb shell uiautomator dump /sdcard/u.xml >/dev/null 2>&1; adb pull /sdcard/u.xml out/ui.xml >/dev/null 2>&1
python3 - > out/pts.txt <<'Q'
import re
x=open('out/ui.xml',encoding='utf8').read()
for m in re.finditer(r'<node [^>]*?content-desc="([^"]+)"[^>]*?bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"',x):
    a=list(map(int,m.groups()[1:])); print((a[0]+a[2])//2,(a[1]+a[3])//2,m.group(1).replace(' ','_'))
Q
A=$(grep -viE "Ordner|Uhr|Suche" out/pts.txt | sed -n 1p); B=$(grep -viE "Ordner|Uhr|Suche" out/pts.txt | sed -n 2p); F=$(grep Ordner out/pts.txt | head -1)
set -- $A; AX=$1; AY=$2; set -- $B; BX=$1; BY=$2; set -- $F; FX=$1; FY=$2
sw $AX $AY $AX $AY 900; s 06_popup 1
adb shell input keyevent 4; sleep 1
[ -n "$FX" ] && adb shell input tap $FX $FY; s 07_folder 2
adb shell input keyevent 4; sleep 1
# Ziehen: A auf B = Ordner
drag(){ adb shell "input motionevent DOWN $1 $2; sleep 0.9; input motionevent MOVE $1 $(($2+60)); input motionevent MOVE $((($1+$3)/2)) $((($2+$4)/2)); input motionevent MOVE $3 $4; sleep 0.5; input motionevent MOVE $3 $4"; [ -n "$5" ] && s $5 0; adb shell input motionevent UP $3 $4; }
drag $AX $AY $BX $BY 08_dragging; s 09_merged 1
drag $BX $BY 1070 1500 10_edge; s 11_moved 2
adb shell input keyevent 3; sleep 1
sw 900 1300 150 1300 200; s 12_page2 2
adb shell input keyevent 3; sleep 1
sw 540 1250 540 1900 200; s 13_notif 2
adb shell input keyevent 4; sleep 1
adb shell input tap 540 900 ; sleep 1; adb shell input keyevent 3; sleep 1
sw 540 1500 540 500 250; sleep 2; adb shell input tap 540 230; sleep 2; adb shell input text set; s 14_search 2
adb shell input keyevent 66; s 15_launched 4
adb shell input keyevent 3; s 16_backhome 2
for p in "" glass icons home dock drawer gest hidden access backup; do sheet "$p"; s 2_set_${p:-main} 2; adb shell input keyevent 3; sleep 1; done
# Uhr halten -> Menue
sw 300 350 300 350 900; s 30_clockmenu 1; adb shell input keyevent 4; sleep 1
# Drehung, Neustart
adb shell am force-stop $P; adb shell input keyevent 3; s 31_restart 5
adb shell run-as $P ls >/dev/null 2>&1
timeout 90 adb shell monkey -p $P --pct-syskeys 0 --throttle 60 -s 7 800 > out/monkey.txt 2>&1; adb shell input keyevent 3; s 40_aftermonkey 4
adb logcat -d -b crash > out/crash.txt; adb logcat -d | grep -E "klar|AndroidRuntime|ANR in" | tail -200 > out/logcat.txt
adb shell dumpsys gfxinfo $P | head -30 > out/gfx.txt
exit 0
