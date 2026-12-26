"""Original-game abilities the base classes lacked: extra moves (ids 40+), mutations/passives, clips and mutation visuals.
Emits entity/CanonData.java, client/canon/CanonClips.java, client/canon/CanonVisuals.java.  Run: python3 tools/canon_moves.py"""
import os
J = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src/main/java/com/reevil/')
EASE = ['LIN', 'SM', 'IN', 'OUT', 'SNAP']

RIGS = {
 'mrx':    dict(torso='torso', base='base', head='head', jaw=None, aL='armL', aR='armR', fL='foreL', fR='foreR', tL='thighL', tR='thighR'),
 'nemesis': dict(torso='torso', base='base', head='head', jaw=None, aL='armL', aR='armR', fL='foreL', fR='foreR', tL='thighL', tR='thighR'),
 'zombie': dict(torso='chest', base='body', head='head', jaw='jaw', aL='leftArm', aR='rightArm', fL='leftForearm', fR='rightForearm', tL='leftThigh', tR='rightThigh'),
 'licker': dict(torso='torso', base='base', head='head', jaw='jaw', aL='armL', aR='armR', fL='foreL', fR='foreR', tL='thighL', tR='thighR'),
 'chimera': dict(torso='chest', base='base', head='head', jaw=None, aL='armL', aR='armR', fL='foreL', fR='foreR', tL='thighL', tR='thighR'),
 'hunter': dict(torso='chest', base='hips', head='head', jaw='jaw', aL='armL', aR='armR', fL='foreL', fR='foreR', tL='thighL', tR='thighR'),
 'moth':   dict(torso='body', base=None, head='head', jaw=None, aL='wingL', aR='wingR', fL=None, fR=None, tL=None, tR=None),
 'plant':  dict(torso='stem1', base=None, head='head', jaw=None, aL='stem2', aR=None, fL=None, fR=None, tL=None, tR=None),
 'neptune': dict(torso='body', base=None, head='head', jaw='jaw', aL=None, aR=None, fL=None, fR=None, tL=None, tR=None),
 'cerb':   dict(torso='chest', base='body', head='head', jaw='jaw', aL='flUpper', aR='frUpper', fL=None, fR=None, tL='hlThigh', tR='hrThigh'),
 'yawn':   dict(torso='body', base=None, head='head', jaw='jaw', aL=None, aR=None, fL=None, fR=None, tL=None, tR=None),
 'lisa':   dict(torso='chest', base='hips', head='head', jaw=None, aL='lArm', aR='rArm', fL='lForearm', fR='rForearm', tL='lThigh', tR='rThigh'),
}
RIGS['neptune']['tail'] = 'tail1'
for r_ in ('mrx', 'nemesis', 'licker', 'chimera', 'hunter'): RIGS[r_].update(sL='shinL', sR='shinR')
RIGS['zombie'].update(sL='leftShin', sR='rightShin'); RIGS['lisa'].update(sL='lShin', sR='rShin', bL='lArm2', bR='rArm2')
RIGS['ganado'] = RIGS['mrx']

def rows(*r): return list(r)

