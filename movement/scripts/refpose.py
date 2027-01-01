"""Same network and settings as the audio study (rtmlib BodyWithFeet balanced, 1920-wide frames) on the showcase shots. usage: refpose.py first stop out.npz"""
import sys, numpy as np, cv2, pathlib, onnxruntime as ort
cv2.setNumThreads(1); _S = ort.InferenceSession
def ses(*a, **k):
    o = ort.SessionOptions(); o.intra_op_num_threads = 2; k['sess_options'] = o; return _S(*a, **k)
ort.InferenceSession = ses
from rtmlib import BodyWithFeet
R = pathlib.Path(__file__).resolve().parents[1]; a, b = int(sys.argv[1]), int(sys.argv[2]); m = BodyWithFeet(mode='balanced', backend='onnxruntime', device='cpu')
c = cv2.VideoCapture(str(R.parents[1]/'source/footage.f401.mp4')); c.set(cv2.CAP_PROP_POS_FRAMES, a); F, K, S = [], [], []
for i in range(a, b):
    ok, im = c.read(); k, s = m(cv2.resize(im, (1920, 1080), interpolation=cv2.INTER_AREA))
    for kk, ss in zip(k, s): F.append(i); K.append(kk); S.append(ss)
np.savez_compressed(sys.argv[3], frame=np.array(F), kpt=np.array(K, 'f4'), score=np.array(S, 'f4')); print(a, b, len(F))
