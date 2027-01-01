"""Save full showcase frames (4K) listed on the command line."""
import sys, cv2
from concurrent.futures import ThreadPoolExecutor
from common import R
V = str(R.parents[1]/'source/footage.f401.mp4'); F = list(map(int, sys.argv[1:]))
def one(f): cv2.setNumThreads(1); c = cv2.VideoCapture(V); c.set(1, f); ok, im = c.read(); cv2.imwrite(str(R/f'work/show/{f}.jpg'), im, [1, 95])
with ThreadPoolExecutor(6) as ex: list(ex.map(one, F))
