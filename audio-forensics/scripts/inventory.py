"""Timestamped inventory of every detected sound event plus tone passages and noted ambience.
Acoustic class is set from sound alone. Visual context is added afterwards from the silent-video measurements.
usage: inventory.py evD.csv evV.csv motion.npz gap.npz ridgeD.npz ridgeV.npz"""
import sys, pandas as pd; from common import *
E = pd.concat([pd.read_csv(p) for p in sys.argv[1:3]]).reset_index(drop=True); M = np.load(sys.argv[3]); gap = np.load(sys.argv[4])['gap']; c = M['contacts']; V = np.abs(M['vel']); ht = M['height']; names = [str(s) for s in M['names']]; L = pd.read_csv(DATA/'loudest_labels.csv'); R = []
def cls(r):
    """audio only"""
    if r.snr_db < 8: return 'weak transient'
    w = 'dull' if r.centroid < 1200 else 'mid' if r.centroid < 2500 else 'bright'; return f'{w} impact, {"short" if r.t20_ms < 15 or not np.isfinite(r.t20_ms) else "longer"} decay'
for i, r in E.iterrows():
    f = int(np.clip((r.t-.02)*FPS, 0, 4266)); fin = r.t >= 175.6; dt = r.t-c[:, 0]/FPS; k = np.flatnonzero((dt > -.07) & (dt < .096)); k = k[np.argsort(abs(dt[k]-.013))]; v = V[:, f]; j = int(np.nanargmax(v)) if np.isfinite(v).any() else None; g = gap[f] if f < len(gap) else np.nan; lab = L[abs(L.t-r.t) < .012]
    R.append(dict(id=f'E{i+1:03d}', t_s=round(r.t, 3), frame=int(r.t*FPS), set='D' if r.t < SPLIT else 'V', acoustic_class=cls(r), peak_dbfs=round(r.peak_db, 1), snr_db=round(r.snr_db, 2), centroid_hz=round(r.centroid), bandwidth_hz=round(r.bandwidth), rolloff85_hz=round(r.rolloff85), flatness=float(f'{r.flatness:.3g}'), attack_ms=None if not np.isfinite(r.attack_ms) else round(r.attack_ms, 2), t20_ms=round(r.t20_ms, 1), decay_db_per_s=None if not np.isfinite(r.decay_db_s) else round(r.decay_db_s), ild_db=round(r.ild_db, 1), itd_us=round(r.itd_us), heard_side='left' if r.ild_db > 3 else 'right' if r.ild_db < -3 else 'centre',
        detected_foot_contact=('; '.join(f"P{int(c[q, 1])+1} {'LR'[int(c[q, 2])]} {dt[q]*1e3:+.0f} ms" for q in k[:3])), player_gap_in_heights=None if not np.isfinite(g) else round(float(g), 3), players_overlap=None if not np.isfinite(g) else bool(g < .04), fastest_joint=None if j is None else names[j], fastest_joint_rad_s=None if j is None else round(float(v[j]), 1), nearest_player_height_px=round(float(np.nanmax(np.nan_to_num(ht[:, f])))), eye_note=lab.note.iloc[0] if len(lab) else '', in_fade_or_end_card=bool(fin)))
D = pd.DataFrame(R); D.to_csv(RES/'events.csv', index=False)
T = []
for p, off in ((sys.argv[5], 0.), (sys.argv[6], SPLIT)):
    q = np.load(p); g = np.convolve((q['a'] > 7) & (q['b'] > 7), np.ones(9)/9, 'same') > .5; e = np.flatnonzero(np.diff(np.r_[0, g.astype(int), 0]))
    for a, b in zip(e[::2], e[1::2]):
        if b-a >= 12 and q['t'][a]+off < END: T.append(dict(t_start_s=round(float(q['t'][a])+off, 2), t_end_s=round(float(q['t'][b-1])+off, 2), f1_hz=round(float(np.median(q['f'][a:b]))), f2_hz=round(float(np.median(q['f'][a:b])*1.0429)), shaft_rpm_if_f1_is_order_70=round(float(np.median(q['f'][a:b]))/70*60), level_above_background_db=round(float(np.median((q['a']+q['b'])[a:b])/2), 1)))
pd.DataFrame(T).to_csv(RES/'tone_passages.csv', index=False)
N = [dict(t_start_s=40.3, t_end_s=40.9, kind='harmonic call', note='half-second call with bands near 1.4 and 2.7 kHz. Source unknown: a spectator or a bird. Read from a spectrogram, not tested'), dict(t_start_s=0, t_end_s=177.4, kind='ambience', note='continuous broadband bed: wind, distant crowd, traffic not separable'), dict(t_start_s=0, t_end_s=89, kind='chirps', note='short falling chirps near 5-6.5 kHz in sets of three, probably birds. Times in chirps.json'), dict(t_start_s=130.3, t_end_s=130.7, kind='best breath-template match', note='score 0.61; not confirmed as breath'), dict(t_start_s=175.6, t_end_s=177.4, kind='fade-out', note='level falls about 40 dB'), dict(t_start_s=177.8, t_end_s=184.2, kind='end card', note='no match footage')]
(RES/'inventory.json').write_text(json.dumps(dict(note='Times are seconds in the published file. Sound class from audio only; visual fields from silent video. Detected foot contacts have about 85% recall and precision.', transient_events=json.loads(D.to_json(orient='records')), tone_passages=T, other=N), indent=1)+'\n')
print(len(D), 'events |', D.acoustic_class.value_counts().to_dict()); print('overlap share', D.players_overlap.mean(), 'with contact', (D.detected_foot_contact != '').mean()); print(len(T), 'tone passages', sum(t['t_end_s']-t['t_start_s'] for t in T)); print(pd.DataFrame(T).sort_values('level_above_background_db', ascending=False).head(8).to_string())
