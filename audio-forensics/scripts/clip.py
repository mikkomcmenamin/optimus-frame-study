"""Annotated excerpt: video with the measured skeleton, live spectrogram, impacts, foot contacts and joint speed.
usage: clip.py match.wav video_1920.mp4 t0 t1 name "caption" [fmax_khz]"""
import sys, subprocess, pandas as pd, cv2; from common import *
plt = style(); wav, vid, a, b, name, cap = sys.argv[1:7]; a, b = float(a), float(b); fmax = float(sys.argv[7]) if len(sys.argv) > 7 else 12
M = np.load(DATA/'motion.npz'); K, H, C = M['kpt'], M['height'], M['contacts']; V = np.abs(M['vel']); E = pd.read_csv(RES/'events.csv'); E = E[E.snr_db > 8]; x = load(wav); W, VH, PH = 1280, 676, 384; u = np.arange(4267)/FPS
BONES = [(5, 6), (5, 7), (7, 9), (6, 8), (8, 10), (5, 11), (6, 12), (11, 12), (11, 13), (13, 15), (12, 14), (14, 16)]; COL = [(222, 125, 37), (48, 114, 244)]   # BGR: player 1 blue, player 2 orange
fig, ax = plt.subplots(2, 1, figsize=(W/100, PH/100), dpi=100, gridspec_kw=dict(height_ratios=[2.6, 1]), sharex=True); f, t, Z = signal.stft(x[int(max(0, a-.2)*SR):int((b+.2)*SR)].mean(1), SR, 'hann', 1024, 864, boundary=None); P = 10*np.log10(abs(Z)**2+1e-13); k = (f > 100) & (f < fmax*1e3); P = P[k]-np.percentile(P[k], 15, axis=1)[:, None]
ax[0].pcolormesh(t+max(0, a-.2), f[k]/1e3, P, cmap=seqmap(), vmin=3, vmax=38, shading='nearest', rasterized=True); ax[0].set_ylim(-fmax*.14, fmax); ax[0].set_ylabel('kHz'); e = E.t_s[(E.t_s > a) & (E.t_s < b)]; c = C[:, 0]/FPS; c = c[(c > a) & (c < b)]
ax[0].vlines(e, -fmax*.065, -fmax*.01, color=ORANGE, lw=2); ax[0].vlines(c, -fmax*.135, -fmax*.08, color=AQUA, lw=2); ax[0].set_xlim(a, b); i = slice(int(a*FPS), int(b*FPS)+1)
for p, cc in ((0, BLUE), (1, ORANGE)): ax[1].plot(u[i], np.nanmax(V[p*6:p*6+6, i], 0), color=cc, lw=1.5, label=f'player {p+1}, fastest joint')
ax[1].set_ylabel('rad/s'); ax[1].set_ylim(0); ax[1].legend(loc='upper right', fontsize=8, ncol=2); ax[1].set_xlabel('seconds. Orange ticks: impacts heard. Green ticks: foot contacts seen'); fig.subplots_adjust(left=.055, right=.99, top=.97, bottom=.13, hspace=.08); fig.canvas.draw(); base = cv2.cvtColor(np.asarray(fig.canvas.buffer_rgba())[..., :3], cv2.COLOR_RGB2BGR)
x0, x1 = (ax[0].transData.transform([(a, 0), (b, 0)])[:, 0]); cv = cv2.VideoCapture(vid); cv.set(1, int(round(a*FPS))); n = int(round((b-a)*FPS)); s = W/1920; tmp = FIG.parent/'excerpts'/f'{name}.wav'; sf.write(tmp, x[int(a*SR):int(b*SR)], SR)
q = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{VH+PH}', '-r', str(FPS), '-i', '-', '-i', str(tmp), '-c:v', 'libx264', '-threads', '3', '-crf', '20', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(tmp.with_suffix('.mp4'))], stdin=subprocess.PIPE)
for m in range(n):
    fr = int(round(a*FPS))+m; ok, im = cv.read(); im = cv2.resize(im, (W, VH), interpolation=cv2.INTER_AREA); now = fr/FPS
    for p in (0, 1):
        if fr < 4267 and np.isfinite(H[p, fr]):
            z = (K[p, fr]*s).astype(int); [cv2.line(im, tuple(map(int, z[g])), tuple(map(int, z[h])), COL[p], 2, cv2.LINE_AA) for g, h in BONES]
    for r in C[(C[:, 0] >= fr-3) & (C[:, 0] <= fr)]: z = K[int(r[1]), fr][[15, 16][int(r[2])]]*s; cv2.circle(im, tuple(z.astype(int).tolist()), 16, (148, 184, 0), 3, cv2.LINE_AA) if np.isfinite(z).all() else 0
    cv2.rectangle(im, (0, VH-34), (W, VH), (25, 25, 25), -1); cv2.putText(im, cap, (14, VH-11), cv2.FONT_HERSHEY_SIMPLEX, .56, (255, 255, 255), 1, cv2.LINE_AA); cv2.putText(im, f'{now:7.2f} s', (W-110, VH-11), cv2.FONT_HERSHEY_SIMPLEX, .56, (255, 255, 255), 1, cv2.LINE_AA)
    if ((E.t_s >= now-.1) & (E.t_s <= now+1/FPS)).any(): cv2.rectangle(im, (2, 2), (W-3, VH-37), (48, 114, 244), 5)
    pn = base.copy(); X = int(x0+(now-a)/(b-a)*(x1-x0)); cv2.line(pn, (X, 8), (X, PH-52), (25, 25, 25), 1); q.stdin.write(np.vstack([im, pn]).tobytes())
q.stdin.close(); q.wait(); tmp.unlink(); print(name, tmp.with_suffix('.mp4').stat().st_size//1000, 'kB')
