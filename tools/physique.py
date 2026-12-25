"""The build of every single creature: joints, stance, girth of each limb, muscles, humps, bellies and its own way of walking.
Writes assets/reevil/physique.txt, read by client/organic/Physique.java and laid over the shared rigs (attack clips keep working).
Lengths in model pixels, angles in radians; front is -z, up is -y, the creature's left is +x. A pair (l, r) gives the two sides different values.
Run: python3 tools/physique.py [--check]"""
import os, sys, re, math
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = []
def f(v): return ('%.4f' % v).rstrip('0').rstrip('.') or '0'
class Body:
    """raw writer: pose = offset + rotation added to the rig's rest pose, girth = box scale (costume parts inherit it), blob = ellipsoid grown on a bone"""
    def __init__(b, id, egg=0.0, own=1, gait=None):
        b.id = id; b.p = {}; b.g = {}; OUT.append(b); b.l = []; b.egg = egg; b.own = own; b.gait = gait
    def pose(b, bone, x=0, y=0, z=0, a=0, h=0, r=0): q = b.p.setdefault('/' + bone, [0] * 6); b.p['/' + bone] = [m + n for m, n in zip(q, (x, y, z, a, h, r))]; return b
    def girth(b, bone, x=1, y=1, z=1): b.g['/' + bone] = (x, y, z); return b
    def blob(b, bone, x, y, z, rx, ry, rz, tilt=0, roll=0, carve=0): b.l.append(('/' + bone, x, y, z, max(0.15, rx), max(0.15, ry), max(0.15, rz), tilt, roll, carve)); return b
    def both(b, bone, x, y, z, rx, ry, rz, tilt=0, roll=0, carve=0):
        for s in (1, -1): b.blob(bone, s * x, y, z, rx, ry, rz, tilt, s * roll, carve)
        return b
    def text(b):
        o = ['body %s %s %d' % (b.id.replace('_', ''), f(b.egg), b.own)]
        if b.gait: o.append('gait - ' + ' '.join(map(f, b.gait)))
        o += ['pose %s %s' % (k, ' '.join(map(f, v))) for k, v in b.p.items() if any(v)] + ['girth %s %s' % (k, ' '.join(map(f, v))) for k, v in b.g.items()]
        return o + ['blob %s %s' % (v[0], ' '.join(map(f, v[1:]))) for v in b.l]

def names(rig):
    if rig == 'zom':
        T = 'body/waist/chest'; s = lambda n: 'left' if n == 'L' else 'right'
        return dict(G='body', V='body/waist', T=T, N=T + '/neck', H=T + '/neck/head', A=lambda n: '%s/%sArm' % (T, s(n)), F=lambda n: '%s/%sArm/%sForearm' % (T, s(n), s(n)), W=lambda n: '%s/%sArm/%sForearm/%sHand' % (T, s(n), s(n), s(n)),
                    L=lambda n: 'body/%sThigh' % s(n), S=lambda n: 'body/%sThigh/%sShin' % (s(n), s(n)), O=None)
    T = 'base/torso'
    return dict(G='base', V=None, T=T, N=T + '/neck', H=T + '/neck/head', A=lambda n: '%s/arm%s' % (T, n), F=lambda n: '%s/arm%s/fore%s' % (T, n, n), W=lambda n: '%s/arm%s/fore%s/hand%s' % (T, n, n, n),
                L=lambda n: 'base/thigh' + n, S=lambda n: 'base/thigh%s/shin%s' % (n, n), O=lambda n: 'base/thigh%s/shin%s/foot%s' % (n, n, n))
DIM = {'mrx': dict(W=4.5, H=10, D=2.5, a=9, ra=1.9, fo=9, rf=1.7, t=7, rt=2.0, s=7, rs=1.9), 'nem': dict(W=5, H=11, D=2.6, a=10, ra=1.9, fo=10, rf=1.7, t=7, rt=2.1, s=7, rs=2.0),
       'gan': dict(W=4, H=10, D=2, a=9, ra=1.6, fo=9, rf=1.5, t=8, rt=2.0, s=8, rs=2.0), 'zom': dict(W=4.5, H=6, D=2.5, a=4, ra=1.5, fo=5, rf=1.5, t=6, rt=2.0, s=6, rs=2.0)}
# what the box model of each creature really measures: torso w h d, upper arm w l, forearm w l, thigh w l, shin w l
OWN = dict(birkin=(14,13,7,8,13,9,13,6,11,5,10), blademolded=(8,10,4,5.6,11,5.2,8,4,8,4,8), daughter=(7.4,10,4.6,3.2,9,3.6,8.6,3.6,7,3.4,7), dimitrescu=(8.4,9.6,5,3.4,9,3,9,4,7,3.6,7), elgigante=(12.4,10,7.2,7.2,9,6.8,9,6,7,5.6,5), eveline=(7.8,11,4.4,3.2,10,2.8,9,3.4,7,3.4,7), executionermajini=(12,11,7.2,6,9,5.6,9,5.6,7,5.2,7), garrador=(11.6,12,6.8,5.2,11,5,10,5.2,8,4.8,8), gatlingmajini=(9.6,10.4,5.2,4.4,9,4,9,4.8,8,4.4,8), gnezdo=(6.6,10,4,2.8,9,2.6,9,3.6,7,3.2,7), haos=(11.2,12,7.2,4.8,11,4.6,11,4,7,2.8,7), heisenberg=(9,10.6,5.4,4.2,9,3.8,9,4.2,7,4,7), jackbaker=(9.8,11,5.8,4.4,9,4,9,4.6,7,4.2,7), jill=(7.6,10,4.4,3.4,5,3.4,9,4,7,3.8,7), krauser=(9,9.4,5,4,5,3.6,6,4.6,8,4.4,8), licker=(8,7,10,3,8,3,8,4,7,3,8), marguerite=(7.2,10,4.4,2.8,9,2.6,9,3.6,7,3.4,7), mendez=(10.4,11,6,4.6,9,4.2,9,4.6,7,4.2,7), mia=(7.6,10.4,4.6,3,9,2.6,9,3.8,7,3.4,7), miranda=(9.6,11.4,5.2,4.4,10,5.2,9.4,4,7,4,7), moreau=(9.2,12.4,6,3.6,9.4,3,9.6,4,7,3.6,7), napad=(14,13,9,6.8,10,7.2,10,6,7,5.6,7), ndesu=(13.2,8,8.4,6.6,10.4,6.2,9.6,6,7,5.4,7), ogroman=(13.6,10,8.4,8,9,8.8,9,6.4,7,6,7), quickmolded=(8,7,10,3,8,3,8,4,7,3,8), re2rlicker=(8,7,10,3,8,3,8,4,7,3,8), re4relgigante=(12.4,10,7.2,7.2,9,6.8,9,6,7,5.6,5), re4rkrauser=(9,9.4,5,4,5,3.6,6,4.6,8,4.4,8), re4rverdugo=(8.4,7,5.6,3.2,10,3,10,4,7,3,7), reaper=(8.8,11,5.8,3.2,10.5,2.8,9.5,4,7.4,3,7.4), saddler=(10,11,5,5.6,10,6.6,10,4.8,7,4.6,7), simmons=(10,11,5,4,10,4,10,4.4,7,4.2,7), soldat=(8.8,10,4.8,4,9,4,9,4.4,7,4,7), urias=(11.6,11,6.4,5.4,9,4.8,9,5.2,7,4.8,7), uroboros=(15,14,11,10,13,11.2,11,6.8,7,6.4,7), verdugo=(8.4,7,5.6,3.2,10,3,10,4,7,3,7), wesker=(9.2,10,5.2,4.4,9,4.2,9,4.4,7,4.2,7))
def lr(v): return v if isinstance(v, tuple) else (v, v)

def human(id, rig, torso=(1, 1, 1), waist=None, lean=0.0, bow=0.0, twist=0.0, roll=0.0, neck=(0, 0), nod=0.0, tilt=0.0, turn=0.0, head=1.0, sh=(0, 0, 0), arm=1.0, al=1.0, fore=None, fl=None, hand=None, swing=0.0, abd=0.0, elbow=0.0, inward=0.0,
          hips=(1, 1, 1), hipx=0.0, leg=1.0, ll=1.0, shin=None, sl=None, foot=1.0, spread=0.0, knee=0.0, step=0.0, m=1.0, fat=0.0, hump=0.0, fem=0.0, ribs=0.0, egg=0.0, gait=None, skirt=None, coat=None):
    """torso (w, h, d) factors; lean = whole back forward, bow = neck and head hang on top of that; m = muscle 0 (bones) .. 3 (brute)"""
    n = names(rig); d = DIM[rig]; o = OWN.get(id.replace('_', ''))
    if o: d = dict(W=o[0] / 2, H=o[1], D=o[2] / 2, ra=o[3] / 2, a=o[4], rf=o[5] / 2, fo=o[6], rt=o[7] / 2, t=o[8], rs=o[9] / 2, s=o[10])
    if not egg: head = tuple(0.87 * v for v in (head if isinstance(head, tuple) else (head,) * 3))   # the box heads are a quarter of the body, real ones an eighth
    b = Body(id, egg, 1, gait); T = n['T']
    if rig == 'zom': b.girth('body/waist/flap', 0.01, 0.01, 0.01)   # the torn shirt tail hung in the air in front of the new hips
    w, h, z = torso; W, H, D = d['W'] * w, d['H'] * h, d['D'] * z
    b.pose(n['V'] or T, a=lean * (0.45 if n['V'] else 1), h=twist, r=roll); b.girth(T, w, h, z)
    if n['V']: b.pose(T, a=lean * 0.55); q = waist or (0.5 + w * 0.5, h, 0.5 + z * 0.5); b.girth(n['V'], *q)
    b.pose(n['N'], 0, neck[0], neck[1], bow - lean * 0.55); nk = 0.55 + 0.35 * w * (0.7 + 0.3 * m) if fem < 0.5 else 0.8; b.girth(n['N'], nk, 1, nk); b.pose(n['H'], a=nod - lean * 0.4 - bow * 0.6, h=turn, r=tilt); hd = head if isinstance(head, tuple) else (head,) * 3; b.girth(n['H'], *hd)
    b.girth(n['G'], *hips); arm, al, swing, abd, elbow, inward = lr(arm), lr(al), lr(swing), lr(abd), lr(elbow), lr(inward); fore = lr(fore if fore is not None else tuple(0.35 + 0.65 * v for v in arm)); fl = lr(fl if fl is not None else al); hand = lr(hand if hand is not None else tuple(0.5 + 0.5 * v for v in arm))
    leg, ll, knee, step, spread = lr(leg), lr(ll), lr(knee), lr(step), lr(spread); shin = lr(shin if shin is not None else tuple(0.3 + 0.7 * v for v in leg)); sl = lr(sl if sl is not None else ll)
    for i, (N, s) in enumerate((('L', 1), ('R', -1))):
        A, F, X, L, S = n['A'](N), n['F'](N), n['W'](N), n['L'](N), n['S'](N)
        b.pose(A, s * sh[0], sh[1], sh[2], swing[i], s * inward[i], -s * abd[i]); b.girth(A, arm[i], al[i], arm[i]); b.pose(F, a=elbow[i]); b.girth(F, fore[i], fl[i], fore[i]); b.girth(X, hand[i], hand[i], hand[i])
        b.pose(L, s * hipx, 0, 0, -knee[i] - step[i], 0, -s * spread[i]); b.girth(L, leg[i], ll[i], leg[i]); b.pose(S, a=2 * knee[i] + abs(step[i]) * (1.2 if step[i] < 0 else 0.3), r=s * spread[i] * 0.5); b.girth(S, shin[i], sl[i], shin[i])
        if n['O']: b.pose(n['O'](N), a=-knee[i] + step[i] - abs(step[i]) * (1.2 if step[i] < 0 else 0.3), r=s * spread[i] * 0.5); ft = foot if isinstance(foot, tuple) else (foot,) * 3; b.girth(n['O'](N), *ft)
        # limb muscles
        ra, La, rf, Lf, rt, Lt, rs, Ls = d['ra'] * arm[i], d['a'] * al[i], d['rf'] * fore[i], d['fo'] * fl[i], d['rt'] * leg[i], d['t'] * ll[i], d['rs'] * shin[i], d['s'] * sl[i]; k = 0.72 + 0.2 * m
        b.blob(A, s * 0.25 * ra, 0.10 * La, 0, 1.22 * ra * k, 0.21 * La, 1.30 * ra * k, 0, s * 0.15)
        b.blob(A, 0, 0.50 * La, -0.42 * ra, 0.86 * ra * k, 0.27 * La, 0.72 * ra * k).blob(A, 0, 0.46 * La, 0.46 * ra, 0.80 * ra * k, 0.30 * La, 0.66 * ra * k)
        b.blob(F, s * 0.15 * rf, 0.24 * Lf, 0.1 * rf, 1.14 * rf * k, 0.29 * Lf, 1.10 * rf * k)
        b.blob(L, s * 0.1 * rt, 0.38 * Lt, -0.32 * rt, 0.98 * rt * k, 0.44 * Lt, 0.82 * rt * k).blob(L, 0, 0.12 * Lt, 0.45 * rt, 1.02 * rt * k, 0.34 * Lt, 0.92 * rt * k).blob(S, 0, 0.27 * Ls, 0.42 * rs, 0.88 * rs * k, 0.31 * Ls, 0.82 * rs * k).blob(S, 0, 0.02 * Ls, -0.5 * rs, 0.62 * rs, 0.13 * Ls, 0.5 * rs)
    if skirt: b.girth(skirt[0], *skirt[1:])
    if coat:   # (length, how far it hangs open in front)
        for i, (N, s) in enumerate((('L', 1), ('R', -1))):
            c = 'base/thigh%s/coat%s' % (N, N); b.girth(c, leg[i], ll[i] * coat[0], leg[i])
            if coat[1]: b.blob(c, -s * 2.2 * leg[i], 9 * coat[0] * ll[i], -3.8 * leg[i], 2.6 * coat[1], 8.5 * coat[0] * ll[i], 2.6 * coat[1], carve=1)
    # trunk
    k = 0.70 + 0.2 * m; Y = -H
    if fem: b.both(T, 0.44 * W, 0.70 * Y, -0.78 * D, 0.40 * W * (0.8 + 0.3 * fem), 0.13 * H * (0.8 + 0.35 * fem), 0.55 * D * (0.7 + 0.45 * fem)).both(n['G'], 0.50 * d['W'] * hips[0], 1.4, 0.25 * d['D'], 0.52 * d['W'] * hips[0], 2.6, 1.05 * d['D'] * hips[2])
    else: b.both(T, 0.42 * W, 0.74 * Y, -0.72 * D, 0.46 * W * k, 0.15 * H, 0.42 * D * k, 0.2, 0.12)
    if n['V'] is None and not fat: b.both(T, 1.02 * W, 0.22 * Y, -0.1 * D, (0.10 + 0.10 * fem) * W, 0.24 * H, 1.3 * D, carve=1)      # the waist
    b.both(T, 0.70 * W, 0.62 * Y, 0.12 * D, 0.32 * W * k, 0.27 * H, 0.82 * D * k, 0, 0.16).both(T, 0.42 * W, 0.98 * Y, 0.15 * D, 0.52 * W * k, 0.09 * H * (0.6 + 0.4 * m), 0.55 * D, 0, 0.32).both(T, 0.44 * W, 0.74 * Y, 0.74 * D, 0.40 * W * k, 0.20 * H, 0.34 * D * k)
    if fat:
        V = n['V']; vy, vh = (-0.35 * 6 * h, 6 * h) if V else (0.26 * Y, H * 0.62)
        b.blob(V or T, 0, vy, -0.42 * D - 0.35 * D * fat, W * (0.80 + 0.22 * fat), vh * (0.46 + 0.1 * fat), D * (0.75 + 0.55 * fat)).both(V or T, 0.55 * W, vy + 0.12 * vh, 0.1 * D, W * (0.42 + 0.22 * fat), vh * 0.34, D * (0.85 + 0.25 * fat)).both(n['G'], 0.42 * W, 1.6, 0.55 * D, 0.52 * W, 2.4, 0.9 * D)
    else: b.both(n['G'], 0.36 * d['W'] * hips[0], 1.5, 0.55 * d['D'], 0.46 * d['W'] * hips[0], 2.2, 0.75 * d['D'] * hips[2])
    if hump: b.blob(T, 0, 0.84 * Y, 0.75 * D, W * (0.55 + 0.35 * hump), 0.24 * H * (0.8 + 0.4 * hump), D * (0.55 + 0.6 * hump), 0.25)
    for i in range(int(4 * ribs)): b.both(T, 0.50 * W, (0.40 + 0.11 * i) * Y, -0.86 * D, 0.46 * W, 0.022 * H, 0.26 * D, 0, 0.28)
    return b

