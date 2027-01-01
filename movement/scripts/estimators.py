"""Estimators to be used in Stage 2, tested here on synthetic data with known answers."""
import numpy as np
def envelope_ratio(La, Lb, cl, q=90):
    """Length ratio A/B from projected lengths: a projection never exceeds the true length, so compare upper percentiles inside
    each cluster (the image scale cancels), then average log ratios over clusters. Returns ratio and per-cluster logs."""
    r = np.array([np.log(np.nanpercentile(La[cl == c], q)/np.nanpercentile(Lb[cl == c], q)) for c in np.unique(cl)]); return np.exp(r.mean()), r
def gravity(t, y_px, d_px, d_m=.22):
    """Downward acceleration (m/s2) from ball height in pixels (image y, down) and ball diameter in pixels."""
    return 2*np.polyfit(t, y_px*d_m/np.median(d_px), 2)[0]
def peak_speed(a, fps=24): return np.nanmax(np.abs((a[2:]-a[:-2])*fps/2))
