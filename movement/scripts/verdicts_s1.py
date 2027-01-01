"""Verdict per S1 flag after looking at full-resolution frames. Writes results/pose_candidates_s1.csv"""
import pandas as pd, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; d = pd.read_csv(R/'results/pose_screen.csv')
W = {('K_l', 4102): 'Both knees fold the normal way in every frame. Network swapped the two legs', ('K_r', 688): 'Players overlap. Both figures fold normally. Network took the other player\'s leg', ('K_r', 1447): 'Seen from behind while running, trailing leg swings out. Foot points away from the camera, so the sign is not defined',
     ('K_r', 2651): 'Players overlap. Both knees fold normally', ('K_r', 2659): 'Players overlap. Both knees fold normally, the near foot points at the camera', ('T', 2118): 'Chest and hips both seen from behind. Dark cloth in shadow misread by the network'}
d['verdict'] = 'rejected'; d['reason'] = [W.get((r.code, r['first']), 'Visor and chest face roughly the same way, clearly under 90 deg apart. Network misread the ears on the smooth helmet') for _, r in d.iterrows()]
d.to_csv(R/'results/pose_candidates_s1.csv', index=False, float_format='%.2f'); print(d.groupby(['code', 'verdict']).size())