def plates(b, p, g, g2, t, t2, s, s2):
    """the armour plates stand off the thin mail they are worn on"""
    for w, N in (('left', 'L'), ('right', 'R')):
        A = 'body/waist/chest/%sArm' % w; L = 'body/%sThigh' % w; b.girth(A + '/pauldron' + N, p, p, p).girth(A + '/%sForearm/gauntlet' % w, g, 1.08, g2).girth(L + '/greaveT', t, 1.1, t2).girth(L + '/%sShin/greave' % w, s, 1.1, s2)

# gait = (cadence, arms, legs, body sway, head sway, limp of the right leg)
# ================================================================== RE1 / RE2 / RE3
human('mr_x', 'mrx', torso=(1.28, 1.10, 1.35), sh=(0.6, 0.4, 0), head=(0.84, 0.92, 0.88), arm=1.32, al=1.05, hand=1.25, abd=0.17, elbow=-0.30, hips=(1.1, 1, 1.15), leg=1.12, ll=1.12, foot=1.15, m=2.4, gait=(0.72, 0.6, 0.85, 1.5, 0.4, 1), coat=(1.25, 0.5))
human('re2r_mr_x', 'mrx', torso=(1.16, 1.16, 1.22), sh=(0.9, 0.2, -0.3), lean=0.07, head=(0.86, 0.95, 0.9), nod=0.10, arm=1.22, al=1.12, hand=1.35, abd=0.13, elbow=(-0.55, -0.22), leg=1.05, ll=1.22, foot=1.2, m=2.0, gait=(0.66, 0.9, 1.0, 0.9, 0.3, 1), coat=(0.92, 0.6))
human('nemesis', 'nem', torso=(1.24, 1.02, 1.35), lean=0.20, bow=0.12, neck=(0.4, -1.6), sh=(0.8, 0.8, 0.2), roll=0.05, tilt=-0.08, head=0.92, arm=(1.18, 1.42), al=(1.12, 1.0), hand=(1.35, 1.2), swing=(-0.35, 0), abd=(0.35, 0.16), elbow=(-0.95, -0.2), leg=1.1, ll=1.05, foot=1.15, step=(0.14, -0.10), m=2.3, hump=0.55, gait=(0.8, 0.8, 1.0, 1.6, 0.6, 1), coat=(1.35, 0.4))
human('re2r_nemesis', 'nem', torso=(1.10, 1.12, 1.15), lean=0.10, sh=(0.3, 0.2, 0), neck=(0, -0.8), head=(0.9, 1.05, 0.9), arm=1.12, al=1.2, hand=1.4, abd=0.1, elbow=-0.12, leg=1.0, ll=1.18, m=1.6, gait=(0.9, 0.5, 1.15, 0.8, 0.5, 1))
human('re3r_nemesis', 'nem', torso=(1.36, 0.96, 1.55), lean=0.34, bow=0.18, neck=(1.6, -2.6), sh=(1.1, 0.6, -0.4), head=0.86, arm=(1.5, 1.35), al=1.14, hand=1.45, swing=(-0.10, -0.35), abd=(0.34, 0.26), elbow=(-0.35, -0.7), leg=1.2, ll=0.98, knee=0.14, spread=0.10, step=(-0.10, 0.12), foot=1.2, m=2.8, hump=1.0, gait=(1.15, 1.1, 1.2, 1.5, 0.8, 1), coat=(1.3, 0.5))
human('zombie', 'zom', torso=(1.0, 1, 0.92), lean=0.16, roll=0.10, tilt=0.38, nod=0.12, turn=-0.15, head=0.82, sh=(0, 0.6, 0), arm=0.95, al=1.10, swing=(0.35, 0.9), abd=(0.10, 0.18), elbow=(0, -0.25), leg=0.86, ll=1.08, knee=0.08, step=(0.06, -0.12), m=0.7, gait=(1.0, 1, 0.8, 1.4, 1.3, 0.45))
human('re1r_zombie', 'zom', torso=(0.92, 1.05, 0.85), lean=0.36, bow=0.25, tilt=-0.22, head=0.8, sh=(-0.3, 0.9, -0.3), arm=0.85, al=1.22, swing=(0.5, 0.2), abd=(0.05, 0.28), elbow=(-0.5, -0.1), leg=0.80, ll=1.12, knee=0.20, spread=0.06, m=0.2, ribs=0.7, gait=(1.25, 1, 0.9, 1.0, 1.6, 0.8))
human('re2r_zombie', 'zom', torso=(1.14, 1, 1.15), lean=0.02, roll=-0.12, tilt=-0.42, turn=0.2, head=0.84, arm=1.18, al=1.05, swing=(1.0, 0.25), abd=(0.24, 0.06), elbow=(-0.2, -0.45), leg=1.02, step=(-0.10, 0.08), m=1.0, fat=0.75, gait=(0.8, 1, 0.7, 1.8, 1.0, 0.3))
human('re3r_zombie', 'zom', torso=(0.80, 0.98, 0.82), lean=0.22, twist=0.18, tilt=0.25, head=0.8, sh=(-0.7, 0.3, 0), arm=0.74, al=1.12, swing=(0.15, 0.65), abd=(0.22, 0.06), elbow=(-0.7, 0), hips=(0.95, 1, 1), leg=0.78, ll=1.12, knee=0.10, spread=-0.05, m=0.4, fem=0.8, gait=(1.35, 1, 0.9, 1.2, 1.4, 0.6))
human('pale_head', 'zom', torso=(0.90, 1.22, 0.95), waist=(0.78, 1.2, 0.8), lean=0.30, bow=0.10, neck=(0, -0.6), tilt=0.12, head=(0.92, 1.12, 1.0), sh=(0.4, 0, 0), arm=0.92, al=1.55, hand=1.35, swing=(0.6, 0.35), abd=(0.30, 0.12), elbow=(-0.35, -0.6), leg=0.84, ll=1.22, knee=0.18, m=1.0, ribs=1.0, gait=(1.5, 1, 1.1, 1.2, 1.5, 0.9))
human('re3r_pale_head', 'zom', torso=(0.78, 1.18, 0.80), waist=(0.62, 1.2, 0.62), lean=0.46, bow=0.30, neck=(0.4, -1.0), tilt=-0.15, head=(0.88, 1.2, 0.95), arm=0.78, al=1.70, hand=1.5, swing=(0.1, 0.5), abd=(0.12, 0.34), elbow=(-0.8, -0.3), leg=0.70, ll=1.28, knee=0.30, spread=0.06, m=0.1, ribs=1.2, hump=0.5, gait=(1.7, 1, 1.2, 1.0, 1.8, 1))
human('crimson_head', 'zom', torso=(1.02, 1.04, 1.05), waist=(0.86, 1.05, 0.95), lean=0.30, bow=-0.30, neck=(0, -0.8), nod=-0.20, tilt=0.10, head=(0.80, 0.98, 0.88), sh=(0.2, 0.4, -0.3), arm=0.92, al=1.22, fore=0.9, hand=1.2, swing=(-0.85, -0.45), abd=(0.38, 0.55), elbow=(-0.55, -0.95), leg=0.92, ll=1.12, knee=0.30, spread=0.12, step=(0.26, -0.22), m=1.1, ribs=0.6, gait=(1.35, 1.2, 1.2, 1.2, 1.0, 1))
# ================================================================== RE4
human('ganado', 'gan', torso=(1.10, 1.0, 1.25), lean=0.14, neck=(0, -0.5), nod=-0.05, head=0.92, arm=1.12, hand=1.05, swing=(-0.35, -0.75), abd=(0.24, 0.20), elbow=(-0.55, -0.80), leg=0.98, knee=0.10, spread=0.07, step=(0.10, -0.12), m=1.1, fat=0.35, gait=(1.0, 0.7, 1.0, 1.2, 1, 1))
human('re4r_ganado', 'gan', torso=(1.24, 1.02, 1.55), lean=0.24, bow=0.08, neck=(0.5, -0.9), sh=(0.5, 0.3, 0), head=0.90, arm=1.30, al=0.98, hand=1.15, swing=(-0.20, -1.15), abd=(0.38, 0.12), elbow=(-0.75, -0.95), leg=1.10, ll=0.94, knee=0.18, spread=0.12, step=(-0.12, 0.16), m=1.6, fat=0.75, gait=(1.15, 0.8, 1.1, 1.4, 1, 1))
human('zealot', 'gan', torso=(0.92, 1.06, 1.12), lean=0.26, bow=0.22, neck=(0, -0.8), sh=(-0.4, 0.5, 0), head=0.94, arm=0.92, al=1.02, swing=(-0.45, -0.60), abd=0.06, inward=0.30, elbow=(-1.15, -0.95), leg=0.85, ll=1.04, m=0.5, gait=(0.8, 0.4, 0.7, 0.7, 0.6, 1), skirt=('base/robe', 0.86, 1.5, 1.05))
human('salvador', 'gan', torso=(1.18, 1.04, 1.35), lean=0.12, twist=0.20, neck=(0.5, -0.4), sh=(0.6, 0, 0), head=1.0, arm=1.42, al=1.04, hand=1.2, swing=(-0.95, -0.85), abd=(0.10, 0.22), inward=(0.35, 0.05), elbow=(-0.55, -0.55), leg=1.10, ll=1.02, knee=0.14, spread=0.24, step=(0.12, -0.14), m=2.0, fat=0.25, gait=(1.2, 0.3, 1.1, 1.3, 1, 1))
human('krauser', 'gan', torso=(1.1, 1.04, 1.18), lean=0.06, neck=(0, -0.3), sh=(0.7, 0.2, 0), head=0.88, arm=1.2, al=1.0, hand=1.2, swing=(-0.40, -0.55), abd=(0.30, 0.22), inward=(0.25, 0.10), elbow=(-1.05, -1.10), hips=(1.05, 1, 1.15), leg=1.05, ll=1.02, knee=0.16, spread=0.12, step=(0.20, -0.16), foot=1.1, m=2.4, gait=(1.2, 0.5, 1.1, 0.8, 0.5, 1))
human('re4r_krauser', 'gan', torso=(1.06, 1.1, 1.1), lean=0.14, twist=-0.25, neck=(0, -0.6), sh=(0.5, 0.2, 0), head=0.86, turn=0.2, arm=1.1, al=1.05, hand=1.2, swing=(-0.75, -0.25), abd=(0.18, 0.38), inward=(0.35, 0), elbow=(-1.25, -0.75), hips=(1, 1, 1.1), leg=1.0, ll=1.08, knee=0.24, spread=0.16, step=(0.26, -0.20), foot=1.1, m=2.1, gait=(1.35, 0.6, 1.2, 0.7, 0.4, 1))
human('saddler', 'nem', torso=(1.02, 1.06, 1.15), lean=0.13, bow=0.10, neck=(0, -0.6), sh=(0.2, 0.4, 0), head=0.92, arm=0.72, al=1.04, swing=(-0.62, -0.40), abd=(0.20, 0.34), elbow=(-0.70, -0.85), leg=0.9, m=0.6, gait=(0.7, 0.3, 0.6, 0.7, 0.6, 1), fore=0.75, skirt=('base/robe', 0.92, 1.2, 0.95), ll=1.05)
human('mendez', 'mrx', torso=(1.06, 1.08, 1.08), lean=0.04, sh=(0.2, 0, 0), neck=(0, -0.2), nod=0.06, head=(0.80, 0.90, 0.84), arm=1.04, al=1.16, hand=1.35, swing=(0, -0.30), abd=(0.12, 0.16), elbow=(-0.20, -0.40), leg=0.96, ll=1.28, foot=1.12, m=1.8, gait=(0.75, 0.7, 1.0, 0.8, 0.4, 1), coat=(1.12, 0))
human('verdugo', 'mrx', torso=(0.98, 0.94, 1.05), lean=0.48, bow=0.12, neck=(0.5, -1.0), sh=(0.6, 0.4, 0), head=(0.78, 0.92, 0.86), arm=0.86, al=1.06, fore=0.84, hand=1.4, swing=(-0.30, -0.10), abd=(0.62, 0.54), elbow=(-0.80, -0.55), hips=(0.85, 1, 0.95), leg=0.95, ll=1.22, shin=0.72, knee=0.52, spread=0.34, foot=(0.9, 0.9, 1.2), m=1.0, ribs=0.8, gait=(1.3, 1.1, 1.1, 1.2, 0.8, 1))
human('re4r_verdugo', 'mrx', torso=(1.12, 0.98, 1.25), lean=0.70, bow=0.10, neck=(0.8, -1.4), sh=(0.9, 0.6, -0.4), head=(0.76, 0.96, 0.9), arm=1.02, al=1.05, fore=0.96, hand=1.5, swing=(-0.62, -0.42), abd=(0.44, 0.60), elbow=(-0.85, -1.1), hips=(0.88, 1, 1), leg=1.05, ll=1.18, shin=0.80, knee=0.70, spread=0.26, step=(0.12, -0.10), foot=(0.95, 0.9, 1.3), m=1.7, ribs=1.0, hump=0.5, gait=(1.5, 1.2, 1.2, 1.4, 0.8, 1))
human('el_gigante', 'mrx', torso=(1.06, 1.02, 1.2), lean=0.34, bow=0.16, neck=(2.2, -2.2), sh=(0.4, 1.4, 0), head=0.90, arm=0.88, al=1.08, hand=1.1, swing=(-0.12, 0.06), abd=(0.24, 0.30), elbow=(-0.45, -0.35), hips=(1.05, 1, 1.2), leg=1.06, ll=1.08, knee=0.24, spread=0.18, foot=1.25, m=2.4, fat=0.45, hump=0.9, egg=0.35, gait=(0.75, 1.2, 1.0, 1.8, 0.8, 1), fore=0.9)
human('re4r_el_gigante', 'mrx', torso=(1.18, 0.96, 1.4), lean=0.62, bow=0.10, neck=(3.0, -2.6), sh=(0.6, 1.8, -1.0), head=0.92, nod=-0.25, arm=0.98, al=1.0, hand=1.2, swing=(-0.75, -0.55), abd=(0.44, 0.34), elbow=(-0.25, -0.40), hips=(1.1, 1, 1.25), leg=1.18, ll=1.0, knee=0.36, spread=0.30, step=(0.12, -0.14), foot=1.35, m=2.9, fat=0.6, hump=1.35, egg=0.35, gait=(0.9, 1.3, 1.1, 1.8, 0.9, 1), fore=1.02)
human('regenerador', 'zom', torso=(0.94, 1.08, 1.0), waist=(1.02, 1.15, 1.15), lean=0.06, bow=0.18, neck=(-0.6, -0.8), tilt=0.10, head=(0.78, 1.02, 0.82), sh=(-0.4, 1.0, 0), arm=0.95, al=1.62, hand=1.4, swing=(1.10, 0.85), abd=(0.14, 0.24), elbow=(-0.10, -0.30), hips=(1.15, 1, 1.2), leg=1.28, ll=1.02, shin=0.92, knee=0.08, m=0.9, fat=0.95, gait=(0.8, 1, 0.8, 1.8, 1.6, 0.7))
human('re4r_regenerador', 'zom', torso=(1.08, 1.12, 1.18), waist=(1.18, 1.2, 1.35), lean=0.20, bow=0.26, neck=(0, -1.2), tilt=-0.20, head=(0.80, 1.12, 0.86), sh=(0.2, 1.4, -0.4), arm=1.15, al=1.78, hand=1.55, swing=(0.95, 1.20), abd=(0.30, 0.12), elbow=(-0.35, 0), hips=(1.25, 1, 1.35), leg=1.40, ll=0.94, shin=1.0, knee=0.18, spread=0.06, m=1.3, fat=1.25, hump=0.4, gait=(0.65, 1, 0.7, 2.0, 1.8, 0.5))
human('iron_maiden', 'zom', torso=(1.12, 1.10, 1.25), waist=(1.15, 1.1, 1.25), lean=0.02, neck=(-0.3, -0.4), head=(0.80, 1.0, 0.84), sh=(0.3, 0.6, 0), arm=1.12, al=1.60, hand=1.3, swing=(0.55, 0.40), abd=(0.85, 0.72), elbow=(-0.15, -0.30), hips=(1.15, 1, 1.2), leg=1.25, ll=1.0, spread=0.14, m=1.1, fat=0.85, gait=(0.7, 1, 0.8, 1.5, 0.9, 1))
human('re4r_iron_maiden', 'zom', torso=(1.26, 1.06, 1.45), waist=(1.3, 1.1, 1.5), lean=0.26, bow=0.12, neck=(0, -0.8), tilt=0.18, head=(0.78, 1.0, 0.84), sh=(0.6, 1.0, -0.4), arm=1.36, al=1.52, hand=1.45, swing=(-0.05, 0.75), abd=(0.35, 0.60), elbow=(-0.30, -0.55), hips=(1.3, 1, 1.35), leg=1.45, ll=0.90, knee=0.16, spread=0.12, m=1.5, fat=1.3, hump=0.7, gait=(0.6, 1, 0.8, 1.9, 0.9, 0.8))
b = human('armadura', 'zom', torso=(1.12, 1.0, 1.18), waist=(0.86, 1.05, 0.95), sh=(0.5, 0, 0), lean=-0.03, head=1.0, arm=0.8, al=1.08, swing=(1.15, 0.35), abd=(0.16, 0.12), elbow=(-0.12, -0.55), leg=0.78, ll=1.10, spread=0.10, m=-0.6, gait=(0.6, 1, 0.8, 0.4, 0.2, 1))
plates(b, 1.08, 1.02, 1.02, 1.0, 1.02, 0.98, 1.0)
b = human('re4r_armadura', 'zom', torso=(1.26, 1.04, 1.32), waist=(0.98, 1.05, 1.05), sh=(0.9, 0, 0), lean=0.14, twist=-0.20, turn=0.18, head=0.96, arm=0.86, al=1.06, swing=(0.30, 0.85), abd=(0.18, 0.34), elbow=(-0.85, -0.45), leg=0.84, ll=1.04, knee=0.16, spread=0.18, step=(0.18, -0.16), m=-0.5, gait=(0.75, 1, 0.9, 0.6, 0.3, 1))
plates(b, 1.28, 1.18, 1.18, 1.12, 1.15, 1.1, 1.12)
# ================================================================== RE5 / RE6
human('majini', 'gan', torso=(0.98, 0.98, 1.05), lean=0.26, twist=0.22, neck=(0, -0.7), nod=-0.12, head=0.86, arm=0.98, al=1.06, hand=1.05, swing=(-0.10, -1.55), abd=(0.44, 0.18), elbow=(-0.55, -0.75), leg=0.98, ll=1.02, knee=0.34, spread=0.16, step=(0.28, -0.22), m=1.2, gait=(1.35, 0.7, 1.2, 1.2, 0.9, 1))
human('chainsaw_majini', 'gan', torso=(1.10, 1.08, 1.12), lean=0.22, bow=0.12, neck=(0.2, -0.8), tilt=0.14, sh=(0.3, 0.3, 0), head=0.94, arm=1.22, al=1.12, hand=1.15, swing=(-0.62, -0.30), abd=(0.12, 0.20), inward=(0.40, 0.05), elbow=(-0.62, -0.95), hips=(0.9, 1, 0.95), leg=0.98, ll=1.12, knee=0.12, spread=0.09, step=(-0.10, 0.14), m=2.2, ribs=0.8, gait=(1.15, 0.4, 1.0, 1.6, 1.4, 1))
human('gatling_majini', 'gan', torso=(1.24, 1.0, 1.4), lean=0.06, sh=(1.2, 0.2, 0), neck=(0.5, -0.4), head=0.82, arm=1.45, al=0.98, hand=1.25, swing=(-0.62, 0.10), abd=(0.12, 0.30), inward=(0.45, 0), elbow=(-0.70, -0.90), hips=(1.1, 1, 1.2), leg=1.22, ll=0.96, shin=1.2, knee=0.14, spread=0.16, foot=1.2, m=2.9, fat=0.2, gait=(0.8, 0.3, 0.9, 1.0, 0.5, 1))
human('executioner_majini', 'mrx', torso=(1.06, 0.98, 1.2), lean=0.34, bow=0.20, neck=(1.4, -1.6), sh=(0.5, 1.2, -0.4), head=1.0, tilt=0.12, arm=1.0, al=1.02, hand=1.2, swing=(-0.62, -0.42), abd=(0.08, 0.20), inward=(0.45, 0.12), elbow=(-0.55, -0.75), hips=(1.05, 1, 1.1), leg=1.1, ll=0.88, step=(-0.08, 0.10), m=2.2, fat=0.9, hump=1.1, gait=(0.7, 0.4, 0.8, 1.8, 0.8, 0.7))
human('ndesu', 'mrx', torso=(1.0, 1.1, 1.1), lean=0.42, bow=0.18, neck=(2.6, -2.4), sh=(0.4, 1.4, -0.6), head=0.92, arm=1.0, al=1.02, hand=1.1, swing=(-0.30, -0.50), abd=(0.34, 0.26), elbow=(-0.55, -0.75), hips=(1.05, 1, 1.1), leg=1.08, ll=0.90, knee=0.30, spread=0.24, step=(0.14, -0.10), foot=1.25, m=2.5, fat=0.55, hump=1.1, egg=0.5, gait=(0.85, 1.2, 1.1, 1.7, 0.8, 1), fore=1.0)
human('wesker', 'mrx', torso=(1.0, 1.04, 1.0), lean=-0.05, sh=(0.1, 0, 0), nod=0.08, head=(0.84, 0.94, 0.88), arm=0.95, al=1.02, swing=(0.02, -0.35), abd=(0.20, 0.14), elbow=(-0.32, -1.45), hips=(0.86, 1, 0.95), leg=0.95, ll=1.18, spread=0.07, step=(0.05, -0.06), m=1.6, gait=(1.05, 0.7, 1.1, 0.5, 0.2, 1), coat=(0.64, 1))
human('jill', 'mrx', torso=(0.78, 0.98, 0.88), lean=0.06, sh=(-1.0, 0, 0), head=(0.84, 0.94, 0.88), arm=0.72, al=0.98, hand=0.85, swing=(-0.85, -0.95), abd=0.02, inward=(0.40, 0.25), elbow=(-0.62, -0.48), hips=(0.92, 1, 1.0), leg=0.88, ll=1.20, shin=0.80, foot=0.9, knee=0.12, spread=0.08, step=(0.16, -0.12), m=0.9, fem=1.0, gait=(1.45, 0.3, 1.2, 0.7, 0.4, 1))
human('javo', 'gan', torso=(1.04, 1.02, 1.10), lean=0.32, twist=-0.24, roll=0.10, neck=(0, -0.7), nod=-0.20, tilt=-0.20, head=0.88, arm=(1.42, 0.95), al=(1.30, 1.02), hand=(1.4, 1.0), swing=(0.05, -0.80), abd=(0.42, 0.34), elbow=(-0.30, -0.70), leg=1.02, knee=0.36, spread=0.12, step=(-0.26, 0.26), m=1.3, gait=(1.4, 0.9, 1.1, 1.5, 1.2, 0.8))
human('simmons', 'nem', torso=(0.94, 1.10, 0.98), lean=-0.03, sh=(-0.3, 0, 0), nod=0.05, turn=-0.15, head=(0.82, 0.92, 0.86), arm=0.95, al=1.04, swing=(-0.35, 0.10), abd=(0.10, 0.30), inward=(0.40, 0), elbow=(-1.65, -0.80), leg=0.88, ll=1.26, step=(0.06, -0.05), m=0.9, gait=(0.9, 0.5, 1.0, 0.5, 0.3, 1), coat=(1.45, 0.8))
human('ustanak', 'mrx', torso=(1.38, 0.98, 1.60), lean=0.20, roll=0.07, neck=(1.4, -1.4), sh=(1.1, 0.8, 0), head=0.82, arm=(1.52, 1.75), al=(1.05, 1.12), hand=(1.3, 1.4), swing=(0.05, -0.75), abd=(0.26, 0.34), elbow=(-0.42, -0.95), hips=(1.15, 1, 1.25), leg=1.30, ll=0.94, shin=1.2, knee=0.16, spread=0.14, step=(0.10, -0.14), foot=1.25, m=2.8, hump=0.6, gait=(0.8, 0.9, 1.0, 1.4, 0.6, 1))
human('ogroman', 'mrx', torso=(0.92, 1.1, 0.92), lean=0.55, bow=-0.10, neck=(1.0, -2.2), sh=(-0.6, 0.8, -0.8), head=(0.80, 1.05, 1.05), nod=-0.35, arm=0.7, al=1.22, hand=0.86, swing=(-0.62, -0.42), abd=(0.36, 0.50), elbow=(-0.55, -0.70), hips=(0.90, 1, 1.0), leg=0.98, ll=1.22, shin=0.86, knee=0.62, spread=0.22, step=(0.26, -0.18), foot=1.35, m=2.4, ribs=1.0, hump=0.6, egg=0.3, gait=(0.8, 1.2, 1.1, 1.5, 0.9, 1), fore=0.62)
# ================================================================== RE7 / RE8
human('molded', 'gan', torso=(1.18, 1.04, 1.25), lean=0.22, bow=0.10, neck=(1.0, -0.8), sh=(0.2, 1.2, 0), head=(0.92, 1.06, 1.0), arm=0.95, al=1.22, hand=1.45, swing=(-0.10, 0.10), abd=(0.26, 0.16), elbow=(-0.30, -0.55), hips=(0.88, 1, 1.0), leg=0.92, ll=1.02, knee=0.14, spread=0.05, m=1.2, hump=0.35, ribs=0.5, gait=(0.95, 0.9, 0.9, 1.6, 1.2, 0.7))
human('molded_fang', 'gan', torso=(1.04, 1.0, 1.35), lean=0.44, bow=-0.10, neck=(1.2, -1.8), sh=(0.2, 1.4, -0.6), head=(1.12, 1.15, 1.35), nod=-0.18, arm=0.88, al=1.12, hand=1.3, swing=(-0.35, -0.55), abd=(0.30, 0.20), elbow=(-0.90, -0.70), hips=(0.85, 1, 1.0), leg=0.90, ll=0.96, knee=0.34, spread=0.10, step=(0.18, -0.16), m=1.2, hump=0.8, gait=(1.3, 0.8, 1.1, 1.8, 1.4, 1))
human('molded_eyeless', 'gan', torso=(0.86, 1.18, 0.98), lean=0.12, bow=0.30, neck=(-0.6, -0.8), tilt=0.28, head=(0.80, 1.35, 0.85), arm=0.74, al=1.42, hand=1.5, swing=(0.05, -0.15), abd=(0.08, 0.14), elbow=(-0.15, -0.35), hips=(0.75, 1, 0.9), leg=0.74, ll=1.20, m=0.4, ribs=1.0, gait=(0.75, 1.2, 0.8, 1.6, 2.0, 0.4))
human('blade_molded', 'gan', torso=(1.12, 1.04, 1.20), lean=0.26, roll=-0.14, twist=0.18, neck=(1.0, -0.9), sh=(0.2, 1.0, 0), tilt=0.14, head=(0.90, 1.06, 1.0), arm=(0.92, 1.45), al=(1.20, 1.05), hand=(1.4, 1.3), swing=(0.10, -0.45), abd=(0.22, 0.50), elbow=(-0.40, -0.55), hips=(0.88, 1, 1.0), leg=0.96, ll=1.02, knee=0.20, spread=0.10, step=(-0.14, 0.16), m=1.4, hump=0.5, gait=(1.0, 0.8, 1.0, 1.7, 1.2, 0.8))
human('arm_molded', 'gan', torso=(1.24, 1.0, 1.40), lean=0.30, roll=-0.18, neck=(1.4, -1.2), sh=(0.3, 1.4, 0), tilt=0.16, head=(0.86, 0.98, 0.95), arm=(0.95, 2.05), al=(1.12, 1.04), hand=(1.3, 2.1), swing=(-0.40, -0.12), abd=(0.22, 0.30), elbow=(-1.05, -0.6), hips=(1.0, 1, 1.1), leg=1.05, ll=0.92, knee=0.20, spread=0.10, m=1.8, hump=0.9, gait=(0.8, 0.8, 0.9, 1.9, 1.2, 0.6))
human('fat_molded', 'zom', torso=(1.05, 0.94, 1.20), waist=(1.10, 1.10, 1.25), lean=-0.02, bow=0.20, neck=(1.0, -0.8), head=(0.80, 0.92, 0.86), sh=(0.1, 1.0, 0), arm=1.10, al=1.25, hand=1.25, swing=(0.85, 1.05), abd=(0.42, 0.34), elbow=(-0.25, -0.10), hips=(1.05, 1, 1.15), leg=1.22, ll=0.92, shin=1.0, spread=0.10, m=1.2, fat=1.1, egg=0.2, gait=(0.6, 1, 0.7, 2.2, 1.0, 1))
human('jack_baker', 'mrx', torso=(1.04, 1.0, 1.16), lean=0.10, bow=0.12, neck=(0.4, -0.8), sh=(0, 0.6, 0), head=(0.90, 1.0, 0.94), arm=0.98, al=1.0, hand=1.15, swing=(0.05, -0.18), abd=(0.16, 0.14), elbow=(-0.22, -0.55), hips=(1.02, 1, 1.15), leg=1.02, ll=1.04, spread=0.06, m=1.3, fat=0.75, gait=(0.85, 0.8, 0.9, 1.3, 0.8, 1))
human('marguerite', 'mrx', torso=(0.78, 0.94, 0.92), lean=0.30, bow=0.18, neck=(0.2, -1.0), nod=-0.08, tilt=0.12, sh=(-1.1, 0.6, -0.3), head=(0.86, 0.96, 0.90), arm=0.66, al=1.06, hand=0.95, swing=(-0.55, -0.15), abd=(0.10, 0.26), elbow=(-0.90, -0.60), hips=(0.95, 1, 1.05), leg=0.80, ll=0.98, knee=0.12, m=0.3, fem=0.7, hump=0.35, gait=(1.2, 0.8, 0.9, 1.4, 1.5, 0.8), coat=(0.95, 0))
human('mia', 'mrx', torso=(0.76, 0.98, 0.84), lean=0.10, bow=0.10, sh=(-1.1, 0.2, 0), tilt=-0.12, head=(0.84, 0.94, 0.88), arm=0.62, al=1.02, hand=0.85, swing=(0.0, -0.40), abd=(0.10, 0.10), elbow=(-0.25, -0.70), hips=(0.90, 1, 1.0), leg=0.86, ll=1.14, shin=0.78, foot=0.88, step=(0.06, -0.08), m=0.6, fem=0.9, gait=(1.25, 0.8, 1.0, 1.0, 1.2, 1))
human('eveline', 'nem', torso=(0.66, 0.80, 0.74), sh=(-1.9, 0, 0), nod=0.18, neck=(0.4, 0), head=(0.96, 1.05, 0.98), arm=0.58, al=0.78, hand=0.72, abd=0.03, elbow=-0.08, hips=(0.68, 1, 0.8), leg=0.66, ll=0.94, shin=0.60, foot=0.76, spread=-0.03, m=0.3, gait=(1.5, 0.4, 0.8, 0.5, 0.4, 1), skirt=('base/dress', 0.72, 1.12, 0.78))
human('urias', 'mrx', torso=(1.04, 1.0, 1.12), lean=0.16, neck=(1.0, -1.0), sh=(0.5, 0.4, 0), head=0.96, arm=1.08, al=1.02, hand=1.3, swing=(-0.70, -0.38), abd=(0.06, 0.26), inward=(0.55, 0.10), elbow=(-0.62, -0.95), hips=(1.05, 1, 1.15), leg=1.05, ll=0.92, knee=0.22, spread=0.28, step=(0.12, -0.10), foot=1.2, m=2.4, fat=0.45, hump=0.4, gait=(0.8, 0.5, 1.0, 1.5, 0.7, 1))
human('sturm', 'mrx', torso=(1.05, 0.95, 1.15), lean=0.22, sh=(0.5, 0.6, 0), arm=1.30, al=1.02, hand=1.2, swing=(-0.40, -0.55), abd=(0.44, 0.36), elbow=(-0.60, -0.45), hips=(1.02, 1, 1.1), leg=1.22, ll=0.94, knee=0.26, spread=0.24, step=(0.10, -0.12), foot=1.2, m=2.4, hump=0.4, gait=(1.0, 0.8, 1.1, 1.6, 0.5, 1))
human('soldat', 'mrx', torso=(1.08, 1.02, 1.12), lean=0.10, twist=0.14, neck=(0, -0.5), nod=0.10, sh=(0.4, 0.2, 0), head=(0.84, 0.94, 0.88), arm=1.12, al=1.02, hand=1.05, swing=(-0.75, -0.15), abd=(0.24, 0.28), elbow=(-0.75, -0.70), hips=(0.92, 1, 1.0), leg=1.04, ll=1.10, knee=0.12, spread=0.13, step=(0.14, -0.12), foot=1.1, m=2.1, gait=(0.95, 0.6, 1.0, 1.2, 1.0, 0.7))
human('dimitrescu', 'mrx', torso=(0.86, 1.08, 0.96), sh=(-0.8, 0, 0), neck=(-0.9, 0), nod=0.06, turn=0.12, head=(0.70, 0.80, 0.74), arm=0.68, al=1.12, hand=0.86, swing=(0.0, -0.30), abd=(0.16, 0.12), elbow=(-0.18, -1.35), hips=(0.92, 1, 1.05), leg=0.88, ll=1.32, m=0.5, fem=1.5, gait=(0.9, 0.6, 0.8, 0.9, 0.3, 1), skirt=('base/skirt', 1.02, 1.28, 1.05))
human('daughter', 'mrx', torso=(0.74, 1.02, 0.82), lean=0.24, bow=-0.05, sh=(-1.1, 0.2, 0), tilt=0.18, head=(0.80, 0.90, 0.84), arm=0.60, al=1.06, hand=0.82, swing=(0.35, 0.05), abd=(0.72, 0.40), elbow=(-0.30, -0.65), hips=(0.84, 1, 0.95), leg=0.80, ll=1.20, step=(0.10, -0.10), m=0.4, fem=0.9, gait=(1.4, 0.8, 0.9, 1.4, 1.2, 1), skirt=('base/skirt', 0.86, 1.22, 0.92))
human('heisenberg', 'mrx', torso=(1.06, 1.02, 1.12), lean=0.02, roll=-0.05, neck=(0, -0.4), nod=0.12, tilt=0.08, sh=(0.2, 0.2, 0), head=(0.84, 0.94, 0.88), arm=1.02, al=1.02, hand=1.08, swing=(0.0, -0.28), abd=(0.34, 0.18), elbow=(-0.25, -0.62), hips=(0.95, 1, 1.0), leg=0.98, ll=1.14, spread=0.09, step=(0.06, -0.08), foot=1.08, m=1.4, fat=0.15, gait=(0.9, 0.9, 1.1, 1.3, 0.8, 1), coat=(1.0, 1))
human('miranda', 'nem', torso=(0.8, 1.06, 0.9), sh=(-1.2, 0, 0), nod=0.10, head=(0.76, 0.88, 0.80), arm=0.62, al=1.02, hand=0.82, swing=(-0.35, -0.35), abd=0.42, elbow=-0.75, hips=(0.88, 1, 1.0), leg=0.84, ll=1.24, m=0.4, fem=0.8, gait=(0.7, 0.4, 0.5, 0.4, 0.2, 1), fore=0.6, skirt=('base/robe', 0.8, 1.24, 0.88))
human('gnezdo', 'mrx', torso=(1.02, 1.04, 1.10), lean=0.16, roll=0.08, twist=0.12, neck=(0.2, -0.8), tilt=-0.18, head=(0.90, 0.96, 1.0), sh=(0.2, 0.8, 0), arm=(1.05, 0.85), al=(1.18, 1.05), hand=(1.2, 0.95), swing=(-0.30, 0.15), abd=(0.30, 0.44), elbow=(-0.70, -0.35), leg=0.95, ll=1.0, knee=0.10, step=(-0.10, 0.12), m=0.9, hump=0.5, ribs=0.4, gait=(1.1, 1.2, 0.9, 2.2, 1.6, 0.6))

