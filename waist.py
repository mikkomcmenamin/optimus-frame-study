"""Measure intensity patterns in two covered views and one exposed joint. No physical scale inferred."""
import csv
import subprocess
from tempfile import TemporaryDirectory
from pathlib import Path
import cv2
import numpy as np

# frame, row, horizontal seed, left/right silhouette edges, coarse tracking points (frame, x, y)
CASES = [
    (162,1074,2730,2655,2815,[(157,2624,1045),(162,2730,1074),(167,2815,1092)]),
    (3411,1000,1700,1542,1862,[(3406,1791,1046),(3411,1700,1000),(3416,1630,973)])]
VIEWS = {162:'outdoor',3411:'indoor'}

# The uncovered hallway joint, read with the same detector. Its body width is ambiguous,
# so the strip is reported against the lower torso and against the wider hip housings.
JOINT = (428,[(423,1808,1061),(428,1756,1033),(433,1714,1034)],
         {'joint/torso':(1634,1865),'joint/hips':(1603,1895)})

OFFSETS = (0,-8,-4,4,8)
LEVELS = (1.3,1.4,1.5,1.6)

def extract(path,n):
    # Seek between the preceding frame timestamp and the requested one.
    with TemporaryDirectory() as tmp:
        subprocess.run(['ffmpeg','-v','error','-ss',str((n-.25)*1001/24000),
                        '-i',str(path),'-frames:v','11','-compression_level','1',
                        str(Path(tmp)/'%02d.png')],check=True)
        for i in range(1,12):
            yield cv2.imread(str(Path(tmp)/f'{i:02d}.png'),cv2.IMREAD_GRAYSCALE)

def crossing(row,x,w,t):
    threshold=t*row[x-10:x+11].mean()
    reach=round(.40*w)
    hit=np.flatnonzero(row[x-reach:x+reach+1]>threshold)-reach
    left,right=hit[hit<0],hit[hit>0]
    if not len(left) or not len(right):
        return None
    return (int(left[-1]+x),int(right[0]+x))

def sweep(a,x,y,w):
    return [(dy,t,crossing(a[y+dy],x,w,t)) for dy in OFFSETS for t in LEVELS]

def width_summary(a,x,y,w):
    # Width at the stated setting, then how many of the 20 settings find both edges, and their range.
    widths={(dy,t):round((z[1]-z[0])/w,4) for dy,t,z in sweep(a,x,y,w) if z}
    found=widths.values()
    return (widths.get((0,1.5),''),len(widths),min(found,default=''),max(found,default=''))

def gap_edges(row,x,level=45,reach=120,run=20):
    # Where the background visibly starts beside the bare joint. The first bright pixel must open
    # onto a bright area at least `run` pixels wide. Glints on the joint are narrower and leave a blank.
    edges=[]
    for step in (-1,1):
        bright=row[x+step:x+step*(reach+run):step]>level
        first=int(bright[:reach].argmax())
        if not bright[first:first+run].all():
            return None
        edges.append(x+step*(first+1))
    return tuple(edges)

def centers(anchors,n):
    at,ax,ay=zip(*anchors)
    return round(np.interp(n,at,ax)),round(np.interp(n,at,ay))

def smooth(gray):
    return cv2.blur(gray.astype(float),(5,5))

def paired_strength(a,x,y,w):
    # Bright 5x5 patches on both flanks, compared with a central neighborhood.
    h=round(.06*w)
    inner,outer=round(.14*w),round(.36*w)
    band=a[y-h:y+h+1]
    central=np.median(band[:,x-h:x+h+1])
    flanks=[band[:,x-outer:x-inner],band[:,x+inner:x+outer]]
    return float(min(np.max(side) for side in flanks)-central)

def run(path,out):
    sensitivity,frames,widths=[],[],[]
    for key,y,x,lo,hi,anchors in CASES:
        w=hi-lo
        for n,gray in enumerate(extract(path,key-5),key-5):
            cx,cy=centers(anchors,n)
            a=smooth(gray)
            vals=[round(paired_strength(a,cx,cy+round(d*w),w),2) for d in (-.15,0,.15)]
            frames.append([key,n,cx,cy,*vals])
            widths.append([VIEWS[key],n,cx,cy,w,*width_summary(a,cx,cy,w)])
            if n==key:
                for dy,threshold,z in sweep(a,x,y,w):
                    sensitivity.append([key,y+dy,threshold,lo,hi,
                        *( [*z,round((z[1]-z[0])/w,4)] if z else ['','',''] )])
    key,anchors,references=JOINT
    exposed=[(n,smooth(gray)) for n,gray in enumerate(extract(path,key-5),key-5)]
    for view,(lo,hi) in references.items():
        for n,a in exposed:
            cx,cy=centers(anchors,n)
            widths.append([view,n,cx,cy,hi-lo,*width_summary(a,cx,cy,hi-lo)])
    torso,hips=(hi-lo for lo,hi in references.values())
    gaps=[]
    for n,a in exposed:
        cx,cy=centers(anchors,n)
        for dy in (-8,-4,0):
            z=gap_edges(a[cy+dy],cx)
            d=z[1]-z[0] if z else None
            gaps.append([n,cy+dy,*([*z,round(d/torso,4),round(d/hips,4)] if z else ['']*4)])
    for name,rows,labels in [
        ('profiles',sensitivity,'frame,row,threshold,left_body,right_body,left_hit,right_hit,fraction'),
        ('neighbors',frames,'key,frame,x,y,above,waist,below'),
        ('widths',widths,'view,frame,x,y,reference_px,width,settings_found,lowest,highest'),
        ('joint',gaps,'frame,row,left,right,of_torso,of_hips')]:
        with (out/(name+'.csv')).open('w',newline='') as fp:
            wr=csv.writer(fp)
            wr.writerow(labels.split(','))
            wr.writerows(rows)
