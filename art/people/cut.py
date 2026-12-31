"""Patterns. Where the cloth of a coat, a shirt or a pair of trousers lies before it hangs.

A top is a grid. Columns run from the middle of the front, round the figure's left, to the
middle of the back; rows run from the neck to the hem. The armhole is a hole in the grid and
the sleeve is another grid sewn to its edge, point to point. The right side is the mirror."""
import numpy as np

import cloth as C
import flesh

FRONT, SIDE, BACK = 6, 4, 6                 # columns of half a top: to the armhole, over the arm, to the middle
HALF = FRONT + SIDE + BACK
YOKE, HOLE = 2, 4                           # rows from neck to shoulder point, and down the armhole
HEART = np.array([0, -.01, 1.05])           # a point inside the chest that sees all of the shoulders


def curve(xs, x):
    """A smooth line through (place, value) pairs."""
    from scipy.interpolate import PchipInterpolator
    k = np.array(sorted(xs.items()), float) if isinstance(xs, dict) else np.asarray(xs, float)
    return PchipInterpolator(k[:, 0], k[:, 1], extrapolate=True)(np.clip(x, k[0, 0], k[-1, 0]))


class Top:
    """points, quads, and which panel each quad is cut from: front_l front_r back sleeve_l sleeve_r."""

    def __init__(self, form, ease=.03, shoulder=.016, neck=(.080, .080), neck_z=(1.165, 1.208, 1.222), under=1.02, wide=.018,
                 hem=.55, tail=0.0, rows=11, flare=.0, taper=.12, waist=None, sleeve=(.078, .070, .060), past=.05, sleeve_rows=13, oval=(1.0, 1.0)):
        """ease: room at the chest. wide: how far the shoulder drops past the joint. under: height of
        the underarm. flare: extra room at the hem. taper: how readily the cloth falls inwards.
        sleeve: radius at arm, elbow, cuff. past: how far beyond the wrist (less than 0: short of it). oval: how much wider
        the cuff is than round across the hand, and through it. tail: longer behind (or a list,
        front to back)."""
        self.form = form
        k = np.arange(HALF + 1)
        G = np.full((YOKE + HOLE + rows + 1, HALF + 1, 3), np.nan)
        th = np.pi * k / HALF
        # neck
        cy = .012
        z = curve([(0, neck_z[0]), (.5, neck_z[1]), (1, neck_z[2])], k / HALF)
        G[0] = np.stack([neck[0] * np.sin(th), cy - neck[1] * np.cos(th), z], 1)
        # the ring through the shoulder point: across and up are chosen, depth is measured on the body
        S = flesh.SHOULDER
        tip = S[0] + wide
        f, bk = np.arange(FRONT + 1), np.arange(FRONT + SIDE, HALF + 1)
        up = np.arange(FRONT + 1, FRONT + SIDE)
        key = {0: (0, 1.095), 2: (.36 * tip, 1.102), 4: (.70 * tip, 1.125), FRONT: (.965 * tip, 1.166), FRONT + SIDE: (.965 * tip, 1.168), HALF - 4: (.70 * tip, 1.142), HALF - 2: (.36 * tip, 1.128), HALF: (0, 1.125)}
        X2, Z2 = (curve({q: v[i] for q, v in key.items()}, k) for i in (0, 1))
        # under the arm
        a = curve({0: 0, FRONT: 1.02, FRONT + SIDE / 2: np.pi / 2, FRONT + SIDE: np.pi - 1.02, HALF: np.pi}, k)
        zu = np.full(HALF + 1, under)
        r = form.reach(zu, a) + ease
        G[6] = np.stack([r * np.sin(a), form.axis(zu) - r * np.cos(a), zu], 1)
        e = curve({0: ease, 3: ease, FRONT: ease * .7 + shoulder * .3, FRONT + SIDE: ease * .7 + shoulder * .3, HALF: ease * .8}, k)
        for j, (t0, t6, m) in {1: (.5, 0, .6), 2: (0, 0, .85), 3: (0, .27, 1), 4: (0, .54, 1), 5: (0, .79, 1)}.items():
            X = X2 * (1 - t0 - t6) + G[0, :, 0] * t0 + G[6, :, 0] * t6
            Zz = Z2 * (1 - t0 - t6) + G[0, :, 2] * t0 + G[6, :, 2] * t6
            for cs, way in ((f, -1), (bk, 1)):
                G[j, cs] = form.out(np.stack([X[cs], np.full(len(cs), .008), Zz[cs]], 1), (0, way, 0), e[cs] * m)
        # over the shoulder: here height is measured
        for j, x in ((1, (tip + neck[0]) / 2), (2, tip)):
            y = np.linspace(G[j, FRONT, 1] * .72, G[j, FRONT + SIDE, 1] * .72, SIDE + 1)[1:-1]
            xx = x + (.004 if j == 2 else 0) * np.array([0, 1, 0])
            G[j, up] = form.out(np.stack([np.broadcast_to(xx, 3), y, np.full(3, 1.12)], 1), (0, 0, 1), shoulder * (.7 if j == 1 else 1), far=.22)
        # down to the hem, never following the body back in faster than cloth would
        Z = np.linspace(under, hem, rows + 1)
        zz = np.linspace(under, hem - np.max(tail), 60)
        R = np.zeros((60, HALF + 1))
        R[0] = r
        for i in range(1, 60):
            want = form.reach(np.full(HALF + 1, max(zz[i], .3)), a) + ease * .8
            if waist:
                want = want + waist[1] * np.exp(-((zz[i] - waist[0]) / .05) ** 2)
            R[i] = np.maximum(want, R[i - 1] - taper * (zz[0] - zz[1]))
        R += flare * np.clip((under - .12 - zz) / (under - .12 - hem), 0, 2)[:, None] * (1 + .35 * np.cos(2 * a))
        drop = np.interp(a, np.linspace(0, np.pi, len(tail)), tail) if np.ndim(tail) else tail * np.clip((a - np.pi * .5) / (np.pi * .5), 0, 1) ** 1.4
        for j in range(1, rows + 1):
            zc = under + (Z[j] - under) * (1 + drop / (under - hem))
            rr = np.array([np.interp(-zc[c], -zz, R[:, c]) for c in range(HALF + 1)])
            G[6 + j] = np.stack([rr * np.sin(a), np.interp(zc, zz[::-1], form.axis(zz)[::-1]) * .5 + form.axis(under) * .5 - rr * np.cos(a), zc], 1)
        G[:, [0, HALF], 0] = 0
        self.G, self.rows = G, G.shape[0]
        id_ = np.full(G.shape[:2], -1)
        ok = ~np.isnan(G[..., 0])
        id_[ok] = np.arange(ok.sum())
        P = [G[ok]]
        F, panel, at = [], [], []
        for j in range(G.shape[0] - 1):
            for c in range(HALF):
                q = [id_[j, c], id_[j + 1, c], id_[j + 1, c + 1], id_[j, c + 1]]
                if min(q) >= 0 and not (2 <= j < 6 and FRONT <= c < FRONT + SIDE):
                    F.append(q)
                    panel.append(0 if c < FRONT + SIDE // 2 else 1)
                    at.append((j, c))
        # the armhole, starting low at the front, over the top, down the back and along underneath
        f, b = FRONT, FRONT + SIDE
        loop = [id_[j, f] for j in range(6, 2, -1)] + [id_[2, c] for c in range(f, b)] + [id_[j, b] for j in range(2, 6)] + [id_[6, c] for c in range(b, f, -1)]
        self.loop = np.array(loop)
        A = np.vstack(P)[self.loop]
        n, m = sum(len(p) for p in P), len(loop)
        E, W = flesh.ELBOW, flesh.WRIST
        end = W + (C.unit(W - E) * .4 + flesh.HAND_AXES[:, 2] * .6) * past + flesh.HAND_AXES[:, 0] * max(past, 0) * .15
        c0 = A.mean(0)
        path = np.array([c0, c0 * .35 + (S * .45 + E * .55) * .65, E + [0, .004, 0], (E + W) / 2 + [0, .002, 0], W, end])
        if past < .004:
            path = path[:-1]
        seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
        t = np.linspace(0, 1, sleeve_rows + 1)
        stop = 1 + min(past, 0) / seg[-1]                  # a sleeve that ends before the wrist
        cen = np.stack([curve(np.c_[seg / seg[-1], path[:, i]], t * stop) for i in range(3)], 1)
        d = C.unit(np.gradient(cen, axis=0))
        n0 = C.unit(np.cross(A - c0, np.roll(A, -1, 0) - c0).sum(0))
        n0 = n0 if n0[0] > 0 else -n0
        turn = np.clip(t / .32, 0, 1)
        turn = turn * turn * (3 - 2 * turn)
        d = C.unit(n0 * (1 - turn[:, None]) + d * turn[:, None])
        out = np.array([.74, 0, .67])
        e1 = C.unit(out - d * (d @ out)[:, None])
        e2 = np.cross(e1, d)                       # towards the back, on the left arm
        q = A - c0
        ph = np.unwrap(np.arctan2(q @ e2[0], q @ e1[0]))
        even = np.linspace(0, 2 * np.pi, m, endpoint=False)
        even = even + (ph - even).mean()
        ra = np.hypot(q @ e1[0], q @ e2[0])
        off = q @ d[0]
        el = np.linalg.norm(cen - E, axis=1).argmin() / sleeve_rows
        rad = curve([(0, ra.mean()), (.30, sleeve[0]), *([(el, sleeve[1])] if .35 < el < .95 else []), (1, sleeve[2])], t)
        S_ = [A]
        for j in range(1, sleeve_rows + 1):
            w = np.clip(t[j] / .36, 0, 1)
            w = w * w * (3 - 2 * w)
            pj, rj = ph * (1 - w) + even * w, ra * (1 - w) + rad[j] * w
            k = np.clip((t[j] - .62) / .26, 0, 1)
            k = k * k * (3 - 2 * k)
            side = C.unit(flesh.HAND_AXES[:, 0] - d[j] * (d[j] @ flesh.HAND_AXES[:, 0]))       # across the hand
            q_ = rj[:, None] * (np.cos(pj)[:, None] * e1[j] + np.sin(pj)[:, None] * e2[j])
            a_ = q_ @ side
            q_ = q_ + side * (a_ * (oval[0] - 1) * k)[:, None] + (q_ - side * a_[:, None]) * (oval[1] - 1) * k
            S_.append(cen[j] + q_ + d[j] * (off * (1 - w))[:, None])
        ids = [self.loop] + [n + m * j + np.arange(m) for j in range(sleeve_rows)]
        P.append(np.vstack(S_[1:]))
        for j in range(sleeve_rows):
            for i in range(m):
                i2 = (i + 1) % m
                F.append([ids[j][i], ids[j + 1][i], ids[j + 1][i2], ids[j][i2]])
                panel.append(2)
                at.append((j, i))
        self.sleeve_ids, self.sleeve_axis, self.sleeve_mid = np.array(ids), d, cen
        L, F, panel, at = np.vstack(P), np.array(F), np.array(panel), np.array(at)
        # the other half
        nl = len(L)
        mid = np.abs(L[:, 0]) < 1e-9
        mir = np.full(nl, -1)
        mir[mid] = np.nonzero(mid)[0]
        mir[~mid] = nl + np.arange((~mid).sum())
        R = L[~mid] * [-1, 1, 1]
        self.P = np.vstack([L, R])
        self.F = np.vstack([F, mir[F][:, [3, 2, 1, 0]]])
        self.mir = mir
        self.id = np.stack([id_, np.where(id_ >= 0, mir[np.maximum(id_, 0)], -1)])       # side, row, column
        self.sleeves = np.stack([self.sleeve_ids, mir[self.sleeve_ids]])
        self.panel = np.r_[np.array(['front_l', 'back_l', 'sleeve_l'])[panel], np.array(['front_r', 'back_r', 'sleeve_r'])[panel]]
        self.at = np.vstack([at, at])
        self.side = np.r_[np.zeros(len(F), int), np.ones(len(F), int)]
        self.arm = np.r_[panel == 2, panel == 2]

    def ring(self, row):
        """The points of a row, all the way round."""
        l, r = self.id[0, row], self.id[1, row]
        return np.r_[l, r[1:-1][::-1]]

    def charts(self, P, N, W):
        """The trunk (columns -16 to 16, 0 at the middle of the front) and both sleeves, to sew on."""
        from sew import Chart
        t = np.hstack([self.id[1][:, :0:-1], self.id[0][:, :-1]])
        return {'trunk': Chart(t, P, N, W, True, -HALF), 'sleeve_l': Chart(self.sleeves[0], P, N, W, True), 'sleeve_r': Chart(self.sleeves[1][:, ::-1], P, N, W, True)}

    def seams(self, P, middle_back=True):
        """Where one piece of cloth is sewn to the next, as runs of points."""
        j = FRONT + SIDE // 2
        out = {'seam': [], 'arm': [], 'hem': [], 'neck': [], 'cuff': []}
        for s in (0, 1):
            i = self.id[s]
            out['seam'] += [P[i[:YOKE + 1, j]], P[i[YOKE + HOLE:, j]], P[self.sleeves[s][:, 14]]]
            lp = self.sleeves[s][0]
            out['arm'].append(P[np.r_[lp, lp[:1]]])
            c = self.sleeves[s][-1]
            out['cuff'].append(P[np.r_[c, c[:1]]])
        if middle_back:
            out['seam'].append(P[self.id[0][:, HALF]])
        for k, r in (('neck', 0), ('hem', self.rows - 1)):
            q = self.ring(r)
            out[k].append(P[np.r_[q, q[:1]]])
        return out

    def lay_flat(self, part):
        """Pattern places for the whole top: two fronts, one back, two sleeves opened along the underarm."""
        from sew import grid_uv
        uv = np.zeros((len(self.F), 4, 2))
        pan = np.where(np.isin(self.panel, ('back_l', 'back_r')), 'back', self.panel)
        for name in ('front_l', 'front_r', 'back'):
            m = pan == name
            uv[m] = C.flatten(part.P, self.F[m])[self.F[m]]
        k = 0
        for s in (0, 1):
            ids = np.roll(self.sleeves[s], -14, 1)
            Q = part.P[np.hstack([ids, ids[:, :1]])]
            u = np.hstack([np.zeros((len(Q), 1)), np.cumsum(np.linalg.norm(np.diff(Q, axis=1), axis=2), 1)])
            v = np.vstack([np.zeros((1, 17)), np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=2), 0)])
            u, v = u - u[:, 8:9], -v
            g = grid_uv(u, v).reshape(self.sleeves.shape[1] - 1, 16, 4, 2)
            m = np.nonzero(self.arm & (self.side == s))[0]
            r, i = self.at[m].T
            q = g[r, (i - 14) % 16]
            uv[m] = q if s == 0 else q[:, [3, 2, 1, 0]] * [-1, 1]
        part.uv = uv
        return part