# ================================================================== hunters and the lycan (digitigrade rig: base/hips/chest, arms with claws, tail)
def hunter(id, chest=(1, 1, 1), hips=(1, 1, 1), lean=0.0, neck=(1, 1, 1), bow=0.0, head=1.0, nod=0.0, jaw=None, sh=(0, 0, 0), arm=1.0, al=1.0, fore=1.0, fl=1.0, hand=1.0, swing=0.0, abd=0.0, elbow=0.0, leg=1.0, ll=1.0, crouch=0.0, spread=0.0, toes=1.0, m=1.0, hump=0.0, belly=0.0, tail=None, egg=0.0, gait=None, W=5.5, D=4.0, ra=1.5, rt=2.2):
    b = Body(id, egg, 1, gait); C = 'base/hips/chest'; b.girth('base/hips', *hips); b.girth(C, *chest); b.pose(C, a=lean); b.pose(C + '/neck', a=bow - lean * 0.5); b.girth(C + '/neck', *neck); h = head if isinstance(head, tuple) else (head,) * 3; b.girth(C + '/neck/head', *h); b.pose(C + '/neck/head', a=nod - lean * 0.5)
    if jaw: b.girth(C + '/neck/head/jaw', *jaw)
    arm, al, fore, fl, hand, swing, abd, elbow, leg, crouch, spread = map(lr, (arm, al, fore, fl, hand, swing, abd, elbow, leg, crouch, spread)); k = 0.72 + 0.2 * m; w, H, d = W * chest[0], 13 * chest[1], D * chest[2]
    for i, (n, s) in enumerate((('L', 1), ('R', -1))):
        A = '%s/arm%s' % (C, n); F = A + '/fore' + n; X = F + '/hand' + n; L = 'base/thigh' + n; S = L + '/shin' + n; O = S + '/foot' + n
        b.pose(A, s * sh[0], sh[1], sh[2], swing[i] - lean, 0, -s * abd[i]).girth(A, arm[i], al[i], arm[i]).pose(F, a=elbow[i]).girth(F, fore[i], fl[i], fore[i]).girth(X, hand[i], hand[i], hand[i])
        b.pose(L, 0, 0, 0, -crouch[i], 0, -s * spread[i]).girth(L, leg[i], ll, leg[i]).pose(S, a=1.7 * crouch[i], r=s * spread[i] * 0.4).girth(S, 0.3 + 0.7 * leg[i], ll, 0.3 + 0.7 * leg[i]).pose(O, a=-0.7 * crouch[i], r=s * spread[i] * 0.6).girth(O + '/toes' + n, toes, 1, toes)
        a, La, q, Lf, t = ra * arm[i], 7 * al[i], ra * fore[i], 7.5 * fl[i], rt * leg[i]
        b.blob(A, s * 0.3 * a, 0.6, 0, 1.45 * a * k, 0.30 * La, 1.5 * a * k).blob(A, 0, 0.55 * La, -0.4 * a, 0.95 * a * k, 0.28 * La, 0.8 * a * k).blob(F, 0, 0.26 * Lf, 0.2 * q, 1.25 * q * k, 0.30 * Lf, 1.2 * q * k).blob(L, 0, 2.2 * ll, 0.2 * t, 1.05 * t * k, 3.6 * ll, 1.25 * t * k).blob(S, 0, 1.8 * ll, 0.8, 1.3 * leg[i] * k, 2.4 * ll, 1.3 * leg[i] * k)
    b.both(C, 0.62 * w, -0.62 * H, 0.2 * d, 0.36 * w * k, 0.26 * H, 0.85 * d * k, 0, 0.2).both(C, 0.40 * w, -0.72 * H, -0.75 * d, 0.40 * w * k, 0.15 * H, 0.38 * d * k)
    if hump: b.blob(C, 0, -0.86 * H, 0.55 * d, w * (0.6 + 0.3 * hump), H * 0.2 * (0.8 + 0.4 * hump), d * (0.5 + 0.5 * hump), 0.3)
    if belly: b.blob(C, 0, -0.30 * H, -0.5 * d, w * (0.7 + 0.25 * belly), H * 0.36, d * (0.6 + 0.5 * belly)).blob('base/hips', 0, 0.6, -0.4, 5 * hips[0], 3.2, 3.6 * hips[2])
    if tail is not None: b.girth('base/hips/tail', *tail)
    return b
