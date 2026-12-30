"""The kit in one page: a jar of pickles. python tools/native/bl.py art/lib/example_jar.py out_folder"""
import time, math
import numpy as np
import house as H, paint as P
T = time.time()
H.begin()
glass = H.lathe('glass', [(0, 0), (.078, 0), (.092, .012), (.095, .05), (.095, .175), (.088, .195), (.072, .205), (.072, .21)], 12)
lid = H.lathe('lid', [(.076, .2), (.082, .203), (.082, .238), (.076, .247), (.03, .249), (0, .247)], 12)
s = P.Skin([glass, lid], density=128)
print('skin', s.w, s.h, 'used %.2f' % s.used, '%.1fs' % (time.time() - T))
s.paint('leaf', 2.4, s.of('glass'), band=(s.z, 0, .2, .8))
# pickles pressed against the glass
a = np.arctan2(s.x, -s.y)
for i in range(9):
    c = i / 9 * math.tau - math.pi
    d = np.abs((a - c + math.pi) % math.tau - math.pi)
    m = s.of('glass') & (d < .27) & (s.z > .02) & (s.z < .155 + .015 * (i % 3))
    s.paint('leaf', 3.2 - (d / .27) ** 2 * 1.6, m, edge=0)
    s.line('leaf', 4, m & (P.noise(s.p, .014, 3) > .74))
s.paint('leaf', 4.4, s.of('glass') & (s.z > .178) & (s.z < .2), form=.2)
lab = H.Pix(26, 13, ('cream', 3)); lab.rect(0, 0, 26, 2, ('red', 3)).rect(0, 11, 26, 2, ('red', 3)); lab.text(2, 4, 'AGNES', ('leaf', 1))
for turn in (0, math.pi):
    r = (math.cos(turn), math.sin(turn), 0)
    u = s.of('glass') & (np.abs((a - turn + math.pi) % math.tau - math.pi) < 1.02) & (s.z > .05) & (s.z < .152)
    i = np.floor(((a - turn + math.pi) % math.tau - math.pi) * .095 * 128 + 13).astype(int); j = 12 - np.floor((s.z - .05) * 128).astype(int)
    u &= (i >= 0) & (i < 26) & (j >= 0) & (j < 13); s.pix.a[u] = lab.a[np.clip(j, 0, 12), np.clip(i, 0, 25)][u]
s.paint('amber', 2.6, s.of('lid')); s.line('amber', 4.3, s.of('lid') & (s.nz > .9) & (np.hypot(s.x, s.y) > .05) & (np.hypot(s.x, s.y) < .058))
s.wear('amber', 5, .3, s.of('lid'))
s.done('pickles_wet')
s.pix.big(4).save(H.args[0] + '/try_jar_tex.png')
print('painted %.1fs' % (time.time() - T))
H.review(H.args[0] + '/try_jar.jpg', [glass, lid])
print('reviewed %.1fs' % (time.time() - T))
