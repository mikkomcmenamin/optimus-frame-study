"""Exploratory audio-visual alignment in four visually selected intervals."""
import json
import subprocess
from pathlib import Path
import numpy as np
from scipy import signal

WINDOWS = json.loads(Path(__file__).with_name('events.json').read_text())
FPS = 24
SR = 24000

def mono(path):
    data = subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vn',
                                   '-ac','1','-ar',str(SR),'-f','f32le','-'])
    return np.frombuffer(data,dtype='<f4')

def onsets(x):
    f,t,z = signal.stft(x,SR,nperseg=480,noverlap=360)
    mag = abs(z[(f>=2000)&(f<=9000)])
    flux = np.maximum(0,np.diff(mag,axis=1)).sum(axis=0)
    return t[1:],flux

def counts(events,peaks,length,tolerance):
    # Shift the entire set of events together inside a single window.
    shifts = np.arange(round(length*1000))/1000
    dist = (np.asarray(events)[None,:,None]+shifts[:,None,None]-peaks[None,None,:])
    dist = (dist+length/2)%length-length/2
    return (np.abs(dist)<=tolerance+1e-10).any(axis=2).sum(axis=1)

def run(path,out):
    x = mono(path)
    rng = np.random.default_rng(20270101)
    windows = []
    for w in WINDOWS:
        s,e = w['start']/FPS,w['stop']/FPS
        t,flux = onsets(x[round(s*SR):round(e*SR)])
        p = signal.find_peaks(flux,distance=20,height=np.percentile(flux,90))[0]
        events = np.array(w['plants'])/FPS-s
        windows.append((events,t[p],e-s))
    trials = []
    for ms in [50,25,75,100]:
        scores = [counts(a,b,L,ms/1000) for a,b,L in windows]
        null = sum(rng.choice(z,size=50000) for z in scores)
        actual = sum(int(z[0]) for z in scores)
        trials.append(dict(ms=ms, hits=actual, shifted_mean=round(float(null.mean()),2),
            shifted_95pct_range=np.percentile(null,[2.5,97.5]).tolist(),
            upper_tail=round(float((1+(null>=actual).sum())/50001),5),
            by_window=[int(z[0]) for z in scores]))
    npairs = sum(len(a) for a,b,L in windows)
    result = dict(contacts=npairs, tests=trials, peaks_s=[[round(float(v)+w['start']/FPS,4)
        for v in b] for w,(_,b,_) in zip(WINDOWS,windows)])
    (out/'audio.json').write_text(json.dumps(result,indent=2)+'\n')
    print(trials)