def arche(kind, rig, dur, hits):
    """clip rows (ticks) for an archetype on a rig. Bones the rig lacks are skipped."""
    g = RIGS[rig]; h = hits[0] if hits else dur // 2; c = {}
    def put(slot, rr):
        b = g.get(slot)
        if b: c[b] = c.get(b, []) + rr if False else rr
    def row(slot, *rr): put(slot, list(rr))
    S = 'SNAP'; O, E = (0, 0, 0, 0), (dur, 0, 0, 0)
    def pos(*r):
        if g['base']: c.setdefault('@pos', {})[g['base']] = [O, *r, E]
    if kind == 'slam':
        row('aL', (0, 0, 0, 0), (h - 7, -165, 0, -14), (h, -12, 0, -6, S), (h + 10, -6, 0, 0), (dur, 0, 0, 0)); row('aR', (0, 0, 0, 0), (h - 7, -165, 0, 14), (h, -12, 0, 6, S), (h + 10, -6, 0, 0), (dur, 0, 0, 0))
        row('torso', (0, 0, 0, 0), (h - 7, -26, 0, 0), (h, 42, 0, 0, S), (dur, 0, 0, 0)); row('head', (0, 0, 0, 0), (h - 7, -20, 0, 0), (h, 22, 0, 0), (dur, 0, 0, 0))
        row('tL', (0, 0, 0, 0), (h, -28, 0, 0), (dur, 0, 0, 0)); row('tR', (0, 0, 0, 0), (h, -28, 0, 0), (dur, 0, 0, 0))
        if g['base']: c.setdefault('@pos', {})[g['base']] = [(0, 0, 0, 0), (h - 7, 0, -2, 2), (h, 0, 6, -3, S), (dur, 0, 0, 0)]
    elif kind == 'thrust':
        row('aR', (0, 0, 0, 0), (h - 6, -40, 24, 0), (h, -88, -6, 0, S), (h + 10, -50, 0, 0), (dur, 0, 0, 0)); row('aL', (0, 0, 0, 0), (h - 6, -50, -20, 0), (h, -20, 0, 0), (dur, 0, 0, 0))
        row('torso', (0, 0, 0, 0), (h - 6, -4, 30, 0), (h, 20, -26, 0, S), (dur, 0, 0, 0)); row('head', (0, 0, 0, 0), (h, 10, -14, 0), (dur, 0, 0, 0))
        row('tR', (0, 0, 0, 0), (h - 6, 26, 0, 0), (h, -30, 0, 0), (dur, 0, 0, 0)); row('tL', (0, 0, 0, 0), (h - 6, -20, 0, 0), (h, 22, 0, 0), (dur, 0, 0, 0))
    elif kind == 'sweep':
        row('aR', (0, 0, 0, 0), (h - 8, -50, 0, 85), (h, -40, 0, -85, S), (h + 12, -20, 0, -20), (dur, 0, 0, 0)); row('aL', (0, 0, 0, 0), (h - 8, -40, 0, -50), (h, -30, 0, 20), (dur, 0, 0, 0))
        row('torso', (0, 0, 0, 0), (h - 8, 4, 52, 0), (h, 12, -60, 0, S), (dur, 0, 0, 0)); row('head', (0, 0, 0, 0), (h, 6, -20, 0), (dur, 0, 0, 0)); row('base', (0, 0, 0, 0), (h - 8, 0, 26, 0), (h, 0, -30, 0, S), (dur, 0, 0, 0))
    elif kind == 'flurry':
        r1 = [(0, 0, 0, 0)]; r2 = [(0, 0, 0, 0)]; t1 = [(0, 0, 0, 0)]
        for i, t in enumerate(hits):
            (r1 if i % 2 == 0 else r2).extend([(t - 4, -30, 0, 10), (t, -98, 0, -10, S)])
            t1.extend([(t, 8, -22 if i % 2 == 0 else 22, 0, S)])
        r1.append((dur, 0, 0, 0)); r2.append((dur, 0, 0, 0)); t1.append((dur, 0, 0, 0))
        put('aR', r1); put('aL', r2); put('torso', t1)
        if len(hits) < 2: put('aL', [(0, 0, 0, 0), (dur, 0, 0, 0)])
        row('head', (0, 0, 0, 0), (hits[0], 6, 12, 0), (dur, 0, 0, 0))
        row('jaw', (0, 0, 0, 0), (hits[0] - 4, 26, 0, 0), (dur - 4, 26, 0, 0), (dur, 0, 0, 0))
    elif kind == 'dash':
        row('torso', (0, 0, 0, 0), (6, 28, 0, 0), (h, 34, 0, 0, S), (dur, 0, 0, 0)); row('head', (0, 0, 0, 0), (6, -20, 0, 0), (dur, 0, 0, 0))
        row('aR', (0, 0, 0, 0), (6, 40, 0, 16), (h, -86, 0, 0, S), (dur, 0, 0, 0)); row('aL', (0, 0, 0, 0), (6, 40, 0, -16), (h, -86, 0, 0, S), (dur, 0, 0, 0))
        q = max(2, (h - 6) // 2)
        row('tL', (0, 0, 0, 0), (6, -34, 0, 0), (6 + q, 34, 0, 0), (h, -30, 0, 0), (dur, 0, 0, 0)); row('tR', (0, 0, 0, 0), (6, 34, 0, 0), (6 + q, -34, 0, 0), (h, 30, 0, 0), (dur, 0, 0, 0))
    elif kind == 'cast':
        row('aL', (0, 0, 0, 0), (h - 8, -120, 0, -60), (h, -150, 0, -70, S), (dur - 6, -90, 0, -40), (dur, 0, 0, 0)); row('aR', (0, 0, 0, 0), (h - 8, -120, 0, 60), (h, -150, 0, 70, S), (dur - 6, -90, 0, 40), (dur, 0, 0, 0))
        row('torso', (0, 0, 0, 0), (h - 8, -16, 0, 0), (h, -24, 0, 0), (dur, 0, 0, 0)); row('head', (0, 0, 0, 0), (h - 8, -26, 0, 0), (h, 10, 0, 0, S), (dur, 0, 0, 0)); row('jaw', (0, 0, 0, 0), (h - 6, 40, 0, 0), (dur - 6, 40, 0, 0), (dur, 0, 0, 0))
        if g['base']: c.setdefault('@pos', {})[g['base']] = [(0, 0, 0, 0), (h - 8, 0, 1, 0), (h, 0, -2, 0), (dur, 0, 0, 0)]
    elif kind == 'aimhold':
        row('aR', (0, 0, 0, 0), (6, -88, -6, 0), (dur - 6, -88, -6, 0), (dur, 0, 0, 0)); row('aL', (0, 0, 0, 0), (6, -80, 14, 0), (dur - 6, -80, 14, 0), (dur, 0, 0, 0))
        row('torso', (0, 0, 0, 0), (6, 6, -14, 0), (dur - 6, 6, -14, 0), (dur, 0, 0, 0)); row('head', (0, 0, 0, 0), (6, 4, 10, 0), (dur - 6, 4, 10, 0), (dur, 0, 0, 0))
    elif kind == 'lean':   # body only (tail / tongue strikes): bow forward on each hit
        ts = [(0, 0, 0, 0)]
        for t in hits: ts += [(t - 5, -10, 0, 0), (t, 24, 0, 0, S)]
        ts.append((dur, 0, 0, 0)); put('torso', ts); row('head', (0, 0, 0, 0), (hits[0], -14, 0, 0), (dur, 0, 0, 0))
        for i, n in enumerate(('bL', 'bR')): row(n, O, *[(q, x, y * (1 - 2 * i), 0) + e_ for t in hits for q, x, y, e_ in ((t - 5, 42, 10, ()), (t, -96, -14, (S,)))], E)
    elif kind == 'bow':   # hunched rigs (arms already forward, chest bent): straighten up, bow arm out, draw and loose
        row('torso', (0, 0, 0, 0), (6, -24, -18, 0), (dur - 6, -24, -18, 0), (dur, 0, 0, 0)); row('head', (0, 0, 0, 0), (6, 10, 16, 0), (dur - 6, 10, 16, 0), (dur, 0, 0, 0))
        row('aL', (0, 0, 0, 0), (6, -42, 12, 0), (dur - 6, -42, 12, 0), (dur, 0, 0, 0)); row('aR', (0, 0, 0, 0), (6, -30, -30, 0), (h - 1, -22, -50, 0), (h, -34, -20, 0, S), (dur, 0, 0, 0))
    elif kind == 'bite':
        row('torso', (0, 0, 0, 0), (h - 6, -18, 0, 0), (h, 28, 0, 0, S), (h + 10, 10, 0, 0), (dur, 0, 0, 0)); row('head', (0, 0, 0, 0), (h - 6, -22, 0, 0), (h, 20, 0, 0, S), (dur, 0, 0, 0)); row('jaw', (0, 0, 0, 0), (h - 6, 42, 0, 0), (h, 3, 0, 0, S), (dur, 0, 0, 0))
        row('aL', (0, 0, 0, 0), (h - 6, -70, 0, -20), (h, -100, 0, -10, S), (dur, 0, 0, 0)); row('aR', (0, 0, 0, 0), (h - 6, -70, 0, 20), (h, -100, 0, 10, S), (dur, 0, 0, 0))
    elif kind == 'spit':
        row('head', (0, 0, 0, 0), (h - 7, -34, 0, 0), (h, 18, 0, 0, S), (dur, 0, 0, 0)); row('jaw', (0, 0, 0, 0), (h - 7, 40, 0, 0), (h + 4, 40, 0, 0), (dur, 0, 0, 0)); row('torso', (0, 0, 0, 0), (h - 7, -20, 0, 0), (h, 16, 0, 0, S), (dur, 0, 0, 0))
        row('aL', (0, 0, 0, 0), (h - 7, -30, 0, -20), (dur, 0, 0, 0)); row('aR', (0, 0, 0, 0), (h - 7, -30, 0, 20), (dur, 0, 0, 0))
    elif kind == 'grab':
        ts = [(0, 0, 0, 0)]
        for t in hits: ts += [(t - 4, 6, 0, 0), (t, 22, 0, 0, S)]
        ts.append((dur, 0, 0, 0)); put('torso', ts)
        row('aL', (0, 0, 0, 0), (hits[0] - 4, -90, 0, -22), (hits[0], -92, 0, 26, S), (hits[-1], -92, 0, 30), (dur, 0, 0, 0)); row('aR', (0, 0, 0, 0), (hits[0] - 4, -90, 0, 22), (hits[0], -92, 0, -26, S), (hits[-1], -92, 0, -30), (dur, 0, 0, 0))
        row('head', (0, 0, 0, 0), (hits[0], 20, 0, 0), (hits[-1], 24, 0, 0), (dur, 0, 0, 0)); row('jaw', (0, 0, 0, 0), (hits[0] - 4, 30, 0, 0), (hits[-1], 6, 0, 0), (dur, 0, 0, 0))
    elif kind == 'kick':
        row('tR', (0, 0, 0, 0), (h - 6, -100, 0, 0), (h, -92, 0, 0, S), (h + 8, -30, 0, 0), (dur, 0, 0, 0)); row('tL', (0, 0, 0, 0), (h, 12, 0, 0), (dur, 0, 0, 0))
        row('torso', (0, 0, 0, 0), (h - 6, 4, 20, 0), (h, 18, -26, 0, S), (dur, 0, 0, 0)); row('aL', (0, 0, 0, 0), (h - 6, -20, 0, -60), (h, -10, 0, -85), (dur, 0, 0, 0)); row('aR', (0, 0, 0, 0), (h - 6, -10, 0, 70), (h, 0, 0, 85), (dur, 0, 0, 0))
    # ---- hand-made kinds (pass 6): one silhouette per kind of blow, so that a chop, a backhand and a haymaker no longer look alike
    elif kind == 'chop':     # one-handed overhead blow (axe, hammer, blade)
        row('aR', O, (h - 9, -172, 0, 18), (h - 3, -178, 0, 22), (h, -20, -8, 0, S), (h + 8, -8, 0, 0), E); row('aL', O, (h - 9, -46, 0, -34), (h, 22, 0, -14), E)
        row('torso', O, (h - 9, -16, 24, 4), (h, 36, -18, -4, S), (h + 8, 22, -8, 0), E); row('head', O, (h - 9, -8, -18, 0), (h, 8, 14, 0), E); row('tL', O, (h, -28, 0, 0), E); row('tR', O, (h, 18, 0, 0), E); pos((h - 9, 0, -1, 2), (h, 0, 4, -4, S))
    elif kind == 'backhand':
        row('aR', O, (h - 7, -72, 0, -78), (h, -80, 0, 84, S), (h + 9, -30, 0, 50), E); row('aL', O, (h - 7, -24, 0, 10), (h, 14, 0, -40), E)
        row('torso', O, (h - 7, 10, -54, 0), (h, 0, 50, 4, S), E); row('head', O, (h - 7, 0, 30, 0), (h, 0, -26, 0), E); row('base', O, (h - 7, 0, -22, 0), (h, 0, 28, 0, S), E)
    elif kind == 'uppercut':
        row('aR', O, (h - 7, 34, 0, 16), (h, -152, -12, 0, S), (h + 8, -128, 0, 4), E); row('aL', O, (h - 7, -52, 0, -12), (h, 18, 0, -26), E)
        row('torso', O, (h - 7, 30, 30, 8), (h, -20, -26, -4, S), E); row('head', O, (h - 7, -16, -18, 0), (h, -14, 16, 0), E); row('tL', O, (h - 7, -34, 0, 0), (h, 0, 0, 0), E); row('tR', O, (h - 7, 26, 0, 0), (h, 10, 0, 0), E); pos((h - 7, 0, 4, 1), (h, 0, -3, -2, S))
    elif kind == 'spin':     # whole-body turn, both arms out: hits everything around it
        t = min(h + 8, dur - 4)
        row('base', O, (h - 7, 0, 46, 0), (h, 0, -150, 0), (t, 0, -360, 0), (dur, 0, -360, 0)); row('torso', O, (h - 7, 10, 34, 0), (h, 12, -26, 0), E)
        row('aR', O, (h - 7, -40, 0, 60), (h, -62, 0, 86), (t, -50, 0, 70), E); row('aL', O, (h - 7, -40, 0, -60), (h, -62, 0, -86), (t, -50, 0, -70), E); row('tR', O, (h, -22, 0, 10), E); row('tL', O, (h, 20, 0, -8), E)
    elif kind == 'stomp':
        row('tR', O, (h - 9, -98, 0, 0), (h - 3, -104, 0, 0), (h, -10, 0, 0, S), E); row('tL', O, (h - 9, 6, 0, 0), (h, -16, 0, 0), E); pos((h - 9, 0, -2, 1), (h, 0, 3, -2, S))
        row('torso', O, (h - 9, -14, 10, 7), (h, 28, -6, 0, S), E); row('head', O, (h - 9, 18, 0, 0), (h, 12, 0, 0), E); row('aL', O, (h - 9, -26, 0, -74), (h, -6, 0, -40), E); row('aR', O, (h - 9, -26, 0, 74), (h, -6, 0, 40), E)
    elif kind == 'hug':      # arms thrown wide, then crushing shut and squeezing
        z = hits[-1]
        row('aL', O, (h - 6, -72, 0, -82), (h, -88, 0, 40, S), (z, -92, 0, 44), E); row('aR', O, (h - 6, -72, 0, 82), (h, -88, 0, -40, S), (z, -92, 0, -44), E)
        row('torso', O, (h - 6, -18, 0, 0), (h, 22, 0, 0, S), *[(q, 26, 9 * (-1) ** i, 0, S) for i, q in enumerate(hits[1:])], E); row('head', O, (h - 6, -20, 0, 0), (h, 22, 0, 0), E); row('jaw', O, (h - 4, 34, 0, 0), (z, 12, 0, 0), E)
    elif kind == 'impale':   # run through, hoisted, flung aside
        a, b = min(h + 9, dur - 9), min(h + 18, dur - 4)
        row('aR', O, (h - 8, 14, 36, 10), (h, -94, -4, 0, S), (a, -150, 0, 8), (b, -64, 0, 74, S), E); row('aL', O, (h - 8, -60, -20, 0), (h, 12, 0, -18), (a, -20, 0, -40), E)
        row('torso', O, (h - 8, 0, 42, 0), (h, 28, -32, 0, S), (a, -20, -8, 0), (b, 14, 36, 0, S), E); row('head', O, (h, 6, 26, 0), (a, -24, 0, 0), E); row('tR', O, (h - 8, 28, 0, 0), (h, -30, 0, 0), (a, 0, 0, 0), E); row('tL', O, (h - 8, -20, 0, 0), (h, 24, 0, 0), (a, 0, 0, 0), E)
    elif kind == 'roar':
        z = max(dur - 9, h + 8)
        row('aL', O, (h - 8, -34, 0, 14), (h, -28, 0, -98, S), (z, -34, 0, -88), E); row('aR', O, (h - 8, -34, 0, -14), (h, -28, 0, 98, S), (z, -34, 0, 88), E); row('torso', O, (h - 8, 34, 0, 0), (h, -24, 0, 0, S), (z, -20, 0, 0), E)
        row('head', O, (h - 8, 26, 0, 0), (h, -36, 0, 0, S), (h + 4, -30, 12, 0), (h + 8, -34, -12, 0), (z, -30, 0, 0), E); row('jaw', O, (h - 3, 0, 0, 0), (h, 46, 0, 0), (z, 40, 0, 0), E)
    elif kind == 'shoulder': # shoulder charge
        q = max(2, (h - 6) // 2)
        row('torso', O, (6, 24, -44, 0), (h, 32, -62, 0, S), (h + 8, 8, -20, 0), E); row('head', O, (6, -14, 38, 0), (h, -10, 48, 0), E); row('aL', O, (6, -54, 0, 24), (h, -66, 0, 38), E); row('aR', O, (6, 38, 0, 14), (h, 34, 0, 26), E)
        row('tL', O, (6, -36, 0, 0), (6 + q, 34, 0, 0), (h, -34, 0, 0), E); row('tR', O, (6, 34, 0, 0), (6 + q, -36, 0, 0), (h, 28, 0, 0), E); pos((6, 0, 2, 0), (h, 0, 3, -3))
    elif kind == 'headbutt':
        row('torso', O, (h - 6, -28, 0, 0), (h, 48, 0, 0, S), (h + 7, 30, 0, 0), E); row('head', O, (h - 6, -32, 0, 0), (h, 28, 0, 0, S), E); row('aL', O, (h - 6, -36, 0, -30), (h, 44, 0, -22), E); row('aR', O, (h - 6, -36, 0, 30), (h, 44, 0, 22), E); pos((h - 6, 0, 0, 3), (h, 0, 3, -5, S))
    elif kind == 'throw':    # one-handed pitch
        row('aR', O, (h - 10, -30, 40, 62), (h - 4, -176, 0, 28), (h, -62, -12, -8, S), (h + 8, -14, 0, 0), E); row('aL', O, (h - 10, -84, 10, 0), (h, 14, 0, -24), E)
        row('torso', O, (h - 10, -12, 48, 0), (h, 26, -36, 0, S), E); row('head', O, (h - 10, 4, -36, 0), (h, 0, 26, 0), E); row('tL', O, (h - 10, -42, 0, 0), (h, -24, 0, 0), E); row('tR', O, (h - 10, 14, 0, 0), (h, 26, 0, 0), E)
    elif kind == 'heave':    # stoops, tears something out of the ground, hurls it two-handed
        a = max(4, h - 17)
        row('torso', O, (a, 58, 0, 0), (a + 4, 60, 0, 0), (h - 5, -30, 0, 0), (h, 36, 0, 0, S), E); row('aL', O, (a, -56, 0, 16), (a + 4, -56, 0, 20), (h - 5, -178, 0, 10), (h, -66, 0, 8, S), E); row('aR', O, (a, -56, 0, -16), (a + 4, -56, 0, -20), (h - 5, -178, 0, -10), (h, -66, 0, -8, S), E)
        row('head', O, (a, 10, 0, 0), (h - 5, -10, 0, 0), (h, -12, 0, 0), E); row('tL', O, (a, -38, 0, 0), (h - 5, 0, 0, 0), (h, -26, 0, 0), E); row('tR', O, (a, -38, 0, 0), (h - 5, 0, 0, 0), (h, 14, 0, 0), E); pos((a, 0, 5, 0), (h - 5, 0, -2, 2), (h, 0, 3, -3, S))
    elif kind == 'reap':     # both blades cross like scissors
        row('aL', O, (h - 7, -62, 0, -98), (h, -80, 0, 58, S), (h + 8, -50, 0, 40), E); row('aR', O, (h - 7, -62, 0, 98), (h, -80, 0, -58, S), (h + 8, -50, 0, -40), E); row('torso', O, (h - 7, -20, 0, 0), (h, 26, 0, 0, S), E); row('head', O, (h - 7, -14, 0, 0), (h, 12, 0, 0), E); pos((h - 7, 0, -1, 2), (h, 0, 2, -4, S))
    elif kind == 'rake':     # feral diagonal claws, the whole body thrown into every swipe
        r1, r2, t1, hd = [O], [O], [O], [O]
        for i, t in enumerate(hits):
            k = 1 if i % 2 == 0 else -1; w = max(1, t - 5); (r1 if k > 0 else r2).extend([(w, -148, 0, 34 * k), (t, -34, 0, -34 * k, S)]); (r2 if k > 0 else r1).append((t, 16, 0, -22 * k)); t1 += [(w, -6, 24 * k, 8 * k), (t, 30, -30 * k, -12 * k, S)]; hd.append((t, -8, 20 * k, 0))
        put('aR', r1 + [E]); put('aL', r2 + [E]); put('torso', t1 + [E]); put('head', hd + [E]); row('jaw', O, (h - 3, 32, 0, 0), (hits[-1], 24, 0, 0), E)
    elif kind == 'leapslam': # knees up in the air, both fists down on landing
        row('aL', O, (6, 30, 0, -20), (h - 5, -174, 0, -10), (h, -30, 0, 0, S), E); row('aR', O, (6, 30, 0, 20), (h - 5, -174, 0, 10), (h, -30, 0, 0, S), E); row('torso', O, (6, 34, 0, 0), (h - 5, -28, 0, 0), (h, 46, 0, 0, S), (h + 7, 34, 0, 0), E)
        row('tL', O, (6, -30, 0, 0), (h - 5, -86, 0, 0), (h, -44, 0, 0, S), E); row('tR', O, (6, -30, 0, 0), (h - 5, -72, 0, 0), (h, -20, 0, 0, S), E); row('head', O, (h - 5, 10, 0, 0), (h, -16, 0, 0), E); pos((6, 0, 5, 0), (h - 5, 0, -3, 0), (h, 0, 6, -2, S))
    elif kind == 'lowsweep': # drops into a crouch and scythes a leg round
        row('tR', O, (h - 6, -24, 0, 46), (h, -76, 0, -40, S), (h + 6, -50, 0, -30), E); row('tL', O, (h - 6, -52, 0, 0), (h, -46, 0, 0), E); row('torso', O, (h - 6, 34, 34, 0), (h, 44, -42, 0, S), E); row('base', O, (h - 6, 0, 40, 0), (h, 0, -52, 0, S), E)
        row('aL', O, (h - 6, -40, 0, -40), (h, -20, 0, -70), E); row('aR', O, (h - 6, 10, 0, 50), (h, 30, 0, 40), E); pos((h - 6, 0, 6, 0), (h, 0, 7, 0))
    elif kind == 'wring':    # one-handed lift by the throat
        z = hits[-1]
        row('aR', O, (h - 6, -40, 10, 24), (h, -92, -8, 0, S), (h + 8, -128, -6, 0), (z, -132, -6, 0), E); row('aL', O, (h - 6, -14, 0, -20), (h, 18, 0, -26), (z, 24, 0, -30), E); row('torso', O, (h - 6, 8, 26, 0), (h, 12, -18, 0, S), (h + 8, -14, -10, 0), *[(q, -18, -10 + 10 * (-1) ** i, 0, S) for i, q in enumerate(hits[1:])], E); row('head', O, (h, 6, 10, 0), (h + 8, -22, 6, 0), (z, -24, 6, 0), E)
    elif kind == 'dive':     # throws itself flat at the legs
        row('torso', O, (h - 8, -10, 0, 0), (h, 62, 0, 0, S), (h + 8, 56, 0, 0), E); row('head', O, (h - 8, -20, 0, 0), (h, -44, 0, 0), E); row('aL', O, (h - 8, -40, 0, -20), (h, -150, 0, -8, S), E); row('aR', O, (h - 8, -40, 0, 20), (h, -150, 0, 8, S), E); row('jaw', O, (h - 4, 34, 0, 0), (h, 8, 0, 0), E)
        row('tL', O, (h - 8, -36, 0, 0), (h, 34, 0, 0), E); row('tR', O, (h - 8, 14, 0, 0), (h, 40, 0, 0), E); pos((h - 8, 0, 2, 0), (h, 0, 8, -3), (h + 8, 0, 8, -3))
    elif kind == 'hipfire':  # weapon braced at the hip, the body jolting with the recoil
        ts = [O, (6, 8, -22, 0)]
        for t in hits: ts += [(t, 2, -27, 0, S), (t + 1, 8, -21, 0)]
        put('torso', ts + [E]); row('aR', O, (6, -58, -4, 0), (dur - 6, -58, -4, 0), E); row('aL', O, (6, -66, 30, 0), (dur - 6, -66, 30, 0), E); row('head', O, (6, 2, 22, 0), (dur - 6, 2, 22, 0), E); row('tL', O, (6, -18, 0, 0), (dur - 6, -18, 0, 0), E); row('tR', O, (6, 18, 0, 0), (dur - 6, 18, 0, 0), E)
    elif kind == 'thrash':   # limbless bodies (sharks, worms): the whole trunk whips from side to side
        ts, hd = [O], [O]
        for i, t in enumerate(hits): k = 1 if i % 2 == 0 else -1; ts += [(max(1, t - 5), 4, 26 * k, 6 * k), (t, -4, -40 * k, -12 * k, S)]; hd.append((t, 0, -30 * k, 0))
        put('torso', ts + [E]); put('head', hd + [E]); row('jaw', O, (h - 4, 30, 0, 0), (h, 6, 0, 0, S), E); row('tail', O, (h - 5, 0, -38, 0), (h, 0, 50, 0, S), E)
    else: raise ValueError(kind)
    for n in 'LR':   # knees: a raised thigh folds the shin, a kick snaps it straight on the hit
        if g.get('t' + n) in c: row('s' + n, *[(r[0], 6 if kind in ('kick', 'lowsweep') and r[0] in hits else max(0, min(100, round(-0.95 * r[1] if r[1] < 0 else 0.35 * r[1]))), 0, 0) + tuple(r[4:]) for r in c[g['t' + n]]])
    return c

MIRROR = {'aL': 'aR', 'fL': 'fR', 'tL': 'tR', 'sL': 'sR'}
def manner(c, rig, h, dur, mir=0, wind=1.0, amp=1.0, hunch=0):
    """the creature's own way of moving: handedness, how long it winds up, how far it throws its body, how bent it fights"""
    g = RIGS[rig]; swap = {g[a]: g[b] for a, b in list(MIRROR.items()) + [(b, a) for a, b in MIRROR.items()] if g.get(a) and g.get(b)}
    def rr(bone, rows, ps):
        out = []; arm = bone in (g.get('aL'), g.get('aR'), g.get('tL'), g.get('tR'))
        for r in rows:
            t, x, y, z = r[:4]
            if 0 < t < h: t = max(1, min(h - 1, round(h - (h - t) * wind)))
            if mir: x, y, z = (-x, y, z) if ps else (x, -y, -z)
            if not ps and abs(y) < 200: k = 1 if arm else amp; x, y, z = round(x * k, 1), round(y * k, 1), round(z * (amp if arm else k), 1)
            if hunch and bone == g['torso'] and not ps and 0 < r[0] < dur: x = round(x + hunch, 1)
            out.append((t, x, y, z) + tuple(r[4:]))
        return out
    pos = {b: rr(b, r, True) for b, r in c.pop('@pos', {}).items()}
    d = {swap.get(b, b) if mir else b: rr(b, r, False) for b, r in c.items()}
    if pos: d['@pos'] = pos
    return d

CHAIN = set('sweep slam thrust kick chop reap backhand uppercut bite spit headbutt throw stomp spin dash shoulder'.split())   # kinds that animate one blow: repeated for every hit of a combo
def build(m, mir, wind, amp, hunch):
    """clip rows of a move; 'a+b' = first hit a, second hit b. In a combo every hit gets its own wind-up and strike, from alternating sides (armed hands answer with a backhand)."""
    ks, H = m.a.split('+'), m.hits or [m.dur // 2]
    if len(ks) == 1 and (len(H) == 1 or m.a not in CHAIN): return manner(arche(m.a, m.rig, m.dur, H), m.rig, H[0], m.dur, mir, wind, amp, hunch)
    out, b = {}, 0
    for i, h in enumerate(H):
        e = m.dur if i == len(H) - 1 else round(h + (H[i + 1] - h) * 0.45); k = ks[min(i, len(ks) - 1)]; flip = mir
        if len(ks) == 1 and i % 2:
            if k in ('kick', 'stomp', 'headbutt') or m.ent not in ARMED: flip = 1 - mir
            elif k == 'sweep': k = 'backhand'
        lh = h - b; hv = max(lh, 12); T = lambda t: t * lh / hv if t < hv else t - hv + lh   # a hurried follow-up keeps its whole wind-up, only faster
        c = manner(arche(k, m.rig, hv + e - h, [hv]), m.rig, hv, hv + e - h, flip, wind, amp, hunch); parts = [((), n, r) for n, r in c.pop('@pos', {}).items()]; parts = [('@pos', n, r) for _, n, r in parts] + [('', n, r) for n, r in c.items()]
        for w, n, rr in parts:
            d = out.setdefault('@pos', {}) if w else out; old = d.setdefault(n, [] if i == 0 else [(b, 0, 0, 0)])
            for r in rr:
                t = round(T(r[0]), 1)
                if (t <= 0 and i) or (t >= e - b and i < len(H) - 1): continue
                old.append((b + t,) + tuple(r[1:]))
        b = e
    return out

class M:
    def __init__(s, ent, rig, id, name, dur, hits, mn, mx, cd, w, dmg, kb, a, tick=(), hit=None, nodef=False, can=None, move=False, start=None, end=None):
        s.__dict__.update(locals()); s.hit = hit or {}

DEFS = []
def mv(*a, **k): DEFS.append(M(*a, **k))
PO = lambda t=100, a=1: 'effect(net.minecraft.world.effect.MobEffects.POISON, %d, %d)' % (t, a)
SLOW = lambda t=60, a=2: 'effect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN, %d, %d)' % (t, a)
INV = 'selfEffect(net.minecraft.world.effect.MobEffects.INVISIBILITY, %d, 0)'
SPD = 'selfEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SPEED, %d, 1)'

# ---- RE4
mv('colmillos', 'cerb', 40, 'plaga_tentacle_whip', 36, [18], 0, 4, 70, 3, 7, 1.2, 'bite', hit={0: ['aoe(4, 7f, 1.2)']}, nodef=True)   # RE4: the Plaga on its back whips with its tentacles
mv('zealot', 'ganado', 40, 'sickle_rush', 34, [18], 2, 7, 50, 3, 7, 1.0, 'dash', can='s -> s instanceof com.reevil.entity.ganado.GanadoEntity g && g.getWeapon() == 3', tick=[(6, 18, 'lunge(0.5, 0)')])
mv('krauser', 'ganado', 40, 'arm_blade_cleave', 36, [18], 0, 4, 44, 4, 14, 1.4, 'sweep', can='mut(1)', tick=[(12, 17, 'lunge(0.25, 0)')])
mv('krauser', 'ganado', 41, 'stealth_cloak', 24, [], 0, 12, 150, 2, 0, 0, 'cast', can='mut(1)', end=[INV % 160, SPD % 160])
mv('salazar', 'plant', 40, 'spawn_larvae', 44, [22], 0, 10, 200, 2, 0, 0, 'cast', hit={0: ["summon(\"larva\", 3)"]}, nodef=True)
# ---- RE5
mv('wesker', 'mrx', 40, 'phantom_step_strike', 20, [11], 3, 9, 30, 3, 10, 1.3, 'thrust', tick=[(3, 3, 'blink()')])
mv('wesker', 'mrx', 41, 'lava_tentacle_lash', 27, [11, 18], 0, 7, 30, 4, 9, 1.2, 'sweep', can='mut(1)', hit={0: ['aoe(6, 8f, 1.4)', 'fire(4)'], 1: ['aoe(6, 8f, 1.4)']}, nodef=True)
mv('wesker', 'mrx', 42, 'charge_rush', 24, [13], 3, 10, 40, 3, 14, 2.4, 'dash', can='mut(1)', tick=[(4, 13, 'lunge(0.7, 0)')], hit={0: ['launch(0.45)']})
mv('jill', 'mrx', 40, 'flip_kick', 30, [14], 0, 3.4, 40, 3, 9, 1.6, 'kick', tick=[(8, 13, 'lunge(0.3, 0)')])
# ---- RE6
mv('ogroman', 'mrx', 40, 'charging_smash', 42, [24], 3, 9, 70, 3, 14, 2.4, 'dash', tick=[(8, 24, 'lunge(0.45, 0)')], hit={0: ['launch(0.5)']})
mv('ogroman', 'mrx', 41, 'overhead_pound', 44, [24], 0, 5.5, 60, 3, 12, 1.8, 'slam', hit={0: ['aoe(6, 11f, 1.8)']}, nodef=True)
mv('simmons', 'nemesis', 40, 'centaur_leap_slam', 40, [24], 3, 11, 70, 3, 13, 2.0, 'dash', can='form(1)', tick=[(8, 22, 'lunge(0.55, 0.3)')], hit={0: ['aoe(4, 9f, 1.6)']}, nodef=True)
mv('simmons', 'nemesis', 44, 'spine_spear_drag', 46, [16, 28, 34, 40], 0, 11, 90, 3, 5, 0, 'lean', can='form(1)', hit={0: ['pull(1.6)']})   # stabs with the spear and drags the victim into the small tentacles
mv('simmons', 'nemesis', 42, 'devour', 44, [22], 0, 5, 70, 4, 20, 0.6, 'bite', can='form(2)')
mv('simmons', 'nemesis', 43, 'giga_stomp', 40, [20], 0, 4, 50, 4, 12, 1.2, 'cast', can='form(2)', hit={0: ['aoe(6, 12f, 1.6)']}, nodef=True)
mv('simmons', 'nemesis', 45, 'giga_charge', 44, [24], 6, 18, 90, 3, 15, 2.6, 'dash', can='form(2)', tick=[(8, 26, 'lunge(0.7, 0)')])
mv('simmons', 'nemesis', 46, 'giga_roar', 50, [18], 0, 14, 160, 2, 0, 0, 'cast', can='form(2)', hit={0: ['aoe(10, 3f, 0.4)', SLOW(60, 3)]}, nodef=True)
mv('simmons', 'nemesis', 47, 'debris_spit', 40, [20], 8, 26, 90, 3, 12, 0, 'spit', can='form(2)', hit={0: ['shot("rock", 12f)']}, nodef=True)
mv('simmons', 'nemesis', 48, 'toxic_glob', 34, [12, 18, 24], 5, 28, 50, 5, 5, 0, 'spit', can='form(3)', hit={i: ['shot("poison", 6f)'] for i in range(3)}, nodef=True)
mv('simmons', 'nemesis', 49, 'fly_foreleg_strike', 32, [16], 0, 5, 30, 4, 13, 1.4, 'slam', can='form(3)')
mv('simmons', 'nemesis', 50, 'fly_body_press', 46, [26], 3, 14, 110, 3, 14, 2.0, 'dash', can='form(3)', tick=[(8, 24, 'lunge(0.6, 0.35)')], hit={0: ['aoe(5, 12f, 1.8)']}, nodef=True)
mv('ustanak', 'mrx', 40, 'chain_hook_pull', 40, [18], 4, 10, 70, 3, 6, 0, 'thrust', can='mutIn(0, 2)', hit={0: ['pull(1.8)', SLOW(40, 1)]})   # RE6 "Extending Claw"
# ---- RE7
mv('molded', 'ganado', 40, 'blade_arm_slash', 30, [14], 0, 3.2, 34, 3, 8, 1.0, 'thrust')
mv('molded', 'ganado', 41, 'crawl_lunge', 34, [18], 2, 7, 50, 3, 7, 1.0, 'dash', tick=[(6, 18, 'lunge(0.5, 0)')])
mv('jack_baker', 'mrx', 40, 'door_slam_rush', 40, [22], 3, 8, 60, 3, 12, 2.2, 'dash', tick=[(6, 22, 'lunge(0.5, 0)')], hit={0: ['launch(0.45)']})
mv('jack_baker', 'mrx', 41, 'headlock_grab', 56, [16, 30, 44], 0, 2, 60, 3, 4, 0, 'grab', hit={0: [SLOW(70, 3)]})
# ---- RE8
mv('dimitrescu', 'mrx', 40, 'blood_lunge', 36, [18], 3, 8, 50, 3, 11, 0.8, 'dash', tick=[(6, 18, 'lunge(0.6, 0)')], hit={0: ['heal(8f)']})
mv('dimitrescu', 'mrx', 41, 'vault_kick', 30, [14], 0, 3.6, 40, 3, 9, 1.8, 'kick', tick=[(8, 13, 'lunge(0.3, 0)')])
mv('heisenberg', 'mrx', 40, 'magnet_pull', 36, [16], 4, 12, 70, 3, 4, 0, 'cast', hit={0: ['pull(2.2)']})
mv('heisenberg', 'mrx', 41, 'hammer_toss', 40, [20], 4, 14, 70, 2, 13, 0.6, 'thrust', hit={0: ['shot("arrow", 13f)']}, nodef=True)
# ---- RE1-3 gaps

PASSIVES0 = {'javo': ['mutateAt(0.65f, 1, 2, 3, 4)'], 'krauser': ['mutateAt(0.5f, 1)'], 'wesker': ['mutateAt(0.3f, 1)'], 'mendez': ['mutateAt(0.5f, 1)'], 'regenerador': ['regen(0.01f)'], 're4r_regenerador': ['regen(0.01f)']}
# entity -> {mut stage: [part paths]} (parts exist in the model; shown only while getMut()==stage)
VIS = {'wesker': [('base/torso/uroT%d' % i, 'mut == 1') for i in (1, 2, 3, 4)]}
SPIN = {}; HOLD = {}
GAIT = {}    # ent -> [(path, axis, rest, idleAmp, idleRate, walkAmp, walkPhase, {moveId: amp})]: legs, wings and necks of transformed bodies (no clip knows them)
SWING = {}   # ent -> [(path, rest xRot, amplitude, {moveId: swings})]: unregistered parts (tails) whipped during those moves, gently swaying otherwise


# ===================================================== canon v2 (wiki-verified, see CANON_NOTES.md)
REPL = set(); DMGS = {}; HURTS = {}; DEATHS = {}
PASSIVES = dict(PASSIVES0); PASSIVES.pop('javo', None)
BLIND = 'effect(net.minecraft.world.effect.MobEffects.BLINDNESS, 40, 0)'
# ---- Gnezdo: swarm woman + hidden Queen
REPL.add('gnezdo')
mv('gnezdo', 'mrx', 40, 'swarm_slash', 30, [14], 0, 2.8, 30, 4, 5, 0.6, 'sweep', hit={0: [PO(60, 0)]})
mv('gnezdo', 'mrx', 41, 'insect_barrage', 40, [16], 0, 5, 60, 3, 3, 0, 'cast', hit={0: ['aoe(4, 4f, 0.8)', PO(80, 0)]}, nodef=True)
mv('gnezdo', 'mrx', 42, 'engulf_grab', 56, [16, 30, 44], 0, 2, 60, 3, 4, 0, 'grab', hit={0: [SLOW(60, 3)]})
mv('gnezdo', 'mrx', 43, 'swarm_lunge', 30, [16], 3, 9, 50, 3, 6, 0.8, 'dash', tick=[(6, 16, 'lunge(0.5, 0)')])
mv('gnezdo', 'mrx', 44, 'queen_bite', 24, [12], 0, 2.5, 24, 5, 9, 0.4, 'bite', can='mut(1)')
PASSIVES['gnezdo'] = ['mutateAt(0.35f, 1)']; DMGS['gnezdo'] = ['(s, src) -> s.getMut() == 0 ? 0.55f : 1f']
# ---- Daughters: swarm form (hard to hurt, DoT, lunge-bite) / cold -> sickle frenzy
REPL.add('daughter')
mv('daughter', 'mrx', 40, 'swarm_lunge_bite', 34, [18], 3, 10, 50, 4, 8, 0.8, 'dash', can='notCold()', tick=[(6, 18, 'lunge(0.6, 0)')], hit={0: ['heal(6f)']})
mv('daughter', 'mrx', 41, 'swarm_cloud', 40, [14, 26], 0, 4, 70, 3, 3, 0, 'cast', can='notCold()', hit={0: ['aoe(4, 3f, 0)'], 1: ['aoe(4, 3f, 0)']}, nodef=True)
mv('daughter', 'mrx', 42, 'sickle_frenzy', 44, [8, 14, 20, 26, 32], 0, 3, 36, 6, 6, 0.5, 'flurry', can='isCold()')
DMGS['daughter'] = ['(s, src) -> CanonMoves.cold(s) ? 1f : 0.15f']
# ---- Marguerite: woman controlling insects, mutated hive form
REPL.add('marguerite')
mv('marguerite', 'mrx', 40, 'neck_lift_choke', 48, [14, 26, 38], 0, 2.2, 50, 3, 5, 0, 'grab', hit={0: [SLOW(40, 3)]})
mv('marguerite', 'mrx', 41, 'leg_drag', 44, [16, 30], 0, 2.4, 50, 3, 4, 0, 'grab', hit={0: ['pull(1.2)']})
mv('marguerite', 'mrx', 42, 'swift_dash', 30, [16], 3, 10, 40, 3, 8, 1.0, 'dash', tick=[(6, 16, 'lunge(0.55, 0)')])
mv('marguerite', 'mrx', 43, 'swarm_discharge', 46, [22], 0, 8, 70, 4, 3, 0, 'cast', can='mut(1)', hit={0: ['aoe(8, 4f, 0.8)', PO(100, 1)]}, nodef=True)
mv('marguerite', 'mrx', 44, 'elongated_arm_snatch', 36, [16], 3, 10, 50, 3, 6, 0, 'thrust', can='mut(1)', hit={0: ['pull(2.2)']})
mv('marguerite', 'mrx', 45, 'wall_ambush_leap', 38, [22], 4, 10, 60, 3, 11, 1.2, 'dash', can='mut(1)', tick=[(8, 22, 'lunge(0.6, 0.35)')])
PASSIVES['marguerite'] = ['mutateAt(0.5f, 1)']
# ---- Soldat variants by form: 0 Eins, 1 Zwei, 2 Jet, 3 Panzer
REPL.add('soldat')
mv('soldat', 'mrx', 40, 'drill_impale', 30, [14], 0, 3, 32, 4, 9, 0.8, 'thrust')
mv('soldat', 'mrx', 41, 'drill_bludgeon', 34, [18], 0, 3, 32, 3, 8, 1.6, 'slam')
mv('soldat', 'mrx', 42, 'double_drill', 36, [14, 22], 0, 3, 36, 4, 8, 0.8, 'flurry', can='mutIn(1, 3)')
mv('soldat', 'mrx', 43, 'jet_dash', 36, [22], 4, 12, 60, 4, 14, 2.2, 'dash', can='mutIn(2)', tick=[(6, 22, 'lunge(0.8, 0.1)')])
mv('soldat', 'mrx', 44, 'drill_barrage', 50, [12, 18, 24, 30, 36, 42], 0, 3.4, 50, 3, 6, 0.6, 'flurry', can='mutIn(3)')
DMGS['soldat'] = ['rearWeak(1.5f)']
# ---- Sturm: armless engine torso with propeller
REPL.add('sturm')
mv('sturm', 'mrx', 40, 'propeller_charge', 56, [40], 4, 14, 90, 4, 18, 3.0, 'dash', tick=[(20, 40, 'lunge(0.85, 0)')], hit={0: ['launch(0.6)']})
mv('sturm', 'mrx', 41, 'body_ram', 30, [14], 0, 3, 30, 3, 10, 2.0, 'bite')
mv('sturm', 'mrx', 42, 'overheat_flame', 60, [10, 16, 22, 28, 34, 40, 46, 52], 0, 6, 80, 4, 4, 0.1, 'aimhold', can='mut(1)', hit={i: ['cone(6, 4f, 6)'] for i in range(8)}, nodef=True)
mv('sturm', 'mrx', 43, 'chain_charge', 70, [30, 56], 4, 12, 90, 3, 16, 2.4, 'dash', can='mut(1)', tick=[(14, 30, 'lunge(0.8, 0)'), (40, 56, 'lunge(0.8, 0)')], hit={0: ['launch(0.5)'], 1: ['launch(0.5)']})
PASSIVES['sturm'] = ['mutateAt(0.5f, 1)']; DMGS['sturm'] = ['rearWeak(1.6f)']
# ---- Urias: troll-like Lycan with war-hammer, huge jumps, column throwing (El Gigante base moves)
mv('urias', 'mrx', 40, 'giant_leap', 44, [28], 5, 14, 80, 3, 12, 2.0, 'dash', tick=[(8, 26, 'lunge(0.55, 0.45)')], hit={0: ['aoe(4, 8f, 1.8)']}, nodef=True)
# ---- Reaper: cockroach - stinging, grabbing, claws
# ---- Ndesu: giant human; punches, slams, throws objects
# ---- Adjule: Plaga dog, head splits open to devour
mv('adjule', 'cerb', 40, 'head_split_devour', 46, [20, 30, 40], 0, 2.4, 70, 3, 7, 0, 'bite', start=['mutate(1)'], end=['mutate(0)'], hit={0: [SLOW(50, 2), PO(60, 0)]})
# ---- Kipepeo: Plaga butterfly; grabs
REPL.add('kipepeo')
mv('kipepeo', 'moth', 40, 'plaga_grab', 40, [18], 0, 3, 40, 4, 4, 0, 'thrust', hit={0: [SLOW(50, 2)]})
mv('kipepeo', 'moth', 41, 'flutter_dive', 30, [16], 3, 9, 40, 3, 5, 0.5, 'dash', tick=[(6, 16, 'lunge(0.5, 0.2)')])
for m_ in ('majini', 'chainsaw_majini', 'gatling_majini', 'executioner_majini'): DEATHS.setdefault(m_, []).append('burstInto("kipepeo", 3, 0.12f)')
# ---- Executioner Majini: Slam, Double Swing, Berserk, Grab (+ leap)
REPL.add('executioner_majini')
mv('executioner_majini', 'mrx', 40, 'axe_slam', 44, [24], 0, 5.5, 40, 4, 18, 2.0, 'slam', hit={0: ['aoe(4, 12f, 1.5)']}, nodef=True)
mv('executioner_majini', 'mrx', 41, 'double_swing', 46, [14, 28], 0, 6, 40, 4, 14, 1.8, 'sweep', hit={0: ['aoe(5, 10f, 1.8)'], 1: ['aoe(5, 10f, 1.8)']}, nodef=True)
mv('executioner_majini', 'mrx', 42, 'berserk', 60, [10, 18, 26, 34, 42, 50], 0, 6, 60, 5, 9, 1.2, 'flurry', can='hpBelow(0.35f)', hit={i: ['aoe(5, 7f, 1.2)'] for i in range(6)}, nodef=True)
mv('executioner_majini', 'mrx', 43, 'grab_throw_slam', 64, [16, 40, 56], 0, 2.6, 70, 3, 8, 0, 'grab', hit={0: [SLOW(60, 3)], 1: ['launch(0.6)'], 2: ['strike(14f, 1.0, 3.5)']})
mv('executioner_majini', 'mrx', 44, 'leap', 40, [26], 5, 12, 90, 2, 12, 1.5, 'dash', tick=[(8, 24, 'lunge(0.55, 0.5)')], hit={0: ['aoe(3.5, 8f, 1.5)']}, nodef=True)
# ---- Fat Molded: projectile bile, charge, arm swing, grapple-vomit, headless exploding variant
REPL.add('fat_molded')
mv('fat_molded', 'zombie', 40, 'bile_vomit', 40, [20], 0, 7, 50, 4, 4, 0, 'spit', hit={0: ['cone(7, 4f, 0)', PO(80, 0), 'stunAoe(4, 60)']}, nodef=True)
mv('fat_molded', 'zombie', 41, 'acid_charge', 40, [24], 3, 9, 70, 3, 10, 2.0, 'dash', tick=[(8, 24, 'lunge(0.4, 0)')])
mv('fat_molded', 'zombie', 42, 'arm_swing', 30, [14], 0, 2.8, 30, 4, 8, 1.4, 'sweep')
mv('fat_molded', 'zombie', 43, 'grapple_vomit', 44, [16, 32], 0, 1.8, 60, 3, 5, 0, 'grab', hit={0: [SLOW(50, 3)], 1: ['cone(2, 6f, 0)', PO(80, 0)]})
mv('fat_molded', 'zombie', 44, 'headless_explosion', 34, [18], 0, 3, 10, 9, 14, 2.4, 'dash', can='mut(1)', tick=[(4, 17, 'lunge(0.45, 0)')], hit={0: ['aoe(4, 12f, 2.4)', 'suicide()']}, nodef=True)
HURTS['fat_molded'] = ['counter(40, 0.35f)']; DEATHS['fat_molded'] = ['explodeOnDeath(4, 5f)']
mv('jack_baker', 'mrx', 42, 'chainsaw_swing', 32, [14, 22], 0, 3.4, 30, 4, 11, 1.0, 'sweep', can='mutIn(1, 2)')
mv('jack_baker', 'mrx', 43, 'chainsaw_lunge', 30, [16], 2, 8, 50, 3, 14, 1.8, 'dash', can='mutIn(1, 2)', tick=[(5, 16, 'lunge(0.55, 0)')], hit={0: ['launch(0.35)']})
mv('jack_baker', 'mrx', 44, 'tendril_lash', 36, [18], 0, 6, 40, 4, 10, 1.4, 'sweep', can='mut(2)', hit={0: ['aoe(6, 8f, 1.4)']}, nodef=True)
mv('jack_baker', 'mrx', 45, 'maw_snatch', 40, [18], 3, 9, 60, 3, 8, 0, 'thrust', can='mut(2)', hit={0: ['pull(2.2)', PO(80, 1)]})
mv('jack_baker', 'mrx', 46, 'mutant_ground_slam', 44, [24], 0, 5.5, 70, 3, 14, 2.0, 'slam', can='mut(2)', hit={0: ['aoe(5.5, 11f, 1.8)']}, nodef=True)
PASSIVES['jack_baker'] = ['mutateAt(0.66f, 1)', 'mutStep(1, 2, 0.33f)']
VIS['jack_baker'] = [('base/torso/armR/foreR/handR/shovel', 'mut == 0'), ('base/torso/armR/foreR/handR/csaw', 'mut == 1'), ('base/torso/maw', 'mut == 2'), ('base/torso/tendL', 'mut == 2'), ('base/torso/tendR', 'mut == 2'), ('base/torso/lump', 'mut == 2')]
# ---- RE7 additions
DMGS['quick_molded'] = ['weakSpots(1.5f, 1.3f)']
mv('blade_molded', 'ganado', 40, 'double_blade_cross', 34, [14, 22], 0, 3.2, 36, 4, 8, 0.8, 'flurry')
DMGS['blade_molded'] = ['weakSpots(1.5f, 1.3f)']
mv('arm_molded', 'ganado', 40, 'giant_arm_smash', 44, [24], 0, 5.5, 60, 4, 11, 1.8, 'slam', hit={0: ['aoe(5, 9f, 1.6)']}, nodef=True)
mv('arm_molded', 'ganado', 41, 'giant_arm_sweep', 36, [18], 0, 4, 40, 3, 9, 1.6, 'sweep')
DMGS['arm_molded'] = ['weakSpots(1.5f, 1.3f)']
mv('molded_fang', 'ganado', 40, 'fang_lunge_bite', 30, [16], 2, 7, 50, 3, 8, 0.6, 'dash', tick=[(5, 16, 'lunge(0.5, 0)')])
DMGS['molded_fang'] = ['weakSpots(1.5f, 1.3f)']
mv('molded_eyeless', 'ganado', 40, 'blind_swing', 34, [16], 0, 3.2, 40, 3, 8, 1.0, 'sweep')
DMGS['molded_eyeless'] = ['weakSpots(1.5f, 1.3f)']; PASSIVES['molded_eyeless'] = ['senseSound(16)']
DMGS['molded'] = ['weakSpots(1.5f, 1.3f)']
for b_ in ('bug_larva', 'bug_adult', 'bug_large', 'bug_small', 'small_spider'): DMGS[b_] = ['bugWeak(2f, 2.5f)']
REPL.add('insect_nest')
mv('insect_nest', 'plant', 40, 'release_flyers', 40, [20], 0, 14, 120, 3, 0, 0, 'cast', hit={0: ['summon("bug_small", 3)']}, nodef=True)
mv('insect_nest', 'plant', 41, 'release_bugs', 40, [20], 0, 14, 160, 2, 0, 0, 'cast', hit={0: ['summon("bug_larva", 2)']}, nodef=True)
VIS['fat_molded'] = [('body/waist/chest/neck/head', 'mut != 1')]
# ---- Mendez: back limbs, talons (2nd form)
REPL.add('mendez') if False else None
mv('mendez', 'mrx', 40, 'back_limb_grab', 36, [16], 3, 9, 50, 3, 7, 0, 'thrust', can='mut(1)', hit={0: ['pull(1.5)', SLOW(40, 1)]})
mv('mendez', 'mrx', 41, 'talon_rake', 36, [10, 18, 26], 0, 3.4, 36, 4, 8, 1.0, 'flurry', can='mut(1)')
mv('mendez', 'mrx', 42, 'limb_fling_leap', 40, [24], 4, 11, 70, 3, 11, 1.6, 'dash', can='mut(1)', tick=[(8, 24, 'lunge(0.55, 0.5)')])
# ---- Dimitrescu dragon form
mv('dimitrescu', 'mrx', 42, 'dragon_wing_sweep', 40, [16], 0, 7, 60, 4, 10, 1.8, 'sweep', can='mut(1)', hit={0: ['aoe(7, 10f, 1.8)']}, nodef=True)
mv('dimitrescu', 'mrx', 43, 'dragon_dive', 44, [26], 4, 14, 80, 3, 15, 2.0, 'dash', can='mut(1)', tick=[(8, 26, 'lunge(0.7, 0.4)')], hit={0: ['aoe(4, 9f, 1.6)']}, nodef=True)
PASSIVES['dimitrescu'] = ['mutateAt(0.3f, 1)']
# ---- Heisenberg slug machine form
mv('heisenberg', 'mrx', 42, 'machine_gun_burst', 50, [10, 16, 22, 28, 34], 5, 16, 60, 4, 5, 0, 'aimhold', can='mut(1)', hit={i: ['shot("arrow", 5f)'] for i in range(5)}, nodef=True)
mv('heisenberg', 'mrx', 43, 'steel_slam', 44, [24], 0, 5, 60, 3, 13, 2.0, 'slam', can='mut(1)', hit={0: ['aoe(5, 11f, 1.8)']}, nodef=True)
PASSIVES['heisenberg'] = ['mutateAt(0.35f, 1)']
# ---- Moreau 2nd form
# ---- J'avo: every mutation of the wiki list (slots: arm bits0-3, leg 4-7, head 8-11, torso 12-15)
SL = lambda sh, v: 'slot(%d, %d)' % (sh, v)
mv('javo', 'mrx', 40, 'web_spit', 36, [16], 3, 10, 50, 3, 2, 0, 'spit', can=SL(8, 1), hit={0: ['shot("slow", 2f)', SLOW(80, 3)]}, nodef=True)
mv('javo', 'mrx', 41, 'mandible_lift', 52, [18, 34], 0, 2.6, 60, 3, 10, 0, 'grab', can=SL(8, 2), hit={0: ['launch(0.4)', SLOW(40, 3)]})
mv('javo', 'mrx', 42, 'berserk_frenzy', 40, [8, 14, 20, 26, 32], 0, 3, 40, 4, 6, 0.6, 'flurry', can=SL(8, 3))
mv('javo', 'mrx', 43, 'poison_gas', 44, [20], 0, 6, 70, 3, 2, 0, 'cast', can=SL(8, 4), hit={0: ['aoe(6, 2f, 0)', PO(120, 1), BLIND]}, nodef=True)
mv('javo', 'mrx', 44, 'sickle_slash', 30, [14], 0, 4.2, 34, 4, 10, 1.0, 'sweep', can=SL(0, 1))
mv('javo', 'mrx', 45, 'stretch_grab', 36, [16], 3, 10, 50, 3, 5, 0, 'thrust', can=SL(0, 2), hit={0: ['pull(2.2)', SLOW(40, 2)]})
mv('javo', 'mrx', 46, 'shield_bash', 34, [14], 0, 2.6, 36, 3, 7, 1.8, 'slam', can=SL(0, 3))
mv('javo', 'mrx', 47, 'insect_pounce', 34, [18], 3, 9, 50, 4, 9, 1.0, 'dash', can=SL(4, 1), tick=[(6, 18, 'lunge(0.6, 0.35)')])
mv('javo', 'mrx', 48, 'wing_dive_sting', 38, [22], 3, 11, 60, 4, 10, 1.4, 'dash', can=SL(4, 2), tick=[(6, 22, 'lunge(0.6, 0.3)')], hit={0: [PO(100, 1)]})
mv('javo', 'mrx', 49, 'insect_leg_kick', 30, [14], 0, 3.6, 40, 4, 9, 2.0, 'kick', can=SL(4, 3))
mv('javo', 'mrx', 50, 'armored_jump_kick', 34, [16], 2, 8, 50, 4, 11, 2.2, 'kick', can=SL(4, 4), tick=[(6, 15, 'lunge(0.45, 0.5)')])
PASSIVES['javo'] = ['multiMutate(0.8f, 0.55f, 0.3f)', 'chrysalis()', 'gasEmitter()']
DMGS['javo'] = ['armorAndScales()']; DEATHS['javo'] = ['s -> { if (slotOf(s, 12) == 1) aoe(5, 10f, 2f).run(s, null); }']


# ---- Drain Deimos: mutated flea (claws, grabbing, egg implantation)
HUNGER = 'effect(net.minecraft.world.effect.MobEffects.HUNGER, 200, 1)'; WEAK = 'effect(net.minecraft.world.effect.MobEffects.WEAKNESS, 200, 1)'


# ---- Hunter gamma: the mutated 'Glimmers' vomit acid


PASSIVES['krauser'] = ['mutateAt(0.5f, 1)']


# ---- Wesker: Magnum in combat, bullet/blow dodging, faster everything
mv('wesker', 'mrx', 43, 'magnum_shot', 26, [10, 18], 5, 32, 24, 8, 13, 0, 'aimhold', hit={0: ['shot("magnum", 13f)'], 1: ['shot("magnum", 13f)']}, nodef=True)
DMGS['wesker'] = ['dodge(0.65f, 22)']
VIS['wesker'] = VIS.get('wesker', []) + [('base/torso/armR/foreR/handR/magnum', 'move == 43')]
# ---- Krauser: explosive-arrow bow (entity), knife parry, TMP and flash grenades
DMGS['krauser'] = ['parry(0.5f, 30, "knife_slash")']
mv('krauser', 'ganado', 42, 'tmp_burst', 34, [10, 13, 16, 19, 22, 25], 5, 18, 50, 3, 3, 0, 'aimhold', hit={i: ['shot("arrow", 3f)'] for i in range(6)}, nodef=True)
mv('krauser', 'ganado', 43, 'flash_grenade', 26, [14], 4, 14, 140, 2, 2, 0, 'cast', hit={0: ['aoe(5, 2f, 0)', BLIND, SLOW(60, 2)]}, nodef=True)
# ---- sound hunters: a sneaking player is not noticed beyond a few blocks
for e_ in ('licker', 're2r_licker', 'garrador'): PASSIVES.setdefault(e_, []).append('senseSound(3.5)')


# ---- Nemesis in the remakes: RE3R flamethrower, RE2R machine gun
mv('re3r_nemesis', 'nemesis', 40, 'flamethrower', 60, [10, 16, 22, 28, 34, 40, 46, 52], 0, 7, 70, 5, 4, 0.1, 'aimhold', hit={i: ['cone(7, 4f, 6)'] for i in range(8)}, nodef=True, can='form(0)')
mv('re3r_nemesis', 'nemesis', 41, 'maul_bite', 36, [18], 0, 4, 50, 4, 16, 0.8, 'bite', can='form(1, 2)')
mv('re3r_nemesis', 'nemesis', 42, 'hound_pounce', 38, [22], 4, 13, 70, 4, 14, 1.8, 'dash', can='form(1)', tick=[(8, 22, 'lunge(0.75, 0.3)')])
mv('re3r_nemesis', 'nemesis', 43, 'double_slam', 48, [22, 34], 0, 6, 60, 4, 12, 1.4, 'slam', can='form(2)', hit={0: ['aoe(6, 12f, 1.6)'], 1: ['aoe(6, 12f, 1.6)']}, nodef=True)
mv('re3r_nemesis', 'nemesis', 44, 'pustule_acid', 40, [18], 0, 12, 110, 3, 6, 0, 'cast', can='form(2)', hit={0: ['aoe(6, 5f, 0.2)', PO(80, 1)]}, nodef=True)
mv('nemesis', 'nemesis', 40, 'acid_vomit', 38, [18], 0, 9, 80, 4, 6, 0, 'spit', can='form(2)', hit={0: ['cone(7, 6f, 0)', PO(80, 1)]}, nodef=True)   # RE3: the last form sprays acid
mv('re2r_nemesis', 'nemesis', 40, 'machine_gun_burst', 50, [10, 14, 18, 22, 26, 30, 34, 38, 42, 46], 5, 28, 50, 6, 3, 0, 'aimhold', hit={i: ['shot("arrow", 3.5f)'] for i in range(10)}, nodef=True)
VIS['re3r_nemesis'] = [('base/torso/armR/foreR/handR/flamer', 'move == 40'), ('base/torso/tank', 'true')]
VIS['re2r_nemesis'] = [('base/torso/armR/foreR/handR/mgun', 'move == 40')]
VIS['insect_nest'] = [('base/stem1', 'false')] + [('base/root%d' % k, 'false') for k in range(4)]   # Plant 42 rig: only the hive is the nest
SWING['verdugo'] = [('base/tail1', 0.3, 1.0, {41: 1, 42: 4}), ('base/tail1/tail2', 0.25, 0.8, {41: 1, 42: 4}), ('base/tail1/tail2/tail3', 0.25, 0.7, {41: 1, 42: 4})]   # trails behind, whips over the head on a strike
VIS['lycan'] = [('base/hips/chest/armR/foreR/handR/axe', 'e.getId() % 4 != 0'), ('base/hips/chest/armL/foreL/handL/bow', 'e.getId() % 4 == 0')]   # RE8: a few Lycans are archers
DMGS['ogroman'] = DMGS.get('ogroman', []) + ['rearWeak(1.6f)']                                                                                    # RE6: exposed organs on its back
DMGS['uroboros'] = DMGS.get('uroboros', []) + ['(s, src) -> src.is(net.minecraft.tags.DamageTypeTags.IS_FIRE) ? 2.5f : 1f']                      # RE5: sensitive to extreme heat (flamethrower)
SWING['re4r_verdugo'] = [(p_, r_, a_, {40: 1, 41: 4}) for p_, r_, a_, _ in SWING['verdugo']]
mv('re4r_verdugo', 'mrx', 40, 'tail_impale', 34, [16], 2, 6, 50, 4, 13, 0.6, 'lean', hit={0: ['strike(13f, 0.6, 6.5)', 'launch(0.4)']}, nodef=True)
mv('re4r_verdugo', 'mrx', 41, 'tail_flurry', 44, [12, 20, 28, 36], 1, 5, 60, 3, 7, 0.4, 'lean', hit={i: ['strike(7f, 0.4, 5.5)'] for i in range(4)}, nodef=True)
# Mia (RE7): comes back with a chainsaw once wounded
VIS['mia'] = [('base/torso/armR/foreR/handR/csaw', 'mut == 1')]; PASSIVES['mia'] = PASSIVES.get('mia', []) + ['mutateAt(0.6f, 1)']
# Ustanak (RE6, wiki attack table): swaps its arm attachment mid-battle - claw + back cage (mut 0), gun (1), needle claw (2)
PASSIVES['ustanak'] = ['mutateAt(0.66f, 1)', 'mutStep(1, 2, 0.33f)']
VIS['ustanak'] = [('base/torso/armR/foreR/handR/gun', 'mut == 1'), ('base/torso/armR/foreR/handR/needles', 'mut == 2')] + [('base/torso/armR/foreR/handR/claw' + c_, 'mut != 1') for c_ in 'ABCD']
mv('ustanak', 'mrx', 41, 'shot', 36, [20], 6, 22, 50, 5, 10, 0, 'aimhold', can='mut(1)', hit={0: ['shot("magnum", 10f)']}, nodef=True)                # takes a stance and fires the gun attachment
mv('ustanak', 'mrx', 42, 'battering_ram', 44, [26], 4, 12, 80, 3, 14, 2.4, 'dash', tick=[(10, 26, 'lunge(0.6, 0)')], hit={0: ['launch(0.45)']})     # crouches, then a shoulder charge that tramples
mv('ustanak', 'mrx', 43, 'grenade', 40, [20], 6, 16, 160, 2, 6, 0, 'cast', hit={0: ['shot("bomb", 6f)']}, nodef=True)                                # three-grenade cluster from its pouch
mv('ustanak', 'mrx', 44, 'kick', 30, [14], 0, 3.2, 40, 3, 10, 1.6, 'kick', hit={0: [SLOW(100, 4)]})                                                  # powerful kick, 5 s stun
mv('ustanak', 'mrx', 45, 'overhead_smash', 44, [24], 0, 4, 50, 3, 16, 1.2, 'slam')                                                                  # heavily telegraphed overhead swing of the attachment
mv('ustanak', 'mrx', 46, 'cage_deposit', 64, [16, 34, 52], 0, 2.6, 160, 2, 4, 0, 'grab', can='mut(0)', hit={0: [SLOW(120, 6)]})                      # claw grab, victim dropped into the back cage (held, drained)
mv('ustanak', 'mrx', 47, 'blood_drain', 64, [14, 26, 38, 50], 0, 2.6, 120, 4, 5, 0, 'grab', can='mut(2)', hit={0: [SLOW(80, 5)], 1: ['heal(6f)'], 2: ['heal(6f)'], 3: ['heal(6f)']})   # four hydraulic needles drain the victim
mv('ivy', 'plant', 40, 'acid_glob', 34, [16], 5, 14, 50, 4, 5, 0, 'spit', hit={0: ['shot("poison", 5f)']}, nodef=True)                              # RE2: launches a glob of acid from afar (no real wind-up)
# ---- gap audit: signature abilities the roster still lacked
BLIND = 'effect(net.minecraft.world.effect.MobEffects.BLINDNESS, 80, 0)'
mv('jill', 'mrx', 41, 'machine_pistol_burst', 34, [10, 14, 18, 22, 26], 5, 16, 60, 3, 3, 0, 'aimhold', hit={i: ['shot("arrow", 3f)'] for i in range(5)}, nodef=True)   # RE5: twin machine pistols
mv('simmons', 'nemesis', 41, 'bone_quill_volley', 40, [12, 16, 20, 24, 28], 5, 18, 70, 3, 4, 0, 'aimhold', can='form(1)', hit={i: ['shot("arrow", 4f)'] for i in range(5)}, nodef=True)   # RE6: the Centaur fires shards of its spine
DMGS['napad'] = ['rearWeak(1.6f)']                                                                                                               # RE6: shell protects the front, weak spot on the back
DMGS['reaper'] = ['rearWeak(1.8f)']                                                                                                              # RE5: weak point on its back
PASSIVES['pale_head'] = ['regen(0.02f)']; PASSIVES['re3r_pale_head'] = ['regen(0.02f)']                                                          # RE3R: regenerates rapidly
VIS['re4r_krauser'] = [('base/torso/armR/foreR/mutBlade', 'mut == 1'), ('base/torso/armR/mutLump', 'mut == 1')]   # built on Krauser's own mesh (truepar): same mutation parts

# ================================================================== audit against the originals: creatures that inherited moves of the rig they were built on.
# REPL = only these moves (plus the remake ones) remain. Names follow the wiki attack tables.
FROZEN = '(s, src) -> s.getTicksFrozen() > 0 || src.is(net.minecraft.tags.DamageTypeTags.IS_FREEZING) ? 2.5f : 0.8f'
BURN = lambda k: '(s, src) -> src.is(net.minecraft.tags.DamageTypeTags.IS_FIRE) ? %sf : 1f' % k
def only(ent, rig, *moves):
    REPL.add(ent)
    for m in moves: mv(ent, rig, *m[:-1], **m[-1])
K = dict
CLAW3 = lambda i, n, d, r=3.0: (i, n, 34, [10, 17, 25], 0, r, 32, 6, d, 0.4, 'flurry', K())
def leap(i, n, d, w=4, mn=3, mx=9, v=0.4, **k): return (i, n, 36, [20], mn, mx, 50, w, d, 0.9, 'dash', K(tick=[(7, 19, 'lunge(0.55, %s)' % v)], **k))
def grabs(i, n, d, r=2.4, cd=90, w=3, **k): h = k.pop('hit', {}); return (i, n, 56, [16, 30, 44], 0, r, cd, w, d, 0, 'grab', K(hit={0: [SLOW(70, 4)] + h.pop(0, []), **h}, **k))
# RE3
only('drain_deimos', 'chimera', (40, 'claw_swipe', 26, [12], 0, 2.8, 26, 6, 6, 0.5, 'thrust', K()), CLAW3(41, 'double_claw', 5), grabs(42, 'grab_drain', 4, hit={1: ['heal(3f)'], 2: ['heal(3f)']}),
     (43, 'egg_implant', 40, [20], 0, 2.4, 140, 2, 4, 0, 'thrust', K(hit={0: [HUNGER, WEAK, 'effect(net.minecraft.world.effect.MobEffects.CONFUSION, 160, 0)']})), leap(44, 'leaping_pounce', 7))
only('brain_sucker', 'chimera', (40, 'claw_left', 24, [11], 0, 2.8, 24, 5, 5, 0.4, 'thrust', K()), CLAW3(41, 'claw_right_left', 4), (42, 'double_claw', 36, [18], 0, 3, 44, 4, 8, 0.9, 'slam', K()), grabs(43, 'grapple_feed', 4, hit={0: ['effect(net.minecraft.world.effect.MobEffects.CONFUSION, 120, 0)'], 2: ['heal(4f)']}),
     (44, 'venom_spit', 34, [16], 4, 13, 60, 4, 4, 0, 'spit', K(hit={0: ['shot("poison", 4f)']}, nodef=True)))
only('hunter_gamma', 'hunter', (40, 'claw_strike', 28, [13], 0, 2.8, 26, 6, 6, 0.7, 'sweep', K()), leap(41, 'claw_jump', 7), (42, 'claw_thrust', 28, [14], 0, 3.2, 34, 5, 7, 0.9, 'thrust', K()),
     (43, 'mandible_charge', 42, [24], 4, 11, 70, 3, 9, 1.4, 'dash', K(tick=[(9, 23, 'lunge(0.5, 0)')])), grabs(44, 'swallow_whole', 6, cd=120, w=3, hit={2: ['execute(0.5f, 3.4)']}))
DMGS['hunter_gamma'] = [BURN(2.0), 'weakSpots(1.3f, 1.4f)']                                                                 # skin shrugs off bullets; mandibles, legs and fire hurt it
# RE4
only('novistador', 'chimera', (40, 'cloak_vanish', 24, [], 0, 30, 180, 2, 0, 0, 'cast', K(end=[INV % 200, SPD % 200])), CLAW3(41, 'claw_attack', 4), (42, 'acid_vomit', 34, [16], 0, 4, 50, 3, 5, 0, 'spit', K(hit={0: ['cone(5, 5f, 0)', PO(80, 0)]}, nodef=True)),
     leap(43, 'flying_kick', 6), grabs(44, 'acid_vomit_grab', 4, hit={1: [PO(100, 1)]}), (45, 'beheading', 38, [22], 0, 2.6, 120, 2, 8, 0.2, 'sweep', K(hit={0: ['execute(0.3f, 3.2)']})))
VERD = lambda i: [CLAW3(i, 'claw_combo', 7, 3.4), leap(i + 1, 'leap_slash', 11), grabs(i + 2, 'rend_grab', 5, cd=70)]
tail_ = lambda i, d: [(i, 'tail_impale', 34, [16], 2, 6, 50, 4, d, 0.6, 'lean', K(hit={0: ['strike(%sf, 0.6, 6.5)' % d, 'launch(0.4)']}, nodef=True)), (i + 1, 'tail_flurry', 44, [12, 20, 28, 36], 1, 5, 60, 3, 6, 0.4, 'lean', K(hit={j: ['strike(6f, 0.4, 5.5)'] for j in range(4)}, nodef=True))]
only('verdugo', 'mrx', *tail_(41, 12), *VERD(43)); DMGS['verdugo'] = [FROZEN]                                                # shell stops bullets until liquid nitrogen makes it brittle
only('re4r_verdugo', 'mrx', *VERD(43)); DMGS['re4r_verdugo'] = [FROZEN]
for ar_ in ('armadura', 're4r_armadura'):
    only(ar_, 'zombie', (40, 'vertical_cut', 38, [20], 0, 3.8, 40, 5, 12, 1.2, 'slam', K(tick=[(13, 19, 'lunge(0.2, 0)')])), (41, 'horizontal_cut', 36, [18], 0, 3.8, 40, 5, 10, 1.4, 'sweep', K()),
         (42, 'surprise_strike', 40, [22], 3, 8, 80, 3, 13, 1.4, 'dash', K(tick=[(9, 21, 'lunge(0.4, 0)')])), (43, 'plaga_lash', 34, [12, 20], 0, 5, 50, 5, 8, 0.7, 'lean', K(can='mut(1)')))
    PASSIVES[ar_] = ['mutateAt(0.45f, 1)']; VIS[ar_] = [('body/waist/chest/neck/plagaA', 'mut == 1'), ('body/waist/chest/neck/head', 'mut != 1')]   # helmet bursts, the Plaga inside lashes out
only('regenerador', 'zombie', (40, 'stretch_arm_bite', 52, [16, 30, 44], 2, 7, 70, 4, 6, 0, 'grab', K(hit={0: ['pull(2.0)', SLOW(60, 4)]})), (41, 'beat_down', 40, [12, 20, 28], 0, 2.8, 40, 5, 5, 0.4, 'flurry', K()), leap(42, 'leap_bite', 8, 3, 2, 6, 0.25), (43, 'neck_bite', 40, [20], 0, 2.2, 60, 4, 9, 0, 'bite', K(hit={0: [SLOW(50, 3)]})))
only('re4r_regenerador', 'zombie', (40, 'stretch_arm_bite', 52, [16, 30, 44], 2, 7, 70, 4, 6, 0, 'grab', K(hit={0: ['pull(2.0)', SLOW(60, 4)]})), (41, 'beat_down', 40, [12, 20, 28], 0, 2.8, 40, 5, 5, 0.4, 'flurry', K()), leap(42, 'leap_bite', 8, 3, 2, 6, 0.25))
for im_ in ('iron_maiden', 're4r_iron_maiden'):
    only(im_, 'zombie', (40, 'spike_impale', 52, [16, 30, 44], 0, 5, 70, 4, 7, 0, 'grab', K(hit={0: ['pull(1.8)', SLOW(60, 4)], 2: ['execute(0.25f, 3.0)']})),   # arms stretch out and pull the victim onto the spikes
         (41, 'spike_burst', 22, [8], 0, 3, 50, 3, 6, 0.8, 'slam', K(hit={0: ['aoe(3, 6f, 0.8)']}, nodef=True)), (42, 'beat_down', 40, [12, 20, 28], 0, 2.8, 40, 5, 6, 0.5, 'flurry', K()), leap(43, 'leap_bite', 9, 2, 2, 6, 0.25))
for g_ in ('ganado', 're4r_ganado', 'majini'):
    mv(g_, 'ganado', 40, 'hatchet_throw', 36, [18], 5, 13, 90, 2, 4, 0.3, 'thrust', can='s -> s.getId() % 3 == 0', hit={0: ['shot("arrow", 4f)']}, nodef=True)
    mv(g_, 'ganado', 41, 'dynamite_throw', 44, [24], 7, 15, 220, 1, 5, 0, 'thrust', can='s -> s.getId() % 7 == 1', hit={0: ['shot("bomb", 5f)']}, nodef=True)
mv('zealot', 'ganado', 41, 'crossbow_shot', 40, [22], 6, 18, 70, 3, 5, 0.2, 'aimhold', can='s -> s instanceof com.reevil.entity.ganado.GanadoEntity g && g.getWeapon() == 6', hit={0: ['shot("arrow", 5f)']}, nodef=True)
for eg_ in ('el_gigante', 're4r_el_gigante'):
    mv(eg_, 'mrx', 40, 'tackle', 48, [28], 7, 16, 120, 3, 14, 2.6, 'dash', tick=[(11, 27, 'lunge(0.6, 0)')], hit={0: ['launch(0.4)']}); mv(eg_, 'mrx', 41, 'rock_throw', 48, [28], 8, 22, 110, 3, 12, 1.5, 'slam', hit={0: ['shot("rock", 12f)']}, nodef=True)
    mv(eg_, 'mrx', 42, 'hammer_punch', 48, [28], 0, 6.5, 60, 4, 15, 2.0, 'slam', hit={0: ['aoe(5, 13f, 1.8)']}, nodef=True)
PASSIVES['saddler'] = ['mutateAt(0.6f, 1)']; DMGS['saddler'] = ['weakSpots(1.6f, 1.2f)']                                       # transformed: the eye on the stalk and the eyes on the leg joints
mv('saddler', 'nemesis', 41, 'tentacle_vertical', 42, [22], 0, 7.5, 40, 6, 13, 1.0, 'slam', can='mut(1)'); mv('saddler', 'nemesis', 42, 'tentacle_horizontal', 40, [20], 0, 7, 40, 6, 11, 1.8, 'sweep', can='mut(1)')
mv('saddler', 'nemesis', 43, 'double_tentacle', 48, [16, 28], 0, 7.5, 60, 4, 9, 1.0, 'flurry', can='mut(1)'); mv('saddler', 'nemesis', 44, 'leg_trample', 44, [16, 28], 0, 4.5, 60, 4, 10, 1.0, 'cast', can='mut(1)', hit={0: ['aoe(4.5, 9f, 1.2)'], 1: ['aoe(4.5, 9f, 1.2)']}, nodef=True)
mv('saddler', 'nemesis', 45, 'girder_throw', 48, [28], 7, 20, 120, 3, 12, 1.6, 'slam', can='mut(1)', hit={0: ['shot("rock", 12f)']}, nodef=True)
# RE5
only('reaper', 'mrx', CLAW3(40, 'claw_rake', 6, 3.4), (41, 'scythe_sweep', 36, [18], 0, 3.6, 40, 4, 9, 1.0, 'sweep', K()), grabs(42, 'puncture_embrace', 7, 2.6, 120, 3, hit={2: ['execute(0.6f, 3.4)']}), (43, 'vent_gas', 36, [16], 0, 8, 160, 2, 0, 0, 'cast', K(hit={0: [BLIND]}, end=[INV % 60], nodef=True)))
only('ndesu', 'mrx', (40, 'boulder_throw', 48, [28], 5, 18, 90, 4, 12, 1.4, 'slam', K(hit={0: ['shot("rock", 12f)']}, nodef=True)), (41, 'double_fist_pound', 48, [26], 0, 5, 60, 4, 13, 1.8, 'slam', K(hit={0: ['aoe(5, 11f, 1.8)']}, nodef=True)),
     (42, 'punch', 32, [15], 0, 4.2, 28, 6, 11, 1.6, 'thrust', K()), (43, 'stomp', 34, [18], 0, 3.6, 44, 4, 12, 1.2, 'kick', K()))
only('uroboros', 'mrx', (40, 'giant_arm_swing', 44, [22], 0, 5.8, 44, 6, 12, 2.0, 'sweep', K(hit={0: ['aoe(5, 8f, 1.8)']}, nodef=True)), (41, 'giant_arm_punch', 40, [20], 0, 6, 44, 5, 13, 1.8, 'thrust', K()), grabs(42, 'arm_grab_absorb', 6, 4.6, 110, 3, hit={0: ['pull(1.8)'], 2: ['heal(6f)']}),
     (43, 'missile_arm', 42, [20], 6, 16, 80, 4, 9, 1.2, 'thrust', K(hit={0: ['strike(9f, 1.2, 16.0)']}, nodef=True)), (44, 'tentacle_slam', 46, [26], 0, 7, 70, 4, 12, 1.6, 'slam', K(can='mut(1)', hit={0: ['aoe(6.5, 10f, 1.6)']}, nodef=True)))
PASSIVES['uroboros'] = ['mutateAt(0.5f, 1)']
mv('gatling_majini', 'ganado', 40, 'grenade_throw', 40, [20], 5, 16, 220, 1, 6, 0, 'cast', hit={0: ['shot("bomb", 6f)']}, nodef=True)
# RE6
only('napad', 'mrx', (40, 'smash', 44, [24], 0, 4, 40, 6, 11, 1.6, 'slam', K(hit={0: ['aoe(3.6, 9f, 1.4)']}, nodef=True)), (41, 'ram', 46, [28], 4, 13, 80, 4, 12, 2.2, 'dash', K(tick=[(12, 27, 'lunge(0.6, 0)')], hit={0: ['launch(0.4)']})),
     (42, 'grab_throw', 56, [14, 26, 42], 0, 3.4, 80, 3, 6, 0, 'grab', K(hit={0: [SLOW(50, 3)], 2: ['launch(0.8)']})), (43, 'arm_swing', 36, [18], 0, 3.8, 36, 5, 9, 1.4, 'sweep', K()))
only('haos', 'mrx', (40, 'hand_smash', 52, [30], 0, 8, 46, 6, 16, 2.0, 'slam', K(hit={0: ['aoe(6.5, 14f, 2.0)']}, nodef=True)), (41, 'arm_swipe', 46, [24], 0, 8, 50, 5, 12, 2.4, 'sweep', K(hit={0: ['aoe(7, 9f, 2.0)']}, nodef=True)), grabs(42, 'grab_crush', 8, 7.5, 140, 3, hit={0: ['pull(2.4)']}),
     (43, 'tentacle_spread', 48, [18, 26, 34], 5, 16, 90, 4, 6, 0.4, 'cast', K(hit={i: ['aoeAt(2.5, 6f)', SLOW(50, 2)] for i in range(3)}, nodef=True)), (44, 'tentacle_lunge', 48, [28], 6, 16, 80, 3, 12, 1.6, 'dash', K(tick=[(11, 27, 'lunge(0.55, 0)')])),
     (45, 'tentacle_lashes', 48, [12, 19, 26, 33, 40], 0, 8, 100, 3, 5, 0.3, 'flurry', K(can='hpBelow(0.5f)')))
# RE3 worm
only('grave_digger', 'yawn', (40, 'ground_burst', 44, [24], 0, 6, 80, 3, 10, 1.6, 'bite', K(hit={0: ['aoe(5, 9f, 1.6)']}, nodef=True)), (41, 'bite', 30, [14], 0, 4.5, 26, 6, 9, 0.8, 'bite', K()),
     (42, 'burrowing_lunge', 44, [24], 5, 14, 80, 4, 11, 1.4, 'dash', K(tick=[(9, 23, 'lunge(0.6, 0.1)')])), (43, 'swallow', 52, [18, 32, 44], 0, 3.6, 130, 2, 7, 0, 'bite', K(hit={0: [SLOW(60, 4)], 2: ['execute(0.4f, 4.6)']})))
# RE7
only('quick_molded', 'licker', (40, 'claw_flurry', 28, [8, 13, 18, 23], 0, 2.6, 24, 5, 4, 0.2, 'flurry', K()), leap(41, 'pounce', 6, 4, 2, 8, 0.15), (42, 'bite', 34, [16], 0, 2, 50, 3, 7, 0, 'bite', K(hit={0: [SLOW(40, 2)]})))
only('mia', 'mrx', (40, 'knife_slash', 28, [13], 0, 2.8, 24, 6, 5, 0.4, 'sweep', K(can='mut(0)')), (41, 'chainsaw_swing', 34, [16], 0, 3.6, 34, 5, 11, 1.2, 'sweep', K(can='mut(1)')), (42, 'chainsaw_lunge', 36, [18], 2, 7, 50, 4, 13, 1.0, 'dash', K(can='mut(1)', tick=[(6, 18, 'lunge(0.5, 0)')])),
     (43, 'throw', 48, [16, 34], 0, 2.6, 120, 3, 4, 0, 'grab', K(hit={0: [SLOW(40, 3)], 1: ['launch(0.6)', 'strike(4f, 2.0, 3.6)']})), (44, 'knife_stab', 30, [15], 0, 3, 40, 4, 8, 0.3, 'thrust', K(can='mut(0)')))
only('eveline', 'nemesis', (40, 'psychic_shove', 34, [16], 0, 9, 60, 3, 5, 0, 'cast', K(hit={0: ['aoe(8, 5f, 2.6)']}, nodef=True)), (41, 'summon_molded', 40, [20], 0, 20, 160, 2, 0, 0, 'cast', K(can='hpBelow(0.8f)', hit={0: ['summon("molded", 2)']}, nodef=True)),
     (42, 'mold_tendril', 38, [18], 3, 12, 50, 4, 6, 0.6, 'cast', K(hit={0: ['aoeAt(2, 6f)']}, nodef=True)), (43, 'hallucination', 36, [18], 0, 14, 200, 2, 0, 0, 'cast', K(hit={0: [BLIND, 'effect(net.minecraft.world.effect.MobEffects.CONFUSION, 160, 0)']}, nodef=True)))
for bg_ in ('bug_small', 'bug_large'): only(bg_, 'moth', (40, 'sting', 24, [11], 0, 2.6, 24, 6, 4, 0.2, 'thrust', K(hit={0: [PO(40, 0)]})), (41, 'swarm_dive', 30, [16], 3, 9, 40, 4, 5, 0.4, 'dash', K(tick=[(6, 16, 'lunge(0.5, 0.1)')])))
# RE8
only('lycan', 'hunter', (40, 'claw_frenzy', 36, [10, 16, 22, 28], 0, 3, 40, 5, 5, 0.5, 'flurry', K()), (41, 'howl_summon', 48, [24], 0, 30, 220, 1, 0, 0, 'cast', K(can='hpBelow(0.7f)', hit={0: ['summon("lycan", 1)']}, nodef=True)), (42, 'bow_shot', 36, [20], 7, 20, 60, 5, 5, 0, 'bow', K(can='s -> s.getId() % 4 == 0', hit={0: ['shot("arrow", 5f)']}, nodef=True)),
     (43, 'axe_chop', 38, [20], 0, 3.2, 36, 5, 9, 0.9, 'slam', K(can='s -> s.getId() % 4 != 0')), leap(44, 'leaping_claw', 7), (45, 'tackle_bite', 50, [18, 30, 42], 0, 4, 90, 3, 5, 0, 'bite', K(tick=[(10, 17, 'lunge(0.4, 0.1)')], hit={0: [SLOW(60, 4)]})))
only('miranda', 'nemesis', (40, 'wing_dive', 40, [22], 4, 12, 70, 3, 13, 2.0, 'dash', K(tick=[(6, 22, 'lunge(0.6, 0.3)')], hit={0: ['aoe(3, 6f, 1.4)']}, nodef=True)), (41, 'shard_volley', 42, [14, 20, 26], 5, 16, 60, 3, 6, 0, 'cast', K(hit={i: ['shot("slow", 6f)'] for i in range(3)}, nodef=True)),
     (42, 'mold_spike_eruption', 40, [22], 6, 18, 70, 3, 9, 0, 'cast', K(hit={0: ['aoeAt(2.5, 9f)']}, nodef=True)), (43, 'fireball_torrent', 50, [14, 20, 26, 32, 38], 5, 18, 110, 2, 5, 0, 'cast', K(hit={i: ['shot("fire", 5f)'] for i in range(5)}, nodef=True)), CLAW3(44, 'claw_combo', 7, 3.4), (45, 'wing_sweep', 38, [19], 0, 4.4, 46, 4, 10, 1.8, 'sweep', K()))
PASSIVES['miranda'] = ['mutateAt(0.6f, 1)', 'mutStep(1, 2, 0.25f)']
only('moreau', 'mrx', (40, 'toxic_spit', 36, [16], 4, 14, 60, 4, 4, 0, 'spit', K(hit={0: ['shot("poison", 4f)']}, nodef=True)), (41, 'acid_vomit', 44, [22], 0, 10, 60, 5, 6, 0, 'spit', K(can='mut(1)', hit={0: ['cone(10, 6f, 0)', PO(100, 1)]}, nodef=True)), (42, 'lunge_bite', 42, [22], 0, 9, 40, 6, 14, 1.8, 'dash', K(can='mut(1)', tick=[(10, 21, 'lunge(0.5, 0)')])),
     (43, 'slimy_swipe', 34, [17], 0, 2.6, 36, 5, 6, 0.8, 'sweep', K(can='mut(0)')), (44, 'acid_rain', 60, [20, 30, 40, 50], 0, 20, 200, 2, 5, 0, 'cast', K(can='mut(1)', hit={i: ['aoeAt(3, 5f)', PO(60, 1)] for i in range(4)}, nodef=True)), leap(45, 'crushing_leap', 14, 3, 5, 14, 0.6, can='mut(1)'))
PASSIVES['moreau'] = ['mutateAt(0.7f, 1)']
mv('heisenberg', 'mrx', 44, 'scrap_storm', 48, [18, 24, 30, 36], 5, 16, 90, 3, 5, 0.4, 'cast', hit={i: ['shot("arrow", 5f)'] for i in range(4)}, nodef=True)
mv('heisenberg', 'mrx', 45, 'sawblade_charge', 46, [26], 5, 15, 90, 4, 14, 2.0, 'dash', can='mut(1)', tick=[(11, 25, 'lunge(0.6, 0)')]); mv('heisenberg', 'mrx', 46, 'summon_soldat', 44, [22], 0, 30, 400, 1, 0, 0, 'cast', can='hpBelow(0.75f)', hit={0: ['summon("soldat", 1)']}, nodef=True)

def f(x): return ('%sf' % x)
# ================================================================== pass 6: every stage fights with its own body; attacks of the wiki tables that were still missing
# OWN = stage whose body has nothing in common with the parent rig: only the moves whose `can` names that stage remain there (all others stay with the human body)
OWN = {'dimitrescu': 'mut(1)', 'heisenberg': 'mut(1)', 'moreau': 'mut(1)', 'krauser': 'mut(1)', 're4r_krauser': 'mut(1)', 'mendez': 'mut(1)', 'jack_baker': 'mut(2)', 'saddler': 'mut(1)',
       'simmons': 'form(1, 2, 3)', 'nemesis': 'form(2, 3)', 're2r_nemesis': 'form(2, 3)', 're3r_nemesis': 'form(1, 2, 3)'}
def add(ent, rig, name, *a, **k): mv(ent, rig, max([39] + [m.id for m in DEFS if m.ent == ent]) + 1, name, *a, **k)
def kinds(d):   # name (or ent:name) -> better kind
    for m in DEFS: m.a = d.get(m.ent + ':' + m.name, d.get(m.name, m.a))
def move_(ent, name): return next(m for m in DEFS if m.ent == ent and m.name == name)
WEAPON = lambda n: 's -> s instanceof com.reevil.entity.ganado.GanadoEntity g && g.getWeapon() == %d' % n
NAUSEA = 'effect(net.minecraft.world.effect.MobEffects.CONFUSION, 160, 0)'
kinds({'ndesu:stomp': 'stomp', 'boulder_throw': 'heave', 'rock_throw': 'heave', 'hatchet_throw': 'throw', 'dynamite_throw': 'throw', 'grenade_throw': 'throw', 'grenade': 'throw', 'flash_grenade': 'throw', 'hammer_toss': 'throw',
       'howl_summon': 'roar', 'summon_soldat': 'roar', 'drill_impale': 'impale', 'tackle': 'shoulder', 'battering_ram': 'shoulder', 'ram': 'shoulder', 'charging_smash': 'shoulder', 'acid_charge': 'shoulder', 'door_slam_rush': 'shoulder',
       'propeller_charge': 'headbutt', 'chain_charge': 'headbutt', 'body_ram': 'headbutt', 'overheat_flame': 'roar', 'claw_frenzy': 'rake', 'claw_combo': 'rake', 'claw_rake': 'rake', 'claw_attack': 'rake', 'talon_rake': 'rake', 'quick_molded:claw_flurry': 'rake', 'drain_deimos:double_claw': 'rake',
       'scythe_sweep': 'reap', 'beheading': 'reap', 'double_blade_cross': 'reap', 'spike_impale': 'hug', 'engulf_grab': 'hug', 'puncture_embrace': 'hug', 'fat_molded:arm_swing': 'backhand', 'miranda:wing_sweep': 'spin', 'executioner_majini:double_swing': 'spin',
       'axe_slam': 'chop', 'axe_chop': 'chop', 'vertical_cut': 'chop', 'drill_bludgeon': 'chop', 'overhead_smash': 'chop', 'executioner_majini:leap': 'leapslam', 'giant_leap': 'leapslam', 'limb_fling_leap': 'leapslam', 'leap_slash': 'leapslam', 'claw_jump': 'leapslam',
       'neck_lift_choke': 'wring', 'cage_deposit': 'wring', 'leg_drag': 'dive', 'crawl_lunge': 'dive', 'tmp_burst': 'hipfire', 'machine_pistol_burst': 'hipfire', 'machine_gun_burst': 'hipfire', 'flamethrower': 'hipfire'})
# ---- RE1
add('zombie', 'zombie', 'dive_bite', 38, [16], 1.5, 4.5, 120, 2, 5, 0, 'dive', can='form(0)', tick=[(7, 15, 'lunge(0.42, 0.10)')], hit={0: [SLOW(40, 2)]})                       # RE2/CV: dives at the legs
add('web_spinner', 'zombie', 'venom_spit', 30, [15], 4, 12, 70, 4, 3, 0, 'spit', hit={0: ['shot("poison", 4f)']}, nodef=True)                                                       # RE1R "Spitting"
add('web_spinner', 'zombie', 'ramming', 32, [16], 2, 7, 60, 4, 6, 1.6, 'headbutt', tick=[(6, 16, 'lunge(0.5, 0.05)')])                                                                # RE1R "Ramming"
DEATHS['web_spinner'] = ['s -> { aoe(3, 2f, 0.2).run(s, null); for (net.minecraft.world.entity.player.Player q : s.level().getEntitiesOfClass(net.minecraft.world.entity.player.Player.class, s.getBoundingBox().inflate(3))) q.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.POISON, 100, 0)); }']   # RE1R "Abdominal venom rupture"
add('neptune', 'neptune', 'swallow', 48, [22, 38], 0, 3.2, 200, 2, 6, 0, 'bite', hit={0: [SLOW(60, 4)], 1: ['execute(0.35f, 3.6)']})                                                  # RE1 "Swallow from head"
only('del_lago', 'neptune', (40, 'gaping_charge', 50, [28], 5, 20, 80, 6, 14, 2.4, 'dash', K(tick=[(8, 28, 'lunge(0.7, 0)')], hit={0: ['launch(0.5)']})), (41, 'swallow', 54, [22, 42], 0, 5, 160, 3, 8, 0, 'bite', K(hit={0: ['pull(1.8)', SLOW(80, 4)], 1: ['execute(0.6f, 5.5)']})),
     (42, 'debris_thrash', 46, [16, 30], 0, 6.5, 70, 4, 10, 2.0, 'thrash', K(hit={0: ['aoe(6.5, 9f, 1.8)'], 1: ['aoe(6.5, 9f, 1.8)']}, nodef=True)))                                 # RE4: rams the boat through debris, swallows the swimmer
add('yawn', 'yawn', 'swallow_whole', 56, [20, 34, 48], 0, 3.8, 260, 2, 6, 0, 'bite', hit={0: [SLOW(80, 5)], 2: ['execute(0.35f, 4.5)']})
add('plant42', 'plant', 'pollen_cloud', 50, [22, 34], 0, 9, 160, 3, 3, 0, 'cast', hit={i: ['aoe(8, 3f, 0)', NAUSEA, PO(60, 0)] for i in (0, 1)}, nodef=True)                       # "Pollen bud"
add('plant42', 'plant', 'vine_throw', 52, [16, 36], 0, 7, 120, 3, 8, 1.8, 'sweep', hit={0: ['pull(1.6)', SLOW(40, 4)], 1: ['launch(0.9)']})                                          # lifts the victim and throws it back down
add('lisa_trevor', 'lisa', 'back_tentacles', 40, [16, 25], 1, 7, 90, 4, 9, 1.2, 'lean', can='form(1)', hit={0: ['strike(9f, 1.2, 7.5)'], 1: ['strike(9f, 1.2, 7.5)']}, nodef=True)                 # RE1R "Tentacle"
add('lisa_trevor', 'lisa', 'double_fist_hammer', 44, [22], 0, 3.4, 60, 4, 13, 1.4, 'slam')                                                                                            # RE1R "Strike - top-to-bottom"
# ---- RE2 / RE3
add('re2r_zombie', 'zombie', 'charging_grab', 50, [18, 32, 44], 3, 8, 140, 2, 4, 0, 'grab', can='form(0)', tick=[(4, 17, 'lunge(0.36, 0)')], hit={0: [SLOW(60, 4)]})                 # RE2R "Charging Grab"
add('grave_digger', 'yawn', 'debris_rain', 50, [26, 32, 38], 4, 16, 140, 3, 6, 0.3, 'headbutt', hit={i: ['aoeAt(2.5, 6f)'] for i in range(3)}, nodef=True)                           # UC: throws five chunks of debris as it surfaces
for n_ in ('nemesis', 're2r_nemesis', 're3r_nemesis'):
    add(n_, 'nemesis', 'dash_punch', 34, [18], 3, 9, 60, 5, 12, 2.0, 'uppercut' if n_ == 're3r_nemesis' else 'shoulder', can='form(0)' if n_ == 're3r_nemesis' else 'form(0, 1)', tick=[(5, 18, 'lunge(0.55, 0)')])   # RE3 "Dash punch"
for n_ in ('nemesis', 're2r_nemesis'):   # RE3 guide book, third form: front body slam, tentacle cleaves, rib scissor, fluid injection
    if n_ != 'nemesis': add(n_, 'nemesis', 'acid_vomit', 38, [18], 0, 9, 80, 4, 6, 0, 'spit', can='form(2, 3)', hit={0: ['cone(7, 6f, 0)', PO(80, 1)]}, nodef=True); move_(n_, 'machine_gun_burst').can = 'form(0, 1)'
    add(n_, 'nemesis', 'body_slam', 46, [26], 0, 5, 60, 5, 15, 1.8, 'slam', can='form(2, 3)', hit={0: ['aoe(5, 14f, 1.8)']}, nodef=True); add(n_, 'nemesis', 'tentacle_cleave', 40, [18], 0, 7.5, 40, 6, 11, 1.8, 'sweep', can='form(2, 3)', hit={0: ['aoe(7.5, 11f, 1.8)']}, nodef=True)
    add(n_, 'nemesis', 'tentacle_thrust', 36, [16, 25], 2, 10, 50, 5, 9, 1.0, 'thrust', can='form(2, 3)', hit={i: ['strike(9f, 1.0, 10)'] for i in (0, 1)}, nodef=True)
    add(n_, 'nemesis', 'rib_scissor', 54, [20, 36], 0, 3.6, 150, 2, 9, 0, 'bite', can='form(2, 3)', hit={0: ['pull(1.8)', SLOW(60, 5)], 1: ['execute(0.4f, 4.5)']}); add(n_, 'nemesis', 'fluid_injection', 44, [14, 22, 30], 6, 20, 70, 4, 5, 0, 'spit', can='form(2, 3)', hit={i: ['shot("poison", 5f)'] for i in range(3)}, nodef=True)
for n_, w_ in (('foreclaw_swipe', 1), ):   # RE3R second form: the hound
    add('re3r_nemesis', 'nemesis', n_, 40, [14, 26], 0, 4, 34, 6, 10, 1.2, 'rake', can='form(1)'); add('re3r_nemesis', 'nemesis', 'back_tentacles', 38, [18], 3, 10, 50, 4, 10, 1.4, 'sweep', can='form(1)', hit={0: ['strike(10f, 1.4, 10)']}, nodef=True)
    add('re3r_nemesis', 'nemesis', 'running_tackle', 46, [28], 5, 16, 100, 3, 14, 2.6, 'dash', can='form(1)', tick=[(8, 28, 'lunge(0.7, 0)')], hit={0: ['launch(0.4)']})
    add('re3r_nemesis', 'nemesis', 'claw_sweep', 44, [22], 0, 7, 44, 6, 14, 2.4, 'sweep', can='form(2, 3)', hit={0: ['aoe(7, 12f, 2.4)']}, nodef=True); add('re3r_nemesis', 'nemesis', 'tentacle_storm', 52, [16, 25, 34], 3, 12, 80, 4, 7, 1.0, 'flurry', can='form(2, 3)', hit={i: ['strike(7f, 1.0, 12)'] for i in range(3)}, nodef=True)
for q_ in ('double_slam', 'pustule_acid'): move_('re3r_nemesis', q_).can = 'form(2, 3)'
move_('re3r_nemesis', 'maul_bite').can = 'form(1, 2, 3)'; move_('nemesis', 'acid_vomit').can = 'form(2, 3)'
# ---- RE4
for g_ in ('ganado', 're4r_ganado', 'zealot', 'majini'): add(g_, 'ganado', 'torch_breath', 40, [20], 0, 3.6, 90, 4, 5, 0, 'spit', can=WEAPON(4), hit={0: ['cone(3.6, 5f, 4)']}, nodef=True)       # "attempt to blow fire at the player"
add('majini', 'ganado', 'leaping_strike', 40, [24], 4, 11, 100, 3, 8, 1.2, 'leapslam', can='s -> s.getId() % 4 == 2', tick=[(7, 22, 'lunge(0.5, 0.42)')])                          # Wetlands Majini leap several metres
for g_ in ('krauser', 're4r_krauser'):   # RE4R wiki: the mutated arm
    if g_ == 're4r_krauser': add(g_, 'ganado', 'arm_blade_cleave', 36, [18], 0, 4, 44, 4, 14, 1.4, 'sweep', can='mut(1)', tick=[(12, 17, 'lunge(0.25, 0)')]); PASSIVES[g_] = ['mutateAt(0.5f, 1)']; DMGS[g_] = list(DMGS['krauser'])
    add(g_, 'ganado', 'double_roundhouse', 40, [13, 25], 0, 2.8, 50, 5, 7, 1.8, 'kick', can='mut(1)'); add(g_, 'ganado', 'blade_uppercut', 32, [15], 0, 3, 50, 4, 11, 0.8, 'uppercut', can='mut(1)', hit={0: ['launch(0.55)']})
    add(g_, 'ganado', 'leg_sweep_slam', 58, [14, 42], 0, 3.2, 120, 3, 8, 0, 'lowsweep+leapslam', can='mut(1)', hit={0: [SLOW(60, 6)], 1: ['execute(0.35f, 3.6)', 'strike(12f, 0.4, 3.6)']}); add(g_, 'ganado', 'spinning_backslash', 38, [18], 1.5, 5.5, 60, 4, 13, 1.6, 'spin', can='mut(1)', tick=[(10, 18, 'lunge(0.35, 0)')])
    add(g_, 'ganado', 'lunging_stab', 40, [22], 4, 12, 80, 4, 15, 1.4, 'impale', can='mut(1)', tick=[(14, 22, 'lunge(0.95, 0)')]); add(g_, 'ganado', 'somersault_slam', 46, [30], 6, 15, 110, 3, 17, 1.6, 'leapslam', can='mut(1)', tick=[(7, 26, 'lunge(0.55, 0.5)')], hit={0: ['aoe(3, 9f, 1.4)']})
only('mendez', 'mrx', (43, 'haymaker_swing', 34, [17], 0, 3.4, 30, 6, 10, 1.6, 'backhand', K(can='mut(0)')), (44, 'downward_swing', 40, [21], 0, 3.4, 44, 4, 12, 1.2, 'slam', K(can='mut(0)')), (45, 'throat_lift', 60, [16, 32, 46], 0, 2.8, 120, 3, 5, 0, 'wring', K(can='mut(0)', hit={0: [SLOW(70, 5)], 2: ['launch(0.5)']})),
     (46, 'bear_hug', 62, [18, 32, 46], 0, 2.8, 150, 2, 6, 0, 'hug', K(can='mut(0)', hit={0: ['pull(1.2)', SLOW(80, 5)], 2: ['execute(0.25f, 3.2)']})), (47, 'charging_shove', 42, [24], 4, 11, 80, 4, 11, 2.4, 'shoulder', K(can='mut(0)', tick=[(8, 24, 'lunge(0.5, 0)')])))
add('mendez', 'mrx', 'limb_cross_slash', 38, [18], 0, 5, 40, 5, 12, 1.4, 'reap', can='mut(1)'); add('mendez', 'mrx', 'burning_timber', 50, [28], 6, 20, 110, 4, 12, 1.4, 'heave', can='mut(1)', hit={0: ['shot("fire", 8f)', 'shot("rock", 8f)']}, nodef=True)   # RE4R: hurls burning beams
add('saddler', 'nemesis', 'leg_kick', 34, [16], 0, 5, 40, 4, 10, 2.0, 'kick', can='mut(1)')
# ---- RE5
add('chainsaw_majini', 'ganado', 'turning_swing', 38, [18], 0, 3.4, 80, 3, 15, 1.4, 'spin', hit={0: ['aoe(3.4, 13f, 1.2)']}, nodef=True)                                             # "180-Degree Swing"
add('ndesu', 'mrx', 'pole_swing', 48, [26], 2, 7.5, 80, 4, 14, 2.6, 'sweep', hit={0: ['aoe(7, 12f, 2.4)']}, nodef=True); add('ndesu', 'mrx', 'ground_quake', 52, [28], 6, 16, 120, 3, 8, 0.8, 'leapslam', hit={0: ['aoe(12, 8f, 0.9)', SLOW(40, 2)]}, nodef=True)
add('ndesu', 'mrx', 'body_charge', 52, [32], 7, 18, 140, 3, 18, 3.0, 'shoulder', tick=[(12, 31, 'lunge(0.6, 0)')], hit={0: ['launch(0.5)']})
# ---- RE6
add('napad', 'mrx', 'pummel', 48, [14, 24, 34], 0, 3, 90, 3, 7, 0.4, 'slam', can='hpBelow(0.7f)', hit={0: [SLOW(50, 4)]}); add('napad', 'mrx', 'rear_backhand', 32, [14], 0, 3.6, 50, 3, 9, 1.8, 'backhand', hit={0: ['aoe(3.8, 9f, 1.8)']}, nodef=True)
add('haos', 'mrx', 'slime_bombs', 50, [20, 25, 30, 35], 7, 22, 120, 4, 6, 0, 'spit', hit={i: ['shot("bomb", 5f)'] for i in range(4)}, nodef=True); add('haos', 'mrx', 'body_slam', 58, [34], 6, 18, 160, 3, 18, 2.6, 'leapslam', tick=[(12, 32, 'lunge(0.6, 0.4)')], hit={0: ['aoe(6.5, 15f, 2.4)']}, nodef=True)
add('haos', 'mrx', 'tentacle_drag', 46, [20], 6, 16, 110, 3, 8, 0, 'thrust', hit={0: ['pull(3.0)', SLOW(50, 3)]})
add('simmons', 'nemesis', 'centaur_claw', 32, [15], 0, 4.4, 30, 6, 11, 1.4, 'thrust', can='form(1)'); add('simmons', 'nemesis', 'gallop_trample', 48, [30], 6, 18, 110, 4, 14, 2.4, 'dash', can='form(1)', tick=[(8, 30, 'lunge(0.75, 0)')], hit={0: ['launch(0.4)']})
add('simmons', 'nemesis', 'tail_swipe', 42, [20], 0, 7, 60, 4, 12, 2.4, 'sweep', can='form(2)', hit={0: ['aoe(7, 11f, 2.2)']}, nodef=True); add('simmons', 'nemesis', 'wing_gust', 44, [14, 22, 30], 0, 10, 120, 3, 2, 1.4, 'cast', can='form(3)', hit={i: ['aoe(9, 2f, 1.3)'] for i in range(3)}, nodef=True)
only('ogroman', 'mrx', (42, 'crushing_fist', 40, [21], 0, 5, 36, 6, 13, 1.6, 'chop', K(hit={0: ['aoe(3.5, 9f, 1.4)']})), (43, 'crushing_stomp', 42, [22], 0, 4.5, 50, 5, 14, 1.2, 'stomp', K(hit={0: ['aoe(4.5, 11f, 1.2)']}, nodef=True)), (44, 'swing_and_crush', 66, [18, 34, 52], 0, 4, 140, 3, 8, 0, 'wring', K(hit={0: [SLOW(80, 6)], 2: ['launch(0.8)', 'strike(10f, 2.0, 5)']})))
JAVOGUN, JAVOBLADE = 's -> s.getId() % 2 == 0 && (s.getMut() & 15) == 0', 's -> s.getId() % 2 != 0 && (s.getMut() & 15) == 0'
only('javo', 'mrx', (51, 'smg_burst', 40, [10, 14, 18, 22, 26, 30], 4, 20, 50, 6, 3, 0, 'hipfire', K(can=JAVOGUN, hit={i: ['shot("arrow", 3f)'] for i in range(6)}, nodef=True)), (52, 'gun_butt', 28, [13], 0, 2.6, 30, 5, 5, 1.0, 'backhand', K(can=JAVOGUN)),
     (53, 'machete_slash', 30, [14], 0, 3, 26, 6, 6, 0.6, 'chop', K(can=JAVOBLADE)), (54, 'machete_combo', 38, [12, 23], 0, 3, 44, 4, 5, 0.5, 'reap', K(can=JAVOBLADE)), (55, 'choke_grab', 56, [16, 30, 44], 0, 2.2, 120, 2, 3, 0, 'wring', K(hit={0: [SLOW(60, 4)]})),
     (56, 'grenade_toss', 42, [22], 7, 16, 260, 1, 5, 0, 'throw', K(can='s -> s.getId() % 5 == 0 && (s.getMut() & 15) == 0', hit={0: ['shot("bomb", 5f)']}, nodef=True)))
# ---- RE7: the Molded claw, bite and drag; they carry no tools and hatch no Plaga
MOLD = lambda i, d, k1, k2: [(i, 'overhead_claw', 34, [17], 0, 3, 28, 6, d, 0.8, k1, K()), (i + 1, 'clawing_swipe', 28, [13], 0, 2.8, 24, 5, d - 1, 0.6, k2, K()), grabs(i + 2, 'grab_and_gnaw', d - 3, cd=110)]
only('molded', 'ganado', *MOLD(42, 7, 'chop', 'backhand')); only('molded_fang', 'ganado', *MOLD(41, 7, 'dive', 'rake')); only('molded_eyeless', 'ganado', *MOLD(41, 7, 'slam', 'spin'))
only('arm_molded', 'ganado', *MOLD(42, 8, 'headbutt', 'backhand')); only('blade_molded', 'ganado', (41, 'blade_thrust', 32, [16], 0, 3.8, 34, 5, 10, 0.8, 'impale', K()), (42, 'blade_overhead', 36, [19], 0, 3.4, 34, 5, 11, 0.8, 'chop', K()), grabs(43, 'pin_and_gnaw', 5, cd=120))
only('jack_baker', 'mrx', (47, 'shovel_swing', 36, [17], 0, 3.4, 30, 6, 9, 1.4, 'sweep', K(can='mut(0)')), (48, 'shovel_overhead', 42, [22], 0, 3.2, 44, 5, 12, 1.0, 'chop', K(can='mut(0)')), (49, 'overhead_saw', 44, [24], 0, 3.4, 60, 4, 16, 1.0, 'chop', K(can='mut(1)')),
     (50, 'bile_vomit', 44, [20], 0, 8, 90, 4, 5, 0, 'spit', K(can='mut(2)', hit={0: ['cone(8, 6f, 0)', PO(100, 1)]}, nodef=True)), (51, 'arm_smash_combo', 54, [16, 28, 42], 0, 4.8, 70, 5, 9, 1.0, 'rake', K(can='mut(2)')), (52, 'grab_and_crush', 60, [18, 32, 46], 0, 3.6, 130, 3, 6, 0, 'hug', K(can='mut(2)', hit={0: ['pull(1.6)', SLOW(80, 5)], 2: ['launch(0.7)']})))
for q_ in ('chainsaw_swing', 'chainsaw_lunge'): move_('jack_baker', q_).can = 'mut(1)'
add('marguerite', 'mrx', 'hive_deposit', 54, [28], 0, 24, 300, 2, 0, 0, 'lean', can='mut(1)', hit={0: ['summon("bug_small", 3)']}, nodef=True); add('marguerite', 'mrx', 'scream_rush', 40, [14, 28], 2, 9, 100, 3, 7, 0.6, 'rake', can='mut(1)', tick=[(16, 27, 'lunge(0.45, 0)')])
# ---- RE8
only('dimitrescu', 'mrx', (44, 'dragon_bite', 36, [18], 0, 6, 34, 6, 13, 1.0, 'bite', K(can='mut(1)')), (45, 'dragon_claw_rake', 44, [16, 29], 0, 6, 44, 5, 11, 1.4, 'rake', K(can='mut(1)')), (46, 'insect_swarm', 54, [20, 30, 40], 3, 18, 150, 3, 4, 0, 'roar', K(can='mut(1)', hit={i: ['aoeAt(3, 4f)', PO(40, 0)] for i in range(3)}, nodef=True)),
     (47, 'tail_lash', 42, [20], 0, 7.5, 60, 4, 11, 2.2, 'sweep', K(can='mut(1)', hit={0: ['aoe(7.5, 10f, 2.2)']}, nodef=True)), (48, 'wide_claw_sweep', 38, [18], 0, 4.2, 30, 6, 10, 1.2, 'sweep', K()), (49, 'backhand_slap', 30, [14], 0, 3.2, 30, 4, 7, 2.0, 'backhand', K()),
     (50, 'impale_and_toss', 56, [20, 38], 0, 4.2, 110, 4, 9, 0, 'impale', K(hit={0: [SLOW(50, 6)], 1: ['launch(0.6)', 'strike(6f, 2.2, 5)']})), (51, 'claw_combo', 50, [14, 25, 38], 0, 3.8, 50, 5, 7, 0.7, 'reap', K()))
DEFS[:] = [m for m in DEFS if (m.ent, m.name) != ('dimitrescu', 'vault_kick')]                                                                                                       # she never kicks
only('heisenberg', 'mrx', (47, 'drill_thrust', 40, [20], 0, 6.5, 40, 6, 14, 1.4, 'thrust', K(can='mut(1)')), (48, 'saw_sweep', 44, [22], 0, 6.5, 44, 6, 13, 2.0, 'sweep', K(can='mut(1)', hit={0: ['aoe(6.5, 12f, 2.0)']}, nodef=True)), (49, 'metal_sheet_wall', 60, [30, 35, 40], 7, 24, 160, 3, 8, 1.4, 'cast', K(can='mut(1)', hit={i: ['shot("rock", 8f)'] for i in range(3)}, nodef=True)),
     (50, 'hammer_swing', 38, [19], 0, 4, 32, 6, 12, 1.8, 'sweep', K()), (51, 'hammer_slam', 46, [25], 0, 4, 50, 5, 14, 1.2, 'chop', K(hit={0: ['aoe(4, 11f, 1.6)']}, nodef=True)), (52, 'hammer_uppercut', 36, [18], 0, 3.4, 50, 3, 10, 0.8, 'uppercut', K(hit={0: ['launch(0.5)']})))
move_('heisenberg', 'machine_gun_burst').name = 'scrap_cannon'; move_('heisenberg', 'magnet_pull').can = None
add('moreau', 'mrx', 'tail_sweep', 42, [20], 0, 7, 60, 4, 11, 2.2, 'sweep', can='mut(1)', hit={0: ['aoe(7, 10f, 2.0)']}, nodef=True)
only('urias', 'mrx', (41, 'hammer_swing', 42, [21], 0, 5, 36, 6, 14, 2.2, 'sweep', K()), (42, 'hammer_slam', 50, [28], 0, 5, 54, 5, 17, 1.4, 'chop', K(hit={0: ['aoe(5, 13f, 1.6)']}, nodef=True)), (43, 'neck_grab_throw', 58, [16, 34, 48], 0, 3.4, 130, 3, 6, 0, 'wring', K(hit={0: [SLOW(70, 6)], 2: ['launch(0.8)', 'strike(6f, 2.4, 4.5)']})),
     (44, 'column_throw', 52, [30], 8, 22, 130, 3, 13, 1.6, 'heave', K(hit={0: ['shot("rock", 13f)']}, nodef=True)), (45, 'war_cry', 50, [20], 0, 16, 300, 1, 0, 0, 'roar', K(can='hpBelow(0.6f)', hit={0: ['summon("lycan", 2)', SPD % 160]}, nodef=True)))
add('miranda', 'nemesis', 'spider_leap_slam', 48, [30], 5, 16, 100, 5, 14, 1.8, 'leapslam', can='mut(2)', tick=[(8, 28, 'lunge(0.55, 0.45)')], hit={0: ['aoe(4.5, 12f, 1.8)']}, nodef=True); add('miranda', 'nemesis', 'leg_spears', 46, [12, 20, 28, 36], 0, 5, 50, 5, 6, 0.4, 'flurry', can='mut(2)')
add('miranda', 'nemesis', 'giant_fireball', 80, [58], 4, 26, 320, 2, 16, 0, 'roar', can='hpBelow(0.5f)', hit={0: ['aoeAt(6, 16f)', 'fire(6)']}, nodef=True); add('miranda', 'nemesis', 'mold_binding', 56, [18, 32, 46], 0, 8, 180, 2, 4, 0, 'cast', can='hpBelow(0.35f)', hit={0: [SLOW(80, 6)], 1: ['strike(4f, 0, 9)'], 2: ['strike(4f, 0, 9)']})

# what each transformed body does during its moves: ent -> {root part: {move id: {'part:axis': amplitude or (wind-up, strike)}}}; axes x y z (radians), py pz (pixels); '#0'/'#1' = even/odd hits only
def id_(ent, name): return move_(ent, name).id
def atk_(ent, root, **mv_): ATK.setdefault(ent, {})[root] = {id_(ent, n): d for n, d in mv_.items()}
def feel_(names, up, dn, k=0.55): return {q: v for n in names for q, v in (('%s0:x' % n, (up, dn)), ('%s0/%s1:x' % (n, n), (up * k, dn * k)))}
# the man himself: only a single slash up close was missing his continuous knife attack and the roundhouse into a hook kick
add('krauser', 'ganado', 'continuous_knife', 40, [10, 18, 26, 33], 0, 2.9, 46, 5, 4, 0.2, 'sweep', can='mut(0)'); add('krauser', 'ganado', 'roundhouse_hook_kick', 40, [14, 27], 0, 2.6, 54, 4, 5, 1.4, 'kick', can='mut(0)')
add('javo', 'mrx', 'stretch_arm_whip', 34, [17], 0, 4.8, 36, 5, 7, 1.0, 'sweep', can=SL(0, 2))
assert len({(m.ent, m.id) for m in DEFS}) == len(DEFS), 'duplicate move id'
ATK = {}
atk_('dimitrescu', 'base/dragon', dragon_wing_sweep={'wingDL:z': (-0.5, 1.2), 'wingDR:z': (0.5, -1.2), 'wingDL:y': (0.3, -0.5), 'wingDR:y': (-0.3, 0.5), ':py': (3, -5), ':x': (0.06, -0.16)}, dragon_dive={'legDL0:x': (0.4, -1.0), 'legDR0:x': (0.4, -1.0), 'wingDL:z': (0.7, -0.5), 'wingDR:z': (-0.7, 0.5), ':x': (-0.45, 0.22), ':py': (-9, 2), 'neckD:x': (-0.3, 0.55)},
     dragon_bite={'neckD:x': (-0.55, 0.8), 'neckD/headD:x': (-0.35, 0.3), ':pz': (4, -9), ':x': (-0.12, 0.12), 'legDL0:x': (0.2, -0.3)}, dragon_claw_rake={'legDL0:x#0': (-1.5, -0.5), 'legDR0:x#1': (-1.5, -0.5), ':y#0': (0.3, -0.35), ':y#1': (-0.3, 0.35), ':x': (-0.2, 0.08), 'neckD:x': (-0.2, 0.2)},
     insect_swarm={'neckD:x': (0.3, -0.6), 'neckD/headD:x': (0.2, -0.4), 'wingDL:z': (0.4, -0.5), 'wingDR:z': (-0.4, 0.5), ':x': (0.05, -0.18)}, tail_lash={':y': (-0.5, 0.9), 'tailD:y': (-0.35, 0.55), 'tailD/tailD1:y': (-0.3, 0.4), 'tailD/tailD1/tailD2:y': (-0.25, 0.35), 'neckD:x': (0.1, 0.2)})
atk_('heisenberg', 'base/mechan', scrap_cannon={'hammerUR:x': (-0.7, -1.1), ':pz': (0, 2.5), ':x': (0, -0.05)}, steel_slam={'hammerUL:x': (-1.7, -0.2), 'hammerUR:x': (-1.7, -0.2), ':x': (-0.28, 0.24), ':py': (-3, 3)}, sawblade_charge={'hammerUL:x': (-0.4, -1.1), 'hammerUL/hammerFL:x': (0, 0.5), ':x': (-0.12, 0.26), ':pz': (4, -5)},
     drill_thrust={'hammerUR:x': (0.4, -1.1), 'hammerUR/hammerFR:x': (-0.5, 0.7), ':y': (-0.4, 0.4), ':pz': (4, -7)}, saw_sweep={'hammerUL:x': (-0.6, -0.9), 'hammerUL:z': (-0.9, 0.7), ':y': (-0.7, 0.8), 'hammerUL/hammerFL:x': (0.2, 0.5)}, metal_sheet_wall={'hammerUL:z': (-0.8, -1.2), 'hammerUR:z': (0.8, 1.2), 'hammerUL:x': (-0.4, -0.6), 'hammerUR:x': (-0.4, -0.6), ':x': (0.08, -0.16), ':py': (2, -3)})
atk_('moreau', 'base/fish', acid_vomit={'fHead:x': (-0.45, 0.32), ':x': (-0.2, 0.12), ':pz': (4, -5)}, lunge_bite={'fHead:x': (-0.35, 0.2), ':x': (-0.22, 0.16), ':pz': (6, -12), 'fBack/fTail:y': (0.4, -0.5)}, acid_rain={':x': (-0.15, -0.5), 'fHead:x': (0.1, -0.4), 'legFL0:x': (0, -0.7), 'legFR0:x': (0, -0.7)},
     crushing_leap={':x': (-0.42, 0.18), ':py': (-10, 2), 'legFL0:x': (0.5, -0.6), 'legFR0:x': (0.5, -0.6), 'fBack:y': (0.1, 0.2)}, tail_sweep={':y': (-0.6, 1.1), 'fBack:y': (-0.3, 0.5), 'fBack/fTail:y': (-0.4, 0.7)})
FE = ('feA', 'feB', 'feC', 'feD', 'feE', 'feF')
for n_ in ('nemesis', 're2r_nemesis'):
    atk_(n_, 'base/mound', acid_vomit={'neckN:x': (-0.75, 0.55), ':x': (-0.22, 0.16), ':pz': (4, -5), **feel_(FE, -0.2, 0.5)}, body_slam={':x': (-0.45, 0.2), ':py': (-6, 3), 'legFL:x': (-0.9, -0.2), 'legFR:x': (-0.9, -0.2), **feel_(FE, -0.2, 0.7)}, tentacle_cleave={':y': (0.4, -0.6), **feel_(('feA', 'feB', 'feF'), -0.4, 1.6), **{q + '0:z': v for q, v in (('feA', (0.5, -0.9)), ('feB', (0.5, -0.9)), ('feF', (0.5, -0.9)))}},
         tentacle_thrust={**{k + '#0': v for k, v in feel_(('feA', 'feF'), -0.5, 1.9, 0.2).items()}, **{k + '#1': v for k, v in feel_(('feB', 'feE'), -0.5, 1.9, 0.2).items()}, ':pz': (3, -4)}, rib_scissor={':x': (-0.35, 0.12), ':pz': (4, -7), 'ribsN:y': (0.3, -0.25), **feel_(FE, -0.5, 1.3)}, fluid_injection={'neckN:x': (-0.45, 0.3), ':x': (-0.08, 0.06), 'feF0:x': (-0.2, 0.5)})
atk_('re3r_nemesis', 'base/hound', foreclaw_swipe={'legFL:x#0': (-1.5, -0.5), 'legFR:x#1': (-1.5, -0.5), ':y#0': (0.25, -0.35), ':y#1': (-0.25, 0.35), ':x': (-0.22, 0.10)}, maul_bite={'neckH:x': (-0.5, 0.55), 'neckH/faceH/jawH:x': (0.6, -0.3), ':pz': (4, -8), ':x': (-0.15, 0.15)}, hound_pounce={'legFL:x': (0.3, -1.2), 'legFR:x': (0.3, -1.2), 'legBL:x': (-0.4, 0.7), 'legBR:x': (-0.4, 0.7), ':x': (-0.35, 0.2), ':py': (-5, 2)},
     back_tentacles={':x': (-0.1, 0.12), **feel_(('hfA', 'hfB', 'hfC', 'hfD'), -0.4, 1.7)}, running_tackle={':x': (-0.1, 0.24), ':py': (2, 1), 'neckH:x': (-0.2, 0.5), 'legFL:x': (0.5, -0.8), 'legFR:x': (-0.5, 0.6), 'legBL:x': (-0.5, 0.7), 'legBR:x': (0.5, -0.6)})
ATK['re3r_nemesis']['base/hulk'] = {id_('re3r_nemesis', n): d for n, d in dict(double_slam={'legFL:x': (-1.5, -0.1), 'legFR:x': (-1.5, -0.1), 'headW:x': (-0.3, 0.3), ':x': (-0.2, 0.14)}, claw_sweep={'legFR:x': (-0.6, -1.0), 'legFR:y': (-0.9, 0.9), ':y': (-0.35, 0.5), 'legFL:x': (0.1, -0.2)}, maul_bite={'headW:x': (-0.45, 0.5), 'headW/jawW:x': (0.5, -0.4), ':x': (-0.15, 0.2), ':pz': (3, -7)},
     pustule_acid={'headW:x': (0.3, -0.55), 'headW/jawW:x': (0, 0.4), ':x': (0.08, -0.16), 'legFL:z': (0.1, -0.35), 'legFR:z': (-0.1, 0.35)}, tentacle_storm={':x': (-0.08, 0.10), **feel_(('wfA', 'wfB', 'wfC'), -0.4, 1.7)}).items()}
atk_('simmons', 'base/beast', centaur_claw={'legFR:x': (-1.5, -0.6), ':y': (-0.25, 0.35), 'trunkB:x': (-0.2, 0.4), ':x': (-0.2, 0.08)}, centaur_leap_slam={'legFL:x': (-1.1, -0.3), 'legFR:x': (-1.1, -0.3), ':x': (-0.5, 0.14), ':py': (-7, 2), 'trunkB:x': (-0.3, 0.5)}, spine_spear_drag={'spear:x': (-0.3, 1.6), 'spear/spearT:x': (0.2, -0.9), 'trunkB:x': (0, 0.25)},
     bone_quill_volley={'trunkB:x': (-0.35, 0.15), 'trunkB:y': (0.2, -0.2), 'spear:x': (0.2, 0.6), ':pz': (0, 1.5)}, gallop_trample={':x': (-0.14, 0.18), 'trunkB:x': (0.1, 0.6), 'legFL:x': (0.6, -0.9), 'legFR:x': (-0.6, 0.6), 'legBL:x': (-0.5, 0.6), 'legBR:x': (0.5, -0.6)})
ATK['simmons']['base/rex'] = {id_('simmons', n): d for n, d in dict(devour={'neckR:x': (-0.45, 0.8), 'neckR/headR/jawR:x': (0.5, -0.3), ':x': (-0.2, 0.22), ':pz': (4, -6)}, giga_stomp={'legBL:x': (-1.1, 0.1), ':x': (-0.18, 0.1), ':z': (0.12, -0.03), ':py': (-2, 2)}, giga_charge={':x': (0.05, 0.2), 'neckR:x': (0.1, 0.35), 'legBL:x': (0.5, -0.7), 'legBR:x': (-0.5, 0.6), 'tailR:y': (0.1, 0.3)},
     giga_roar={'neckR:x': (0.35, -0.5), 'neckR/headR/jawR:x': (0, 0.6), ':x': (0.08, -0.2)}, debris_spit={'neckR:x': (-0.5, 0.35), 'neckR/headR/jawR:x': (0.1, 0.6), ':x': (-0.12, 0.10)}, tail_swipe={':y': (-0.6, 1.2), 'tailR:y': (-0.5, 0.9), 'tailR/tailR1:y': (-0.4, 0.7), 'tailR/tailR1/tailR2:y': (-0.3, 0.6)}).items()}
ATK['simmons']['base/fly'] = {id_('simmons', n): d for n, d in dict(toxic_glob={'headF:x': (-0.45, 0.3), 'headF/probF:x': (0.2, -0.8), 'abdF:x': (0.35, -0.2), ':x': (-0.1, 0.08)}, fly_foreleg_strike={'legF0L:x': (-0.9, -0.5), 'legF0R:x': (-0.9, -0.5), 'legF0L:z': (-0.5, 0.5), 'legF0R:z': (0.5, -0.5), ':x': (-0.3, 0.2), 'headF:x': (-0.2, 0.3)}, fly_body_press={':py': (-9, 3), ':x': (-0.3, 0.1), 'abdF:x': (-0.2, 0.55), 'legF0L:z': (0.3, -0.3), 'legF0R:z': (-0.3, 0.3)},
     wing_gust={':x': (0.12, -0.3), ':py': (1, -4), 'abdF:x': (0.1, 0.45), 'headF:x': (0.1, -0.3)}).items()}
for a_ in ('armadura', 're4r_armadura'): atk_(a_, 'body/waist/chest/neck/plagaA', plaga_lash={':x': (-0.7, 0.9), **{'whip%d:x' % k: (-0.7, 1.3) for k in range(4)}, **{'whip%d/blade%d:x' % (k, k): (-0.5, 0.9) for k in range(4)}})
atk_('jack_baker', 'base/jmass', arm_smash_combo={'legFL:x#0': (-1.7, -0.2), 'legFR:x#1': (-1.7, -0.2), ':y#0': (0.2, -0.28), ':y#1': (-0.2, 0.28), ':x': (-0.2, 0.12), 'neckJ:x': (-0.2, 0.25)}, mutant_ground_slam={'legFL:x': (-1.9, -0.2), 'legFR:x': (-1.9, -0.2), ':x': (-0.32, 0.2), ':py': (-4, 3)},
     tendril_lash={':y': (0.35, -0.5), **feel_(('jfA', 'jfB', 'jfC'), -0.4, 1.7)}, maw_snatch={':pz': (4, -7), ':x': (-0.15, 0.12), 'jfC0:x': (-0.4, 2.0), 'armSL:x': (0.3, -0.9), 'armSR:x': (0.3, -0.9)}, bile_vomit={'neckJ:x': (-0.7, 0.5), ':x': (-0.2, 0.14)},
     grab_and_crush={'legFL:x': (-0.6, -1.0), 'legFR:x': (-0.6, -1.0), 'legFL:z': (-0.4, 0.75), 'legFR:z': (0.4, -0.75), ':x': (-0.12, 0.12), 'neckJ:x': (-0.2, 0.4)})
atk_('insect_nest', 'base/hive', release_flyers={':z': (0.10, -0.12), ':py': (5, -7), ':x': (0.05, -0.08)}, release_bugs={':x': (0.10, -0.16), ':py': (6, -5), ':z': (-0.04, 0.06)})

# limbs that belong to the blow: whips out of the hand, waist tentacles, wings, spider legs, back limbs (check: `bent=` column of -Dshot.anim)
def put_(ent, root, d): ATK.setdefault(ent, {}).setdefault(root, {}).update(d)
WH_ = {('/'.join('whip%d' % j for j in range(k + 1)) + ':x'): (-0.42 - 0.05 * k, 0.12) for k in range(5)}
put_('eveline', 'base/torso/armR/foreR/handR', {42: WH_}); put_('wesker', 'base/torso/armR/foreR/handR', {41: WH_})
put_('wesker', 'base/torso', {41: {'uroT1:x': (-0.5, 1.7), 'uroT3:x': (-0.4, 1.9), 'uroT2:x': (-0.5, 1.7), 'uroT4:x': (-0.4, 1.9)}})
def tents_(l, wind, blow, mid, y=0, par=''): return {k: v for i, c in enumerate(l) for k, v in {'tent%s:x%s' % (c, par): (wind, blow), 'tent%s/tentM%s:x%s' % (c, c, par): (0.5, mid), **({'tent%s:y%s' % (c, par): (0, (-y if i % 2 == 0 else y))} if y else {})}.items()}
atk_('haos', 'base', tentacle_spread=tents_('ABCDEF', 0.6, -1.6, -0.5), tentacle_lunge=tents_('ABCDEF', 0.7, -2.0, -0.6, 0.35), tentacle_drag=tents_('ABCDEF', 0.8, -1.9, -0.7, 0.3), tentacle_lashes={**tents_('ACE', 0.7, -2.0, -0.5, 0, '#0'), **tents_('BDF', 0.7, -2.0, -0.5, 0, '#1')})
atk_('uroboros', 'base', tentacle_slam=tents_('ABCD', 0.7, -1.9, -0.6, 0.3))
def wings_(l, y, z, par=''): return {k: v for w in l for q, n in ((1, 'L'), (-1, 'R')) for k, v in {'wing%s%s:y%s' % (w, n, par): (q * y[0], q * y[1]), 'wing%s%s:z%s' % (w, n, par): (q * z[0], q * z[1])}.items()}
atk_('miranda', 'base/torso', wing_sweep=wings_('ABC', (-0.6, 1.15), (-0.25, 0.2)), wing_dive=wings_('ABC', (0.2, -0.55), (-0.7, 0.45)))
atk_('miranda', 'base', leg_spears={k: v for q, n, o in ((1, 'L', 0), (-1, 'R', 1)) for k, v in {'sp%s0:y#%d' % (n, o): (-0.3 * q, 0.65 * q), 'sp%s0:z#%d' % (n, o): (-0.35 * q, 0.35 * q), 'sp%s0/sq%s0:z#%d' % (n, n, o): (0.35 * q, -1.35 * q), 'sp%s1:y#%d' % (n, 1 - o): (0, 1.0 * q), 'sp%s1/sq%s1:z#%d' % (n, n, 1 - o): (0.3 * q, -1.1 * q)}.items()},
     spider_leap_slam={k: v for q, n in ((1, 'L'), (-1, 'R')) for k, v in {'sp%s0:z' % n: (-0.6 * q, 0.2 * q), 'sp%s1:z' % n: (-0.5 * q, 0.2 * q), 'sp%s0/sq%s0:z' % (n, n): (-0.7 * q, 0.1 * q), 'sp%s2/sq%s2:z' % (n, n): (0.4 * q, -0.4 * q)}.items()})
atk_('saddler', 'base', leg_trample={k: v for c, q, p_ in (('A', 1, 0), ('D', -1, 0), ('B', -1, 1), ('C', 1, 1)) for k, v in {'legM%s:z#%d' % (c, p_): (-0.5 * q, 0.2 * q), 'legM%s/legN%s:z#%d' % (c, c, p_): (-0.7 * q, 0.15 * q)}.items()},
     leg_kick={'legMA:y': (-0.4, 0.85), 'legMA:z': (-0.3, 0.45), 'legMA/legNA:z': (0.3, -1.25)})
atk_('mendez', 'base/torso', limb_cross_slash={'bkL:x': (-0.4, 1.8), 'bkR:x': (-0.4, 1.8), 'bkL/s2:x': (-0.4, 1.35), 'bkR/s2:x': (-0.4, 1.35), 'bkL:y': (0.6, -0.8), 'bkR:y': (-0.6, 0.8)}, back_limb_grab={'bkL:x': (-0.3, 1.9), 'bkR:x': (-0.3, 1.9), 'bkL/s2:x': (-0.6, 1.5), 'bkR/s2:x': (-0.6, 1.5)},
     limb_fling_leap={'bkL:x': (-1.3, 0.5), 'bkR:x': (-1.3, 0.5), 'bkL/s2:x': (0.5, 0.8), 'bkR/s2:x': (0.5, 0.8)})
LEFT = {'stretch_grab', 'stretch_arm_whip', 'shield_bash'}   # the mutated J'avo arm is the left one
# right hand holds the weapon (or is the monstrous one): never mirrored
ARMED = set('arm_molded blade_molded molded executioner_majini chainsaw_majini gatling_majini heisenberg jack_baker javo krauser re4r_krauser mia ogroman nemesis re2r_nemesis re3r_nemesis el_gigante re4r_el_gigante armadura re4r_armadura urias ustanak wesker daughter marguerite zealot ganado majini re4r_ganado lycan uroboros'.split())
# manner: (left-handed, wind-up length, body throw, stoop): nobody shares another creature's timing and bearing
MANNER = {'zealot': (0, 1.0, 1.1, 6), 'krauser': (0, 0.8, 1.15, -4), 're4r_krauser': (1, 0.75, 1.2, 2), 'wesker': (0, 0.7, 0.8, -6), 'jill': (1, 0.8, 1.05, -2), 'ogroman': (0, 1.25, 0.9, 8), 'ustanak': (1, 1.2, 0.95, 5), 'molded': (0, 1.1, 1.25, 12), 'molded_fang': (1, 0.85, 1.2, 18), 'molded_eyeless': (1, 1.25, 1.35, 6),
    'arm_molded': (0, 1.3, 1.2, 4), 'blade_molded': (0, 1.0, 1.3, 10), 'quick_molded': (1, 0.75, 1.1, 0), 'fat_molded': (0, 1.3, 0.75, -6), 'jack_baker': (0, 1.15, 1.2, 3), 'dimitrescu': (0, 0.95, 0.85, -5), 'heisenberg': (1, 1.2, 1.15, 0), 'gnezdo': (1, 0.9, 0.9, -8), 'daughter': (0, 0.75, 1.2, -4), 'marguerite': (1, 1.0, 1.1, 14), 'soldat': (0, 1.2, 0.8, 6),
    'sturm': (0, 1.25, 1.2, 8), 'urias': (0, 1.35, 1.1, 10), 'mendez': (1, 1.15, 0.9, -3), 'executioner_majini': (0, 1.3, 1.05, 4), 'chainsaw_majini': (1, 0.9, 1.2, 6), 'gatling_majini': (0, 1.2, 0.8, -4), 'majini': (0, 0.9, 1.1, 4), 'ganado': (0, 1.05, 1.0, 8), 're4r_ganado': (1, 1.0, 1.15, 10), 'javo': (0, 0.85, 1.0, 2), 'reaper': (0, 0.8, 1.1, -6),
    'ndesu': (0, 1.3, 1.1, 6), 'uroboros': (1, 1.2, 1.25, -4), 'napad': (1, 1.2, 0.9, 10), 'haos': (0, 1.35, 1.0, 0), 'verdugo': (1, 0.8, 1.05, 4), 're4r_verdugo': (0, 0.7, 1.15, 8), 'armadura': (0, 1.35, 0.75, -4), 're4r_armadura': (1, 1.25, 0.8, -2), 'regenerador': (0, 0.9, 1.1, 10), 're4r_regenerador': (1, 1.1, 1.25, 14), 'iron_maiden': (1, 0.85, 1.0, 8), 're4r_iron_maiden': (0, 1.05, 1.15, 12),
    'novistador': (0, 0.8, 1.05, 0), 'drain_deimos': (1, 0.75, 1.15, 4), 'brain_sucker': (0, 0.95, 1.2, 10), 'hunter_gamma': (1, 1.2, 0.9, 6), 'lycan': (0, 0.8, 1.2, 8), 'miranda': (0, 0.9, 0.8, -8), 'moreau': (1, 1.2, 1.1, 16), 'mia': (1, 0.85, 1.15, 6), 'eveline': (0, 1.1, 0.8, -4), 'el_gigante': (0, 1.3, 1.0, 6), 're4r_el_gigante': (1, 1.35, 1.1, 10), 'zombie': (0, 1.1, 1.0, 6), 're2r_zombie': (1, 1.0, 1.2, 10),
    'lisa_trevor': (1, 1.1, 1.15, 8), 'bug_small': (0, 0.7, 1.0, 0), 'bug_large': (0, 1.0, 1.2, 0), 'kipepeo': (1, 0.8, 1.1, 0), 'grave_digger': (0, 1.2, 1.2, 0), 'del_lago': (1, 1.25, 1.1, 0), 'nemesis': (1, 1.1, 1.0, 4), 're2r_nemesis': (0, 1.15, 1.1, 6), 're3r_nemesis': (0, 0.85, 1.2, 8)}

def data_java():
    L = ['package com.reevil.entity;', '', 'import static com.reevil.entity.CanonMoves.*;', '', '/** Generated by tools/canon_moves.py. */', 'final class CanonData {', '    private CanonData() {}', '    static void register() {']
    for m in DEFS:
        d = '        add("%s", new AttackMove(%d, "%s", %d, new int[]{%s}, %s, %s, %d, %d).dmg(%s).kb(%s)%s%s)' % (m.ent, m.id, m.name, m.dur, ', '.join(map(str, m.hits)), f(m.mn), f(m.mx), m.cd, m.w, f(m.dmg), m.kb, '.face(%d)' % (m.hits[0] if m.hits else 12), '')
        own, can = OWN.get(m.ent), m.can
        if own and not (can or '').startswith(('mut', 'form')): can = own + '.negate()' + ('.and(%s)' % can if can else '')   # human moves stay with the human body
        if can: d += '.can(%s)' % can
        for a, b, fx in m.tick: d += '.tick(%d, %d, %s)' % (a, b, fx)
        for i, fxs in m.hit.items():
            for fx in fxs: d += '.hit(%d, %s)' % (i, fx)
        if m.nodef: d += '.noDefault()'
        for fx in (m.start or []): d += '.onStart(%s)' % fx
        for fx in (m.end or []): d += '.onEnd(%s)' % fx
        L.append(d + ';')
    for ent in sorted(REPL): L.append('        replaceBase("%s");' % ent)
    for ent, own in sorted(OWN.items()): L.append('        ownBody("%s", %s);' % (ent, own))
    for ent, fs in DMGS.items():
        for x in fs: L.append('        damage("%s", %s);' % (ent, x))
    for ent, fs in HURTS.items():
        for x in fs: L.append('        onHurt("%s", %s);' % (ent, x))
    for ent, fs in DEATHS.items():
        for x in fs: L.append('        onDeath("%s", %s);' % (ent, x))
    for ent, ps in PASSIVES.items():
        for p in ps: L.append('        passive("%s", %s);' % (ent, p))
    L += ['    }', '}']
    return '\n'.join(L) + '\n'

def rows_java(bone, rr, dur, kind):
    rr = list(rr)
    if rr[0][0] != 0: rr.insert(0, (0, 0, 0, 0))
    if rr[-1][0] != dur: rr.append((dur, 0, 0, 0))
    seen = {}
    for r in rr: seen[r[0]] = r
    rr = [seen[k] for k in sorted(seen)]
    cells = ['k(%sf, %sf, %sf, %sf%s)' % (round(r[0] / dur, 4), r[1], r[2], r[3], (', ' + r[4]) if len(r) > 4 else '') for r in rr]
    return '        %s(b, "%s", %s);' % (kind, bone, ', '.join(cells))

def clips_java():
    L = ['package com.reevil.client.canon;', '', 'import com.reevil.anim.AnimClip;', 'import com.reevil.entity.BioMonster;', 'import net.minecraft.core.registries.BuiltInRegistries;', '', 'import java.util.HashMap;', 'import java.util.Map;', '', 'import static com.reevil.anim.K.*;', '',
         '/** Generated by tools/canon_moves.py: clips for CanonMoves (ids 40+), keyed by entity id. */', 'public final class CanonClips {', '    private CanonClips() {}', '    private static final Map<String, Map<Integer, AnimClip>> CLIPS = new HashMap<>();', '    static {']
    for m in DEFS:
        L.append('        CLIPS.computeIfAbsent("%s", k -> new HashMap<>()).put(%d, c_%s_%d());' % (m.ent, m.id, m.ent, m.id))
    L += ['    }', '    public static AnimClip get(BioMonster e, int id) {', '        Map<Integer, AnimClip> m = CLIPS.get(BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).getPath());', '        return m == null ? null : m.get(id);', '    }']
    seen_ = {}
    for m in DEFS:
        n = m.ent, m.a; seen_[n] = seen_.get(n, -1) + 1; mir, wind, amp, hunch = MANNER.get(m.ent, (0, 1.0, 1.0, 0))   # a second move of the same kind comes from the other side
        c = build(m, 1 if m.name in LEFT else 0 if m.ent in ARMED else (mir + seen_[n]) % 2, wind, amp, hunch)
        pos = c.pop('@pos', {})
        L.append('    private static AnimClip c_%s_%d() {\n        AnimClip.Builder b = AnimClip.create();' % (m.ent, m.id))
        for bone, rr in c.items(): L.append(rows_java(bone, rr, m.dur, 'rot'))
        for bone, rr in pos.items(): L.append(rows_java(bone, rr, m.dur, 'pos'))
        L.append('        return b.build();\n    }')
    L.append('}')
    return '\n'.join(L) + '\n'

def vis_java():
    L = ['package com.reevil.client.canon;', '', 'import com.reevil.entity.BioMonster;', 'import net.minecraft.client.model.geom.ModelPart;', 'import net.minecraft.core.registries.BuiltInRegistries;', '', '/** Generated by tools/canon_moves.py: shows mutation/form parts only while their condition holds; spins propellers. */',
         'public final class CanonVisuals {', '    private CanonVisuals() {}', '    private static ModelPart part(ModelPart root, String path) {', '        ModelPart p = root;', '        for (String s : path.split("/")) { if (!p.hasChild(s)) return null; p = p.getChild(s); }', '        return p;', '    }', '    private static final int[] NONE = {};',
         '    private static int[] hits(BioMonster e, int move) { for (com.reevil.entity.AttackMove m : e.allMoves()) if (m.id == move) return m.hitTicks; return NONE; }',
         '    /** -1 fully wound up, +1 on the hit tick, 0 at rest: every blow of a transformed body draws back, snaps on its hit tick and settles. */',
         '    static float strike(int[] hits, int dur, float t) {', '        if (hits.length == 0) return dur > 0 ? (float) Math.sin(Math.min(1f, t / dur) * Math.PI) : 0f;',
         '        for (int i = 0; i < hits.length; i++) {', '            int h = hits[i], next = i + 1 < hits.length ? hits[i + 1] : dur; float before = i == 0 ? Math.min(h, 14) : Math.min(14f, (h - hits[i - 1]) * 0.6f), after = i + 1 < hits.length ? (next - h) * 0.4f : Math.min(16f, Math.max(1, next - h));',
         '            if (t <= h) { float u = 1f - (h - t) / before; if (u <= 0f) return 0f; return u < 0.7f ? -(float) Math.sin(u / 0.7f * Math.PI / 2) : -1f + 2f * ((u - 0.7f) / 0.3f) * ((u - 0.7f) / 0.3f); }',
         '            if (t < h + after) { float u = (t - h) / after; return (1f - u) * (1f - u); }', '        }', '        return 0f;', '    }',
         '    private static float hit(float st, float up, float down) { return st < 0f ? -st * up : st * down; }',
         '    public static void apply(ModelPart root, BioMonster e, float age, float stride, float walk) {', '        String id = BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).getPath();', '        int mut = e.getMut(), form = e.getForm(), move = e.getMoveId();', '        float tick = e.getMoveTick() + Math.max(0f, Math.min(1f, age - e.tickCount)), prog = e.getMoveDuration() > 0 ? Math.min(1f, tick / e.getMoveDuration()) : 0f;', '        int[] hits = move == 0 ? NONE : hits(e, move); int beat = 0; while (beat < hits.length - 1 && tick > hits[beat]) beat++;', '        float st = move == 0 ? 0f : strike(hits, e.getMoveDuration(), tick);', '        switch (id) {']
    for ent in sorted(set(list(VIS) + list(SPIN) + list(SWING) + list(HOLD) + list(GAIT))):
        L.append('            case "%s" -> {' % ent)
        for pth, expr in VIS.get(ent, []):
            L.append('                { ModelPart p = part(root, "%s"); if (p != null) p.visible = %s; }' % (pth, expr))
        for pth, axis, rate in SPIN.get(ent, []):
            L.append('                { ModelPart p = part(root, "%s"); if (p != null) p.%sRot = age * %sf; }' % (pth, axis, rate))
        for pth, rest, amp, mvs in SWING.get(ent, []):
            ex = ''.join('move == %d ? %sf * (float) Math.abs(Math.sin(prog * Math.PI * %d)) : ' % (m, amp, k) for m, k in sorted(mvs.items()))
            L.append('                { ModelPart p = part(root, "%s"); if (p != null) p.xRot = %sf + (%s0.05f * (float) Math.sin(age * 0.08f)); }' % (pth, rest, ex))
        for pth, rest, held, mvs in HOLD.get(ent, []):
            L.append('                { ModelPart p = part(root, "%s"); if (p != null) p.xRot = net.minecraft.util.Mth.lerp(%s ? Math.min(1, 8 * Math.min(prog, 1 - prog)) : 0, %sf, %sf); }' % (pth, ' || '.join('move == %d' % m for m in mvs), rest, held))
        atk = {}   # (path, axis) -> [(move, up, down, parity)] from ATK
        for root_, mvd in ATK.get(ent, {}).items():
            for mid, d in mvd.items():
                for key_, v in d.items():
                    rel, ax = key_.split(':'); par = '' if '#' not in ax else ax.split('#')[1]; ax = ax.split('#')[0]; up, dn = v if isinstance(v, tuple) else (round(-0.35 * v, 3), v)
                    atk.setdefault((root_ + ('/' + rel if rel else ''), ax), []).append((mid, up, dn, par))
        def term(mid, up, dn, par): return ' + (move == %s%s ? hit(st, %sf, %sf) : 0f)' % (mid, ' && beat %% 2 == %s' % par if par else '', up, dn)
        for pth, ax, rest, ia, ir, wa, ph, mvs in GAIT.get(ent, []):
            ex = ''.join(term(m, round(-0.35 * amp, 3), amp, '') for m, amp in sorted(mvs.items()) if amp and ent not in ATK) + ''.join(term(*q) for q in atk.pop((pth, ax), []))
            L.append('                { ModelPart p = part(root, "%s"); if (p != null) p.%sRot = %sf + %sf * (float) Math.sin(age * %sf + %sf) + %sf * walk * (float) Math.cos(stride + %sf)%s; }' % (pth, ax, rest, ia, ir, ph, wa, ph, ex))
        for (pth, ax), qs in atk.items():
            f_ = ax[1] if ax[0] == 'p' else ax + 'Rot'
            L.append('                { ModelPart p = part(root, "%s"); if (p != null) p.%s = p.getInitialPose().%s%s; }' % (pth, f_, f_, ''.join(term(*q) for q in qs)))
        L.append('            }')
    L += ['            default -> {}', '        }', '    }', '}']
    return '\n'.join(L) + '\n'

if __name__ == '__main__':
    vj = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'canon_vis.json')
    if os.path.exists(vj):
        import json; d = json.load(open(vj)); VIS.update({k: [tuple(x) for x in v] for k, v in d['VIS'].items()}); SPIN.update({k: [tuple(x) for x in v] for k, v in d['SPIN'].items()}); SWING.update({k: [(x[0], x[1], x[2], {int(m): n for m, n in x[3].items()}) for x in v] for k, v in d.get('SWING', {}).items()}); HOLD.update(d.get('HOLD', {})); GAIT.update({k: [tuple(x[:7]) + ({int(m): n for m, n in x[7].items()},) for x in v] for k, v in d.get('GAIT', {}).items()})
    os.makedirs(J + 'client/canon', exist_ok=True)
    open(J + 'entity/CanonData.java', 'w').write(data_java())
    open(J + 'client/canon/CanonClips.java', 'w').write(clips_java())
    open(J + 'client/canon/CanonVisuals.java', 'w').write(vis_java())
    print(len(DEFS), 'moves')
