"""Pose network on a silent proxy. Runs on one frame range so ranges can be processed in parallel.
usage: pose.py proxy.mp4 first stop out.npz"""
import sys, functools, numpy as np, cv2, onnxruntime as ort
cv2.setNumThreads(1)
_S = ort.InferenceSession
def session(*a, **k):                       # cap threads so parallel ranges do not oversubscribe
    o = ort.SessionOptions(); o.intra_op_num_threads = 2; o.inter_op_num_threads = 1
    k['sess_options'] = o
    return _S(*a, **k)
ort.InferenceSession = session
from rtmlib import BodyWithFeet
path, a, b, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
model = BodyWithFeet(mode='balanced', backend='onnxruntime', device='cpu')
cap = cv2.VideoCapture(path); cap.set(cv2.CAP_PROP_POS_FRAMES, a)
F, K, S = [], [], []
for i in range(a, b):
    ok, img = cap.read()
    if not ok: break
    k, s = model(img)
    for kk, ss in zip(k, s): F.append(i); K.append(kk); S.append(ss)
np.savez_compressed(out, frame=np.array(F), kpt=np.array(K, 'f4'), score=np.array(S, 'f4'))
print(a, b, len(F))