hunter('hunter', chest=(1.10, 0.96, 1.15), lean=0.36, neck=(1.3, 0.55, 1.2), bow=-0.10, head=(1.05, 0.95, 1.05), sh=(0.6, 0.8, -0.4), arm=1.45, al=1.18, fore=1.30, fl=1.15, hand=1.3, swing=(0.30, 0.45), abd=(0.24, 0.30), elbow=(-0.10, -0.25), leg=1.15, ll=0.88, crouch=0.22, spread=0.18, toes=1.05, m=1.8, hump=0.9, tail=(0.12, 0.12, 0.12), gait=(1.0, 1, 1, 1.3, 1, 1))
hunter('re1r_hunter', chest=(1.22, 1.02, 1.28), lean=0.12, neck=(1.35, 0.7, 1.3), bow=0.10, head=(1.15, 1.05, 1.15), sh=(1.1, 0.4, 0), arm=1.75, al=1.12, fore=1.65, fl=1.15, hand=1.5, swing=(-0.25, 0.20), abd=(0.40, 0.34), elbow=(-0.75, -0.35), leg=1.40, ll=0.95, crouch=(0.30, 0.10), spread=0.24, toes=1.15, m=2.4, hump=0.6, belly=0.4, tail=(0.8, 0.8, 0.6), gait=(0.85, 1, 1, 1.6, 0.8, 1))
hunter('hunter_beta', chest=(0.98, 1.08, 1.0), hips=(0.85, 1, 0.9), lean=0.20, bow=0.12, neck=(1.0, 0.8, 1.0), head=(0.88, 0.92, 0.9), sh=(0.3, 0.6, 0), arm=(1.5, 1.05), al=(1.38, 1.18), fore=(1.4, 1.0), fl=(1.35, 1.2), hand=(1.6, 1.15), swing=(0.15, -0.35), abd=(0.34, 0.20), elbow=(-0.30, -0.85), leg=1.0, ll=1.08, crouch=(0.12, 0.34), spread=0.22, m=1.5, hump=0.2, tail=(0.12, 0.12, 0.12), gait=(1.25, 1.2, 1.1, 1.2, 1.2, 1))
hunter('re3r_hunter_beta', chest=(1.30, 0.92, 1.35), hips=(1.05, 1, 1.05), lean=0.72, bow=-0.30, neck=(1.4, 0.6, 1.4), head=(1.0, 0.9, 1.1), sh=(0.9, 1.0, -1.0), arm=(1.55, 1.95), al=(0.95, 1.0), fore=(1.5, 1.9), fl=(0.92, 0.96), hand=(1.4, 1.8), swing=(0.35, 0.15), abd=(0.30, 0.42), elbow=(-0.20, -0.05), leg=1.35, ll=0.92, crouch=0.36, spread=0.26, toes=1.1, m=2.6, hump=1.4, tail=(0.12, 0.12, 0.12), gait=(1.1, 1.2, 1.2, 1.8, 1.0, 1))
hunter('hunter_gamma', chest=(1.12, 0.78, 1.10), hips=(1.15, 1, 1.15), lean=0.10, neck=(1.0, 0.45, 1.0), bow=-0.28, head=(1.18, 1.0, 1.05), sh=(1.6, 2.2, -1.5), arm=1.20, al=0.85, fore=1.15, fl=0.92, hand=1.35, swing=(0.05, 0.10), abd=(0.70, 0.62), elbow=(-0.35, -0.45), leg=1.70, ll=0.90, crouch=0.62, spread=0.62, toes=1.15, m=1.3, belly=1.4, egg=0.75, W=7, D=5, gait=(0.8, 0.8, 1.0, 1.8, 0.5, 1))
hunter('lycan', chest=(0.74, 0.92, 0.80), hips=(0.66, 0.9, 0.7), lean=0.42, neck=(0.9, 0.9, 0.9), bow=-0.05, head=(0.78, 0.86, 0.84), sh=(-1.2, 0.6, -0.6), arm=0.66, al=1.22, fore=0.62, fl=1.22, hand=0.74, swing=(0.05, -0.55), abd=(0.20, 0.36), elbow=(-0.35, -0.65), leg=0.62, ll=1.24, crouch=(0.16, 0.34), spread=0.10, toes=0.74, m=1.0, hump=0.5, W=7, D=4.5, ra=3, rt=3.2, gait=(1.45, 1.2, 1.2, 1.4, 1.2, 1))

