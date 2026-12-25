#!/bin/bash
# setup.sh SRC_VIDEO WORKDIR : builds the working folder (run once)
set -e
KIT=$(cd "$(dirname "$0")/.." && pwd); mkdir -p "$2"; cd "$2"
cp "$KIT"/scripts/*.py "$KIT"/scripts/*.sh "$KIT"/assets/*.html .
[ -f scenes.js ] || cp "$KIT"/examples/scenes-10-days.js scenes.js
[ -f project.json ] || python3 - "$1" <<'P'
import subprocess,json,sys
w,h=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',sys.argv[1]],text=True).strip().strip(',').split(',')[:2])
json.dump({'src':sys.argv[1],'w':w,'h':h,'crop':[int(w*.1406),int(h*.1528),int(w*.8828),h]},open('project.json','w'))
P
ffmpeg -v error -y -i "$1" -vn -ac 1 -ar 16000 sp.wav
pip install --break-system-packages -q sherpa-onnx "opencv-python-headless" numpy scipy 2>&1 | grep -v WARN || true
[ -d node_modules/three ] || { npm init -y >/dev/null; npm i three @fontsource/kantumruy-pro @fontsource/amiri >/dev/null; }
cat project.json; echo; echo "ready: $(pwd)"
