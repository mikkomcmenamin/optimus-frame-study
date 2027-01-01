"""Check the published results against each other, without media. Changes nothing unless asked."""
import argparse
import csv
import io
import json
from pathlib import Path
import numpy as np
from figures import distribution
from sound import WINDOWS, counts

def check(ok,name,problem):
    if not ok:
        raise ValueError(f'{name}: {problem}')

def table(root,name):
    with (root/name).open(newline='') as f:
        return list(csv.DictReader(f))

def event_table(peaks_by_window):
    # Nearest detected peak for every marked plant, as the exact text of events.csv.
    out=io.StringIO(newline='')
    writer=csv.writer(out)
    writer.writerow(['window_start_frame','frame','time_s','nearest_peak_s','peak_minus_plant_ms','within_50ms'])
    for w,peaks in zip(WINDOWS,peaks_by_window):
        for frame in w['plants']:
            t=frame/24
            closest=min(peaks,key=lambda p:abs(p-t))
            writer.writerow([w['start'],frame,round(t,5),closest,round((closest-t)*1000,2),
                             int(abs(closest-t)<=.050001)])
    return out.getvalue()

def audit_sound(root):
    a=json.loads((root/'audio.json').read_text())
    check(a['contacts']==sum(len(w['plants']) for w in WINDOWS),'audio.json','contacts differ from events.json')
    for test in a['tests']:
        tol=test['ms']/1000
        hits=[int(counts(np.array(w['plants'])/24-w['start']/24,np.rint((np.array(p)-w['start']/24)*200)/200,
                         (w['stop']-w['start'])/24,tol)[0]) for w,p in zip(WINDOWS,a['peaks_s'])]
        check(test['by_window']==hits and test['hits']==sum(hits),'audio.json',f"hits at {test['ms']} ms")
        pmf=distribution(a['peaks_s'],tol)
        tail=pmf[test['hits']:].sum()
        # Five standard errors of the 50,000 simulated shifts.
        check(abs(tail-test['upper_tail'])<5*np.sqrt(tail*(1-tail)/50000)+1e-4,'audio.json',f"upper tail at {test['ms']} ms")
        print(f"±{test['ms']} ms: {test['hits']} hits, exact shift mean {pmf@np.arange(len(pmf)):.4f}, upper tail {tail:.5f}")
    check((root/'events.csv').read_bytes().decode()==event_table(a['peaks_s']),'events.csv','differs from audio.json and events.json')
    for offset in range(-2,3):
        hits=sum(min(abs(np.asarray(peaks)-(n+offset)/24))<=.050001
            for w,peaks in zip(WINDOWS,a['peaks_s']) for n in w['plants'])
        print('Frame offset',offset,'non-wrapping hits',hits)

def audit_waist(root):
    grid={}
    for r in table(root,'profiles.csv'):
        found=[r[k]!='' for k in ('left_hit','right_hit','fraction')]
        check(all(found) or not any(found),'profiles.csv',f'partly blank row {r}')
        if all(found):
            width=(int(r['right_hit'])-int(r['left_hit']))/(int(r['right_body'])-int(r['left_body']))
            check(round(width,4)==float(r['fraction']),'profiles.csv',f'fraction in {r}')
        grid.setdefault(r['frame'],[]).append(r['fraction'])
    views={}
    for r in table(root,'widths.csv'):
        views.setdefault(r['view'],[]).append(r)
        if r['frame'] in grid:
            # The stated setting is third: middle row, threshold 1.5.
            stated=grid[r['frame']][2]
            found=[float(v) for v in grid[r['frame']] if v]
            check([r['width'],int(r['settings_found']),float(r['lowest']),float(r['highest'])]==
                  [stated,len(found),min(found),max(found)],'widths.csv',f"frame {r['frame']} differs from profiles.csv")
    for view,rows in views.items():
        stated=[float(r['width']) for r in rows if r['width']]
        check(len(rows)==11,'widths.csv',f'{view} needs 11 frames')
        print(f"{view}: stated setting works in {len(stated)}/11 frames, {min(stated):.0%} to {max(stated):.0%}; "
              f"{sum(int(r['settings_found']) for r in rows)}/220 settings, "
              f"{min(float(r['lowest']) for r in rows if r['lowest']):.0%} to {max(float(r['highest']) for r in rows if r['highest']):.0%}")

def audit_joint(root):
    sizes={r['view']:int(r['reference_px']) for r in table(root,'widths.csv')}
    rows=table(root,'joint.csv')
    read=[r for r in rows if r['left']]
    for r in read:
        gap=int(r['right'])-int(r['left'])
        for column,view in (('of_torso','joint/torso'),('of_hips','joint/hips')):
            check(round(gap/sizes[view],4)==float(r[column]),'joint.csv',f'{column} in {r}')
    for column in ('of_torso','of_hips'):
        values=[float(r[column]) for r in read]
        print(f"visible joint {column}: {min(values):.0%} to {max(values):.0%}, {len(read)}/{len(rows)} rows readable")

def audit_shots(root):
    rows=[{k:float(v) for k,v in r.items()} for r in table(root,'matches.csv')]
    for r in rows:
        check(r['show_end_exclusive']-r['show_start']==r['n'] and .95<=r['min_r']<=r['mean_r'],'matches.csv',r)
    print(f"{len(rows)} shared shots, {sum(r['n'] for r in rows):.0f} frames")

def audit(root):
    audit_sound(root)
    audit_waist(root)
    audit_joint(root)
    audit_shots(root)
    print('The published results agree with each other. This does not check them against the footage.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write-events',action='store_true',help='regenerate results/events.csv first')
    root=Path('results')
    if parser.parse_args().write_events:
        peaks=json.loads((root/'audio.json').read_text())['peaks_s']
        (root/'events.csv').write_bytes(event_table(peaks).encode())
    audit(root)