b = Body('tyrant', 0, 1, (0.85, 0.8, 1.1, 1.0, 0.5, 1)); T = 'hips/abdomen/chest'; b.girth(T, 0.92, 1.0, 0.92).girth('hips/abdomen', 0.80, 1.08, 0.86).pose('hips/abdomen', a=0.05).pose(T, a=0.10).girth('hips', 0.82, 1, 0.92).girth(T + '/neck', 0.9, 1.15, 0.9).girth(T + '/neck/head', 0.80, 0.92, 0.84).pose(T + '/neck/head', a=-0.08).girth(T + '/rTrap', 0.9, 0.8, 0.9)
b.both(T, 3.4, -7.4, -3.6, 3.5, 2.3, 1.3, 0.15, 0.12).both(T, 5.0, -5.5, 0.6, 2.2, 3.6, 3.2, 0, 0.2).both(T, 3.2, -10.2, 0.6, 3.6, 1.3, 2.4, 0, 0.35).both('hips/abdomen', 1.6, -2.2, -2.4, 1.5, 1.4, 0.7).both('hips/abdomen', 1.6, -5.0, -2.4, 1.5, 1.3, 0.7).both('hips', 2.6, 1.6, 1.8, 2.9, 2.4, 2.4).blob('hips', -4.6, -0.5, -0.8, 2.2, 2.4, 2.0).blob('hips', -4.2, 2.2, 0.6, 1.6, 1.8, 1.7)
b.pose(T + '/rArm', a=-0.10, r=0.16).girth(T + '/rArm', 1.05, 1.02, 1.05).girth(T + '/rArm/rForearm', 1.0, 1.06, 1.0).pose(T + '/lArm', a=0.02, r=-0.10).girth(T + '/lArm', 0.88, 1.02, 0.88).girth(T + '/lArm/lForearm', 0.84, 1.04, 0.84)
for A, x, w in (('/lArm', 1.5, 0.9), ('/rArm', -2.0, 1.12)): b.blob(T + A, x * 0.9, 0.8, 0, 3.0 * w, 2.9, 3.0 * w).blob(T + A, x, 5.4, -1.0, 2.3 * w, 3.0, 2.0 * w).blob(T + A, x, 5.0, 1.1, 2.2 * w, 3.2, 1.9 * w)
for n, s in (('l', 1), ('r', -1)): F = T + '/%sArm/%sForearm' % (n, n); b.blob(F, 0, 2.8, 0.2, 2.6 if s > 0 else 4.0, 3.4, 2.5 if s > 0 else 3.9); L = 'hips/%sThigh' % n; b.girth(L, 0.86, 1.05, 0.90).pose(L, a=(0.08, -0.14)[s > 0], r=-s * 0.06).pose(L + '/%sShin' % n, a=(0.05, 0.18)[s > 0], r=s * 0.03).blob(L, 0, 4.0, -1.1, 2.7, 4.4, 2.1).blob(L, 0, 1.6, 1.4, 2.6, 3.2, 2.0).girth(L + '/%sShin' % n, 0.84, 1.10, 0.88).blob(L + '/%sShin' % n, 0, 2.4, 1.1, 2.0, 2.6, 1.7).girth(L + '/%sShin/%sFoot' % (n, n), 0.92, 1, 1).pose(L + '/%sShin/%sFoot' % (n, n), a=(-0.13, -0.04)[s > 0], r=s * 0.03)

