#!/bin/bash
# Il percorso di chi usa il programma per la prima volta su un Mac.
OUT="$1"; mkdir -p "$OUT"; QUI="$(cd "$(dirname "$0")" && pwd)"
foto() { screencapture -x "$OUT/$1.png" && sips -s format jpeg -Z 1400 "$OUT/$1.png" --out "$OUT/$1.jpg" >/dev/null; rm -f "$OUT/$1.png"; }
echo "== il Mac"; sw_vers; uname -m; spctl --status; system_profiler SPDisplaysDataType 2>/dev/null | grep -i resol
echo "== Python gia' presenti"; ls -d /Library/Frameworks/Python.framework/Versions/* /opt/homebrew/bin/python3* /usr/local/bin/python3* 2>/dev/null
for p in /Library/Frameworks/Python.framework/Versions/3.1[1-9]/bin/python3 /opt/homebrew/bin/python3 /usr/local/bin/python3; do [ -x "$p" ] && echo "$p" && "$p" -c 'import sys,tkinter;print(sys.version_info[:3],tkinter.TkVersion)' 2>&1 | tail -1; done
echo "== scaricato dal sito, come con Safari"
Z="$HOME/Downloads/SFW.zip"; mkdir -p "$HOME/Downloads"; rm -rf "$HOME/Downloads/SFW"*
curl -fsSL -o "$Z" https://github.com/walterCeravolo/deposito-telematico/raw/main/SFW.zip; shasum -a 256 "$Z"
xattr -w com.apple.quarantine "0083;$(printf %x $(date +%s));Safari;$(uuidgen)" "$Z"
open "$Z"; for i in $(seq 30); do [ -d "$HOME/Downloads/SFW" ] && break; sleep 1; done; sleep 2
[ -d "$HOME/Downloads/SFW" ] || { echo "Utility Compressione non l'ha estratto: uso ditto"; ditto -xk "$Z" "$HOME/Downloads"; }
S="$HOME/Downloads/SFW"; ls -l@ "$S" | head -20
echo "== doppio clic con il blocco di sicurezza"
( open "$S/Avvia.command" & ); sleep 8; foto a1-blocco; pgrep -fl "Avvia.command|finestra.py" || echo "non partito, come deve"
osascript -e 'tell application "System Events" to get {name, name of windows} of (processes whose background only is false)' 2>&1 | head -3
pkill -f Avvia.command; killall CoreServicesUIAgent 2>/dev/null; sleep 1
xattr -dr com.apple.quarantine "$S"      # come premere «Apri comunque»
echo "== senza il Python giusto"
for d in /Library/Frameworks/Python.framework/Versions/3.1[1-9]; do [ -d "$d" ] && sudo mv "$d" "$d.via"; done
for p in /opt/homebrew/bin/python3 /usr/local/bin/python3; do [ -e "$p" ] && sudo mv "$p" "$p.via"; done
( cd / && echo | bash "$S/Avvia.command" ); echo "esce con $?"; sleep 5; foto a2-senza-python; killall Safari 2>/dev/null
echo "== Python dal sito, quello del pulsante giallo"
U=$(curl -fsSL https://www.python.org/downloads/ | grep -oE 'https://www.python.org/ftp/python/[0-9.]+/python-[0-9.]+-macos11.pkg' | head -1); echo "$U"
curl -fsSL -o /tmp/py.pkg "$U" && sudo installer -pkg /tmp/py.pkg -target / | tail -2; ls -d /Library/Frameworks/Python.framework/Versions/*
echo "== primo avvio, con il doppio clic"
t=$(date +%s); open "$S/Avvia.command"
for i in $(seq 480); do pgrep -f "finestra.py" >/dev/null && break; [ $i = 10 ] && foto a3-prepara; sleep 1; done
echo "finestra aperta dopo $(( $(date +%s)-t )) secondi"; sleep 12; foto a4-prima-apertura; ls -a "$HOME" | grep -i "sfw\|slpct"
"$HOME/.sfw/ambiente/bin/pip" list 2>/dev/null
pkill -f finestra.py; sleep 2; osascript -e 'tell application "Terminal" to quit' 2>/dev/null
echo "== secondo avvio"; t=$(date +%s); open "$S/Avvia.command"; for i in $(seq 60); do pgrep -f "finestra.py" >/dev/null && break; sleep 0.5; done; echo "dopo $(( $(date +%s)-t )) secondi"; sleep 8; foto a5-secondo; pkill -f finestra.py; sleep 2
echo "== il programma, pezzo per pezzo"
PY="$HOME/.sfw/ambiente/bin/python"; mkdir -p /tmp/tok
clang -dynamiclib -O2 -w -o /tmp/tok/tokenfinto.dylib "$QUI/tok.c"
T=/tmp/mq; rm -rf $T; cp -R "$QUI" $T; cd $T
openssl req -x509 -newkey rsa:2048 -nodes -days 300 -subj "/O=PROVA NON USARE PER DEPOSITI/CN=CERTIFICATO DI PROVA" -keyout chiave_prova.pem -out cert_prova.pem 2>/dev/null
sed -i '' "s#@PROG@#$S/programma#g; s#@QUI@#$T#g" *.py
"$PY" -W ignore prova_mac.py "$S/programma" "$OUT" & P=$!; ( sleep 600; kill $P 2>/dev/null ) & wait $P; echo "esce con $?"
echo "== firme"; "$PY" -W ignore prova_firma13.py
echo "== tutti gli atti"; "$PY" -W ignore prova_modulo.py | tail -3
echo "== aggiornamento dalla 1.2.0"
mkdir -p /tmp/vecchia && cd /tmp/vecchia && curl -fsSL -o v.zip https://github.com/walterCeravolo/deposito-telematico/raw/ee3f2e9/Deposito_telematico.zip && ditto -xk v.zip . && cd "Deposito telematico/programma" && "$PY" -c "
import nuova_versione as n
print('prima',n.versione());x=n.cerca();print('trovata',x and x.versione);c=n.installa(x);print('dopo',n.versione(),c)" ; ls -l "/tmp/vecchia/Deposito telematico"
echo FINITO
