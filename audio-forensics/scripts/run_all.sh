#!/bin/bash
# Rebuild everything from the published match file.
# usage: run_all.sh python match.mp4 workdir [pose]     without "pose" the stored motion data in data/motion.npz is used
# References need refs/ in workdir (see REFERENCES.md); those steps are skipped when it is missing. Needs ffmpeg, about 8 cores.
set -euo pipefail
PY=$1; SRC=$2; mkdir -p "$3"; W=$(cd "$3" && pwd); S=$(cd "$(dirname "$0")" && pwd); R=$S/../results; D=$S/../data; r() { "$PY" -W ignore "$S/$1.py" "${@:2}" > "$W/$1.$RANDOM.log" 2>&1; }
par() { local rc=0 p; for p in $(jobs -p); do wait "$p" || rc=1; done; [ $rc = 0 ] || { echo "a step failed, see logs in $W"; exit 1; }; }
echo "c2b4db1e expected, file is: $(shasum -a 256 "$SRC" | cut -c1-8)"
[ -f "$W/match.wav" ] || ffmpeg -v error -i "$SRC" -vn -ar 48000 -c:a pcm_f32le "$W/match.wav"
cd "$W"
[ -f p1920.mp4 ] || ffmpeg -v error -i "$SRC" -an -vf scale=1920:-2 -c:v h264_videotoolbox -b:v 12M -g 24 p1920.mp4      # silent proxy; use libx264 off macOS
if [ "${4:-}" = pose ]; then
  mkdir -p seg; "$S/run_pose.sh" "$PY" p1920.mp4 seg
  for i in 0 1 2 3; do b=$(((i+1)*1067)); [ $b -gt 4267 ] && b=4267; r camera p1920.mp4 $((i*1067)) $b seg/cam$i.npz & done; par; r tracks seg motion.npz
  for i in 0 1 2 3 4 5 6 7; do b=$(((i+1)*534)); [ $b -gt 4267 ] && b=4267; r ground p1920.mp4 motion.npz $((i*534)) $b seg/gnd$i.npz & done; par; r contacts motion.npz seg motion2.npz
else cp "$D/motion.npz" motion2.npz; fi
A0=(0 89); A1=(89 177.8); a=match.wav; m=motion2.npz
r events $a 0 89 evD & r events $a 89 177.8 evV & r make_ridge $a 0 89 ridgeD2.npz & r make_ridge $a 89 177.8 ridgeV.npz & par
for c in 1 2 3 4 5 7; do r tests $a $m ridgeD2.npz ${A0[@]} $c tD_$c.json & done; par
for c in 1 2 3 4 5 7; do r tests $a $m ridgeV.npz ${A1[@]} $c tV_$c.json & done; par
r tests $a $m ridgeD2.npz ${A0[@]} 5 tD_5rot.json 60 & r tests $a $m ridgeV.npz ${A1[@]} 5 tV_5rot.json 60 & r ringing $a evD.csv 0 89 ringD.json & r ringing $a evV.csv 89 177.8 ringV.json & r manip $a 0 89 manD.json p1920.mp4 & r manip $a 89 177.8 manV.json p1920.mp4 & par
(r origin fit $m ridgeD2.npz ${A0[@]} originD.json && r origin score $m ridgeV.npz ${A1[@]} originD.json originV.json) & r proximity $a $m evD.csv evV.csv prox.json & r tone_followup $a $m ridgeD2.npz ridgeV.npz tone.json & r tone_direction $a $m ridgeD2.npz ridgeV.npz evD.csv evV.csv tonedir.json & r lines_check $a evD.csv evV.csv ridgeD2.npz ridgeV.npz lines.json & par
r signature $a $m evD.csv evV.csv gap.npz signature.json & r swings $a $m swings.npz & (r glides $a 0 89 glD; r glides $a 89 175 glV) & par
for j in slope:0:real partials slope:1:constant slope:2:constant slope:3:constant slope:4:constant slope:5:constant slope:6:constant slope:1:player slope:2:player slope:3:player; do [ $(jobs -pr | wc -l) -ge 5 ] && par; r tone_controls $a $m ridgeD2.npz ridgeV.npz $j "tc_${j//:/_}.json" & done; par
r upper $a $m "$R/upper_body.json" & r robustness $a $m robust.json; r chirps $a $m chirps.json; r glide_power $a $m glide_power.json; ROT=1 r sensitivity $a $m 0 89 power_rot.csv 12
[ -d refs ] && r breath $a refs breath.json || echo "refs/ missing: breathing and reference steps skipped"
for s in D V; do for c in 1 2 3 4 5 7 5rot; do cp t${s}_$c.json "$R/tests_${s}_C$c.json"; done; cp t${s}_3_c3.npy "$D/"; cp ring$s.json "$R/ringing_$s.json"; cp man$s.json "$R/manipulation_$s.json"; cp gl$s.json "$R/lines_$s.json"; cp origin$s.json "$R/tone_origin_$s.json"; cp ev$s.csv "$D/events_raw_$s.csv"; cp ring$s.npz "$D/"; done
cp ridgeD2.npz "$D/tone_track_D.npz"; cp ridgeV.npz "$D/tone_track_V.npz"; cp $m "$D/motion.npz"; cp gap.npz "$D/player_gap.npz"; cp orders.npz "$D/tone_orders.npz"; cp swings.npz "$D/"
cp tone.json "$R/tone_followup.json"; cp tonedir.json "$R/tone_direction.json"; cp prox.json "$R/proximity.json"; cp robust.json "$R/robustness.json"; cp signature.json chirps.json "$R/"; cp glide_power.json "$R/line_search_power.json"; cp lines.json "$R/tone_orders.json"; cp power_rot.csv "$R/power_unbiased.csv"; [ -f breath.json ] && cp breath.json "$R/breathing.json"
"$PY" -c "import json,glob; json.dump({f[3:-5]: json.load(open(f)) for f in sorted(glob.glob('tc_*.json'))}, open('$R/tone_controls.json', 'w'), indent=1)"
r inventory evD.csv evV.csv $m gap.npz ridgeD2.npz ridgeV.npz; for f in spectrogram impacts tests stereo contact tone power motor swing references; do r figs $f $a & done; par; r make_inspector $a; echo finished