b = Body('lisa_trevor', 0, 1, (0.8, 1.2, 1.0, 1.4, 1.4, 0.6)); T = 'hips/spine'; C = T + '/chest'; b.pose(T, a=0.42).pose(C, a=0.30, r=0.08).girth(C, 1.15, 1.0, 1.1).pose(C + '/neck', a=-0.35).pose(C + '/neck/head', a=-0.25, r=0.22).girth(C + '/neck/head', 0.95, 1.0, 0.98).girth('hips/skirt', 0.80, 0.62, 0.95).girth('hips', 0.9, 1, 1)
b.blob(C, 0, -4.4, 2.2, 3.6, 2.8, 2.4, 0.3).both(C, 2.4, -4.6, 0.4, 1.8, 2.2, 2.4)
for n, s, sw in (('l', 1, -0.95), ('r', -1, -0.62)):
    A = C + '/%sArm' % n; b.pose(A, a=sw, r=-s * 0.22).girth(A, 0.95 if s > 0 else 1.25, 1.02, 0.80 if s > 0 else 1.25).pose(A + '/%sForearm' % n, a=-0.55).girth(A + '/%sForearm' % n, 1.15, 0.86, 1.15).blob(A, (0.9, 0)[s < 0], 1.4, 0, 1.7, 2.6, 1.8).blob(A + '/%sForearm' % n, 0, 2.6, 0, 1.45, 3.0, 1.5)
    L = 'hips/%sThigh' % n; S = L + '/%sShin' % n; b.pose(L, a=(-0.85, -1.05)[s > 0], r=-s * 0.22).girth(L, 1.35, 1.25, 1.35).pose(S, a=(1.45, 1.65)[s > 0], r=s * 0.14).girth(S, 1.15, 1.25, 1.15).pose(S + '/%sFoot' % n, a=-0.60, r=s * 0.08).girth(S + '/%sFoot' % n, 1.3, 1.1, 1.3).blob(L, 0, 2.6, 0, 1.7, 3.8, 1.8).blob(S, 0, 2.2, 0.7, 1.35, 2.6, 1.3).blob(S, 0, 0, -0.6, 1.3, 1.1, 1.0)

b = Body('birkin', 0, 1, (0.9, 0.7, 1.0, 1.5, 0.8, 1)); T = 'base/torso'; b.girth(T, 0.92, 1.0, 1.0).pose(T, a=0.24, r=0.10).pose(T + '/neck', a=0.05).pose(T + '/neck/head', a=-0.22, r=-0.12).girth(T + '/armR', 1.05, 1.0, 1.05).pose(T + '/armR', 0.5, 0.6, 0, -0.30, 0, -0.42).pose(T + '/armR/foreR', a=-0.55).girth(T + '/armR/foreR', 1.05, 1.08, 1.05).girth(T + '/armL', 0.78, 0.98, 0.78).pose(T + '/armL', 1.2, 1.0, 0, 0.10, 0, 0.26).pose(T + '/armL/foreL', a=-0.40).girth(T + '/armL/foreL', 0.72, 1.0, 0.72)
b.blob(T, 0, -9.5, 3.0, 5.0, 3.6, 2.2, 0.2).both(T, 2.9, -9.6, -3.0, 2.9, 2.0, 1.3, 0.15).blob(T + '/armR', 0.6, 1.4, 0, 5.4, 4.2, 5.2).blob(T + '/armR', 0, 7.5, -1.2, 4.2, 4.0, 3.8).blob(T + '/armR/foreR', 0.3, 3.6, 0, 5.4, 4.6, 5.2)
for n, s, k in (('L', 1, 0.14), ('R', -1, 0.06)): b.girth('base/thigh' + n, 0.92, 1, 0.95).pose('base/thigh' + n, a=(-0.30, 0.10)[s > 0], r=-s * 0.12).pose('base/thigh%s/shin%s' % (n, n), a=(0.40, 0.16)[s > 0], r=s * 0.06).pose('base/thigh%s/shin%s/foot%s' % (n, n, n), a=(-0.10, -0.26)[s > 0], r=s * 0.06).girth('base/thigh%s/shin%s' % (n, n), 0.88, 1, 0.92).blob('base/thigh' + n, 0, 3.5, -0.8, 2.9, 4.6, 2.6).blob('base/thigh%s/shin%s' % (n, n), 0, 2.6, 1.0, 2.2, 3.2, 2.0)

human('uroboros', 'mrx', torso=(0.86, 0.98, 0.92), lean=0.42, neck=(2.0, -3.0), head=0.95, sh=(-0.5, 1.5, -1.0), arm=(0.62, 1.02), al=(1.18, 1.30), fore=(0.58, 1.05), hand=(0.72, 1.15), swing=(-0.35, -0.10), abd=(0.42, 0.40), elbow=(-0.30, -0.35), hips=(0.8, 1, 0.8), leg=0.95, ll=1.45, knee=0.36, spread=0.30, m=1.7, hump=1.2, egg=0.45, gait=(0.8, 1.2, 1.1, 2.0, 1.2, 1))
b = Body('haos', 0, 1, (0.8, 1.2, 1, 1.8, 1.4, 1)); T = 'base/torso'; b.girth(T, 0.86, 1.10, 0.86).pose(T, a=0.12, h=0.16, r=0.14).pose(T + '/neck', a=0.35).girth(T + '/neck', 0.9, 1.35, 0.9).pose(T + '/neck/head', a=-0.10, r=-0.16).girth(T + '/neck/head', 0.92, 1.0, 1.0)
b.girth(T + '/armR', 1.95, 1.18, 1.95).pose(T + '/armR', -1.5, 0.8, -0.5, -0.12, 0, 0.12).girth(T + '/armR/foreR', 2.1, 1.12, 2.1).girth(T + '/armR/foreR/handR', 2.1, 1.7, 2.1).girth(T + '/armL', 0.78, 1.15, 0.78).pose(T + '/armL', 0, 0, 0, -0.65, 0, -0.35).girth(T + '/armL/foreL', 0.72, 1.18, 0.72).pose(T + '/armL/foreL', a=-0.55)
b.blob(T + '/armR', -0.8, 1.5, 0, 6.6, 5.4, 6.2).blob(T + '/armR', 0, 7.5, -1.5, 4.8, 5.0, 4.6).blob(T + '/armR/foreR', 0, 4.5, 0, 6.0, 6.4, 6.0).both(T, 3.0, -9.4, -2.8, 2.8, 2.2, 1.1, 0.15).both(T, 2.6, -10.5, 1.8, 2.6, 4.0, 2.0)
for i in range(5): b.both(T, 2.8, -7.0 + 1.35 * i, -2.9, 2.5, 0.35, 0.8, 0, 0.25)
b = Body('napad', 0.5, 0, (0.8, 1.3, 1, 1.8, 0.6, 1)); b.pose('base/torso', a=0.20).pose('base/torso/neck', a=-0.10)

# ================================================================== lickers and the crawling molded (four-legged rig)
def crawler(id, body=(1, 1, 1), pelvis=(1, 1, 1), rise=0.0, neck=(1, 1, 1), n1=0.0, n2=0.0, head=1.0, nod=0.0, arm=1.0, al=1.0, fl=1.0, hand=1.0, asw=(0, 0), abd=0.0, elbow=0.0, leg=1.0, ll=1.0, splay=0.0, knee=0.0, m=1.0, hump=0.0, ribs=0, tongue=None, egg=0.0, gait=None):
    b = Body(id, egg, 1, gait); T = 'base/torso'; b.girth('base', *pelvis).girth(T, *body).pose(T, a=rise).pose(T + '/neck1', a=n1).girth(T + '/neck1', *neck).pose(T + '/neck1/neck2', a=n2); H = T + '/neck1/neck2/head'; b.pose(H, a=nod).girth(H, *(head if isinstance(head, tuple) else (head,) * 3)); k = 0.72 + 0.2 * m
    if tongue: b.girth(H + '/jaw/t1', *tongue)
    for i, (n, s) in enumerate((('L', 1), ('R', -1))):
        A = '%s/arm%s' % (T, n); F = A + '/fore' + n; X = F + '/hand' + n; L = 'base/thigh' + n; S = L + '/shin' + n; O = S + '/foot' + n; e = lr(elbow)[i]
        b.pose(A, 0, 0, 0, asw[i] - rise, 0, -s * abd).girth(A, arm, al, arm).pose(F, a=e, r=s * abd * 1.15).girth(F, 0.3 + 0.7 * arm, fl, 0.3 + 0.7 * arm).pose(X, a=-e * 0.6, r=0).girth(X, hand, hand, hand)
        b.pose(L, 0, 0, 0, -knee, 0, -s * splay).girth(L, leg, ll, leg).pose(S, a=1.8 * knee, r=s * splay * 1.1).girth(S, 0.3 + 0.7 * leg, ll, 0.3 + 0.7 * leg).pose(O, a=-0.8 * knee).girth(O, hand, 1, hand)
        b.blob(A, s * 0.4, 1.4 * al, 0, 2.0 * arm * k, 2.6 * al, 2.1 * arm * k).blob(A, 0, 4.6 * al, -0.6 * arm, 1.4 * arm * k, 2.4 * al, 1.3 * arm * k).blob(F, 0, 2.2 * fl, 0.3, 1.7 * arm * k, 2.8 * fl, 1.7 * arm * k).blob(L, 0, 2.2 * ll, 0.6, 2.2 * leg * k, 3.4 * ll, 2.5 * leg * k).blob(S, 0, 2.0 * ll, 0.9, 1.5 * leg * k, 2.6 * ll, 1.5 * leg * k)
    b.both(T, 2.6 * body[0], -3.0 * body[1], -7.5 * body[2], 2.0 * body[0] * k, 2.2 * body[1] * k, 3.4 * body[2]).both(T, 1.7 * body[0], -3.4 * body[1], -2.5 * body[2], 1.3 * body[0], 1.6 * body[1], 4.5 * body[2])
    if hump: b.blob(T, 0, -4.2 * body[1], -6.5 * body[2], 2.8 * body[0], 2.4 * hump, 4.0 * body[2])
    for i in range(ribs): b.both(T, 3.8 * body[0], 0, (-2.0 - 1.9 * i) * body[2], 0.6, 3.2 * body[1], 0.42 * body[2], 0.12)
    return b
crawler('licker', body=(1.05, 0.95, 1.10), rise=0.10, n1=-0.10, n2=0.05, neck=(1.15, 1.15, 0.8), head=(1.0, 0.95, 1.08), arm=1.25, al=0.98, fl=1.05, hand=1.35, asw=(-0.40, 0.25), abd=0.62, elbow=(0.05, -0.10), leg=1.15, ll=0.92, splay=0.50, knee=0.22, m=1.7, hump=0.5, ribs=3, gait=(1.1, 1, 1.1, 1.3, 1, 1))
crawler('re2r_licker', body=(0.92, 0.82, 1.22), rise=-0.22, n1=-0.30, n2=0.10, nod=0.30, neck=(1.0, 1.0, 1.0), head=(0.92, 1.0, 1.05), arm=1.05, al=1.25, fl=1.30, hand=1.55, asw=(0.25, -0.35), abd=0.38, elbow=(-0.15, 0.15), leg=0.95, ll=1.12, splay=0.34, knee=0.50, m=1.3, hump=0.3, ribs=4, gait=(1.5, 1.2, 1.2, 1.0, 1.3, 1))
crawler('quick_molded', body=(0.72, 0.78, 1.10), pelvis=(0.85, 0.85, 0.9), rise=0.18, n1=0.10, n2=0.10, neck=(0.9, 0.9, 1.1), head=(0.95, 0.95, 1.10), arm=0.72, al=1.35, fl=1.40, hand=1.25, asw=(-0.30, 0.30), abd=0.42, elbow=(0.10, -0.20), leg=0.78, ll=1.25, splay=0.40, knee=0.62, m=0.6, hump=0.8, ribs=3, gait=(1.7, 1.2, 1.2, 1.4, 1.4, 1))

