#!/bin/bash
# usage: run_pose.sh python proxy.mp4 outdir   (4 ranges x 2 threads; exits non-zero if any range fails)
here=$(cd "$(dirname "$0")" && pwd); pids=()
for i in 0 1 2 3; do a=$((i*1067)); b=$(((i+1)*1067)); [ $b -gt 4267 ] && b=4267
  "$1" "$here/pose.py" "$2" $a $b "$3/pose$i.npz" > "$3/pose$i.log" 2>&1 & pids+=($!); done
rc=0; for p in "${pids[@]}"; do wait $p || rc=1; done
for i in 0 1 2 3; do tail -1 "$3/pose$i.log"; done; ls "$3"/pose?.npz | wc -l; exit $rc
