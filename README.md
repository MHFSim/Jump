# Boinkies JUMP: Umbau „BRUTAL“ (Test, ab 18)

CHAOS PUR mit Zerstörung, Horden und Endgegnern. Comic-Gewalt mit viel Blut, nicht für Kinder.

## [⬇ Test-App für Android herunterladen](https://github.com/MHFSim/Jump/raw/brutal/download/Boinkies-BRUTAL-Test.apk)

Ab Android 7. Die Test-App heißt „Boinkies BRUTAL“ und installiert sich neben Boinkies JUMP. Die normale Version liegt im Zweig [lets-jump](https://github.com/MHFSim/Jump/tree/lets-jump).

## Aufbau

- `src.html`, `*.js`: das Spiel, `python3 build.py` baut daraus eine einzige Datei
- `android/`: die Android-App mit dem lokalen Server
- `download/`: die fertige App
- `store/`: Bilder für den Play Store
- `test/`: Prüfprogramme
- `brutal.js`, `boss.js`: Zerstörung, Horden, Endgegner
- `wucht/`: Physik und Effekte, gebündelt mit Vite (`npm ci && npx vite build`)

Verwendet: Rapier, three.js, three.quarks, Yuka, ZzFX, FastNoiseLite. Lizenzen in `LIZENZEN.txt`.