# ================================================================== dogs
def dog(id, chest=(1, 1, 1), hips=(1, 1, 1), neck=(1, 1, 1), up=0.0, head=(1, 1, 1), nod=0.0, jaw=(1, 1, 1), ears=(1, 1, 1), leg=(1, 1), paw=1.0, crouch=0.0, slope=0.0, tail=(1, 1, 1), tup=0.0, m=1.0, ruff=0.0, hump=0.0, ribs=0, gait=None):
    b = Body(id, 0, 1, gait); C, P = 'body/chest', 'body/hips'; k = 0.72 + 0.2 * m; b.pose('body', a=slope).girth(C, *chest).girth(P, *hips).pose(C + '/neck', a=up - slope * 0.5).girth(C + '/neck', *neck).pose(C + '/neck/head', a=nod - slope * 0.5).girth(C + '/neck/head', *head).girth(C + '/neck/head/jaw', *jaw).pose(P + '/tail1', a=tup).girth(P + '/tail1', *tail)
    for n, s in (('L', 1), ('R', -1)): b.girth(C + '/neck/head/ear' + n, *ears).pose(C + '/neck/head/ear' + n, 0, 0.4, 0.8, -0.25, 0, s * 0.25)
    w, l = leg
    for n, s in (('l', 1), ('r', -1)):
        U, W_, Q = C + '/f%sUpper' % n, 'f%sLower' % n, 'f%sPaw' % n; b.girth(U, w, l, w).pose(U, a=-slope).girth(U + '/' + W_, 0.88 * w, l, 0.92 * w).girth(U + '/%s/%s' % (W_, Q), paw, 1, paw)
        T, S, H = P + '/h%sThigh' % n, 'h%sShin' % n, 'h%sHock' % n; b.girth(T, w * 1.05, l, w * 1.1).pose(T, a=-crouch - slope).pose(T + '/' + S, a=1.8 * crouch).girth(T + '/' + S, 0.8 * w, l, 0.9 * w).pose(T + '/%s/%s' % (S, H), a=-0.8 * crouch).girth(T + '/%s/%s' % (S, H), 0.84 * w, l, 0.88 * w)
        b.blob(U, s * 0.1, 0.2, 0.1, 1.35 * w * k, 2.6 * l, 2.0 * w * k, 0.25).blob(U + '/' + W_, 0, 0.4 * l, 0.2, 0.95 * w, 1.4 * l, 1.1 * w).blob(T, s * 0.1, 0.8, 0.3, 1.45 * w * k, 3.2 * l, 2.4 * w * k, -0.25).blob(T + '/' + S, 0, 0.7 * l, 0.6, 0.95 * w, 1.6 * l, 1.05 * w)
    b.blob(C, 0, 1.6 * chest[1], -6.5 * chest[2], 2.6 * chest[0], 3.0 * chest[1], 3.6 * chest[2]).both(P, 1.4 * hips[0], -1.0, 6.2 * hips[2], 1.9 * hips[0] * k, 2.6 * hips[1], 3.0 * hips[2] * k)
    b.both(C + '/neck/head', 1.7 * head[0], 0.6 * head[1], -2.0 * head[2], 1.0 * head[0], 1.4 * head[1], 1.6 * head[2]).blob(C + '/neck', 0, 1.0, -1.6, 1.7 * neck[0], 2.4 * neck[1], 3.0)
    if ruff:
        for j, (x, y, z) in enumerate(((0, -2.4, -9), (2.6, -0.8, -8.6), (-2.6, -0.8, -8.6), (1.6, 2.4, -9.2), (-1.6, 2.4, -9.2), (0, -3.0, -5.5), (2.4, -2.0, -5), (-2.4, -2.0, -5))): b.blob(C, x * chest[0], y * chest[1], z * chest[2], 2.0 * ruff, 2.3 * ruff, 3.0 * ruff, 0.35)
    if hump: b.blob(C, 0, -3.0 * chest[1], -7 * chest[2], 2.2 * chest[0], 2.0 * hump, 3.4 * chest[2])
    for i in range(ribs): b.both(C, 3.35 * chest[0], 0.4, (-1.4 - 1.6 * i) * chest[2], 0.42, 2.5 * chest[1], 0.36, 0.18)
    return b
dog('cerberus', chest=(0.86, 1.10, 1.0), hips=(0.72, 0.72, 1.0), neck=(0.85, 0.95, 1.25), up=-0.12, head=(0.78, 0.82, 1.0), nod=0.10, jaw=(0.95, 0.9, 1.1), ears=(0.55, 0.85, 0.7), leg=(0.86, 1.18), paw=1.0, crouch=0.16, tail=(0.7, 0.7, 1.4), m=1.0, ribs=4, gait=(1.3, 1, 1.2, 1, 1, 1))
dog('adjule', chest=(1.22, 1.18, 1.0), hips=(0.88, 0.84, 0.94), neck=(1.35, 1.15, 1.1), up=0.62, head=(0.92, 0.80, 1.12), nod=-0.30, jaw=(1.2, 0.9, 1.15), ears=(0.7, 0.45, 0.8), leg=(1.20, 1.02), paw=1.25, crouch=0.30, slope=-0.05, tail=(0.6, 0.6, 1.8), tup=-0.5, m=1.9, hump=1.2, ribs=2, gait=(1.0, 1, 1, 1.4, 1, 1))
dog('colmillos', chest=(1.28, 1.24, 1.08), hips=(1.08, 1.05, 1.05), neck=(1.6, 1.45, 1.1), up=0.28, head=(1.10, 1.0, 1.20), nod=-0.08, jaw=(1.2, 1.0, 1.2), ears=(0.8, 0.6, 0.9), leg=(1.28, 1.16), paw=1.4, crouch=0.24, slope=-0.10, tail=(1.7, 1.7, 2.1), tup=-0.75, m=1.6, ruff=1.15, gait=(0.9, 1, 1, 1.2, 1, 1))

# ================================================================== insects on the chimera rig
def insect(id, pitch=0.0, chest=(1, 1, 1), abd=(1, 1, 1), droop=0.0, head=(1, 1, 1), nod=0.0, arm=1.0, al=1.0, fl=1.0, claw=(1, 1, 1), lift=0.0, out=0.0, elbow=0.0, leg=1.0, ll=1.0, sl=1.0, thigh=0.0, knee=0.0, wide=0.0, y=0.0, egg=0.0, gait=None):
    b = Body(id, egg, 1, gait); C = 'base/chest'; b.pose('base', y=y).pose(C, a=pitch).girth(C, *chest).pose(C + '/abdomen', a=droop).girth(C + '/abdomen', *abd).pose(C + '/neck', a=-pitch * 0.7).pose(C + '/neck/head', a=nod - pitch * 0.3).girth(C + '/neck/head', *head)
    lift, out, elbow = lr(lift), lr(out), lr(elbow)
    for i, (n, s) in enumerate((('L', 1), ('R', -1))):
        A = '%s/arm%s' % (C, n); F = A + '/fore' + n; b.pose(A, a=lift[i] - pitch, r=-s * out[i]).girth(A, arm, al, arm).pose(F, a=elbow[i]).girth(F, 0.3 + 0.7 * arm, fl, 0.3 + 0.7 * arm).girth(F + '/claw' + n, *claw)
        L = 'base/thigh' + n; S = L + '/shin' + n; b.pose(L, a=thigh, h=s * (0.45 + wide), r=-s * 0.35).girth(L, leg, ll, leg).pose(S, a=knee, r=s * 0.7).girth(S, 0.4 + 0.6 * leg, sl, 0.4 + 0.6 * leg)
        b.blob(A, 0, 1.2 * al, 0, 1.5 * arm, 2.4 * al, 1.6 * arm).blob(F, 0, 1.0 * fl, 0, 1.2 * arm, 2.0 * fl, 1.3 * arm).blob(L, 0, 2.0 * ll, 0, 1.4 * leg, 3.2 * ll, 1.6 * leg)
    return b
insect('chimera', pitch=-0.42, chest=(0.86, 0.86, 1.05), abd=(0.72, 0.72, 0.9), droop=0.35, head=(0.92, 1.12, 0.92), nod=0.35, arm=1.05, al=1.35, fl=1.45, claw=(1.3, 1.5, 1.3), lift=(-0.75, 0.05), out=(0.25, 0.20), elbow=(-0.55, -0.10), leg=1.10, ll=1.15, sl=1.05, thigh=-0.10, knee=0.05, wide=0.35, y=-1.0, gait=(1.2, 1, 1, 1, 1.2, 1))
insect('drain_deimos', pitch=0.10, chest=(1.25, 0.72, 0.95), abd=(1.10, 0.72, 0.85), droop=-0.05, head=(0.90, 0.80, 0.95), arm=0.95, al=1.25, fl=1.30, claw=(0.9, 1.15, 0.9), lift=(-0.30, -0.18), out=(0.75, 0.75), elbow=(-0.55, -0.55), leg=0.95, ll=1.30, sl=0.98, thigh=0.10, knee=-0.10, wide=0.45, y=2.0, egg=0.6, gait=(1.6, 1, 1, 0.8, 1, 1))
insect('brain_sucker', pitch=-0.12, chest=(1.10, 1.15, 0.95), abd=(1.05, 1.15, 1.15), droop=-0.10, head=(1.05, 1.0, 1.0), arm=1.35, al=0.95, fl=0.92, claw=(1.0, 0.85, 1.0), lift=(0.10, 0.10), out=(0.45, 0.45), elbow=(-0.10, -0.10), leg=1.45, ll=0.95, sl=0.90, wide=0.30, y=1.5, egg=0.8, gait=(1.0, 1, 1, 1.4, 1.2, 1))
b = Body('novistador', 0, 1, (1.2, 1, 1, 1, 1, 1)); C = 'base/chest'; b.girth(C, 0.80, 0.86, 0.95).girth(C + '/abdomen', 0.72, 0.72, 1.55).pose(C + '/abdomen', a=-0.25).girth(C + '/neck/head', 0.92, 0.95, 1.0)
for n, s in (('L', 1), ('R', -1)):
    for w, q, r in (('wing', 1.25, 1.15), ('wingB', 1.1, 1.05)): b.girth(C + '/%s%s' % (w, n), q, 1, r)
    b.girth('base/thigh' + n, 0.72, 1.12, 0.72).girth('base/thigh%s/shin%s' % (n, n), 0.7, 1.15, 0.7).pose('base/thigh' + n, a=-0.35, r=-s * 0.22).pose('base/thigh%s/shin%s' % (n, n), a=0.55).girth(C + '/arm' + n, 0.8, 1.15, 0.8).girth(C + '/limb' + n, 0.85, 1.25, 0.85)
b = Body('reaper', 0.45, 1, (0.85, 0.6, 1.1, 1.6, 1.4, 1)); T = 'base/torso'; b.pose(T, a=0.16).girth(T, 0.82, 1.02, 0.95).girth('base', 0.8, 1.1, 0.95).girth(T + '/neck/head', 0.88, 0.95, 1.0).pose(T + '/neck/head', a=-0.05).girth(T + '/elytra', 0.95, 1, 1.15).blob('base', 0, 5.5, 1.6, 2.6, 5.2, 2.9, 0.30).blob('base', 0, 10.5, 3.4, 1.7, 4.0, 2.0, 0.45)
for i, (n, s) in enumerate((('L', 1), ('R', -1))):
    A = '%s/arm%s' % (T, n); b.pose(A, 0, 0, 0, (-1.30, -1.05)[i], 0, -s * (0.35, 0.55)[i]).girth(A, 0.95, 1.12, 0.95).pose(A + '/fore' + n, a=(-0.45, -0.75)[i]).girth(A + '/fore' + n, 0.95, 1.15, 0.95).girth('%s/fore%s/hand%s/claw%s' % (A, n, n, n), 1.15, 1.45, 1.2)
    L = 'base/thigh' + n; b.pose(L, s * 0.5, 0, 0, -0.75, 0, -s * 0.30).girth(L, 0.72, 1.18, 0.78).pose(L + '/shin' + n, a=1.35).girth(L + '/shin' + n, 0.70, 1.22, 0.72).pose('%s/shin%s/foot%s' % (L, n, n), a=-0.60, r=s * 0.30).girth('%s/shin%s/foot%s' % (L, n, n), 0.8, 0.8, 1.2).girth(T + '/limb' + n, 1.0, 1.15, 1.0)

# ================================================================== spiders
def spider(id, body=(1, 1, 1), head=(1, 1, 1), abd=(1, 1, 1), tilt=0.0, thick=(1, 1, 1), lens=(1, 1, 1), up=0.70, knee=-1.60, foot=-0.50, fan=1.0, bulbs=0.0, egg=0.5, gait=None):
    b = Body(id, egg, 1, gait); b.girth('body', *body).girth('body/head', *head).girth('body/abdomen', *abd).pose('body/abdomen', a=tilt)
    q = lambda u, k, f, L: -10 * L[0] * math.sin(u) - 11 * L[1] * math.sin(u + k) - 7 * L[2] * math.sin(u + k + f)
    b.pose('body', y=-1.2 + q(0.7, -1.6, -0.5, (1, 1, 1)) - q(up, knee, foot, lens))
    for n, s in (('L', 1), ('R', -1)):
        for i in range(4):
            j = 1.12 if i in (0, 3) else 0.94; p = 'body/hip%s%d' % (n, i); h = (0.75, 0.28, -0.25, -0.70)[i] * s
            b.pose(p, h=h * (fan - 1)); b.girth(p, 1, 1, 1)
            for t, r, w, L in (('fem', up - 0.7, thick[0], lens[0]), ('tib', knee + 1.6, thick[1], lens[1]), ('tar', foot + 0.5, thick[2], lens[2])):
                p += '/%s%s%d' % (t, n, i); b.pose(p, r=-s * r).girth(p, L * j, w, w)
                b.blob(p, s * (3.4 if t == 'fem' else 2.2) * L * j, 0, 0, (4.2 if t == 'fem' else 3.0) * L * j, (1.75, 1.25, 0.55)[('fem', 'tib', 'tar').index(t)] * w, (1.75, 1.25, 0.55)[('fem', 'tib', 'tar').index(t)] * w)
    return b
spider('giant_spider', body=(1.05, 1.0, 1.1), head=(1.0, 1.0, 1.05), abd=(1.18, 1.25, 1.12), tilt=-0.18, thick=(1.35, 1.35, 1.3), lens=(1.05, 1.05, 1.0), up=0.85, knee=-1.75, foot=-0.35, gait=(0.8, 1, 1, 1, 1, 1))
spider('web_spinner', body=(1.15, 1.05, 1.0), head=(1.15, 1.1, 1.0), abd=(0.98, 0.95, 0.95), tilt=0.10, thick=(1.75, 1.8, 2.0), lens=(0.80, 0.78, 0.80), up=0.60, knee=-1.35, foot=-0.45, fan=1.15, egg=0.7, gait=(1.0, 1, 1, 1, 1, 1))
spider('small_spider', body=(0.72, 0.72, 0.75), head=(0.68, 0.72, 0.70), abd=(0.82, 0.92, 0.72), tilt=-0.35, thick=(0.62, 0.55, 0.6), lens=(1.30, 1.45, 1.35), up=1.02, knee=-1.95, foot=-0.30, fan=1.25, egg=0.9, gait=(1.6, 1, 1, 1, 1, 1))