class Legs:
    """Trousers. Waist to crotch is one tube; below it each leg has its own, sixteen columns round:
    0 to 12 from the middle of the front, round the outside, to the middle of the back, then four
    along the inside. The crotch seam lies on the middle plane and both legs share it."""

    HALF, IN = 12, 4

    def __init__(self, form, waist=.885, crotch=.695, ease=.014, thigh=.088, knee=.074, hem=.078, bottom=.118, long=1.18, hips=5, rows=15, back_rise=.012):
        """thigh, knee, hem: radius of the leg. bottom: where the hem is before it falls: above the
        shoe, so that it lands on it. long: how much more cloth there is below the knee than leg,
        which is what gathers there."""
        n, m = self.HALF, self.IN
        k = np.arange(n + 1)
        a = curve({0: 0, 6: np.pi / 2, 12: np.pi}, k)
        G = []
        for i in range(hips + 1):
            t = i / hips
            z = waist + (crotch - waist) * t + (back_rise * (1 - t)) * (1 - np.cos(a)) / 2
            r = form.reach(z, a) + ease * (.5 + .5 * t)
            x, y = r * np.sin(a), form.axis(z) - r * np.cos(a)
            G.append(np.stack([x, y, z], 1))
        # the crotch: front to back underneath, on the middle plane
        f, b = G[-1][0], G[-1][-1]
        t = np.linspace(0, 1, m + 1)[1:-1][:, None]
        seam = b * (1 - t) + f * t - [0, 0, .030] * np.sin(np.pi * t)
        P = [np.vstack(G), seam]
        ids = np.arange((hips + 1) * (n + 1)).reshape(hips + 1, n + 1)
        base = ids.size
        sid = base + np.arange(m - 1)
        top = np.r_[ids[-1], sid]
        ring0 = np.vstack(P)[top]
        HIP, KNEE, ANK = flesh.HIP, flesh.KNEE, flesh.ANKLE
        c0 = ring0.mean(0)
        end = np.array([ANK[0] + .002, ANK[1] - .014, bottom])
        path = np.array([c0, (HIP * .45 + KNEE * .55) * [1.0, 1, 1], KNEE, (KNEE + ANK) / 2 + [0, .008, 0], end])
        if bottom > KNEE[2]:                                       # shorts
            path = np.array([c0, HIP * .62 + KNEE * .38, HIP + (KNEE - HIP) * (HIP[2] - bottom) / (HIP[2] - KNEE[2])])
        elif bottom > .22:                                         # tucked into boots
            path = np.vstack([path[:3], KNEE + (ANK - KNEE) * (KNEE[2] - bottom) / (KNEE[2] - ANK[2]) + [0, .010, 0]])
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
        t = np.linspace(0, 1, rows + 1)
        cen = np.stack([curve(np.c_[s / s[-1], path[:, i]], t) for i in range(3)], 1)
        kn = s[2] / s[-1]
        rad = curve([(0, thigh * 1.05), (.18, thigh), (kn, knee), (1, hem)] if kn < 1 else [(0, thigh * 1.05), (.35, thigh), (1, hem)], t)
        q = ring0 - c0
        ph = np.unwrap(np.arctan2(q[:, 0], -q[:, 1]))
        ra = np.hypot(q[:, 0], q[:, 1])
        even = np.linspace(0, 2 * np.pi, n + m, endpoint=False)
        even = even + (ph - even).mean()
        L, legs = [], [top]
        k0 = base + m - 1
        for j in range(1, rows + 1):
            w = np.clip(t[j] / .30, 0, 1)
            w = w * w * (3 - 2 * w)
            p, r = ph * (1 - w) + even * w, ra * (1 - w) + rad[j] * w
            deep = 1.06 * w + (1 - w)
            z = cen[j, 2] + q[:, 2] * (1 - w)
            L.append(np.stack([cen[j, 0] + r * np.sin(p) * (.94 * w + 1 - w), cen[j, 1] - r * np.cos(p) * deep, z], 1))
            legs.append(k0 + (j - 1) * (n + m) + np.arange(n + m))
        P = np.vstack(P + L)
        F, at, leg = [], [], []
        for j in range(hips):
            for c in range(n):
                F.append([ids[j, c], ids[j + 1, c], ids[j + 1, c + 1], ids[j, c + 1]])
                at.append((j, c)), leg.append(False)
        for j in range(rows):
            for c in range(n + m):
                d = (c + 1) % (n + m)
                F.append([legs[j][c], legs[j + 1][c], legs[j + 1][d], legs[j][d]])
                at.append((hips + j, c)), leg.append(True)
        F, nl = np.array(F), len(P)
        mid = np.zeros(nl, bool)
        mid[ids[:, [0, n]].ravel()] = True
        mid[sid] = True
        P[mid, 0] = 0
        mir = np.full(nl, -1)
        mir[mid] = np.nonzero(mid)[0]
        mir[~mid] = nl + np.arange((~mid).sum())
        self.P = np.vstack([P, P[~mid] * [-1, 1, 1]])
        self.F = np.vstack([F, mir[F][:, [3, 2, 1, 0]]])
        self.at, self.leg = np.vstack([at, at]), np.r_[leg, leg]
        self.side = np.r_[np.zeros(len(F), int), np.ones(len(F), int)]
        self.hip_ids, self.leg_ids = np.stack([ids, mir[ids]]), np.stack([np.array(legs), mir[np.array(legs)]])
        self.hips, self.rows, self.long = hips, rows, long
        self.grow = np.ones((len(self.F), 2))
        self.grow[self.leg & (self.at[:, 0] >= hips + rows // 2 - 1), 1] = long

    def ring(self, row):
        l, r = self.hip_ids[0, row], self.hip_ids[1, row]
        return np.r_[l, r[1:-1][::-1]]

    def cuffs(self):
        return self.leg_ids[:, -1]

    def charts(self, P, N, W):
        from sew import Chart
        h = np.hstack([self.hip_ids[1][:, :0:-1], self.hip_ids[0][:, :-1]])
        return {'hips': Chart(h, P, N, W, True, -self.HALF), 'leg_l': Chart(self.leg_ids[0], P, N, W, True), 'leg_r': Chart(self.leg_ids[1][:, ::-1], P, N, W, True)}

    def seams(self, P):
        n = self.HALF
        out = {'seam': [], 'fly': [P[self.hip_ids[0][:, 0]]], 'hem': [], 'waist': []}
        for s in (0, 1):
            out['seam'] += [np.vstack([P[self.hip_ids[s][:, 6]], P[self.leg_ids[s][1:, 6]]]), P[self.leg_ids[s][:, 14]]]
            c = self.leg_ids[s][-1]
            out['hem'].append(P[np.r_[c, c[:1]]])
        out['seam'].append(P[self.hip_ids[0][:, n]])
        q = self.ring(0)
        out['waist'].append(P[np.r_[q, q[:1]]])
        return out

    def lay_flat(self, part):
        """Four pieces: a front and a back for each leg, split down the outside and the inside of the leg."""
        import cloth as C
        c = self.at[:, 1]
        front = (c < 6) | (c >= 14)
        uv = np.zeros((len(self.F), 4, 2))
        for s in (0, 1):
            for f in (True, False):
                m = (self.side == s) & (front == f)
                uv[m] = C.flatten(part.P, self.F[m])[self.F[m]]
        part.uv = uv
        return part


class Apron:
    """A bib apron, one sheet: rows from the top of the bib to the hem, columns from the figure's
    right to its left, 0 in the middle. `at_waist` is the row the ties are sewn to."""

    def __init__(self, form, wide=((1.085, .076), (1.0, .084), (.945, .108), (.905, .170), (.875, .205), (.70, .225), (.47, .240)), waist=.875, up=6, down=9, cols=16, ease=.020, taper=.10):
        """wide: half its width at each height, measured on the cloth."""
        top, hem = wide[0][0], wide[-1][0]
        zs = np.r_[np.linspace(top, waist, up + 1), np.linspace(waist, hem, down + 1)[1:]]
        half = curve(np.array(wide)[::-1], zs)
        th = np.linspace(0, np.pi, 120)
        R = np.zeros((len(zs), 120))
        for i, z in enumerate(zs):
            R[i] = form.reach(np.full(120, z), th) + ease
            if z < waist:
                R[i] = np.maximum(R[i], R[i - 1] - taper * (zs[i - 1] - z))
        # the bib is pulled taut from the straps to the ties, over any hollow
        mid = form.axis(zs[:up + 1])[:, None] * np.cos(th)
        o = R[:up + 1] - mid
        for i in range(1, up):
            for a in range(i):
                for b in range(i + 1, up + 1):
                    o[i] = np.maximum(o[i], o[a] + (o[b] - o[a]) * (zs[a] - zs[i]) / (zs[a] - zs[b]))
        R[:up + 1] = o + mid
        u = np.linspace(-1, 1, cols + 1)
        P = np.zeros((len(zs), cols + 1, 3))
        axis = form.axis(zs)
        low = zs < waist
        axis[low] = axis[low] * .4 + form.axis(waist) * .6
        for i, z in enumerate(zs):
            xy = np.stack([R[i] * np.sin(th), axis[i] - R[i] * np.cos(th)], 1)
            s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
            a = np.abs(u) * half[i]
            P[i] = np.stack([np.interp(a, s, xy[:, 0]) * np.sign(u), np.interp(a, s, xy[:, 1]), np.full(cols + 1, z)], 1)
        self.ids = np.arange(P.size // 3).reshape(P.shape[:2])
        self.P = P.reshape(-1, 3)
        from sew import quads
        self.F = quads(self.ids)
        self.at_waist, self.rows, self.cols = up, len(zs) - 1, cols

    def chart(self, P, N, W):
        from sew import Chart
        return Chart(self.ids, P, N, W, False, -self.cols // 2)
