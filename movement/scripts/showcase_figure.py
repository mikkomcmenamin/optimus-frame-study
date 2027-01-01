"""Figure: open elbows in the showcase video (source/footage.f401.mp4). Brightened (gamma .55); no sharpening."""
import cv2, numpy as np
from common import R
O = 600
def crop(f, x, y, r, n, s):
    im = cv2.imread(str(R/f'work/show/{f}.jpg')); q = O/2/r; t = cv2.warpAffine(im, np.array([[q, 0, O/2-q*x], [0, q, O/2-q*y]]), (O, O), flags=cv2.INTER_CUBIC); t = np.clip((t/255.)**.55*255, 0, 255).astype('u1')
    b = np.full((74, O, 3), 255, 'u1'); cv2.putText(b, n, (10, 30), 0, .78, (20, 20, 20), 2, 16); cv2.putText(b, s, (10, 60), 0, .56, (90, 90, 90), 1, 16); return np.vstack([b, t])
T = [crop(1497, 2255, 1311, 135, 'Player on the pitch', 'showcase 1:02.4, frame 1497'), crop(1485, 1697, 1286, 120, 'Player on the pitch', 'showcase 1:01.9, frame 1485'), crop(2392, 1800, 1350, 135, 'Same design, indoors', 'showcase 1:39.8, frame 2392'),
     crop(2830, 2002, 800, 125, 'Same design, at a shelf', 'showcase 1:58.0, frame 2830'), crop(2834, 2026, 790, 125, 'Same arm, bent further', 'showcase 1:58.2, frame 2834'), crop(372, 2560, 1560, 330, 'Uncovered gold robot: different elbow', 'showcase 0:15.5, frame 372')]
g = np.full((674, 12, 3), 255, 'u1'); row = lambda L: np.hstack([L[0], g, L[1], g, L[2]])
cv2.imwrite(str(R/'figures/elbow_showcase.jpg'), np.vstack([row(T[:3]), row(T[3:])]), [1, 92])
