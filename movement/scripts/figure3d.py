"""A 3D figure with known joint angles, as points and as a drawing. Used only to test the pose search."""
import numpy as np, cv2
def rot(ax, d): a = np.radians(d); c, s = np.cos(a), np.sin(a); return np.array(dict(x=[[1, 0, 0], [0, c, -s], [0, s, c]], y=[[c, 0, s], [0, 1, 0], [-s, 0, c]], z=[[c, -s, 0], [s, c, 0], [0, 0, 1]])[ax])
def joints(p):
    """Body frame: x forward, y left, z up, unit = body height. Angles in degrees. knee < 0 bends backwards. chest, head, pelvis = yaw."""
    J = {}; P = rot('z', p['pelvis']); C = rot('z', p['chest']) @ rot('y', p['lean']); Hd = rot('z', p['head']); mid = np.zeros(3); down = np.array([0, 0, -1.])
    top = mid+C @ [0, 0, .29]; J['neck'] = top; J['crown'] = top+C @ [0, 0, .18]
    for s, sg in (('l', 1), ('r', -1)):
        J[s+'_ear'] = top+C @ [0, 0, .12]+Hd @ [0, sg*.045, 0]; J[s+'_hip'] = mid+P @ [0, sg*.055, 0]; hp, kn, ab, ro, an = p[s+'_leg']
        L = P @ rot('x', sg*ab) @ rot('y', -hp) @ rot('z', sg*ro); J[s+'_knee'] = J[s+'_hip']+L @ down*.245; S = L @ rot('y', kn); J[s+'_ankle'] = J[s+'_knee']+S @ down*.246
        F = S @ rot('y', an); J[s+'_heel'] = J[s+'_ankle']+F @ [-.03, 0, -.035]; J[s+'_toe'] = J[s+'_ankle']+F @ [.115, 0, -.035]
        sh, el, sa = p[s+'_arm']; J[s+'_shoulder'] = top+C @ [0, sg*.11, -.02]; A = C @ rot('x', sg*sa) @ rot('y', -sh); J[s+'_elbow'] = J[s+'_shoulder']+A @ down*.186; J[s+'_wrist'] = J[s+'_elbow']+A @ rot('y', -el) @ down*.146
    return J
def view(J, yaw, elev=6): M = rot('y', elev) @ rot('z', yaw); return {k: (M @ v)[[1, 2, 0]]*[1, -1, 1] for k, v in J.items()}    # image x, image y (down), nearness
def human(r):
    leg = lambda: (r.uniform(-25, 70), r.uniform(0, 110), r.uniform(-5, 30), r.uniform(-25, 40), r.uniform(-15, 40)); arm = lambda: (r.uniform(-50, 70), r.uniform(5, 110), r.uniform(5, 50)); pv = r.uniform(-180, 180); ch = pv+r.uniform(-45, 45)
    return dict(pelvis=pv, chest=ch, head=ch+r.uniform(-70, 70), lean=r.uniform(-5, 35), l_leg=leg(), r_leg=leg(), l_arm=arm(), r_arm=arm())
IDX = dict(crown=17, l_ear=3, r_ear=4, l_shoulder=5, r_shoulder=6, l_elbow=7, r_elbow=8, l_wrist=9, r_wrist=10, l_hip=11, r_hip=12, l_knee=13, r_knee=14, l_ankle=15, r_ankle=16, l_toe=20, r_toe=21, l_heel=24, r_heel=25)
def keypoints(V, H=800.): K = np.full((26, 2), np.nan); [K.__setitem__(i, V[k][:2]*H) for k, i in IDX.items()]; return K
def draw(V, face, back, size=300, bg=None):
    """Capsules painted from far to near. face, back: how much the visor and the back plate point at the viewer (-1..1)."""
    im = np.full((size, size, 3), (70, 120, 80), 'u1') if bg is None else bg.copy(); ys = [v[1] for v in V.values()]; xs = [v[0] for v in V.values()]; s = .84*size/max(np.ptp(ys), np.ptp(xs)); o = np.array([size/2-s*(max(xs)+min(xs))/2, size/2-s*(max(ys)+min(ys))/2]); q = lambda v: tuple(int(8*z) for z in np.asarray(v[:2])*s+o); parts = []
    def cap(a, b, w, c): parts.append(((V[a][2]+V[b][2])/2 if isinstance(a, str) else a[2], lambda: cv2.line(im, q(V[a]), q(V[b]), c, max(1, int(w*s)), 16, 3)))
    for d in 'lr':
        sh = 1.0 if (V[d+'_knee'][2] > V[('r' if d == 'l' else 'l')+'_knee'][2]) else .6; k = tuple(int(v*sh) for v in (62, 56, 54)); cap(d+'_hip', d+'_knee', .085, k); cap(d+'_knee', d+'_ankle', .062, k); cap(d+'_heel', d+'_toe', .045, (30, 30, 30)); g = tuple(int(v*(1 if sh == 1 else .8)) for v in (130, 185, 200)); cap(d+'_shoulder', d+'_elbow', .06, g); cap(d+'_elbow', d+'_wrist', .05, g)
    mid = (V['l_hip']+V['r_hip'])/2
    def trunk(): cv2.line(im, q(mid), q(V['neck']), (48, 44, 42), int(.16*s), 16, 3); a = np.array([q(V['l_shoulder']), q(V['r_shoulder']), q(.55*V['neck']+.45*mid)]); c = (120, 190, 210) if back <= 0 else (110, 110, 105); cv2.fillPoly(im, [a], c, 16, 3); cv2.polylines(im, [a], True, c, int(.05*s), 16, 3)
    def head(): c = (V['l_ear']+V['r_ear'])/2; cv2.circle(im, q(c), int(8*.062*s), (35, 32, 32), -1, 16, 3); f = V['face']; face > -.1 and cv2.circle(im, q(.45*c+.55*f), int(8*.04*s*max(.35, face)), (200, 190, 175), -1, 16, 3)
    parts += [((mid+V['neck'])[2]/2, trunk), ((V['l_ear']+V['r_ear'])[2]/2+.02, head)]; [f() for _, f in sorted(parts, key=lambda t: t[0])]; return im
def render(p, yaw, bg=None, size=300):
    J = joints(p); J['face'] = (J['l_ear']+J['r_ear'])/2+rot('z', p['head']) @ [.06, 0, 0]; f = lambda a: np.cos(np.radians(a+yaw)); return draw(view(J, yaw), f(p['head']), -f(p['chest']), size, bg)
