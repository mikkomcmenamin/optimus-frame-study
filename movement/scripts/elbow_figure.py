import cv2, numpy as np
from common import *
c = R/'work/cand'; rd = lambda n: cv2.imread(str(c/n)); z = lambda n, r, k: rd(n)[660*r:660*(r+1), 660*k:660*(k+1)]; g = lambda r, k: cv2.resize(rd('gold_elbow.jpg')[500*r:500*(r+1), 500*k:500*(k+1)], (660, 660), interpolation=cv2.INTER_CUBIC)
def lab(t, s): t = t.copy(); cv2.rectangle(t, (0, 0), (660, 52), (0, 0, 0), -1); cv2.putText(t, s, (12, 36), 0, .85, (255, 255, 255), 2, 16); return t
T = [lab(z('z2562.jpg', 0, 1), 'Player 1, left elbow, 1:46.6'), lab(z('z2467.jpg', 1, 0), 'Player 1, right elbow, 1:42.8'), lab(z('z311.jpg', 0, 2), 'Player 2, right elbow, 0:13.0'), lab(g(0, 0), 'Uncovered robot, left elbow'), lab(g(1, 2), 'Uncovered robot, right elbow'), lab(g(0, 3), 'Uncovered robot, left elbow')]
cv2.imwrite(str(R/'figures/elbows.jpg'), np.vstack([np.hstack(T[:3]), np.hstack(T[3:])]), [1, 90])