# ================================================================== moths and flies (moth rig)
def flyer(id, body=(1, 1, 1), head=(1, 1, 1), abd=(1, 1, 1), droop=0.0, wing=(1, 1, 1), tipw=None, sweep=0.0, raise_=0.0, leg=1.0, ll=1.0, splay=0.0, egg=0.7, fuzz=0.0):
    b = Body(id, egg, 1); b.girth('body', *body).girth('body/head', *head).girth('body/abdomen', *abd).pose('body/abdomen', a=droop)
    for n, s in (('L', 1), ('R', -1)):
        b.girth('body/wing' + n, *wing).pose('body/wing' + n, h=-s * sweep, r=-s * raise_).girth('body/wing%s/wingOut%s' % (n, n), *(tipw or wing)).pose('body/wing%s/wingOut%s' % (n, n), h=-s * sweep * 0.5)
        for i in range(3): b.girth('body/leg%s%d' % (n, i), leg, ll, leg).pose('body/leg%s%d' % (n, i), a=(-0.35, 0, 0.45)[i] * splay, r=-s * 0.35 * splay)
    if fuzz: b.blob('body', 0, -1.2, -1.0, 2.9 * body[0] * fuzz, 2.4 * body[1] * fuzz, 3.2 * body[2] * fuzz).both('body', 1.6 * body[0], 0, 1.0, 1.8 * fuzz, 2.2 * fuzz, 2.4 * fuzz)
    return b
flyer('giant_moth', body=(1.35, 1.25, 1.2), head=(1.25, 1.2, 1.05), abd=(1.40, 1.35, 1.15), droop=0.05, wing=(1.55, 1, 2.0), tipw=(1.45, 1, 2.0), sweep=0.06, raise_=0.12, leg=1.4, ll=1.3, splay=0.8, fuzz=1.35)
flyer('kipepeo', body=(0.72, 0.75, 1.15), head=(0.75, 0.8, 1.1), abd=(0.50, 0.55, 1.55), droop=-0.10, wing=(1.05, 1, 1.45), tipw=(0.95, 1, 1.05), sweep=0.38, raise_=0.30, leg=0.9, ll=2.4, splay=-0.5)
flyer('bug_large', body=(1.45, 1.45, 1.25), head=(1.55, 1.50, 1.15), abd=(1.45, 1.50, 1.0), droop=0.35, wing=(0.62, 1, 0.62), tipw=(0.62, 1, 0.55), sweep=0.95, raise_=0.22, leg=1.3, ll=2.2, splay=1.4)
flyer('bug_small', body=(0.95, 1.05, 0.95), head=(1.05, 1.05, 0.95), abd=(0.55, 0.58, 1.25), droop=0.70, wing=(0.85, 1, 0.42), tipw=(0.75, 1, 0.34), sweep=0.55, raise_=0.45, leg=0.55, ll=2.3, splay=1.6)

# ================================================================== larvae: a chain of nine segments behind the head
def grub(id, head, seg, pose=None, legs=1.0, egg=0.4, blob=None):
    """seg = girth of each segment in turn, pose = extra bend of each"""
    b = Body(id, egg, 1); b.girth('head', *head).pose('head', y=-1.6); p = 'head'
    for i, g in enumerate(seg):
        p += '/s%d' % (i + 1); b.girth(p, *g)
        if pose and i < len(pose): b.pose(p, a=pose[i])
        if blob and g[0] > 0.1: b.blob(p, 0, -2.5 * g[1], 3.4 * g[2], blob * 3.0 * g[0], blob * 2.5 * g[1], blob * 3.2 * g[2])
    return b

grub('larva', (1.0, 0.95, 0.9), [(1.35, 1.35, 0.95), (1.50, 1.60, 0.95), (1.75, 1.75, 0.95), (1.55, 1.50, 0.95), (1.35, 1.20, 0.9)], pose=(0.22, -0.30, -0.25, 0.22, 0.18), blob=1.12)
grub('bug_larva', (0.62, 0.62, 0.62), [(1.05, 0.95, 0.70), (1.45, 1.25, 0.70), (1.95, 1.75, 0.70), (2.15, 1.95, 0.75), (2.4, 2.1, 0.9)], pose=(0, 0.08, 0.0, -0.12, -0.10), egg=0.6, blob=1.0)
grub('bug_adult', (1.55, 1.25, 1.05), [(1.55, 1.20, 0.80), (1.65, 1.30, 0.75), (1.75, 1.40, 0.70), (1.45, 1.15, 0.70), (1.10, 0.85, 0.70)], pose=(0.0, -0.06, -0.04, 0.10, 0.12), egg=0.7)

# ================================================================== plants and the Queen Plaga: six vines on a stem, posed one by one
VR = (-0.40, 0.45, 0.45, 0.15, -0.55); VY = (0, 1.047, 2.094, 3.142, 4.189, 5.236); VL = (18, 18, 16, 16, 14)
def drop(ang, ln): return sum(L * ln * math.sin(a) for L, a in zip(VL, ang))
def vine(b, n, ang, yaw=None, thick=1.0, ln=1.0, tip=None, at=None, side=0.0):
    """ang = pitch of each of the five segments against the horizon (negative = up)"""
    p = 'base/stem1/t%d' % n; b.pose(p, *(at or (0, 0, 0)), h=0 if yaw is None else yaw - VY[n]); u = 0
    for i, a in enumerate(ang):
        p += '/t%ds%d' % (n, i); b.pose(p, a=a - u - VR[i], h=side if i else 0); u = a; w = thick * (1 - 0.10 * i) if isinstance(thick, (int, float)) else thick[i]; b.girth(p, w, w, ln)
    if tip: b.girth(p + '/bulbT', tip, tip, tip).girth(p + '/thornT', tip, tip, tip)
b = Body('plant42', 0.75, 1); b.girth('base', 0.95, 1.2, 0.95).girth('base/stem1', 1.7, 0.42, 1.7).girth('base/stem1/stem2', 1.6, 0.26, 1.6).pose('base/stem1/stem2', a=0.10).girth('base/stem1/stem2/head', 1.45, 1.38, 1.45).pose('base/stem1/stem2/head', a=-0.10)
for k in range(8): b.girth('base/stem1/stem2/head/petalX%d/petalY%d' % (k, k), 1.75, 1.35, 1.3); b.pose('base/stem1/stem2/head/petalX%d/petalY%d' % (k, k), a=(0.10, -0.14)[k % 2])
for k in range(5): b.girth('base/stem1/stem2/head/whip%d' % k, 1.2, 1.7, 1.2)
for n, a, y, t, l, sd in ((0, (-0.15, 0.35, 0.10, -0.25, -0.9), 0.55, 2.1, 1.15, 0.10), (1, (-1.15, -1.45, -0.95, 0.15, 1.15), 1.25, 2.4, 1.30, 0.06), (2, (-1.30, -1.05, -1.35, -0.45, 0.70), 2.30, 2.2, 1.35, -0.08), (3, (-1.05, -1.40, -1.60, -1.00, 0.10), 3.30, 2.3, 1.20, 0.10), (4, (-1.35, -1.20, -0.70, 0.45, 1.30), 4.05, 2.4, 1.40, -0.05), (5, (-0.80, -1.30, -1.10, 0.05, 0.95), 5.20, 2.0, 1.25, -0.10)): vine(b, n, a, y, t, l, 2.0, side=sd)
b = Body('ivy', 0.7, 1, (1, 1, 1, 1, 1, 1)); LEG = (-0.45, 0.70, 1.25, 1.35, 0.75); hub = 14 * 0.62; b.girth('base', 0.42, 1.2, 0.42).girth('base/stem1', 1.15, 0.62, 1.15).pose('base', y=-0.5 + hub - drop(LEG, 0.62)).pose('base/stem1', a=0.18).girth('base/stem1/stem2', 1.35, 0.72, 1.35).pose('base/stem1/stem2', a=0.62).girth('base/stem1/stem2/head', 0.82, 0.86, 0.82).pose('base/stem1/stem2/head', a=0.55)
for n, y in ((1, 0.85), (2, 2.35), (4, 3.95), (5, 5.45)): vine(b, n, tuple(a + 0.06 * math.sin(3 * n + i) for i, a in enumerate(LEG)), y, 1.75, 0.62, 0.9)
vine(b, 0, (-0.75, -0.25, 0.45, 0.95, 0.35), -0.55, 1.35, 0.86, 1.9, at=(5.5, -4.5, 2)); vine(b, 3, (-0.95, -0.55, 0.25, 0.70, 0.10), 0.62, 1.35, 0.86, 1.9, at=(-5.5, -4.5, -8))
for k in range(5): b.girth('base/stem1/stem2/head/petalX%d/petalY%d' % (k, k), 0.95, 0.72, 1.1)
b = Body('salazar', 0.45, 1); b.girth('base', 1.5, 1.3, 1.5).girth('base/stem1', 1.65, 0.95, 1.6).pose('base/stem1', a=0.10).girth('base/stem1/manQ', 1, 1, 1).girth('base/stem1/stem2', 1.25, 1.35, 1.25).pose('base/stem1/stem2', a=-0.42).girth('base/stem1/stem2/head', 1.45, 1.35, 1.5).pose('base/stem1/stem2/head', a=0.62)
vine(b, 1, (-1.05, -0.75, 0.45, 1.20, 0.85), 0.95, (3.2, 2.9, 2.6, 2.2, 1.6), 1.35, at=(-4, -10, 0)); vine(b, 5, (-0.80, -0.95, 0.10, 1.05, 1.30), 5.30, (3.2, 2.9, 2.6, 2.2, 1.6), 1.35, at=(4, -10, 0))
for n, y, l in ((0, 0.35, 0.75), (2, 2.0, 1.05), (3, 3.3, 0.85), (4, 4.3, 1.05)): vine(b, n, (0.25, 0.30, 0.10, -0.10, 0.05), y, 2.3, l, side=0.22 * (1 if n % 2 else -1))
LG = (-1.02, -0.30, 0.95, 1.40, 1.15); b = Body('re4r_salazar', 0.7, 1); b.girth('base', 0.6, 1, 0.6).pose('base', y=-3 + 14 * 0.6 - drop(LG, 0.92)).girth('base/stem1', 2.3, 0.60, 2.4).girth('base/stem1/manQ', 1.15, 1.15, 1.15).pose('base/stem1/manQ', 0, -3, 4, -0.25).girth('base/stem1/stem2', 1.9, 0.30, 1.9).pose('base/stem1/stem2', a=0.75).girth('base/stem1/stem2/head', 2.0, 1.45, 1.75).pose('base/stem1/stem2/head', a=-0.60).pose('base/stem1/stem2/head/jawQ', a=0.35)
for n, y in ((0, 0.62), (1, 1.35), (2, 2.35), (3, 3.80), (4, 4.75), (5, 5.62)): vine(b, n, tuple(a + 0.10 * math.sin(5 * n + 2 * i) for i, a in enumerate(LG)), y, (2.6, 2.3, 1.9, 1.5, 1.0), 0.92)
b = Body('insect_nest', 0.95, 1)

def write():
    for b in OUT:   # the bodies people turn into have their own proportions
        for r in {'dimitrescu': ['base/dragon'], 'heisenberg': ['base/mechan'], 'saddler': ['base/massM'] + ['base/legM' + c for c in 'ABCD'], 'simmons': ['base/beast', 'base/rex', 'base/fly'], 'nemesis': ['base/mound'], 're2r_nemesis': ['base/mound'], 're3r_nemesis': ['base/hound', 'base/hulk']}.get(b.id, []): b.girth(r)
        for r, dy in {'dimitrescu': {'dragon': 4.8}, 'heisenberg': {'mechan': 2.7}, 'simmons': {'beast': 2.9, 'rex': 1.4, 'fly': 9}, 'nemesis': {'mound': -5}, 're2r_nemesis': {'mound': -1.2}, 're3r_nemesis': {'hound': -1, 'hulk': -5}}.get(b.id, {}).items(): b.pose('base/' + r, y=dy)   # feet on the floor
        if b.id == 'dimitrescu': b.girth('base/dragon/ladyD', 0.62, 0.62, 0.62).girth('base/dragon/neckD', 1.05, 1.05, 1.3).girth('base/dragon/neckD/headD').girth('base/dragon/tailD', 1, 1, 1.45)   # her own body keeps its human size
    L = ['# generated by tools/physique.py - body <id> <roundness> <hand-sculpted>; pose <bone> dx dy dz xRot yRot zRot; girth <bone> x y z; blob <bone> x y z rx ry rz tilt roll carve']
    seen = {}
    for b in OUT: seen[b.id] = b
    for b in seen.values(): L += b.text()
    open(os.path.join(ROOT, 'src/main/resources/assets/reevil/physique.txt'), 'w').write('\n'.join(L) + '\n'); print(len(seen), 'bodies,', len(L), 'lines')
if __name__ == '__main__': write()
