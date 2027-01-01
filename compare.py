"""Reproduce the smaller working copies using local FFmpeg and compare whole shots."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import numpy as np
import cv2
import csv

def signatures(path, match):
    with TemporaryDirectory() as tmp:
        target = str(Path(tmp)/'proxy.mp4')
        subprocess.run(['ffmpeg','-loglevel','error','-i',str(path),'-an','-vf','scale=960:-2',
                        '-c:v','libx264','-preset','veryfast','-crf','18',target],check=True)
        cap = cv2.VideoCapture(target)
        vectors,changes = [],[]
        prev = None
        while cap.grab():
            frame = cap.retrieve()[1]
            small = cv2.resize(frame,(96,54),interpolation=cv2.INTER_AREA).astype(float)
            changes.append(0 if prev is None else abs(small-prev).mean())
            prev = small
            gray = cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
            if match:
                gray = gray[:,30:930]
            v = cv2.resize(gray,(64,36),interpolation=cv2.INTER_AREA)[6:34,5:-5].flatten().astype('float32')
            v -= v.mean()
            vectors.append(v/(np.linalg.norm(v)+1e-5))
        cap.release()
    return np.array(vectors),np.array(changes)

def match_shots(a,b,cuts):
    similarity = a @ b.T
    best = similarity.argmax(axis=1)
    high = similarity.max(axis=1)
    for start,stop in zip(cuts,cuts[1:]):
        if stop-start>=24 and high[start:stop].min()>=.95 and np.all(np.diff(best[start:stop])==1):
            yield (int(start),int(stop),int(best[start]),int(stop-start),
                   round(float(high[start:stop].mean()),5),round(float(high[start:stop].min()),5))

def run(show,match,out):
    a,d = signatures(show,False)
    b,e = signatures(match,True)
    if (len(a),len(b))!=(3809,4421):
        raise ValueError(f'Unexpected frame counts {len(a)}, {len(b)}')
    cuts = np.r_[0,np.flatnonzero(d>27),len(d)]
    with (out/'matches.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['show_start','show_end_exclusive','match_start','n','mean_r','min_r'])
        writer.writerows(match_shots(a,b,cuts))
    with (out/'cuts.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['threshold','show_flags','match_flags','first_match_flag'])
        for t in (20,22,25,27,30,35,40):
            ix=np.flatnonzero(e>t)
            writer.writerow([t,sum(d>t),len(ix),ix[0] if len(ix) else ''])
