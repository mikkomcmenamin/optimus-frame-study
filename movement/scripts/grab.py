"""Save the sampled full-resolution frames and person boxes (YOLOX, boxes only, for cropping). usage: grab.py part parts"""
import sys, numpy as np, pandas as pd, cv2, pathlib, json, glob, onnxruntime as ort
cv2.setNumThreads(1); R = pathlib.Path(__file__).resolve().parents[1]; S = R.parents[1]/'source'
p, n = int(sys.argv[1]), int(sys.argv[2]); d = pd.read_csv(R/'data/sample.csv').iloc[p::n]
_S = ort.InferenceSession
def ses(*a, **k):
    o = ort.SessionOptions(); o.intra_op_num_threads = 1; k['sess_options'] = o; return _S(*a, **k)
ort.InferenceSession = ses
from rtmlib import YOLOX
det = YOLOX(glob.glob(str(pathlib.Path.home()/'.cache/rtmlib/hub/checkpoints/yolox_m*.onnx'))[0], model_input_size=(640, 640), score_thr=.3, backend='onnxruntime', device='cpu')
cap = dict(match=cv2.VideoCapture(str(S/'match.mp4')), show=cv2.VideoCapture(str(S/'footage.f401.mp4'))); (R/'work/frames').mkdir(exist_ok=True); out = {}
for r in d.itertuples():
    c = cap[r.video]; c.set(cv2.CAP_PROP_POS_FRAMES, r.frame); ok, im = c.read(); assert ok and int(c.get(cv2.CAP_PROP_POS_FRAMES)) == r.frame+1
    cv2.imwrite(str(R/f'work/frames/{r.id}.jpg'), im, [1, 96]); b = det(cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)); out[r.id] = (np.array(b)*2).round().tolist()
json.dump(out, open(R/f'work/boxes{p}.json', 'w')); print(p, len(out))
