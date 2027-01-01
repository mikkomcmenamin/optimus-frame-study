"""Shared loading, spectra, plotting style."""
import json, hashlib, datetime, numpy as np
from pathlib import Path
from scipy import signal
import soundfile as sf
SR, FPS, SPLIT, END = 48000, 24, 89.0, 177.8
ROOT = Path(__file__).resolve().parents[1]
RES, FIG, DATA = ROOT/'results', ROOT/'figures', ROOT/'data'
SEQ = ['#ffffff', '#cce3fd', '#84b9f3', '#338ced', '#1b64be', '#0e3d7e', '#06204a']
BLUE, ORANGE, AQUA, INK, MUTED = '#257de0', '#f47230', '#00b894', '#191919', '#666666'
def load(path):
    x, sr = sf.read(path, dtype='float64', always_2d=True); assert sr == SR, sr
    return x
def style():
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size': 9, 'axes.edgecolor': '#c9c9c9', 'axes.labelcolor': MUTED, 'xtick.color': MUTED, 'ytick.color': MUTED,
        'axes.spines.top': False, 'axes.spines.right': False, 'text.color': INK, 'axes.titlelocation': 'left', 'axes.titlesize': 10,
        'figure.facecolor': 'white', 'savefig.dpi': 150, 'legend.frameon': False, 'lines.linewidth': 1.4})
    return plt
def seqmap():
    from matplotlib.colors import LinearSegmentedColormap
    return LinearSegmentedColormap.from_list('seq', SEQ)
def stft(x, n, hop, win='hann'):
    f, t, Z = signal.stft(x, SR, win, n, n-hop, boundary=None, padded=False); return f, t, Z
def whiten(P, tn, fn):
    """dB above local background: subtract a running median over time (tn columns) and frequency (fn bins)."""
    from scipy.ndimage import median_filter
    D = 10*np.log10(P+1e-16); D = D-median_filter(D, (1, tn), mode='nearest')
    return D-median_filter(D, (fn, 1), mode='nearest') if fn else D
def save(name, obj): (RES/name).write_text(json.dumps(obj, indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))+'\n')
def freeze(stage, files):
    p = RES/'freeze.json'; L = json.loads(p.read_text())
    for f in files: L.append(dict(file=str(Path(f).name), stage=stage, sha256=hashlib.sha256(Path(f).read_bytes()).hexdigest(), utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    p.write_text(json.dumps(L, indent=1)+'\n')
