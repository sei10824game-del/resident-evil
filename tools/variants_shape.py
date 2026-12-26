"""Body-plan audit against the originals (see CANON_NOTES.md): creatures rebuilt on a fitting rig. Overrides the older specs; run last of the variant tools.
Run: python3 tools/variants_shape.py [id ...]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import variants_canon as vc
from variants_canon import spec, A, Z, SPECS, humanoid, vgen, D, HAT, face, fur, cm, BONE
from PIL import ImageOps
R = lambda x, y, z, a, b, c: 'PartPose.offsetAndRotation(%sf, %sf, %sf, %sf, %sf, %sf)' % (x, y, z, a, b, c)
def tone(black, white):
    def fn(im):
        c = ImageOps.colorize(ImageOps.autocontrast(ImageOps.grayscale(im.convert('RGB'))), black=black, white=white).convert('RGBA'); c.putalpha(im.split()[3]); return c
    return fn
def both(path, pose, *cubes):
    """the same part left and right: %s in the path is the side, pose is a function of the sign"""
    return [A(path.replace('%s', n), pose(sg), *[(c[0] if sg > 0 else -c[0] - c[3],) + tuple(c[1:]) for c in cubes]) for n, sg in (('L', 1), ('R', -1))]
def V(*c, n=0.1): return D(c=c, n=n, d='veins', vc=tuple(int(x * 0.62) for x in c))   # quiet veins: only a darker shade of the skin itself
IDS = []; DEF = D(c=(120, 110, 100), n=0.1)
def shape(**kw):
    kw['sty'].setdefault('sk', DEF); IDS.append(kw['id']); cm.VIS.pop(kw['id'], None); cm.SPIN.pop(kw['id'], None); spec(**kw)

# ================================================================== chimera rig: wall-crawling insects
WINGS = ['base/chest/wingL', 'base/chest/wingR']; BLADES = ['base/chest/armL/foreL/bladeL', 'base/chest/armR/foreR/bladeR']
CK = D(c=(104, 92, 70), n=0.12, d='bruise'); CK2 = V(142, 112, 98, n=0.12); CLW = D(c=(206, 190, 150), n=0.08, d='spike'); REDE = D(c=(210, 40, 24), n=0.05)
def insect_limbs(c, c2, claw=10):
    return (both('base/chest/arm%s', lambda s: R(4.8 * s, 0, -5.5, -0.5, 0, -0.3 * s), (-1.2, -1, -1.2, 2.4, 8, 2.4, c)) + both('base/chest/arm%s/fore%s'.replace('fore%s', 'fore%s'), lambda s: R(0, 6.5, 0, 0.1, 0, 0), (-1, 0, -1, 2, 8, 2, c2))
            + both('base/chest/arm%s/fore%s/claw%s', lambda s: R(0, 7.5, 0, -0.95, 0, 0), (-0.8, -1, -1.3, 1.6, claw + 2, 2.6, 'cl'))
            + both('base/chest/limb%s', lambda s: R(4, 2, -3, -0.7, 0.3 * s, -0.7 * s), (-0.7, 0, -0.7, 1.4, 7, 1.4, c)) + both('base/chest/limb%s/clawT%s', lambda s: R(0, 6.4, 0, -0.9, 0, 0), (-0.45, -0.4, -0.6, 0.9, 5, 1.2, 'cl')))
shape(id='drain_deimos', pkg='draindeimos', C='DrainDeimos', ppkg='chimera', pm='ChimeraModel', W=128, H0=128, texfrom=('chimera', tone((34, 28, 20), (160, 144, 112))), clear=WINGS + BLADES,
  sty=D(bd=CK, b2=CK2, cl=CLW, ey=REDE),
  parts=[A('base/chest', R(0, -1, -1, -0.1, 0, 0), (-4.5, -5, -7, 9, 8, 8, 'bd'), (-3.5, -6.2, -6, 7, 2, 7, 'b2')),
         A('base/chest/abdomen', R(0, -2, 0, -0.1, 0, 0), (-5, -5, 0, 10, 10, 6, 'b2'), (-5.6, -5.6, 5, 11.2, 11, 6, 'bd'), (-4.6, -4.6, 10, 9.2, 9, 5, 'b2'), (-2.5, -2.5, 14, 5, 5, 3, 'bd'))]
        + insect_limbs('bd', 'b2') + both('base/chest/neck/head/mand%s', lambda s: R(1.6 * s, 1.8, -4.6, 0.3, -0.35 * s, 0), (-0.6, -0.6, -4.5, 1.2, 1.2, 4.5, 'cl')))
BSK = V(140, 104, 62, n=0.12); BSK2 = V(112, 62, 48, n=0.12)
HD = lambda: ((-2.6, -3, -5, 5.2, 5.6, 5.4, 'bs'), (-2.1, 1.5, -6.2, 4.2, 1.8, 3.4, 'b2'), (-3, -2.4, -4.6, 1.6, 1.9, 1.9, 'ey'), (1.4, -2.4, -4.6, 1.6, 1.9, 1.9, 'ey'))
shape(id='brain_sucker', pkg='brainsucker', C='BrainSucker', ppkg='chimera', pm='ChimeraModel', W=128, H0=128, texfrom=('chimera', tone((36, 18, 12), (196, 150, 92))),
  clear=WINGS + BLADES + ['base/chest/neck/head/eyeL', 'base/chest/neck/head/eyeR'], sty=D(bs=BSK, b2=BSK2, cl=CLW, ey=REDE),
  parts=[A('base/chest', R(0, -1, -1, -0.1, 0, 0), (-5.5, -5, -7, 11, 8, 8, 'bs'), (-4, -6, -5, 8, 2, 6, 'b2')), A('base/chest/abdomen', R(0, -2, 0, -0.2, 0, 0), (-5, -4, 0, 10, 9, 7, 'b2'), (-4.2, -3.6, 6, 8.4, 8, 5, 'bs'), (-2.8, -2.6, 10, 5.6, 5.6, 4, 'b2')),
         A('base/chest/neck/head', R(-3.1, 0, -2.6, 0.25, 0.3, 0), *HD()), A('base/chest/neck/headTwin', R(3.1, 0.4, -2.6, 0.3, -0.3, 0), *HD())] + insect_limbs('bs', 'b2', 8))
NV = D(c=(112, 94, 66), n=0.12, d='bruise'); NV2 = V(142, 122, 88); NW = D(c=(150, 156, 150), n=0.06); NEY = D(c=(210, 190, 60), n=0.05)
shape(id='novistador', pkg='novistador', C='Novistador', ppkg='chimera', pm='ChimeraModel', W=128, H0=128, texfrom=('chimera', tone((34, 26, 16), (168, 146, 108))), clear=BLADES + ['base/chest/neck/head/eyeL', 'base/chest/neck/head/eyeR'],
  sty=D(nv=NV, n2=NV2, cl=CLW, w=NW, ey=NEY),
  parts=[A('base', 'PartPose.offset(0, 8, 0)'), A('base/chest', R(0, -3, 0.5, -1.0, 0, 0), (-3.6, -4.4, -8, 7.2, 6.8, 9, 'nv'), (-2.6, 1.4, -7, 5.2, 1.6, 7, 'n2')), A('base/chest/abdomen', R(0, -1.2, 0.4, -0.25, 0, 0), (-2.8, -2.6, 0, 5.6, 5.4, 6, 'n2'), (-2.3, -2.2, 5, 4.6, 4.6, 5, 'nv'), (-1.4, -1.4, 9, 2.8, 2.8, 5, 'n2')),
         A('base/chest/neck', R(0, -0.6, -8, 0.7, 0, 0), (-1.6, -1.6, -3, 3.2, 3.4, 3.8, 'nv')),
         A('base/chest/neck/head', R(0, 0, -2.6, 0.45, 0, 0), (-2.5, -2.8, -4.6, 5, 5, 5, 'nv'), (-1.7, 0.6, -5.8, 3.4, 1.8, 2.6, 'n2'), (-3, -2, -3.8, 1.3, 2, 2.2, 'ey'), (1.7, -2, -3.8, 1.3, 2, 2.2, 'ey'))]
        + both('base/chest/wing%s', lambda s: R(2 * s, -4, -4.6, 0.35, 0.75 * s, -0.25 * s), (0, -0.4, -2, 4.6, 0.8, 16, 'w')) + both('base/chest/wingB%s', lambda s: R(2 * s, -4, -2.6, -0.1, 0.45 * s, -0.2 * s), (0, -0.4, -2, 4, 0.8, 14, 'w'))
        + both('base/chest/neck/head/ant%s', lambda s: R(1 * s, -2.6, -4, -0.9, -0.3 * s, 0), (-0.25, -0.25, -8, 0.5, 0.5, 8, 'nv'))
        + both('base/chest/arm%s', lambda s: R(4.2 * s, -0.5, -6, 0.35, 0, -0.35 * s), (-1.1, -1, -1.1, 2.2, 8, 2.2, 'nv')) + both('base/chest/arm%s/fore%s', lambda s: R(0, 6.6, 0, -0.75, 0, 0), (-0.95, 0, -0.95, 1.9, 8, 1.9, 'n2'))
        + both('base/chest/arm%s/fore%s/claw%s', lambda s: R(0, 7.4, 0, -0.35, 0, 0), (-1.1, -0.4, -0.9, 2.2, 2.4, 1.8, 'nv'), (-1.2, 1.6, -1, 0.7, 4.4, 0.9, 'cl'), (0.5, 1.6, -1, 0.7, 4.4, 0.9, 'cl'))
        + both('base/chest/limb%s', lambda s: R(3 * s, -3.6, -6.6, -2.3, 0, -0.5 * s), (-0.8, 0, -0.8, 1.6, 7.5, 1.6, 'nv')) + both('base/chest/limb%s/limbF%s', lambda s: R(0, 7, 0, -1.1, 0, 0), (-0.8, 0, -1.2, 1.6, 8, 2.4, 'n2'), (-0.4, 7, -1, 0.8, 3, 0.9, 'cl'))
        + both('base/thigh%s', lambda s: R(2.4 * s, 1, 1.5, -0.55, 0, -0.18 * s), (-1.1, -0.5, -1.1, 2.2, 8.5, 2.2, 'nv')) + both('base/thigh%s/shin%s', lambda s: R(0, 7.6, 0, 1.0, 0, 0.12 * s), (-0.9, 0, -0.9, 1.8, 8.4, 1.8, 'n2')) + both('base/thigh%s/shin%s/tars%s', lambda s: R(0, 8, 0, -0.45, 0, 0), (-0.8, 0, -2.6, 1.6, 1, 3.6, 'nv')))

# ================================================================== hunter rig: Hunter Gamma ("frogger")
GS = V(70, 108, 100, n=0.08); GB = D(c=(140, 156, 132), n=0.08); GM = V(150, 60, 66, n=0.1); GC = D(c=(214, 208, 180), n=0.06, d='spike')
shape(id='hunter_gamma', pkg='huntergamma', C='HunterGamma', ppkg='hunter', pm='HunterModel', W=128, H0=128, texfrom=('hunter', tone((16, 32, 34), (116, 158, 144))),
  clear=['base/hips/tail', 'base/hips/tail/tail2'], sty=D(g=GS, b=GB, m=GM, c=GC),
  parts=[A('base/hips', 'PartPose.offset(0, -4.5f, 0)', (-5.5, -2, -4, 11, 6, 8, 'g')), A('base/hips/chest', R(0, -1, 0, 0.75, 0, 0), (-7, -12, -5, 14, 13, 10, 'g'), (-5.5, -11, -6, 11, 11, 2, 'b')),
         A('base/hips/chest/neck', R(0, -11, -1, -0.45, 0, 0), (-5, -4, -4, 10, 6, 8, 'g')),
         A('base/hips/chest/neck/head', R(0, -2.5, -1, -0.3, 0, 0), (-6.5, -4.5, -9, 13, 5.5, 11, 'g'), (-5.5, 0.4, -8.4, 11, 1, 9, 'm')),
         A('base/hips/chest/neck/head/jaw', R(0, 1, 0, 0.22, 0, 0), (-6, 0, -8.6, 12, 3, 10, 'b'), (-5, -0.6, -8, 10, 1, 8, 'm'))])

# ================================================================== licker rig: Quick Molded on all fours
QM = D(c=(20, 22, 22), n=0.14, d='bruise'); QM2 = V(36, 38, 36, n=0.12); QT = D(c=(206, 200, 176), n=0.06)
HP = 'base/torso/neck1/neck2/head'
shape(id='quick_molded', pkg='quickmolded', C='QuickMolded', ppkg='licker', pm='LickerModel', W=128, H0=64, texfrom=('licker', tone((8, 10, 10), (56, 58, 54))),
  clear=[HP + '/jaw' + ''.join('/t%d' % j for j in range(1, k + 1)) for k in range(1, 7)], sty=D(q=QM, q2=QM2, t=QT),
  parts=[A(HP, R(0, 0, -4, 0.15, 0, 0), (-3, -4, -6, 6, 6, 7, 'q'), (-2.6, 1.2, -6.4, 5.2, 0.9, 1, 't'), (-3.4, -4.6, -3, 6.8, 3, 4, 'q2')),
         A(HP + '/jaw', R(0, 2, -1, 0.2, 0, 0), (-2.6, 0, -5.2, 5.2, 1.6, 6, 'q2'), (-2.3, -0.8, -5, 4.6, 0.9, 1, 't')),
         *both('base/torso/arm%s/fore%s/hand%s', lambda s: R(0, 8, 0, 0.5, 0, 0), (-1.8, 0, -2, 3.6, 2.2, 4, 'q2'), (-1.7, 0.2, -5, 1.1, 1.6, 4, 'q'), (-0.55, 0.2, -5.6, 1.1, 1.6, 4.4, 'q'), (0.6, 0.2, -5, 1.1, 1.6, 4, 'q')),
         A('base/torso/ridge', Z, (-2, -5.4, -9, 4, 2, 9, 'q2'), (-4.6, -4, -9.5, 3, 4, 5, 'q'), (1.8, -4.4, -8, 3, 4, 4, 'q'))])

# ================================================================== Mr. X rig: upright giants
RS = D(c=(126, 66, 26), n=0.14, d='bruise'); RS2 = V(166, 98, 42); RSC = V(222, 200, 150, n=0.08); RB = D(c=(74, 36, 18), n=0.12); RBL = D(c=(196, 150, 84), n=0.08, d='spike')
shape(id='reaper', pkg='reaper', C='Reaper', ppkg='mrx', pm='MrXModel', W=128, H0=64, clear=HAT, sty=D(s=RS, s2=RS2, sac=RSC, bk=RB, bl=RBL, ey=REDE),
  parts=[p for p in humanoid(hips=[(-3.6, -2, -2.6, 7.2, 4.6, 5.2, 's2'), (-3, 1.6, -2.8, 6, 3.4, 4.6, 'sac'), (-2.2, 4.4, -2.6, 4.4, 3, 3.8, 's2'), (-1.4, 6.8, -2.2, 2.8, 2.6, 2.8, 's')], torso=[(-4.4, -10.5, -3, 8.8, 11, 5.8, 's'), (-2.8, -9, -3.9, 5.6, 3.4, 1.6, 's2'), (-2.4, -5.2, -3.9, 4.8, 3.4, 1.8, 'sac')], neck=[(-1.8, -2, -2, 3.6, 3, 4, 's')],
    head=[(-2.8, -4.6, -5, 5.6, 4.8, 6, 's'), (-3.4, -4, -4.4, 1.6, 2, 2.4, 'ey'), (1.8, -4, -4.4, 1.6, 2, 2.4, 'ey')], arm=[], fore=[], hand=[],
    thigh=[(-2, 0, -2, 4, 7.4, 4, 's')], shin=[(-1.5, 0, -1.5, 3, 7.4, 3, 's2')], foot=[(-1.5, 0, -4.6, 3, 2, 6.4, 's')]) if '/arm' not in p['path']]
   + both('base/torso/arm%s', lambda s: R(5.6 * s, -9, -0.5, -0.5, 0, -0.55 * s), (-1.6, -1, -1.6, 3.2, 10.5, 3.2, 's')) + both('base/torso/arm%s/fore%s', lambda s: R(0, 9, 0, -1.55, 0, 0.25 * s), (-1.4, 0, -1.4, 2.8, 9.5, 2.8, 's2')) + both('base/torso/arm%s/fore%s/hand%s', lambda s: R(0, 9, 0, 0.5, 0, 0), (-1.3, 0, -1.3, 2.6, 2, 2.6, 's'))
   + both('base/torso/arm%s/fore%s/hand%s/claw%s', lambda s: R(0, 1.2, 0, 1.75, 0, 0), (-0.8, -1, -1.6, 1.6, 12, 3, 'bl'), (-0.6, 10, -0.4, 1.2, 5, 2.4, 'bl'), (-0.4, 1.5, -2.8, 0.8, 1.4, 1.6, 'bl'), (-0.4, 4.5, -2.8, 0.8, 1.4, 1.6, 'bl'), (-0.4, 7.5, -2.6, 0.8, 1.4, 1.6, 'bl'))
   + [A('base/torso/elytra', R(0, -10, 3, 0.16, 0, 0), (-5.2, -1.5, 0, 5, 20, 1.8, 'bk'), (0.2, -1.5, 0, 5, 20, 1.8, 'bk'), (-4, -2.6, -4.5, 8, 2.6, 6, 'bk'))]
   + both('base/torso/limb%s', lambda s: R(4 * s, -4, -1.6, -0.75, 0, -0.75 * s), (-1, 0, -1, 2, 7, 2, 's2')) + both('base/torso/limb%s/limbF%s', lambda s: R(0, 6.4, 0, -0.7, 0, 0.3 * s), (-0.8, 0, -0.8, 1.6, 7, 1.6, 's'), (-0.4, 6, -0.9, 0.8, 4, 1.2, 'bl'))
   + both('base/torso/neck/head/ant%s', lambda s: R(1.4 * s, -4.4, -3.6, -1.15, -0.35 * s, 0), (-0.25, -0.25, -13, 0.5, 0.5, 13, 'bk')) + both('base/torso/neck/head/mand%s', lambda s: R(1.4 * s, -0.4, -4.8, 0.3, -0.3 * s, 0), (-0.5, -0.5, -3, 1, 1, 3, 'bl')))

NS = V(128, 66, 54, n=0.14); NSH = D(c=(94, 74, 60), n=0.14, d='bruise'); NSP = D(c=(176, 158, 104), n=0.08, d='spike'); NFL = V(168, 62, 58, n=0.12); NM = D(c=(60, 20, 24), d='mouth')
def napad_arm():
    return dict(arm=[(-3.4, -1, -3.4, 6.8, 10, 6.8, 'sk'), (-3.9, -1.6, -3.9, 7.8, 5, 7.8, 'sh')], fore=[(-3.6, 0, -3.6, 7.2, 10, 7.2, 'sk'), (-4.1, 2, -4.1, 8.2, 7, 8.2, 'sh')], hand=[(-3.4, 0, -3.4, 6.8, 5.5, 6.8, 'sk')])
shape(id='napad', pkg='napad', C='Napad', ppkg='mrx', pm='MrXModel', W=128, H0=64, clear=HAT, sty=D(sk=NS, sh=NSH, sp=NSP, fl=NFL, m=NM, ey=D(c=(230, 180, 60), n=0.05)),
  parts=[p for p in humanoid(hips=[(-5.5, -2, -3.5, 11, 5, 7, 'sk')], torso=[(-7, -12, -4.5, 14, 13, 9, 'sk'), (-7.8, -13.4, -5.2, 15.6, 6, 7, 'sh'), (-5, -6.4, -5.2, 10, 5.4, 2, 'sh')], neck=[(-3, -1.5, -3.5, 6, 3, 5, 'sk')],
    head=[(-3.2, -4.6, -5.4, 6.4, 5.4, 6.4, 'sk'), (-3.6, -5.6, -5, 7.2, 2.6, 6.6, 'sh'), (-2.6, -0.8, -5.9, 5.2, 1.6, 1.4, 'm'), (-2.4, -2.7, -5.8, 1.2, 0.9, 0.8, 'ey'), (1.2, -2.7, -5.8, 1.2, 0.9, 0.8, 'ey')],
    thigh=[(-3, 0, -3, 6, 7, 6, 'sk')], shin=[(-2.8, 0, -2.8, 5.6, 7, 5.6, 'sh')], foot=[(-3.2, 0, -5.4, 6.4, 2, 8.6, 'sk')], **napad_arm()) if p['path'] not in ('base/torso', 'base/torso/neck') and '/arm' not in p['path'][:16]]
   + [A('base/torso', R(0, -1.5, 0, 0.32, 0, 0), (-7, -12, -4.5, 14, 13, 9, 'sk'), (-7.8, -13.4, -5.2, 15.6, 6, 7, 'sh'), (-5, -6.4, -5.2, 10, 5.4, 2, 'sh')), A('base/torso/neck', R(0, -11, -3, -0.3, 0, 0), (-3, -1.5, -3.5, 6, 3, 5, 'sk')),
      A('base/torso/backflesh', Z, (-4.6, -11, 3.6, 9.2, 10, 2.2, 'fl'))]
   + both('base/torso/arm%s', lambda s: R(9.6 * s, -9.5, -0.5, -0.32, 0, -0.10 * s), *napad_arm()['arm']) + both('base/torso/arm%s/fore%s', lambda s: R(0, 9, 0, -0.25, 0, 0), *napad_arm()['fore']) + both('base/torso/arm%s/fore%s/hand%s', lambda s: 'PartPose.offset(0, 9.5f, 0)', *napad_arm()['hand'])
   + both('base/torso/arm%s/spikes%s', lambda s: Z, (1.5, -5.5, -2.4, 1.8, 5, 1.8, 'sp'), (3.6, -3.6, 0.4, 1.6, 4, 1.6, 'sp')) + both('base/torso/arm%s/fore%s/spikesF%s', lambda s: Z, (3.6, 3, -1, 3.4, 1.6, 1.6, 'sp'), (3.6, 6, 0.6, 2.8, 1.4, 1.4, 'sp'))
   + [A('base/torso/spikesB', Z, (-7, -19, 0, 2.6, 8, 2.6, 'sp'), (4.8, -18, 0, 2.6, 7, 2.6, 'sp'), (-3, -22, 1, 2.8, 11, 2.8, 'sp'), (1.6, -20, 1, 2.6, 9, 2.6, 'sp'))])

HS = V(168, 160, 154, n=0.08); HS2 = V(142, 130, 126); HT = V(112, 100, 102); HE = D(c=(240, 140, 50), n=0.08, d='veins', vc=(255, 210, 120)); HM = D(c=(70, 24, 30), d='mouth')
def tent(n, x, z, rx, ry, l):   # train of tentacles instead of legs
    p = 'base/tent' + n
    return [A(p, R(x, 1, z, rx, ry, 0), (-1.8, 0, -1.8, 3.6, 8, 3.6, 'tn')), A(p + '/tentM' + n, R(0, 7.5, 0, 0.45, 0, 0), (-1.4, 0, -1.4, 2.8, l, 2.8, 'tn')), A(p + '/tentM' + n + '/tentE' + n, R(0, l - 0.5, 0, 0.35, 0, 0), (-0.9, 0, -0.9, 1.8, l, 1.8, 'tn'))]
TENTS = [('A', 3.6, 0, 0.35, 0.9, 7), ('B', -3.6, 0, 0.35, -0.9, 7), ('C', 3, 3, 0.55, 0.45, 9), ('D', -3, 3, 0.55, -0.45, 9), ('E', 1.2, 4, 0.75, 0.15, 10), ('F', -1.2, 4, 0.75, -0.15, 10)]
hz = humanoid(hips=[(-4.4, -2, -3.4, 8.8, 7, 7.4, 'h2'), (-3.6, 2, -1, 7.2, 6, 8, 'tn')], torso=[], neck=[], head=[(-2.9, -6.4, -3.6, 5.8, 6.8, 6.4, 'h'), (-1.9, -1.8, -4.2, 3.8, 1.8, 1.2, 'm'), (-2.1, -4.4, -3.9, 1.3, 1.1, 0.8, 'm'), (0.8, -4.4, -3.9, 1.3, 1.1, 0.8, 'm')],
  arm=[], fore=[], hand=[], thigh=[(-2, 0, -2, 4, 7, 4, 'tn')], shin=[(-1.4, 0, -1.4, 2.8, 7, 2.8, 'tn')], foot=[(-1, 0, -2.6, 2, 1.4, 3.6, 'tn')])
shape(id='haos', pkg='haos', C='Haos', ppkg='mrx', pm='MrXModel', W=128, H0=64, clear=HAT, sty=D(h=HS, h2=HS2, tn=HT, e=HE, m=HM),
  parts=[p for p in hz if p['path'] not in ('base/torso',) and '/arm' not in p['path']]
   + [A('base/torso', R(0, -1.5, 0, 0.42, 0, 0), (-5.6, -11, -3.6, 11.2, 12, 7.2, 'h'), (-3.2, -6.4, -4.3, 6.4, 5.6, 1.6, 'e')), A('base/torso/neck', R(0, -10, -1, -0.12, 0, 0), (-1.9, -6.4, -2, 3.8, 8, 4, 'h')), A('base/torso/neck/head', R(0, -5.6, -0.6, -0.12, 0, 0), *hz[2]['cubes'])]
   + both('base/torso/arm%s', lambda s: R(6.4 * s, -8.6, -1, -0.75, 0, -0.12 * s), (-2.4, -1, -2.4, 4.8, 11, 4.8, 'h')) + both('base/torso/arm%s/fore%s', lambda s: R(0, 9.4, 0, -0.35, 0, 0), (-2.3, 0, -2.3, 4.6, 11, 4.6, 'h2')) + both('base/torso/arm%s/fore%s/hand%s', lambda s: R(0, 10.4, 0, -0.25, 0, 0), (-3, 0, -2.4, 6, 6, 4.8, 'h'))
   + both('base/torso/arm%s/fore%s/hand%s/digits%s', lambda s: R(0, 5, 0, -0.7, 0, 0), (-3, 0, -0.9, 1.35, 5.5, 1.5, 'h2'), (-1.4, 0, -0.9, 1.35, 6.4, 1.5, 'h2'), (0.2, 0, -0.9, 1.35, 6.2, 1.5, 'h2'), (1.8, 0, -0.9, 1.35, 5.2, 1.5, 'h2'))
   + both('base/torso/limbA%s', lambda s: R(4.6 * s, -9, 2.4, 2.1, 0.35 * s, 0), (-1.7, 0, -1.7, 3.4, 9, 3.4, 'h2')) + both('base/torso/limbA%s/limbAF%s', lambda s: R(0, 8.4, 0, -1.25, 0, 0), (-1.4, 0, -1.4, 2.8, 9, 2.8, 'h')) + both('base/torso/limbA%s/limbAF%s/limbAE%s', lambda s: R(0, 8.4, 0, -0.95, 0, 0), (-1, 0, -1, 2, 8, 2, 'h2'))
   + both('base/torso/limbB%s', lambda s: R(4.8 * s, -3, 2, 1.1, 0.75 * s, 0), (-1.4, 0, -1.4, 2.8, 8, 2.8, 'h2')) + both('base/torso/limbB%s/limbBF%s', lambda s: R(0, 7.4, 0, -0.9, 0, 0), (-1.1, 0, -1.1, 2.2, 8, 2.2, 'h'))
   + [q for t in TENTS for q in tent(*t)])
cm.SWING['haos'] = [('base/tent' + t[0], t[3], 0.3, {}) for t in TENTS]

UB = V(16, 12, 16, n=0.14); UB2 = V(40, 26, 36, n=0.14); UC = V(240, 150, 40, n=0.08)
shape(id='uroboros', pkg='uroboros', C='Uroboros', ppkg='mrx', pm='MrXModel', W=128, H0=64, clear=HAT, sty=D(k=UB, k2=UB2, c=UC),
  parts=[p for p in humanoid(hips=[(-6, -3, -4.5, 12, 8, 9, 'k')], torso=[(-7.5, -13, -5.5, 15, 14, 11, 'k'), (-9.5, -12, -4, 6, 8, 8, 'k2'), (3, -14, -4.5, 7, 8, 9, 'k2'), (-3.6, -8.6, -6.6, 4.4, 4.4, 2.4, 'c'), (2, -4.4, -6.2, 3, 3, 2, 'c'), (-1.8, -12, 4.6, 4, 4, 2.4, 'c')], neck=[(-3.5, -2, -3.5, 7, 3, 7, 'k2')],
    head=[(-3.4, -5, -3.8, 6.8, 6, 6.8, 'k'), (-1.4, -3.4, -4.6, 2.8, 2.6, 1.6, 'c')], arm=[], fore=[], hand=[], thigh=[(-3.4, 0, -3.4, 6.8, 7, 6.8, 'k')], shin=[(-3.2, 0, -3.2, 6.4, 7, 6.4, 'k2')], foot=[(-3.8, 0, -5.4, 7.6, 2.4, 9, 'k')]) if '/arm' not in p['path']]
   + [A('base/torso/armR', R(-9.5, -9.5, 0, 0, 0, 0.12), (-5, -3, -5, 10, 13, 10, 'k'), (-6.4, 2, -1.6, 3, 3, 3, 'c')), A('base/torso/armR/foreR', R(0, 9, 0, -0.25, 0, 0), (-5.6, 0, -5.6, 11.2, 11, 11.2, 'k2'), (-2, 4, -6.8, 4, 4, 2.4, 'c')),
      A('base/torso/armR/foreR/handR', 'PartPose.offset(0, 10, 0)', (-6, 0, -6, 12, 6, 12, 'k')),
      A('base/torso/armL', R(8.4, -9, 0, 0, 0, -0.1), (-2.4, 0, -2.4, 4.8, 10, 4.8, 'k2')), A('base/torso/armL/foreL', R(0, 9, 0, -0.25, 0, 0), (-1.9, 0, -1.9, 3.8, 10, 3.8, 'k')), A('base/torso/armL/foreL/handL', 'PartPose.offset(0, 9, 0)', (-1.4, 0, -1.4, 2.8, 8, 2.8, 'k2'))]
   + [A('base/torso/tentS' + n, R(x, y, z, a, b, 0), (-1.2, 0, -1.2, 2.4, 9, 2.4, 'k2')) for n, x, y, z, a, b in (('a', 5, -13, 2, 2.6, 0.5), ('b', -4, -13, 3, 2.4, -0.4), ('c', 0, -14, 0, 3.0, 0), ('d', 7, -6, 3, 1.5, 0.9), ('e', -5, -4, 4, 1.2, -0.5))]
   + [q for t in TENTS[:4] for q in tent(*t)] + [A('base/torso/mutSpikes', Z, (-9, -18, -2, 2.4, 7, 2.4, 'k2'), (6, -19, -1, 2.4, 7, 2.4, 'k2'), (-2, -20, 1, 2.6, 8, 2.6, 'k2'))])
for q in SPECS['uroboros']['parts']:
    q['cubes'] = [tuple(c[:6]) + ('k2' if c[6] == 'tn' else c[6],) for c in q['cubes']]
cm.VIS['uroboros'] = [('base/torso/mutSpikes', 'mut >= 1')]
cm.SWING['uroboros'] = [('base/tent' + t[0], t[3], 0.3, {}) for t in TENTS[:4]]

# ================================================================== zombie rig: naked regenerating bodies
from variants_char import hum, rebuild, P
ZC = 'body/waist/chest'; ZH = ZC + '/neck/head'
TTH = D(c=(196, 186, 160), n=0.06); MTH = D(c=(58, 20, 24), n=0.1)
shape(id='regenerador', pkg='regenerador', C='Regenerador', ppkg='zombie', pm='ZombieModel', W=128, H0=64, texfrom=('zombie_labcoat', tone((58, 66, 74), (164, 172, 178))), sty=D(m=MTH, t=TTH, s=V(118, 126, 134)),
  parts=[A(ZH + '/maw', Z, (-2.4, -1.9, -4.5, 4.8, 2.2, 0.9, 'm'), (-2.2, -1.8, -4.8, 0.7, 1, 0.6, 't'), (-1, -1.8, -4.8, 0.7, 1.2, 0.6, 't'), (0.3, -1.8, -4.8, 0.7, 1.2, 0.6, 't'), (1.5, -1.8, -4.8, 0.7, 1, 0.6, 't')), A(ZC + '/folds', Z, (-4.2, 1, -2.9, 8.4, 4, 5.8, 's'))])
shape(id='pale_head', pkg='palehead', C='PaleHead', ppkg='zombie', pm='ZombieModel', W=128, H0=64, texfrom=('zombie_labcoat', tone((92, 66, 60), (210, 178, 166))), sty=D(m=MTH, t=TTH, s=V(186, 150, 138)),
  parts=[A(ZH + '/capDome', Z, (-4, -7.6, -3.8, 8, 3, 8.2, 's')), A(ZH + '/fangs', Z, (-2.2, -1, -4.7, 0.8, 1.4, 0.7, 't'), (1.4, -1, -4.7, 0.8, 1.4, 0.7, 't'))])
import random
rr = random.Random(5)
def quills(path, n, box, tag, l=(8, 13)):   # long thin spikes standing out of a body box in every direction
    out = []; x, y, z, w, h, d = box
    for i in range(n):
        side = rr.choice((0, 0, 1, 2, 3)); px, py, pz = x + rr.random() * w, y + rr.random() * h, z + rr.random() * d
        ax = {0: (rr.uniform(-1.9, -1.2), 0), 1: (rr.uniform(1.2, 1.9), 0), 2: (rr.uniform(-0.4, 0.4), rr.uniform(-1.9, -1.3)), 3: (rr.uniform(-0.4, 0.4), rr.uniform(1.3, 1.9))}[side]
        px, pz = (px, z) if side == 0 else (px, z + d) if side == 1 else (x + w, pz) if side == 2 else (x, pz)
        out.append(A('%s/spike%s%d' % (path, tag, i), R(px, py, pz, ax[0], 0, ax[1]), (-0.3, -0.5, -0.3, 0.6, rr.randint(*l), 0.6, 'q')))
    return out
shape(id='iron_maiden', pkg='ironmaiden', C='IronMaiden', ppkg='zombie', pm='ZombieModel', W=128, H0=64, texfrom=('zombie_labcoat', tone((62, 52, 46), (170, 152, 138))), sty=D(m=MTH, t=TTH, q=D(c=(150, 132, 112), n=0.1, d='spike'), s=V(128, 108, 96)),
  parts=[A(ZH + '/maw', Z, (-2.4, -1.9, -4.5, 4.8, 2.2, 0.9, 'm'), (-2, -1.8, -4.8, 0.7, 1, 0.6, 't'), (-0.4, -1.8, -4.8, 0.7, 1.2, 0.6, 't'), (1.3, -1.8, -4.8, 0.7, 1, 0.6, 't'))]
   + quills(ZC, 16, (-4.5, -5.5, -2.5, 9, 6, 5), 'c') + quills('body/waist', 8, (-4, -6, -2, 8, 6, 4), 'w') + quills(ZH, 5, (-3.5, -6, -3.5, 7, 4, 7), 'h', (5, 8))
   + [q for s in ('left', 'right') for q in quills('body/%sThigh' % s, 4, (-2, 0.5, -2, 4, 5, 4), s[0] + 't') + quills('body/%sThigh/%sShin' % (s, s), 3, (-2, 0, -2, 4, 5, 4), s[0] + 's', (6, 9)) + quills(ZC + '/%sArm' % s, 3, (-1.5, 0, -1.5, 3, 4, 3), s[0] + 'a', (6, 10)) + quills(ZC + '/%sArm/%sForearm' % (s, s), 4, (-1.5, 0, -1.5, 3, 5, 3), s[0] + 'f', (6, 10))])

# ================================================================== Sturm: legs under an aircraft engine, no head, no arms
EN = D(c=(44, 46, 50), n=0.14, d='bruise'); EN2 = D(c=(84, 86, 90), n=0.1); PBL = D(c=(58, 60, 62), n=0.06); PIPE = D(c=(120, 108, 92), n=0.1); TRS = D(c=(92, 94, 82), n=0.1); BLT = D(c=(48, 40, 34), n=0.08); EXH = D(c=(236, 110, 40), n=0.05)
def cyl(n, sg, ang): return A('base/torso/gearC%s%d' % ('L' if sg > 0 else 'R', n), R(4.6 * sg, -9 + 1.2 * n, -0.5, 0, 0, ang * sg), (0 if sg > 0 else -6, -2, -2.2, 6, 4, 4.4, 'e2'), (5.4 if sg > 0 else -7, -1.3, -1.4, 1.6, 2.6, 2.8, 'pp'))
shape(id='sturm', pkg='sturm', C='Sturm', ppkg='mrx', pm='MrXModel', W=128, H0=64, clear=HAT, sty=D(en=EN, e2=EN2, bl=PBL, pp=PIPE, tr=TRS, bt=BLT, ex=EXH),
  parts=[p for p in humanoid(hips=[(-4.6, -2, -2.6, 9.2, 4.5, 5.2, 'tr'), (-4.9, -2.6, -2.9, 9.8, 1.6, 5.8, 'bt')], torso=[(-6, -15, -5, 12, 14.5, 10, 'en'), (-3.4, -18, -3, 6.8, 4, 6, 'e2'), (-1.8, -9, 4.6, 3.6, 4, 1.4, 'ex')], neck=[], head=[], arm=[], fore=[], hand=[],
      thigh=[(-2.6, 0, -2.6, 5.2, 7, 5.2, 'tr')], shin=[(-2.3, 0, -2.3, 4.6, 7, 4.6, 'bt'), (-2.5, 0, -2.9, 5, 3.6, 1.2, 'en')], foot=[(-2.5, 0, -5, 5, 2, 7, 'bt')])]
   + [cyl(0, 1, -0.5), cyl(0, -1, -0.5), cyl(3, 1, 0.1), cyl(3, -1, 0.1), cyl(6, 1, 0.6), cyl(6, -1, 0.6), A('base/torso/gearP', Z, (-5.4, -13, 4.6, 2, 13, 2, 'pp'), (3.4, -13, 4.6, 2, 13, 2, 'pp'), (-1, -17, 3.4, 2, 9, 2, 'pp')),
      A('base/torso/prop', 'PartPose.offset(0, -9, -5.6)', (-2.4, -2.4, -2.4, 4.8, 4.8, 3.4, 'e2'), (-1.2, -1.2, -4, 2.4, 2.4, 2, 'pp'))]
   + [A('base/torso/prop/blade%d' % k, R(0, 0, -1, 0, 0.35, 2.0944 * k), (-1.5, -18, -0.3, 3, 17, 0.7, 'bl')) for k in range(3)])
cm.SPIN['sturm'] = [('base/torso/prop', 'z', 0.9)]

# ================================================================== Grave Digger: worm with a round, many-toothed maw
GW = V(104, 52, 38, n=0.14); GW2 = D(c=(72, 34, 26), n=0.14, d='bruise'); GTH = D(c=(222, 206, 170), n=0.06, d='spike'); GMW = D(c=(66, 12, 14), n=0.12)
YH = 'body/neck1/neck2/neck3/head'
def ring(n, r, l, sz, tag, z, tilt):
    import math
    return [A('%s/fang%s%d' % (YH, tag, k), R(round(r * math.cos(2 * math.pi * k / n), 2), round(-1 + r * 0.86 * math.sin(2 * math.pi * k / n), 2), z, 0, 0, round(2 * math.pi * k / n + math.pi / 2, 3)), (-sz / 2, 0, -sz / 2, sz, l, sz, 't')) for k in range(n)]
shape(id='grave_digger', pkg='gravedigger', C='GraveDigger', ppkg='yawn', pm='YawnModel', W=256, H0=64, texfrom=('yawn', tone((34, 14, 10), (150, 82, 58))),
  clear=[YH + x for x in ('/fangL', '/fangR', '/jaw', '/jaw/tongue', '/jaw/tongue/tongueTip')], sty=D(w=GW, w2=GW2, t=GTH, m=GMW),
  parts=[A(YH, 'PartPose.offset(0, 1, -8)', (-6, -6.6, -8.4, 12, 11.4, 11, 'w'), (-4.6, -5.6, -9.4, 9.2, 9.2, 1.6, 'm'))] + ring(12, 4.4, 2.6, 0.8, 'a', -9.6, 0) + ring(8, 2.6, 1.6, 0.6, 'b', -9.4, 0)
   + [A('%s/mand%s' % (YH, n), R(x, y, -8.4, a, b, 0), (-0.8, -0.8, -7, 1.6, 1.6, 7, 't')) for n, x, y, a, b in (('A', 5.2, -5, 0.35, 0.45), ('B', -5.2, -5, 0.35, -0.45), ('C', 5.2, 3.4, -0.35, 0.45), ('D', -5.2, 3.4, -0.35, -0.45))]
   + [A('body/ringsW', Z, (-6.6, -5.8, -3, 13.2, 11, 2.4, 'w2'), (-6.6, -5.8, 1, 13.2, 11, 2.4, 'w2'))])

# ================================================================== Blade Molded: the right arm is a mass of curved blades
MB = D(c=(18, 20, 22), n=0.14, d='bruise'); MBB = D(c=(44, 48, 50), n=0.1, d='spike'); MBV = V(30, 32, 32)
shape(id='blade_molded', pkg='blademolded', C='BladeMolded', ppkg='ganado', pm='GanadoModel', W=128, H0=64, sty=D(m=MB, b=MBB, v=MBV),
  parts=[A('base/torso/armR', R(-5.8, -9.4, 0, 0, 0, 0.18), (-2.8, -1.6, -2.8, 5.6, 11, 5.6, 'm'), (-3.6, -2.6, -3, 6, 5, 6, 'v')), A('base/torso/armR/foreR', R(0, 8.6, 0, -0.35, 0, 0), (-2.6, 0, -2.6, 5.2, 8, 5.2, 'v'), (-2, 6, -2, 4, 5, 4, 'm')),
         A('base/torso/armR/foreR/clawBig', R(0, 8.4, 0, -0.35, 0, 0.1), (-1.1, 0, -2, 2.2, 20, 4, 'b')), A('base/torso/armR/foreR/clawMid', R(-1.4, 5, 0, -0.2, 0, 0.75), (-0.9, 0, -1.6, 1.8, 15, 3.2, 'b')), A('base/torso/armR/clawUp', R(-2, 0, 0.6, 0.2, 0, 2.25), (-1, 0, -1.7, 2, 15, 3.4, 'b')),
         A('base/torso/armR/clawTop', R(-1, -1.4, 0.4, 0.3, 0, 2.95), (-0.8, 0, -1.4, 1.6, 10, 2.8, 'b')), A('base/torso/lumpL', Z, (3, -11.4, -2.6, 4.4, 4, 5, 'v'))])

# ================================================================== the molded: no eyes, all mouth - but every kind of them has its own head
MM = D(c=(30, 28, 32), n=0.14, d='bruise'); MM2 = D(c=(46, 42, 44), n=0.14, d='veins', vc=(20, 18, 22)); MRED = D(c=(74, 16, 18), n=0.1); MTO = D(c=(208, 196, 160), n=0.08, d='spike'); MHD = 'base/torso/neck/head'
def maw(cranium, up, low, gape, teeth, long_, tilt=0.0):
    """cranium, upper and lower jaw boxes, how far it gapes, teeth per row, their length"""
    ux, uy, uz, uw, uh, ud = up; lx, ly, lz, lw, lh, ld = low
    row = lambda tag, p, y, z, w, d, sg: [A('%s/fang%s%d' % (p, tag, i), R(round(-w / 2 + 0.4 + (w - 0.8) * i / (teeth - 1), 2), y, round(z + 0.5 + 1.6 * abs(2 * i / (teeth - 1) - 1) ** 2, 2), 0.10 * sg, 0, 0), (-0.32, 0 if sg > 0 else -long_ * (0.75 + 0.35 * (i % 2)), -0.32, 0.64, long_ * (0.75 + 0.35 * (i % 2)), 0.64, 't')) for i in range(teeth)]
    return [A(MHD, R(0, -1.5, 0, tilt, 0, 0), tuple(cranium) + ('m',)), A(MHD + '/muzzleU', Z, tuple(up) + ('m2',), (ux + 0.5, uy + uh - 0.7, uz + 0.5, uw - 1, 1.0, ud - 0.6, 'mr'))] + row('U', MHD + '/muzzleU', uy + uh - 0.1, uz, uw, ud, 1) \
        + [A(MHD + '/jawM', R(0, ly, -0.4, gape, 0, 0), (lx, 0, lz, lw, lh, ld, 'm2'), (lx + 0.5, -0.3, lz + 0.5, lw - 1, 0.9, ld - 0.8, 'mr'))] + row('L', MHD + '/jawM', 0.1, lz, lw, ld, -1)
MST = D(m=MM, m2=MM2, mr=MRED, t=MTO)
def strands(spots): return [A('base/torso/tendM%d' % i, R(x, y, z, a, 0, r), (-0.7, 0, -0.7, 1.4, l, 1.4, 'm')) for i, (x, y, z, a, r, l) in enumerate(spots)]   # ropes of mold hanging off it
shape(id='molded', pkg='molded', C='Molded', ppkg='ganado', pm='GanadoModel', W=128, H0=64, sty=dict(MST), parts=maw((-2.9, -7.6, -2.8, 5.8, 6.6, 6.4), (-2.8, -4.6, -5.4, 5.6, 2.8, 4.4), (-2.6, -1.4, -4.8, 5.2, 1.6, 5.2), 0.55, 7, 1.3)
  + strands([(-4.4, -10, 1, 0.3, 0.5, 6), (4.2, -9.6, 1, 0.2, -0.6, 5), (-2.4, -9.8, 2.2, 0.5, 0.2, 8), (2.0, -9.0, 2.2, 0.45, -0.2, 9), (3.4, -3, 1.8, 0.3, -0.3, 7)]))
shape(id='molded_fang', pkg='moldedfang', C='MoldedFang', ppkg='ganado', pm='GanadoModel', W=128, H0=64, sty=dict(MST), parts=maw((-2.6, -5.8, -1.8, 5.2, 5, 5.6), (-3.2, -4.4, -7.6, 6.4, 3, 6.4), (-3.0, -1.4, -7.2, 6, 1.8, 7.4), 0.85, 6, 3.1)
  + [A('base/torso/spineM%d' % i, R(0, -9.6 + 2.4 * i, 2, -0.7, 0, 0), (-0.6, 0, -0.6, 1.2, 3.4 - 0.4 * i, 1.2, 't')) for i in range(4)])
shape(id='molded_eyeless', pkg='moldedeyeless', C='MoldedEyeless', ppkg='ganado', pm='GanadoModel', W=128, H0=64, sty=dict(MST), parts=maw((-2.7, -9.4, -3.2, 5.4, 9.2, 6.8), (-1.6, -2.8, -3.9, 3.2, 1.4, 2.4), (-1.5, -1.3, -3.6, 3, 1.1, 3.2), 0.30, 5, 0.8)
  + strands([(-3.6, -9.6, 0, 0.0, 0.25, 15), (3.6, -9.6, 0, 0.0, -0.25, 13), (0, -8, 2.0, 0.3, 0, 12)]))
shape(id='arm_molded', pkg='armmolded', C='ArmMolded', ppkg='ganado', pm='GanadoModel', W=128, H0=64, sty=dict(MST), parts=maw((-2.6, -6.4, -2.6, 5.2, 5.6, 6), (-2.9, -4.2, -4.8, 5.8, 2.4, 3.8), (-2.8, -1.6, -4.4, 5.6, 2, 4.8), 0.42, 6, 1.5)
  + [A('base/torso/armR/foreR/handR/clawG%d' % i, R(-1.2 + 0.8 * i, 2.4, -0.4, 0.12, 0, 0.18 - 0.12 * i), (-0.42, 0, -0.42, 0.84, 4.2, 0.84, 't')) for i in range(4)] + [A('base/torso/armR/eggM%d' % i, R(x, y, z, 0, 0, 0), (-r, -r, -r, 2 * r, 2 * r, 2 * r, 'm2')) for i, (x, y, z, r) in enumerate([(-1.2, 1, 0.6, 1.5), (0.6, 4.6, -1.2, 1.1), (-0.9, 7.4, 0.8, 1.2)])])
SPECS['blade_molded']['parts'] += maw((-2.7, -7.2, -2.7, 5.4, 6.2, 6.2), (-2.5, -4.2, -5.0, 5, 2.4, 4), (-2.3, -1.4, -4.4, 4.6, 1.5, 4.8), 0.40, 6, 1.1, 0.10); SPECS['blade_molded']['sty'].update(MST, m=MB)
for k_, v_ in SPECS['fat_molded']['sty'].items():
    if v_['c'] in ((18, 24, 20), (30, 38, 32)): SPECS['fat_molded']['sty'][k_] = dict(v_, c=(36, 32, 36) if v_['c'][0] == 18 else (58, 50, 48))   # soot, not moss
SPECS['fat_molded']['parts'] = [p for p in SPECS['fat_molded']['parts'] if not p['path'].endswith(('/lump', '/spikes'))] + [A('body/waist/chest/eggF%d' % i, R(x, y, z, 0, 0, 0), (-r, -r, -r, 2 * r, 2 * r, 2 * r, 'k')) for i, (x, y, z, r) in enumerate([(-3.4, -5.4, 2.2, 2.2), (2.8, -4.6, 2.6, 2.5), (-0.4, -6.4, 1.6, 1.8), (4.6, -1.0, 1.4, 1.9), (-4.4, 0.6, -2.4, 1.6), (2.4, 2.6, -4.6, 1.4)])]; IDS.append('fat_molded')

# ================================================================== Hunter beta: head and shoulders swollen with tumours
TB = D(c=(134, 48, 36), n=0.16, d='bruise'); TB2 = D(c=(160, 74, 50), n=0.16, d='bruise'); HB = D(c=(84, 98, 56), n=0.12, d='bruise')
def tumours(path, tag, spots): return [A('%s/tumor%s' % (path, tag), Z, *[(x - r, y - r, z - r, 2 * r, 2 * r, 2 * r, 't' if i % 2 else 't2') for i, (x, y, z, r) in enumerate(spots)])]
HHD = 'base/hips/chest/neck/head'
shape(id='hunter_beta', pkg='hunterbeta', C='HunterBeta', ppkg='hunter', pm='HunterModel', W=128, H0=128, texfrom=('hunter', tone((26, 36, 16), (128, 146, 90))), sty=D(t=TB, t2=TB2, h=HB, tt=TTH, m=MTH),
  parts=[A(HHD, R(0, -3.5, -0.5, -0.3, 0, 0), (-4, -4.4, -6.4, 8, 6, 8, 'h'), (-2.8, 0.2, -7.2, 5.6, 1, 1.4, 'tt'))]
   + tumours(HHD, 'A', [(-3, -4.4, -3.6, 2.3), (0.6, -5.6, -3.6, 2.5), (3.4, -4, -2.8, 2.2), (-1.6, -5.8, 0, 2.6), (2.4, -5.6, 0.6, 2.4), (-4.2, -2.6, -0.6, 2.2), (4.6, -2, 0.4, 2), (0, -4.4, -6.2, 1.7)])
   + tumours('base/hips/chest', 'B', [(-6, -13, 0, 2.6), (6, -13, 0, 2.6), (-3, -14, 2, 2.4), (3.2, -14, 2.4, 2.5), (-7, -10.6, 1.6, 2), (7, -10.4, 1.6, 2)]))

# ================================================================== flying Plaga
KF = V(132, 50, 40, n=0.14); KW = D(c=(168, 72, 58), n=0.12, d='veins', vc=(110, 26, 24)); KB_ = D(c=(206, 176, 140), n=0.08, d='spike')
shape(id='kipepeo', pkg='kipepeo', C='Kipepeo', ppkg='giantmoth', pm='GiantMothModel', W=128, H0=64, texfrom=('giant_moth', tone((70, 20, 18), (206, 116, 98))), sty=D(f=KF, w=KW, b=KB_),
  parts=[A('body/abdomen', R(0, 0.5, 2.5, -0.9, 0, 0), (-1.8, -1.8, 0, 3.6, 3.6, 8, 'f'), (-1.2, -1.2, 7, 2.4, 2.4, 7, 'f')), A('body/abdomen/tentK', R(0, 0, 13, -0.4, 0, 0), (-0.7, -0.7, 0, 1.4, 1.4, 9, 'f'))]
   + [A('body/wing' + n, R(2.2 * s, -1.5, 0, 0, 0, -0.22 * s), (0 if s > 0 else -13, -0.4, -6, 13, 0.8, 12, 'w')) for n, s in (('L', 1), ('R', -1))] + [A('body/wing%s/wingOut%s' % (n, n), R(10 * s, 0, 0, 0, 0, -0.18 * s), (0 if s > 0 else -13, -0.4, -7, 13, 0.8, 11, 'w')) for n, s in (('L', 1), ('R', -1))]
   + [A('body/wingB%s' % n, R(2 * s, -1, 3, 0, -0.55 * s, -0.12 * s), (0 if s > 0 else -11, -0.4, -4, 11, 0.8, 8, 'w')) for n, s in (('L', 1), ('R', -1))])

def hoodie(c, x=3.8, top=-7.9):   # open at the front: back, crown and two side strips (one closed box would be wrapped over the face)
    return A('base/torso/neck/head/hood', Z, (-x, top, -0.8, 2 * x, 8.6, 4.8, c), (-x, top + 0.4, -4, 1.3, 7.6, 3.6, c), (x - 1.3, top + 0.4, -4, 1.3, 7.6, 3.6, c), (-x + 0.4, top - 0.9, -4.1, 2 * x - 0.8, 1.6, 6, c))

# ================================================================== people and lords in their own clothes
def redo(sid, body, sty, drop=(), **kw):
    """rebuild the body, keep the mutation parts, drop the named leftovers"""
    if sid in SPECS: rebuild(sid, body, sty, clear=HAT if SPECS[sid]['ppkg'] in ('mrx', 'elgigante') else (), **kw); SPECS[sid]['parts'] = [p for p in SPECS[sid]['parts'] if p in body or p['path'].split('/')[-1] not in drop]
    SPECS[sid]['sty'].setdefault('sk', DEF); IDS.append(sid); return SPECS[sid]
CARRY = -1.6   # long weapons are carried level, not dangling through the floor
def grip(path, *cubes): return A('base/torso/armR/foreR/handR/' + path, R(0, 1.5, 0, CARRY, 0, 0), *cubes)

# Dimitrescu: black wide-brimmed hat, short black curls, ivory gown to the floor, long black gloves
IV = D(c=(214, 208, 192), n=0.05); IV2 = D(c=(186, 178, 160), n=0.06); BKG = D(c=(24, 22, 26), n=0.08); PSK = D(c=(226, 214, 206), n=0.04)
redo('dimitrescu', humanoid(hips=[(-4.4, -2, -2.6, 8.8, 4, 5.2, 'iv')], torso=[(-4.2, -10, -2.5, 8.4, 9.6, 5, 'iv'), (-3.6, -10.3, -2.2, 7.2, 2, 4.4, 'psk'), (-3.9, -1.6, -2.7, 7.8, 1.2, 5.4, 'i2')], neck=[(-1.3, -2, -1.3, 2.6, 3, 2.6, 'psk')], head=[(-3, -6.8, -3, 6, 6.8, 6, 'fc')],
   arm=[(-1.7, 0, -1.7, 3.4, 9, 3.4, 'iv')], fore=[(-1.5, 0, -1.5, 3, 9, 3, 'bk')], hand=[(-1.5, 0, -1.5, 3, 3, 3, 'bk')], thigh=[(-2, 0, -2, 4, 7, 4, 'iv')], shin=[(-1.8, 0, -1.8, 3.6, 7, 3.6, 'iv')], foot=[(-1.8, 0, -4.2, 3.6, 2, 5.6, 'bk')])
   + [A('base/torso/neck/head/hat', R(0, 0, 0, -0.12, 0, 0.06), (-8.5, -7.4, -8.5, 17, 1, 17, 'bk'), (-3.9, -10.6, -3.9, 7.8, 3.6, 7.8, 'bk')), A('base/torso/neck/head/hair', Z, (-3.5, -6.6, 0.4, 7, 5.6, 3.2, 'bk')),
      A('base/skirt', Z, (-5.2, -1, -3.6, 10.4, 9, 7.2, 'iv'), (-6.4, 7, -4.6, 12.8, 10.2, 9.2, 'iv'))], D(iv=IV, i2=IV2, bk=BKG, psk=PSK, fc=face((228, 216, 208), (22, 20, 24), (196, 160, 60), mc=(150, 24, 34))))

# Miranda: black robe, embroidered white stole, gilded halo behind a bone mask, six raven wings
BR = D(c=(26, 24, 26), n=0.1); STO = D(c=(196, 190, 176), n=0.14, d='bruise'); GLD = D(c=(150, 122, 66), n=0.1); FEA = D(c=(48, 42, 34), n=0.16, d='fur'); FEA2 = D(c=(74, 62, 46), n=0.16, d='fur')
import math
halo = [A('base/torso/neck/head/crown%d' % k, R(round(6.4 * math.sin(k * 0.524), 2), round(-4 - 6.4 * math.cos(k * 0.524), 2), 3, 0, 0, round(k * 0.524, 3)), (-1.9, -0.9, -0.5, 3.8, 1.8, 1, 'g'), (-0.4, -2.8, -0.4, 0.8, 2.2, 0.8, 'g')) for k in range(-4, 5)]
def mwing(n, y, rot, l, vis=''):
    return both('base/torso/wing' + n + '%s', lambda s: R(2 * s, y, 3, 0.25, -0.35 * s, rot * s), (0, -0.8, -1.4, l, 1.6, 2.4, 'f2'), (l * 0.12, 0, -1, l * 0.36, 0.7, 11, 'f'), (l * 0.42, 0, -1, l * 0.36, 0.7, 14, 'f'), (l * 0.72, 0, -1, l * 0.34, 0.7, 12, 'f'))
redo('miranda', hum('nem', hips=[(-4.6, -1.5, -2.6, 9.2, 4, 5.2, 'br')], torso=[(-4.8, -11, -2.6, 9.6, 11.4, 5.2, 'br'), (-3.6, -11.2, -2.9, 7.2, 1.6, 5.8, 'g')], neck=[(-1.4, -1.4, -1.4, 2.8, 2.4, 2.8, 'br')], head=[(-3, -6.8, -3.1, 6, 6.8, 6.2, 'fc')],
   arm=[(-2.2, 0, -2.2, 4.4, 10, 4.4, 'br')], fore=[(-2.6, 0, -2.6, 5.2, 9.4, 5.2, 'br')], hand=[(-1.3, 0, -1.3, 2.6, 3, 2.6, 'psk')], thigh=[(-2, 0, -2, 4, 7, 4, 'br')], shin=[(-2, 0, -2, 4, 7, 4, 'br')], foot=[(-1.8, 0, -4.4, 3.6, 2, 5.6, 'br')])
   + [A('base/robe', Z, (-5.6, -1, -3.8, 11.2, 9, 7.6, 'br'), (-7, 7.4, -4.8, 14, 9.6, 9.6, 'br')), A('base/torso/sash', Z, (-3.4, -10.4, -4.3, 2.4, 11, 1.5, 'st'), (1, -10.4, -4.3, 2.4, 11, 1.5, 'st')), A('base/sashLow', Z, (-3.4, -1, -5.1, 2.4, 16, 0.9, 'st'), (1, -1, -5.1, 2.4, 16, 0.9, 'st')),
      hoodie('br', 3.7, -7.2)] + halo + mwing('A', -10, -0.95, 21) + mwing('B', -8, -0.3, 20) + mwing('C', -5, 0.35, 16),
   D(br=BR, st=STO, g=GLD, f=FEA, f2=FEA2, psk=PSK, fc=face((206, 196, 174), (26, 24, 26), (30, 24, 20), mc=(120, 96, 84))), drop=('mantle', 'hair', 'wingL', 'wingR'))
cm.VIS['miranda'] = [('base/torso/mass', 'mut == 2'), ('base/torso/tentA', 'mut == 2'), ('base/torso/tentB', 'mut == 2')] + [('base/torso/wingC' + n, 'mut >= 1') for n in 'LR']

# Eveline: pale girl in a black dress and boots, long black hair
EVD = D(c=(34, 36, 38), n=0.08); EVH = D(c=(20, 18, 20), n=0.08, d='fur'); EVS = D(c=(206, 194, 186), n=0.05, d='bruise')
redo('eveline', hum('nem', hips=[(-3.8, -1.5, -2.2, 7.6, 3, 4.4, 'd')], torso=[(-3.9, -11, -2.2, 7.8, 11, 4.4, 'd')], neck=[(-1.2, -1.4, -1.2, 2.4, 2.4, 2.4, 'es')], head=[(-3.3, -7, -3.3, 6.6, 7, 6.6, 'fc')], arm=[(-1.6, 0, -1.6, 3.2, 10, 3.2, 'd')], fore=[(-1.4, 0, -1.4, 2.8, 9, 2.8, 'd'), (-1.2, 8.6, -1.2, 2.4, 1.6, 2.4, 'es')], hand=[(-1.3, 0, -1.3, 2.6, 2.6, 2.6, 'es')],
   thigh=[(-1.7, 0, -1.7, 3.4, 7, 3.4, 'es')], shin=[(-1.7, 0, -1.7, 3.4, 7, 3.4, 'bt')], foot=[(-1.8, 0, -4, 3.6, 2, 5.4, 'bt')])
   + [A('base/dress', Z, (-4.6, -1, -3, 9.2, 5, 6, 'd'), (-5.8, 3, -4, 11.6, 6.6, 8, 'd')), A('base/torso/neck/head/hair', Z, (-3.8, -7.6, -3.7, 7.6, 2.2, 7.4, 'h'), (-4, -6, 0.2, 8, 17, 3.8, 'h'), (-4.1, -6.4, -3.6, 1.5, 13, 4, 'h'), (2.6, -6.4, -3.6, 1.5, 13, 4, 'h'))],
   D(d=EVD, h=EVH, es=EVS, bt=D(c=(28, 26, 26), n=0.08), fc=face((206, 194, 186), (20, 18, 20), (40, 50, 60), mc=(130, 96, 96))), drop=('bow',))

# Verdugo: black insectoid, long clawed limbs, thorns, bone face; the segmented stinger tail arches overhead
VB = D(c=(34, 32, 36), n=0.12, d='bruise'); VB2 = V(58, 52, 56); VBN = D(c=(150, 140, 124), n=0.08, d='spike'); VBF = D(c=(196, 178, 150), n=0.1, d='mouth')
vtail = ['base/tail1', 'base/tail1/tail2', 'base/tail1/tail2/tail3', 'base/tail1/tail2/tail3/tail4', 'base/tail1/tail2/tail3/tail4/tail5']
redo('verdugo', humanoid(hips=[(-3.4, -2, -2.4, 6.8, 5, 4.8, 'vb')], torso=[(-4.2, -10.4, -2.8, 8.4, 7, 5.6, 'vb'), (-3, -4.6, -2.2, 6, 5, 4.4, 'v2'), (-2.6, -8.4, -3.4, 5.2, 4, 1.4, 'v2')], neck=[(-1.5, -2.4, -1.5, 3, 4, 3, 'v2')], head=[(-2.9, -6.4, -3.2, 5.8, 6.4, 6.4, 'vb'), (-2.2, -4.6, -4, 4.4, 4.4, 1.2, 'vf')],
   arm=[(-1.6, 0, -1.6, 3.2, 10, 3.2, 'vb')], fore=[(-1.5, 0, -1.5, 3, 10, 3, 'v2')], hand=[(-1.6, 0, -1.4, 3.2, 3, 2.8, 'vb'), (-1.6, 2.6, -1.2, 0.9, 6, 0.9, 'bn'), (-0.4, 2.6, -1.2, 0.9, 7, 0.9, 'bn'), (0.8, 2.6, -1.2, 0.9, 6, 0.9, 'bn')], thigh=[(-2, 0, -2, 4, 7, 4, 'vb')], shin=[(-1.5, 0, -1.5, 3, 7, 3, 'v2')], foot=[(-1.7, 0, -4.6, 3.4, 2, 6.2, 'vb')])
   + both('base/torso/arm%s/thornA%s', lambda s: Z, (1, -1.6, -0.6, 1.4, 4, 1.4, 'bn')) + both('base/torso/arm%s/fore%s/thornF%s', lambda s: R(0.6 * s, 7, 1, 2.6, 0, 0), (-0.5, 0, -0.5, 1, 5, 1, 'bn')) + [A('base/torso/thornS', Z, (-0.6, -10, 2.4, 1.2, 1.2, 4, 'bn'), (-0.6, -6.4, 2, 1.2, 1.2, 4, 'bn'))]
   + both('base/torso/neck/head/mand%s', lambda s: R(1.8 * s, -0.6, -3.2, 0.5, -0.4 * s, 0), (-0.5, -0.5, -2.6, 1, 1, 3, 'bn'))
   + [A(t, R(0, -1 if i == 0 else 0, 2 if i == 0 else 7.4, a, 0, 0), (-1.3 + i * 0.1, -1.3 + i * 0.1, 0, 2.6 - i * 0.2, 2.6 - i * 0.2, 8, 'v2' if i % 2 else 'vb'), (-0.4, -2.4, 3, 0.8, 1.6, 2.4, 'bn')) for i, (t, a) in enumerate(zip(vtail, (0.5, 0.55, 0.6, 0.55, 0.5)))]
   + [A(vtail[-1] + '/stinger', R(0, 0, 7.4, 0.3, 0, 0), (-0.9, -0.9, 0, 1.8, 1.8, 10, 'bn'))],
   D(vb=VB, v2=VB2, bn=VBN, vf=VBF), drop=('blade', 'tail1', 'tail2', 'tail3'))
cm.SWING['verdugo'] = [(t, a, b, {41: 1, 42: 4}) for t, a, b in zip(vtail, (0.5, 0.55, 0.6, 0.55, 0.5), (0.5, 0.35, 0.35, 0.3, 0.3))]

# Urias: giant with a mane of grey hair and beard, long coat, war-hammer
UH = D(c=(150, 148, 142), n=0.12, d='fur'); UCO = D(c=(70, 72, 68), n=0.1); UCO2 = D(c=(98, 98, 86), n=0.1); USK = D(c=(150, 128, 112), n=0.1, d='bruise'); UBT = D(c=(50, 42, 36), n=0.1); IRN = D(c=(92, 70, 62), n=0.14, d='bruise'); WD = D(c=(92, 72, 50), n=0.1)
redo('urias', humanoid(hips=[(-4.6, -1.5, -2.8, 9.2, 4, 5.6, 'c2')], torso=[(-5.8, -10.4, -3.2, 11.6, 11, 6.4, 'co'), (-2.6, -10, -3.7, 5.2, 9, 1, 'c2')], neck=[(-2, -1, -2, 4, 2, 4, 'sk')], head=[(-3.4, -7, -3.5, 6.8, 7, 7, 'fc')], arm=[(-2.7, 0, -2.7, 5.4, 9, 5.4, 'co')], fore=[(-2.4, 0, -2.4, 4.8, 9, 4.8, 'co')], hand=[(-2.3, 0, -2.3, 4.6, 4, 4.6, 'sk')],
   thigh=[(-2.6, 0, -2.6, 5.2, 7, 5.2, 'c2')], shin=[(-2.4, 0, -2.4, 4.8, 7, 4.8, 'bt')], foot=[(-2.6, 0, -5.4, 5.2, 2, 7.6, 'bt')], coat=[(-3, -1, -3.4, 6, 10, 6.8, 'co')])
   + [A('base/torso/neck/head/hairMane', Z, (-4.6, -7.8, -3.4, 9.2, 3.4, 8, 'uh'), (-5, -5.6, 0, 10, 12, 4.6, 'uh'), (-5, -5.6, -3.4, 2, 9, 4, 'uh'), (3, -5.6, -3.4, 2, 9, 4, 'uh')), A('base/torso/neck/head/beardU', Z, (-3, -2.2, -5, 6, 9, 3, 'uh')),
      grip('warhammer', (-0.9, -10, -0.9, 1.8, 34, 1.8, 'w'), (-4.5, 20, -6.5, 9, 9, 13, 'ir'), (-5, 21.5, -5, 10, 6, 3, 'ir'), (-5, 21.5, 2, 10, 6, 3, 'ir'))],
   D(co=UCO, c2=UCO2, sk=USK, bt=UBT, uh=UH, ir=IRN, w=WD, fc=face((150, 128, 112), (150, 148, 142), (230, 210, 120), mc=(80, 20, 20), beard=True)))

# Executioner Majini: nailed hood, blood-dark robe, bare red arms, giant axe
EXH_ = D(c=(56, 34, 36), n=0.12, d='bruise'); EXR = D(c=(84, 46, 52), n=0.12, d='bruise'); EXS = V(150, 78, 66, n=0.1); NAIL = D(c=(150, 146, 140), n=0.06)
redo('executioner_majini', humanoid(hips=[(-4.8, -1.5, -3, 9.6, 4, 6, 'er')], torso=[(-6, -10.5, -3.6, 12, 11, 7.2, 'er')], neck=[(-2.6, -2, -2.6, 5.2, 3, 5.2, 'eh')], head=[(-3.4, -7, -3.5, 6.8, 7, 7, 'eh')], arm=[(-3, 0, -3, 6, 9, 6, 'es')], fore=[(-2.8, 0, -2.8, 5.6, 9, 5.6, 'es')], hand=[(-2.5, 0, -2.5, 5, 4, 5, 'es')],
   thigh=[(-2.8, 0, -2.8, 5.6, 7, 5.6, 'er')], shin=[(-2.6, 0, -2.6, 5.2, 7, 5.2, 'eh')], foot=[(-2.7, 0, -5.2, 5.4, 2, 7.4, 'eh')], coat=[(-3.4, -1, -3.8, 6.8, 13, 7.6, 'er')])
   + [A('base/torso/neck/head/hood', Z, (-4.2, -8, -4, 8.4, 9, 8.4, 'eh')), A('base/torso/collarH', Z, (-5.2, -11.6, -4, 10.4, 4, 8, 'eh')), A('base/torso/neck/head/spikeN', Z, (-4.6, -6, -1, 1, 1, 1, 'nl')),
      grip('axe', (-0.8, -10, -0.8, 1.6, 32, 1.6, 'w'), (-0.8, 14, -11, 1.6, 12, 11, 'ax'), (-1.4, 16, -2, 2.8, 8, 5, 'ir'), (-0.7, 15, 3, 1.4, 5, 5, 'ax'))]
   + [A('base/torso/neck/head/spikeN%d' % k, R(x, y, z, a, 0, b), (-0.25, 0, -0.25, 0.5, 3, 0.5, 'nl')) for k, (x, y, z, a, b) in enumerate([(-3, -7.6, -3, 2.7, 0.3), (3, -7.6, -2, 2.8, -0.4), (0, -8, 0, 3.1, 0.1), (-4, -5, 1, 3, 1.2), (4, -4, -1, 3, -1.3), (1.6, -7.8, 3, -2.6, -0.2)])],
   D(eh=EXH_, er=EXR, es=EXS, nl=NAIL, ir=IRN, ax=D(c=(142, 132, 128), n=0.12, d='bruise'), w=WD), drop=('apron',))

# Daughters: black hooded gowns and cloaks, hair and tint tell them apart, sickle
def dg_(dress, hair): return D(dr=D(c=dress, n=0.08), hd=D(c=tuple(int(x * 0.75) for x in dress), n=0.08), hr=D(c=hair, n=0.08, d='fur'), fc=face((206, 196, 186), hair, (190, 150, 50), mc=(130, 20, 30)))
redo('daughter', humanoid(hips=[(-3.6, -1.5, -2.3, 7.2, 3.5, 4.6, 'dr')], torso=[(-3.7, -10, -2.3, 7.4, 10, 4.6, 'dr')], neck=[(-1.2, -1.4, -1.2, 2.4, 2.4, 2.4, 'sk')], head=[(-3, -6.8, -3, 6, 6.8, 6, 'fc')], arm=[(-1.6, 0, -1.6, 3.2, 9, 3.2, 'dr')], fore=[(-1.8, 0, -1.8, 3.6, 8.6, 3.6, 'dr')], hand=[(-1.3, 0, -1.3, 2.6, 3, 2.6, 'sk')],
   thigh=[(-1.8, 0, -1.8, 3.6, 7, 3.6, 'dr')], shin=[(-1.7, 0, -1.7, 3.4, 7, 3.4, 'dr')], foot=[(-1.7, 0, -4.2, 3.4, 2, 5.4, 'sh')], coat=[(-0.1, 0, -0.1, 0.2, 0.2, 0.2, 'dr')])
   + [A('base/skirt', Z, (-4.6, -1, -3.2, 9.2, 9, 6.4, 'dr'), (-6, 7, -4.4, 12, 10, 8.8, 'dr')), hoodie('hd', 3.8, -7.4), A('base/torso/neck/head/hairS', Z, (-3.4, -5.4, -3.3, 1.4, 9, 2, 'hr'), (2, -5.4, -3.3, 1.4, 9, 2, 'hr')),
      A('base/torso/capeD', R(0, -10, 2.4, 0.12, 0, 0), (-5, 0, 0, 10, 24, 0.9, 'hd')),
      grip('sickle', (-0.5, -3, -0.5, 1, 9, 1, 'wd')), A('base/torso/armR/foreR/handR/sickle/clawS', R(0, 5.4, 0, -1.2, 0, 0), (-0.4, 0, -0.9, 0.8, 9, 1.8, 'sc'))],
   dg_((34, 34, 38), (24, 20, 22)))
SPECS['daughter']['svar'] = {'_bela': dg_((36, 36, 40), (206, 186, 126)), '_cassandra': dg_((30, 30, 32), (26, 20, 20)), '_daniela': dg_((44, 30, 32), (130, 52, 34))}

# Gatling Majini: huge bare-armed soldier, red beret, bandoliers; the gun rides at the hip
GSK = D(c=(92, 62, 48), n=0.08, d='bruise'); GVT = D(c=(196, 156, 52), n=0.1); GPT = D(c=(92, 58, 48), n=0.1); BRS = D(c=(206, 170, 70), n=0.12, d='spike'); BRT = D(c=(170, 30, 34), n=0.06)
gm = SPECS['gatling_majini']; gun = [p for p in gm['parts'] if p['path'].endswith('/gatling')][0]; gun['pose'] = R(0, 2, 0, 0.35, 0, 0)
redo('gatling_majini', hum('gan', hips=[(-4.4, -1.5, -2.4, 8.8, 3.4, 4.8, 'pt')], torso=[(-4.8, -10.2, -2.6, 9.6, 10.4, 5.2, 'sk'), (-5, -10.4, -2.9, 3.4, 10.4, 5.8, 'vt'), (1.6, -10.4, -2.9, 3.4, 10.4, 5.8, 'vt')], neck=[(-1.7, -2, -1.7, 3.4, 3, 3.4, 'sk')], head=[(-3.4, -7, -3.4, 6.8, 7, 6.8, 'fc'), (-3.9, -8.4, -3.8, 7.8, 2.2, 7.8, 'be')],
   arm=[(-2.2, 0, -2.2, 4.4, 9, 4.4, 'sk')], fore=[(-2, 0, -2, 4, 9, 4, 'sk')], hand=[(-1.9, 0, -1.9, 3.8, 3, 3.8, 'sk')], thigh=[(-2.4, 0, -2.4, 4.8, 8, 4.8, 'pt')], shin=[(-2.2, 0, -2.2, 4.4, 8, 4.4, 'bt')], foot=[(-2.3, 0, -4.6, 4.6, 2, 6.4, 'bt')])
   + [A('base/torso/beltX', R(0, -5, 0, 0, 0, 0.75), (-7, -1, -3.3, 14, 2, 1, 'br'), (-7, -1, 2.4, 14, 2, 1, 'br')), A('base/torso/beltY', R(0, -5, 0, 0, 0, -0.75), (-7, -1, -3.5, 14, 2, 1, 'br'), (-7, -1, 2.6, 14, 2, 1, 'br'))],
   D(sk=GSK, vt=GVT, pt=GPT, br=BRS, be=BRT, bt=UBT, fc=face((92, 62, 48), (34, 28, 26), (220, 40, 30), mc=(70, 24, 24))))
gm = SPECS['gatling_majini']; gm['clear'] = list(dict.fromkeys(list(gm.get('clear') or []) + ['base/torso/neck/head/hat', 'base/torso/neck/bulb']))
cm.HOLD['gatling_majini'] = [('base/torso/armR/foreR/handR/gatling', 0.35, 1.74, (10,))]

# Mendez: bald, black beard, long grey-brown coat
MCO = D(c=(98, 92, 84), n=0.1); MCO2 = D(c=(70, 64, 58), n=0.1); MSK_ = D(c=(188, 156, 134), n=0.06)
redo('mendez', humanoid(hips=[(-4.4, -1.5, -2.8, 8.8, 4, 5.6, 'mo')], torso=[(-5.2, -10.4, -3, 10.4, 11, 6, 'mc'), (-1.6, -10, -3.5, 3.2, 10, 1, 'm2')], neck=[(-1.8, -2, -1.8, 3.6, 3, 3.6, 'sk')], head=[(-3.2, -7, -3.4, 6.4, 7, 6.8, 'fc')], arm=[(-2.3, 0, -2.3, 4.6, 9, 4.6, 'mc')], fore=[(-2.1, 0, -2.1, 4.2, 9, 4.2, 'mc'), (-2.3, 6.8, -2.3, 4.6, 2, 4.6, 'm2')], hand=[(-1.9, 0, -1.9, 3.8, 4, 3.8, 'sk')],
   thigh=[(-2.3, 0, -2.3, 4.6, 7, 4.6, 'm2')], shin=[(-2.1, 0, -2.1, 4.2, 7, 4.2, 'bt')], foot=[(-2.2, 0, -5, 4.4, 2, 7, 'bt')], coat=[(-3, -1, -3.3, 6, 13, 6.6, 'mc')])
   + [A('base/torso/collarM', Z, (-3.6, -12, -2.8, 7.2, 3, 6, 'm2')), A('base/torso/neck/head/beardM', Z, (-2.2, -1.8, -4.4, 4.4, 5, 2.4, 'bd'))],
   D(mc=MCO, m2=MCO2, mo=MCO2, sk=MSK_, bt=UBT, bd=D(c=(38, 32, 30), n=0.1, d='fur'), fc=face((188, 156, 134), (184, 152, 130), (190, 60, 40), mc=(90, 40, 36), beard=True, bc=(38, 32, 30))), drop=('jawmass', 'coat2'))

# Jack Baker: grey, balding, grey beard, tan work jacket over a stained shirt
JJ = D(c=(150, 126, 74), n=0.1); JSH = D(c=(128, 122, 110), n=0.12, d='bruise'); JPT = D(c=(70, 78, 92), n=0.1); JSK = D(c=(190, 160, 138), n=0.06)
jb = SPECS['jack_baker']; shv = [p for p in jb['parts'] if p['path'].endswith('/shovel')][0]
redo('jack_baker', humanoid(hips=[(-4.4, -1.5, -2.8, 8.8, 4, 5.6, 'jp')], torso=[(-4.9, -10.4, -2.9, 9.8, 11, 5.8, 'jj'), (-1.8, -10, -3.4, 3.6, 10, 1, 'jh')], neck=[(-1.8, -2, -1.8, 3.6, 3, 3.6, 'sk')], head=[(-3.3, -7, -3.4, 6.6, 7, 6.8, 'fc')], arm=[(-2.2, 0, -2.2, 4.4, 9, 4.4, 'jj')], fore=[(-2, 0, -2, 4, 9, 4, 'jj')], hand=[(-1.8, 0, -1.8, 3.6, 3.4, 3.6, 'sk')],
   thigh=[(-2.3, 0, -2.3, 4.6, 7, 4.6, 'jp')], shin=[(-2.1, 0, -2.1, 4.2, 7, 4.2, 'jp')], foot=[(-2.2, 0, -5, 4.4, 2, 7, 'bt')])
   + [A('base/torso/neck/head/hair', Z, (-3.7, -6.4, 0.6, 7.4, 5, 3.2, 'gh')), A('base/torso/neck/head/beardJ', Z, (-2.4, -1.4, -4, 4.8, 2.4, 1.8, 'gh')), A(shv['path'], R(0, 1.5, 0, CARRY, 0, 0), *[(c[0], c[1] - 6) + tuple(c[2:]) for c in shv['cubes']])],
   D(jj=JJ, jh=JSH, jp=JPT, sk=JSK, bt=UBT, gh=UH, fc=face((190, 160, 138), (150, 146, 138), (120, 130, 130), mc=(110, 60, 56), beard=True, bc=(160, 156, 148))), drop=('stains',))

# Heisenberg: battered hat, round shades, stubble, long olive coat, open shirt, industrial hammer
HCO = D(c=(92, 90, 68), n=0.1); HCO2 = D(c=(70, 68, 54), n=0.1); HSH = D(c=(168, 160, 140), n=0.1); HPT = D(c=(64, 54, 44), n=0.1); HHT = D(c=(42, 38, 34), n=0.08); HSK = D(c=(186, 152, 128), n=0.06)
hb = SPECS['heisenberg']; ham = [p for p in hb['parts'] if p['path'].endswith('/hammer')][0]
redo('heisenberg', humanoid(hips=[(-4, -1.5, -2.4, 8, 4, 4.8, 'hp')], torso=[(-4.5, -10.2, -2.7, 9, 10.6, 5.4, 'hc'), (-1.9, -9.8, -3.1, 3.8, 9.8, 0.9, 'hs')], neck=[(-1.5, -2, -1.5, 3, 3, 3, 'sk')], head=[(-3.2, -7, -3.3, 6.4, 7, 6.6, 'fc')], arm=[(-2.1, 0, -2.1, 4.2, 9, 4.2, 'hc')], fore=[(-1.9, 0, -1.9, 3.8, 9, 3.8, 'hc')], hand=[(-1.6, 0, -1.6, 3.2, 3, 3.2, 'gl')],
   thigh=[(-2.1, 0, -2.1, 4.2, 7, 4.2, 'hp')], shin=[(-2, 0, -2, 4, 7, 4, 'bt')], foot=[(-2.1, 0, -4.8, 4.2, 2, 6.6, 'bt')], coat=[(-2.9, -1, -3.1, 5.8, 14, 6.2, 'hc')])
   + [A('base/torso/collarK', Z, (-3.6, -11.6, -2.6, 7.2, 2.6, 5.4, 'h2')), A('base/torso/neck/head/hat', R(0, 0, 0, 0.08, 0, 0), (-6, -7.2, -6, 12, 1, 12, 'ht'), (-3.7, -10.2, -3.8, 7.4, 3.6, 7.6, 'ht')), A('base/torso/neck/head/hair', Z, (-3.6, -6, 0.6, 7.2, 5.6, 3.2, 'gy')),
      A(ham['path'], R(0, 1.5, 0, CARRY, 0, 0), (-0.8, -8, -0.8, 1.6, 30, 1.6, 'ir'), (-3.6, 18, -5, 7.2, 8, 10, 'ir'), (-4, 19.4, -2, 8, 5, 4, 'ht'))],
   D(hc=HCO, h2=HCO2, hs=HSH, hp=HPT, ht=HHT, sk=HSK, bt=UBT, ir=IRN, gl=D(c=(60, 46, 36), n=0.08), gy=D(c=(96, 92, 86), n=0.1, d='fur'), fc=face((186, 152, 128), (96, 92, 86), (10, 10, 12), mc=(110, 60, 56), beard=True, bc=(120, 112, 102), shades=True)), drop=('gauntlet', 'gauntlet2'))

# Ndesu: ogre-like Plaga giant, cracked tan hide, spiked bracelets and shoulder, trophy belt
NDS = V(178, 150, 114, n=0.12); NDS2 = V(150, 122, 92, n=0.12); NDL = D(c=(54, 42, 36), n=0.1); NDP = D(c=(120, 104, 84), n=0.08, d='spike')
redo('ndesu', humanoid(hips=[(-6, -2.4, -4, 12, 6, 8, 'nd'), (-6.4, 0, -4.4, 12.8, 4.6, 8.8, 'nl')], torso=[(-6.6, -11.5, -4, 13.2, 8, 8.4, 'nd'), (-6, -6, -4.6, 12, 7, 9, 'n2')], neck=[(-2.8, -2, -2.8, 5.6, 3, 5.4, 'nd')], head=[(-3, -6, -4, 6, 6.4, 6.6, 'fc')], arm=[(-3.3, -1, -3.3, 6.6, 10.4, 6.6, 'nd')], fore=[(-3.1, 0, -3.1, 6.2, 9.6, 6.2, 'n2')], hand=[(-2.8, 0, -2.8, 5.6, 4.6, 5.6, 'nd')],
   thigh=[(-3, 0, -3, 6, 7, 6, 'nd')], shin=[(-2.7, 0, -2.7, 5.4, 7, 5.4, 'n2')], foot=[(-2.9, 0, -5.6, 5.8, 2, 8.2, 'nd')])
   + both('base/torso/arm%s', lambda s: R(8.6 * s, -9.6, 0, 0, 0, -0.1 * s), (-3.3, -1, -3.3, 6.6, 10.4, 6.6, 'nd'))
   + [A('base/torso/arm%s/fore%s/spikeB%s%d' % (n, n, n, k), R(round(3 * math.cos(k * 1.57), 2), 6, round(3 * math.sin(k * 1.57), 2), 0, 0, 0), (-0.7 + (1.6 if k == 0 else -1.6 if k == 2 else 0), -0.7, -0.7 + (1.6 if k == 1 else -1.6 if k == 3 else 0), 1.4, 1.4, 1.4, 'np')) for n in 'LR' for k in range(4)]
   + both('base/thigh%s/shin%s/spikeS%s', lambda s: R(2.4 * s, 4.6, 0, 0, 0, -1.9 * s), (-0.7, 0, -0.7, 1.4, 4, 1.4, 'np')),
   D(nd=NDS, n2=NDS2, nl=NDL, np=NDP, fc=face((178, 150, 114), (176, 148, 112), (220, 60, 40), mc=(60, 20, 20))), drop=('spikes', 'loin', 'brR', 'brL'))

# Saddler: the staff stands upright beside him; transformed, a one-eyed stalk rises between armoured spider legs
sd_ = SPECS['saddler']; stf = [p for p in sd_['parts'] if p['path'].endswith('/staff')][0]; stf['cubes'] = [(c[0], c[1] - 26) + tuple(c[2:]) for c in stf['cubes']]
from variants_canon import DARK
SLG = V(92, 60, 56, n=0.14); SLB = D(c=(196, 178, 140), n=0.08, d='spike'); SEY = D(c=(226, 190, 70), n=0.05)
sd_['sty'].update(D(lg=SLG, lb=SLB, sy=SEY, pu=DARK, sm=V(136, 60, 58)))
def sleg(n, x, z, ry):
    s = 1 if x > 0 else -1; p = 'base/legM' + n
    return [A(p, R(x, -2, z, 0, ry, -2.2 * s), (-2, 0, -2, 4, 22, 4, 'lg')), A(p + '/legN' + n, R(0, 21, 0, 0, 0, 1.75 * s), (-1.6, 0, -1.6, 3.2, 24, 3.2, 'lg')), A(p + '/legN' + n + '/clawM' + n, R(0, 23, 0, 0, 0, 0.35 * s), (-1.1, 0, -1.1, 2.2, 11, 2.2, 'lb'))]
SLEGS = ['A', 'B', 'C', 'D']
sd_['parts'] += [q for n, x, z, ry in (('A', 4, -3, 0.55), ('B', -4, -3, -0.55), ('C', 4, 3, -0.55), ('D', -4, 3, 0.55)) for q in sleg(n, x, z, ry)]
sd_['parts'] += [A('base/massM', Z, (-7, -5, -6, 14, 9, 13, 'sm')), A('base/torso/neck/stalkM', R(0, -3, 0, -0.3, 0, 0), (-1.8, -11, -1.8, 3.6, 12, 3.6, 'sm')), A('base/torso/neck/stalkM/orbM', R(0, -12, 0, 0.3, 0, 0), (-3, -3, -3, 6, 6, 6, 'sy'), (-1, -1, -3.5, 2, 2, 1.2, 'pu')),
   A('base/torso/tentMR', R(-5, -9, 2, 2.4, 0.4, 0), (-1.2, 0, -1.2, 2.4, 20, 2.4, 'sm')), A('base/torso/tentML', R(5, -9, 2, 2.4, -0.4, 0), (-1.2, 0, -1.2, 2.4, 20, 2.4, 'sm'))]
cm.VIS['saddler'] = [('base/legM' + n, 'mut == 1') for n in SLEGS] + [(p, 'mut == 1') for p in ('base/massM', 'base/torso/neck/stalkM', 'base/torso/tentMR', 'base/torso/tentML')] + [(p, 'mut == 0') for p in ('base/torso/neck/head', 'base/torso/armR/foreR/handR/staff')]
cm.SWING['saddler'] = [('base/torso/tentMR', 2.4, 1.6, {41: 1, 42: 1, 43: 2}), ('base/torso/tentML', 2.4, 1.6, {41: 1, 43: 2})]
IDS.append('saddler')

# ================================================================== Moreau: hunchback under a ragged cloak; transformed, a bloated many-eyed fish
MSN = V(150, 150, 128, n=0.1); MCL = D(c=(66, 66, 54), n=0.12, d='bruise'); MCL2 = D(c=(48, 48, 40), n=0.12); MBC = D(c=(140, 124, 92), n=0.08, d='spike'); FSH = V(92, 104, 82, n=0.14); FSB = V(156, 140, 112, n=0.12); FEY = D(c=(226, 206, 90), n=0.05); FMO = D(c=(104, 40, 44), n=0.12, d='mouth'); FFI = V(76, 82, 66)
fish = [A('base/fish', 'PartPose.offset(0, -5.6f, 0)', (-19, -22, -26, 38, 34, 32, 'fs'), (-15, 4, -28, 30, 12, 34, 'fb')), A('base/fish/fHead', R(0, -2, -24, 0, 0, 0), (-17, -16, -20, 34, 18, 22, 'fs'), (-13, 0, -17, 26, 4, 18, 'mo')),
   A('base/fish/fHead/fJaw', R(0, 5, 0, 0.35, 0, 0), (-15, 0, -20, 30, 9, 22, 'fb'), (-12, -2, -18, 24, 3, 18, 'mo')), A('base/fish/fBack', R(0, -2, 4, -0.08, 0, 0), (-15, -16, 0, 30, 28, 24, 'fs')), A('base/fish/fBack/fTail', R(0, 0, 22, -0.1, 0, 0), (-10, -10, 0, 20, 20, 22, 'fs')),
   A('base/fish/fBack/fTail/caudalF', R(0, 0, 20, 0, 0, 0), (-1, -18, 0, 2, 34, 20, 'fi')), A('base/fish/dorsalF', R(0, -20, -14, -0.2, 0, 0), (-1, -14, 0, 2, 16, 28, 'fi')),
   A('base/fish/fHead/orbsF', Z, *[(x - r, y - r, z - r, 2 * r, 2 * r, 2 * r, 'ey') for x, y, z, r in ((-14, -13, -14, 3), (14, -13, -14, 3), (-9, -16, -8, 2.4), (8, -16.4, -10, 2.6), (-16, -8, -6, 2.4), (16, -7, -7, 2.6), (0, -16, -15, 2.2))] + [(x * 1.04 - 0.8, y - 0.8, z - r - 0.4, 1.6, 1.6, 1.4, 'pu') for x, y, z, r in ((-14, -13, -14, 3), (14, -13, -14, 3), (-9, -16, -8, 2.4), (8, -16.4, -10, 2.6), (0, -16, -15, 2.2))]),
   A('base/fish/fHead/manF', R(0, 1, -15, 0.5, 0, 0), (-4, -9, -3, 8, 10, 6, 'ms'), (-2.8, -15, -3, 5.6, 6, 5.6, 'ms'))] + [A('base/fish/legF%s%d' % (n, k), R(15 * s, 8, z, 0, 0, -0.35 * s), (-3.6, 0, -4, 7.2, 14, 8, 'fb')) for n, s in (('L', 1), ('R', -1)) for k, z in enumerate((-18, 8))]
SPECS['moreau'] = dict(id='moreau', pkg='moreau', C='Moreau', ppkg='mrx', pm='MrXModel', W=256, H0=64, clear=HAT, sty=D(ms=MSN, mc=MCL, m2=MCL2, bc=MBC, fs=FSH, fb=FSB, ey=FEY, pu=DARK, mo=FMO, fi=FFI, sk=DEF, fc=face((150, 150, 128), (66, 66, 54), (220, 210, 150), mc=(60, 30, 30))),
  parts=[A('base', 'PartPose.offset(0, 6.5, 0)')] + [p for p in humanoid(torso=[], head=[(-3, -6.4, -3.4, 6, 6.6, 6.4, 'fc')], neck=[], arm=[(-1.8, 0, -1.8, 3.6, 9.4, 3.6, 'mc')], fore=[(-1.5, 0, -1.5, 3, 9.6, 3, 'ms')], hand=[(-1.6, 0, -1.6, 3.2, 3.6, 3.2, 'ms')], thigh=[(-2, 0, -2, 4, 7, 4, 'm2')], shin=[(-1.8, 0, -1.8, 3.6, 7, 3.6, 'm2')], foot=[(-1.9, 0, -4.6, 3.8, 2, 6, 'ms')]) if p['path'] not in ('base/torso', 'base/torso/neck')]
   + [A('base/torso', R(0, 1, 0, 0.62, 0, 0), (-4.6, -10.4, -3, 9.2, 12.4, 6, 'mc'), (-5.2, -11.6, 0, 10.4, 9, 6.4, 'mc'), (-3.6, -9, 5, 7.2, 5, 2.4, 'mc')), A('base/torso/neck', R(0, -9.4, -2, -0.35, 0, 0), (-1.6, -2, -1.6, 3.2, 3, 3.2, 'ms')), hoodie('mc', 3.9, -7),
      A('base/torso/capeM', R(0, -9, 4.6, -0.5, 0, 0), (-6, 0, -0.5, 12, 21, 1, 'mc')), A('base/torso/ragsM', R(0, -1, -3, -0.62, 0, 0), (-4.6, 0, -0.5, 9.2, 10, 1, 'm2'))]
   + [A('base/torso/neck/head/crown%d' % k, R(round(3 * math.sin(k * 0.9), 2), -6.6, round(-3 * math.cos(k * 0.9), 2), 0, 0, round(3.14 + 0.35 * math.sin(k * 0.9), 2)), (-0.5, 0, -0.5, 1, 3.4, 1, 'bc')) for k in range(7)] + fish)
IDS.append('moreau')
cm.VIS['moreau'] = [('base/fish', 'mut == 1')] + [(p, 'mut != 1') for p in ('base/torso', 'base/thighL', 'base/thighR')]
cm.SWING['moreau'] = [('base/fish/fHead/fJaw', 0.35, 0.5, {41: 1, 42: 1, 44: 1})]

# ================================================================== Mia Winters: long dark hair, worn grey dress top and jeans; knife, later the chainsaw
MSH = D(c=(150, 146, 136), n=0.12, d='bruise'); MJN = D(c=(62, 70, 84), n=0.1); MHR = D(c=(40, 28, 22), n=0.08, d='fur'); MSK2 = D(c=(200, 178, 162), n=0.06, d='bruise'); MSW = D(c=(200, 120, 30), n=0.08); MST = D(c=(170, 174, 180), n=0.06)
shape(id='mia', pkg='mia', C='Mia', ppkg='jill', pm='JillModel', W=128, H0=64, clear=HAT + ['base/torso/neck/head/bob', 'base/torso/device'], sty=D(sh=MSH, jn=MJN, hr=MHR, ms=MSK2, bt=UBT, sw=MSW, st=MST, fc=face((200, 178, 162), (40, 28, 22), (190, 160, 60), mc=(120, 50, 50))),
  parts=humanoid(hips=[(-3.8, -1.5, -2.2, 7.6, 3.4, 4.4, 'jn')], torso=[(-3.8, -10, -2.3, 7.6, 10.4, 4.6, 'sh')], neck=[(-1.2, -2, -1.2, 2.4, 3, 2.4, 'ms')], head=[(-3, -6.8, -3, 6, 6.8, 6, 'fc')], arm=[(-1.5, 0, -1.5, 3, 9, 3, 'ms')], fore=[(-1.3, 0, -1.3, 2.6, 9, 2.6, 'ms')], hand=[(-1.3, 0, -1.3, 2.6, 3, 2.6, 'ms')],
      thigh=[(-1.9, 0, -1.9, 3.8, 7, 3.8, 'jn')], shin=[(-1.7, 0, -1.7, 3.4, 7, 3.4, 'jn')], foot=[(-1.7, 0, -4.2, 3.4, 2, 5.6, 'bt')])
   + [A('base/torso/neck/head/hair', Z, (-3.5, -7.3, -3.4, 7, 2, 7, 'hr'), (-3.6, -6, 0.2, 7.2, 13, 3.4, 'hr'), (-3.6, -6, -3.2, 1.2, 9, 3.4, 'hr'), (2.4, -6, -3.2, 1.2, 9, 3.4, 'hr')),
      grip('knife', (-0.6, -2, -0.6, 1.2, 3.6, 1.2, 'bt'), (-0.4, 1.4, -0.9, 0.8, 7, 1.8, 'st')), grip('csaw', (-1.8, -3, -2, 3.6, 7, 5, 'sw'), (-0.6, 4, -1, 1.2, 15, 3.4, 'st'))])
cm.VIS['mia'] = [('base/torso/armR/foreR/handR/csaw', 'mut == 1'), ('base/torso/armR/foreR/handR/knife', 'mut == 0')]

# ================================================================== Armadura: the Plaga that bursts out of the helmet
import variants_remake
PLA = V(176, 70, 66, n=0.12); PLB = D(c=(206, 196, 170), n=0.08, d='spike')
for a_ in ('armadura', 're4r_armadura'):
    sp = SPECS[a_]; sp['sty'].update(D(pl=PLA, pb=PLB)); cm.VIS.pop(a_, None)
    sp['parts'] = [p for p in sp['parts'] if 'plagaA' not in p['path']] + [A(ZC + '/neck/plagaA', 'PartPose.offset(0, -1, 0)', (-2.4, -5, -2.4, 4.8, 6, 4.8, 'pl'))] + [A(ZC + '/neck/plagaA/whip%d' % k, R(1.4 * (1 if k % 2 else -1), -4, 0, 2.7 - 0.5 * (k // 2), 0.9 * (1 if k % 2 else -1), 0), (-0.8, 0, -0.8, 1.6, 9, 1.6, 'pl')) for k in range(4)] \
        + [A(ZC + '/neck/plagaA/whip%d/blade%d' % (k, k), R(0, 8.4, 0, -1.4, 0, 0), (-0.5, 0, -0.8, 1, 7, 1.6, 'pb')) for k in range(4)]
    # forged plate around the body instead of boards in front of it
    steel, dark, edge = (D(c=(150, 152, 158), n=0.1), D(c=(18, 18, 20), n=0.03), D(c=(120, 100, 62), n=0.08)) if a_ == 'armadura' else (D(c=(112, 114, 124), n=0.12), D(c=(18, 18, 20), n=0.03), D(c=(134, 40, 36), n=0.1)); sp['sty'].update(D(pa=steel, pd=dark, pe=edge))
    sp['texfrom'] = ('zombie_labcoat', tone((14, 14, 16), (66, 66, 72)))   # mail between the plates
    sp['parts'] = [p for p in sp['parts'] if p['path'].split('/')[-1] not in ('plate', 'helm', 'skirt')] + [
        A(ZC + '/neck/head/helm', Z, (-3.9, -7.4, -4.2, 7.8, 7.8, 8.4, 'pa'), (-0.45, -8.9, -3.8, 0.9, 2.6, 8, 'pe'), (-3.3, -4.5, -4.55, 6.6, 0.7, 0.6, 'pd'), (-2.9, -3.2, -5.3, 5.8, 3, 1.7, 'pa')),
        A(ZC + '/cuirass', Z, (-5.1, -6.3, -3.3, 10.2, 7, 6.6, 'pa'), (-0.4, -5.6, -3.9, 0.8, 5.8, 0.9, 'pe'), (-3.6, -7.3, -3, 7.2, 1.9, 6, 'pa')), A('body/waist/cuirassW', Z, (-4.3, -6, -2.7, 8.6, 5.8, 5.4, 'pa'), (-4.5, -0.7, -2.9, 9, 1.1, 5.8, 'pe'))] \
        + [A('body/waist/tasset' + n, R(2.3 * s, 0, 0, 0, 0, -0.14 * s), (-2.5, -0.2, -2.9, 5, 4.4, 5.8, 'pa')) for n, s in (('L', 1), ('R', -1))] + [A(ZC + '/%sArm/pauldron%s' % (w, w[0].upper()), R(0.3 * s, -0.4, 0, 0, 0, -0.2 * s), (-2.6, -1.9, -2.7, 5.2, 4.4, 5.4, 'pa')) for w, s in (('left', 1), ('right', -1))] \
        + [A(ZC + '/%sArm/%sForearm/gauntlet' % (w, w), Z, (-1.95, 1.2, -1.95, 3.9, 3.6, 3.9, 'pa'), (-2.1, 0.2, -2.1, 4.2, 0.9, 4.2, 'pe')) for w in ('left', 'right')] + [A('body/%sThigh/greaveT' % w, Z, (-2.35, 0.9, -2.4, 4.7, 3.9, 4.7, 'pa')) for w in ('left', 'right')] \
        + [A('body/%sThigh/%sShin/greave' % (w, w), Z, (-2.2, 1.0, -2.3, 4.4, 3.9, 4.5, 'pa'), (-1.7, -1.3, -2.9, 3.4, 2.4, 1.8, 'pe'), (-2.1, 4.6, -4, 4.2, 1.5, 6, 'pa')) for w in ('left', 'right')]
    IDS.append(a_)

# ================================================================== RE3R / RE4R versions of the rebuilt creatures: same anatomy, own skin
def like(sid, src, sty=(), extra=(), **kw):
    old = SPECS[sid]; new = dict(SPECS[src]); new['sty'] = dict(new['sty']); new['sty'].update(sty); new['parts'] = list(new['parts']) + list(extra)
    new.update(id=sid, pkg=old['pkg'], C=old['C'], **{k: old.get(k) for k in ('clipfn', 'clipcls', 'clipent') if old.get(k)}, **kw); SPECS[sid] = new; IDS.append(sid); cm.VIS.pop(sid, None)
like('re4r_regenerador', 'regenerador', D(s=V(96, 98, 100)), texfrom=('zombie_labcoat', tone((40, 42, 46), (140, 142, 144))))
like('re4r_iron_maiden', 'iron_maiden', D(q=D(c=(96, 88, 82), n=0.1, d='spike')), texfrom=('zombie_labcoat', tone((44, 40, 40), (138, 126, 122))))
like('re3r_pale_head', 'pale_head', D(s=V(206, 190, 182)), texfrom=('zombie_labcoat', tone((120, 104, 98), (226, 212, 204))), extra=[A(ZC + '/ribsP', Z, (-3.6, -5, -2.9, 7.2, 0.8, 0.8, 's'), (-3.4, -3.2, -2.9, 6.8, 0.8, 0.8, 's'), (-3, -1.4, -2.9, 6, 0.8, 0.8, 's'))])
like('re4r_verdugo', 'verdugo', D(vb=D(c=(44, 36, 34), n=0.12, d='bruise'), v2=V(70, 56, 50)))
cm.SWING['re4r_verdugo'] = [(t, a, b, {40: 1, 41: 4}) for t, a, b, _ in cm.SWING['verdugo']]
like('re3r_hunter_beta', 'hunter_beta', D(t=D(c=(96, 60, 48), n=0.16, d='bruise'), t2=D(c=(124, 84, 62), n=0.16, d='bruise'), h=D(c=(70, 66, 56), n=0.12, d='bruise')), texfrom=('hunter', tone((26, 24, 20), (122, 116, 98))))

# ================================================================== Garrador: bare-chested brute, iron head-piece, three long blades on each arm
GSK2 = D(c=(176, 148, 130), n=0.1, d='bruise'); GLT = D(c=(62, 54, 48), n=0.12); GTR = D(c=(84, 92, 82), n=0.12); GIR = D(c=(110, 108, 104), n=0.12); GBL = D(c=(176, 178, 180), n=0.08, d='spike'); GPL = V(176, 64, 80, n=0.12)
shape(id='garrador', pkg='garrador', C='GarradorBody', ppkg='garrador', pm='GarradorModel', W=128, H0=64, clear=['base/torso/armL/foreL/handL/claw%d' % k for k in range(3)], sty=D(s=GSK2, l=GLT, t=GTR, i=GIR, b=GBL, p=GPL, fc=face((176, 148, 130), (170, 140, 122), (120, 60, 56), mc=(80, 30, 30))),
  parts=[A('base', 'PartPose.offset(0, 9, 0)', (-4.6, -2, -3, 9.2, 4.6, 6, 't'), (-5, -2.4, -3.3, 10, 1.8, 6.6, 'l')), A('base/torso', 'PartPose.offset(0, -2, 0)', (-5.8, -12, -3.4, 11.6, 12, 6.8, 's'), (-4.8, -4, -3.7, 9.6, 4, 7.4, 'l'), (-6, -12.2, -3.8, 2.6, 9, 7.6, 'l'), (3.4, -12.2, -3.8, 2.6, 9, 7.6, 'l')),
         A('base/torso/neck', 'PartPose.offset(0, -12, 0)', (-2.2, -2, -2.2, 4.4, 3, 4.4, 's')), A('base/torso/neck/head', 'PartPose.offset(0, -1.5f, 0)', (-3.4, -7, -3.5, 6.8, 7, 7, 'fc')),
         A('base/torso/neck/head/plateG', Z, (-3.9, -7.6, -3.9, 7.8, 2, 7.8, 'i'), (-3.9, -5.6, 1, 7.8, 5, 3, 'i'), (-3.9, -1.6, -4, 1.4, 1.8, 5, 'i'), (2.5, -1.6, -4, 1.4, 1.8, 5, 'i'), (-0.6, -5.8, -4.2, 1.2, 4, 0.8, 'i')),
         A('base/torso/plaga', 'PartPose.offset(0, -6, 3.5f)', (-2.8, -3, -0.6, 5.6, 6, 3.6, 'p'))]
   + both('base/torso/arm%s', lambda s: R(8 * s, -10, 0, 0, 0, -0.1 * s), (-2.6, 0, -2.6, 5.2, 11, 5.2, 's')) + both('base/torso/arm%s/fore%s', lambda s: R(0, 10.6, 0, -0.2, 0, 0), (-2.5, 0, -2.5, 5, 10, 5, 's'), (-2.9, 4.6, -2.9, 5.8, 5.4, 5.8, 'i')) + both('base/torso/arm%s/fore%s/hand%s', lambda s: 'PartPose.offset(0, 10, 0)', (-2.2, 0, -2.2, 4.4, 4, 4.4, 's'))
   + [A('base/torso/arm%s/fore%s/hand%s/claw%d' % (n, n, n, k), R((k - 1) * 1.7, -1, -1.6, 0.05, 0, -0.07 * (k - 1)), (-0.4, 0, -1.1, 0.8, 15 + 2 * (k == 1), 2, 'b')) for n in 'LR' for k in range(3)]
   + both('base/thigh%s', lambda s: R(3 * s, 1.5, 0, 0, 0, 0), (-2.6, 0, -2.6, 5.2, 8, 5.2, 't')) + both('base/thigh%s/shin%s', lambda s: 'PartPose.offset(0, 8, 0)', (-2.4, 0, -2.4, 4.8, 8, 4.8, 'l'), (-2.6, 0, -3, 5.2, 5, 1.2, 'i')) + both('base/thigh%s/shin%s/foot%s', lambda s: 'PartPose.offset(0, 8, 0)', (-2.6, 0, -4.8, 5.2, 2.4, 7, 'l')))

# ================================================================== Crow: a sleek black bird, not a block with a red face
CB = D(c=(20, 21, 27), n=0.14, d='fur'); CB2 = D(c=(30, 32, 44), n=0.14, d='fur'); CBK = D(c=(30, 28, 30), n=0.06); CEY = D(c=(120, 60, 24), n=0.02)
shape(id='crow', pkg='crow', C='CrowBody', ppkg='crow', pm='CrowModel', W=64, H0=32, clear=[], sty=D(b=CB, b2=CB2, k=CBK, e=CEY),
  parts=[A('body', R(0, 17.5, 0, -0.35, 0, 0), (-2, -2.1, -4, 4, 4.4, 7, 'b'), (-1.5, -1.8, 2, 3, 3, 4, 'b')), A('body/neck', R(0, -1, -3.6, -0.2, 0, 0), (-1.5, -1.6, -2.2, 3, 3.2, 3.6, 'b')), A('body/neck/head', R(0, -0.6, -1.5, 0.55, 0, 0), (-1.4, -1.9, -2.8, 2.8, 2.8, 3.4, 'b'), (-1.55, -1, -1.9, 0.5, 0.6, 0.6, 'e'), (1.05, -1, -1.9, 0.5, 0.6, 0.6, 'e')),
         A('body/neck/head/beak', 'PartPose.offset(0, -0.5f, -2.6f)', (-0.45, -0.5, -3, 0.9, 0.9, 3, 'k')), A('body/neck/head/jaw', 'PartPose.offset(0, 0.3f, -2.6f)', (-0.35, 0, -2.4, 0.7, 0.5, 2.4, 'k'))]
   + both('body/wing%s1', lambda s: R(2 * s, -1.5, -2, 0, -1.45 * s, -1.4 * s), (0, -0.35, -1, 4.6, 0.7, 5, 'b2')) + both('body/wing%s1/wing%s2', lambda s: R(4 * s, 0, 0, 0, 0, 0), (0, -0.3, -1, 4.6, 0.6, 4.4, 'b'))
   + [q for i in range(3) for q in both('body/wing%s1/wing%s2/feather%s' + str(i), lambda s: R(4 * s, 0, -0.5 + i * 1.5, 0, 0, 0), (0, -0.2, -1, 5, 0.4, 2, 'b2'))]
   + both('body/leg%s', lambda s: R(1 * s, 1.6, 0.5, 0.35, 0, 0), (-0.6, -0.3, -0.6, 1.2, 1.9, 1.2, 'b')) + both('body/leg%s/shin%s', lambda s: 'PartPose.offset(0, 1.5f, 0)', (-0.22, 0, -0.22, 0.44, 2.8, 0.44, 'k')) + both('body/leg%s/shin%s/foot%s', lambda s: 'PartPose.offset(0, 2.6f, 0)', (-0.2, 0, -2, 0.4, 0.4, 2.8, 'k'), (-0.9, 0, -1.5, 0.4, 0.4, 1.6, 'k'), (0.5, 0, -1.5, 0.4, 0.4, 1.6, 'k'))
   + [A('body/tail', R(0, -0.8, 4.4, -0.1, 0, 0), (-1.5, -0.35, 0, 3, 0.7, 5, 'b2')), A('body/tail/tailTip', 'PartPose.offset(0, 0, 4)', (-1.8, -0.25, 0, 3.6, 0.5, 3.6, 'b'))])

# ================================================================== the plants and Salazar's Queen Plaga (Plant 42 rig)
S42 = 'base/stem1'; H42 = S42 + '/stem2/head'
def petals(n, l, w, r, tilt, c, y=-9, z=-9): return [A('%s/petalX%d' % (H42, k), R(round(r * math.sin(2 * math.pi * k / n), 2), round(y - r * math.cos(2 * math.pi * k / n), 2), z, 0, 0, round(2 * math.pi * k / n + math.pi, 3)), (-0.1, 0, -0.1, 0.2, 0.2, 0.2, c)) for k in range(n)] \
    + [A('%s/petalX%d/petalY%d' % (H42, k, k), R(0, 0, 0, tilt, 0, 0), (-w / 2, 0, -1, w, l, 2, c)) for k in range(n)]
def tips(c, sp, r=3.6): return [q for n in range(6) for p in [S42 + '/t%d' % n + ''.join('/t%ds%d' % (n, i) for i in range(5))] for q in (A(p + '/bulbT', R(0, 0, -9, 0, 0, 0), (-r, -r, -2.2 * r, 2 * r, 2 * r, 2.4 * r, c)), A(p + '/thornT', R(0, 0, -9, 0, 0, 0), *[(x - 0.6, y - 0.6, -2.2 * r - 3.4, 1.2, 1.2, 4, sp) for x, y in ((-2, -2), (2, -2), (-2, 2), (2, 2), (0, 0))]))]
OLDP = [H42 + '/petal' + x for x in 'TBLR'] + [H42 + '/sacL', H42 + '/sacR']
PSH = D(c=(120, 88, 44), n=0.16, d='bruise'); PPT = D(c=(142, 62, 88), n=0.14, d='veins', vc=(92, 26, 52)); PTH = D(c=(206, 180, 112), n=0.1, d='spike'); PIN = D(c=(196, 150, 120), n=0.1)
shape(id='plant42', pkg='plant42', C='Plant42Flower', ppkg='plant42', pm='Plant42Model', W=256, H0=256, clear=OLDP, sty=D(b=PSH, p=PPT, t=PTH, i=PIN),
  parts=[A(H42, 'PartPose.offset(0, -20, 0)', (-15, -27, -7, 30, 28, 26, 'b'), (-5, -14, -12, 10, 10, 7, 'i'))] + petals(8, 26, 12, 5, -1.05, 'p', z=-8) + tips('b', 't')
   + [A(H42 + '/whip%d' % k, R(round(3 * math.sin(k * 1.257), 2), -9 + round(3 * math.cos(k * 1.257), 2), -11, -1.2 + 0.25 * math.cos(k * 1.257), round(0.4 * math.sin(k * 1.257), 2), 0), (-0.6, 0, -0.6, 1.2, 14, 1.2, 'i')) for k in range(5)])
IRD = D(c=(186, 30, 26), n=0.12, d='veins', vc=(110, 10, 14)); IPU = D(c=(132, 40, 140), n=0.16, d='bruise'); IGR = D(c=(60, 104, 64), n=0.12, d='veins', vc=(28, 60, 36)); ITP = D(c=(196, 40, 66), n=0.1)
ISH = D(c=(128, 18, 20), n=0.12, d='veins', vc=(74, 6, 10)); IST = D(c=(40, 62, 40), n=0.18, d='bruise')
shape(id='ivy', pkg='ivy', C='Ivy', ppkg='plant42', pm='Plant42Model', W=256, H0=256, clear=OLDP + [S42 + '/leaf%d' % k for k in range(4)], sty=D(r=IRD, r2=ISH, p=IPU, g=IGR, g2=IST, t=ITP),
  parts=[A(H42, 'PartPose.offset(0, -20, 0)', (-7, -9, -8, 14, 13, 13, 'p'), (-4.5, -5, -13, 9, 8, 7, 'p'))] + petals(6, 17, 11, 5, -1.35, 'p', y=-2, z=-9) + tips('t', 't', 2.8)
   + [A(S42 + '/stem2/eggShell%d' % k, R(0, y, z, t, 0, 0), (-w, -l, -3.5, 2 * w, 2 * l, 7, 'r' if k % 2 else 'r2')) for k, (y, z, w, l, t) in enumerate([(2, 5.5, 9, 9, -0.15), (-6, 7.5, 11.5, 10, 0.0), (-14, 7.5, 12.5, 10, 0.2), (-22, 5.0, 11.5, 9.5, 0.55), (-28.5, -0.5, 9.5, 9, 1.0), (-31.5, -8, 7, 8, 1.4)])]
   + [A(S42 + '/stem2/eggRim%d%d' % (k, s > 0), R(s * x, y, z, t, 0, -0.35 * s), (-3.2, -7, -5, 6.4, 14, 10, 'r')) for k, (x, y, z, t) in enumerate([(10, -8, 3.5, 0.1), (10.5, -18, 2.5, 0.4), (8, -26, -4, 0.9)]) for s in (1, -1)]
   + [A(S42 + '/stem2/arm%d' % k, R(5 * s, -12 - 6 * (k % 2), -2, -0.5 + 0.35 * (k % 2), 0, -0.25 * s), (-1.1, 0, -1.1, 2.2, 15, 2.2, 'g2')) for k, s in enumerate((1, 1, -1, -1))])
QFL = V(150, 96, 88, n=0.14); QFD = V(108, 60, 60, n=0.14); QBN = D(c=(210, 196, 160), n=0.08, d='spike'); QEY = D(c=(226, 180, 50), n=0.05); QMO = D(c=(90, 20, 26), n=0.1)
queen = [A(H42, 'PartPose.offset(0, -22, 0)', (-9, -16, -9, 18, 15, 20, 'q'), (-7, -10, -20, 14, 6, 13, 'q')), A(H42 + '/jawQ', R(0, -3, -8, 0.4, 0, 0), (-6.4, 0, -13, 12.8, 4, 15, 'q2')), A(H42 + '/orbQ', R(0, -14, -9, 0, 0, 0), (-4, -4, -4, 8, 8, 8, 'e'), (-1.2, -1.2, -4.7, 2.4, 2.4, 1.4, 'pu'))] \
   + [A(H42 + '/fangQ%d' % k, R(x, -4.4, z, 0, 0, 0), (-0.7, 0, -0.7, 1.4, 5, 1.4, 'b')) for k, (x, z) in enumerate([(-6, -19), (-2.4, -20), (2.4, -20), (6, -19), (-6.4, -14), (6.4, -14)])] \
   + [A(S42 + '/shellQ', Z, (-11, -34, 2, 22, 24, 12, 'q2'), (-8, -20, -9, 16, 14, 10, 'q')), A(S42 + '/manQ', R(0, -24, -8, 0.25, 0, 0), (-3, -9, -2, 6, 9, 4, 'cl'), (-2.4, -14.6, -2.4, 4.8, 5.6, 4.8, 'sf'), (-3, -15.6, -2.8, 6, 2, 5.6, 'sh'), (-5.6, -9, -1, 2.6, 8, 2.6, 'cl'), (3, -9, -1, 2.6, 8, 2.6, 'cl'))]
QST = D(q=QFL, q2=QFD, b=QBN, e=QEY, m=QMO, pu=DARK, cl=D(c=(60, 44, 88), n=0.1), sf=face((206, 196, 182), (196, 192, 186), (200, 60, 40)), sh=D(c=(196, 192, 186), n=0.08, d='fur'))
shape(id='salazar', pkg='salazar', C='Salazar', ppkg='plant42', pm='Plant42Model', W=256, H0=256, texfrom=('plant42', tone((44, 16, 18), (188, 126, 108))), clear=OLDP + [S42 + '/leaf%d' % k for k in range(4)], sty=QST, parts=queen)
like('re4r_salazar', 'salazar', D(q=V(132, 84, 88), q2=V(88, 52, 60)), texfrom=('plant42', tone((34, 14, 20), (160, 108, 104))))

# ================================================================== RE7 insects: every one its own animal
BUG = D(c=(74, 54, 34), n=0.16, d='bruise'); BUE = D(c=(104, 66, 30), n=0.14, d='veins', vc=(58, 34, 16)); BUL = D(c=(48, 34, 22), n=0.1, d='spike'); EYB = D(c=(24, 16, 14), n=0.04)
def bug_leg(seg, k, z, h, l=1.0): return both('head/%s/thighB%s%d' % (seg, '%s', k), lambda s: R(3.6 * s, -1.6, z, -0.55 * h, 0, -1.95 * s), (-0.7, 0, -0.7, 1.4, 6 * l, 1.4, 'l')) + both('head/%s/thighB%s%d/shinB%s%d' % (seg, '%s', k, '%s', k), lambda s: R(0, 6 * l - 0.4, 0, 0, 0, 1.75 * s), (-0.45, 0, -0.45, 0.9, 9.5 * l, 0.9, 'l'))
S1 = 's1'; S2 = 's1/s2'; S3 = 's1/s2/s3'
shape(id='bug_adult', pkg='bugadult', C='BugAdult', ppkg='larva', pm='LarvaModel', W=64, H0=64, texfrom=('larva', tone((30, 22, 14), (128, 92, 52))), sty=D(b=BUG, e=BUE, l=BUL, y=EYB),
  parts=both('head/chelB%s', lambda s: R(1.6 * s, -1.4, -4.2, 0.25, 0.45 * s, 0), (-0.7, -0.5, -7, 1.4, 1.2, 7.4, 'l')) + both('head/antB%s', lambda s: R(1.2 * s, -3.6, -3.6, -0.55, -0.5 * s, 0), (-0.2, -0.2, -13, 0.4, 0.4, 13, 'l'))
   + both('head/' + S1 + '/wingE%s', lambda s: R(0.3 * s, -5.8, 2, 0.02, 0.10 * s, 0.30 * s), (0, -0.6, 0, 4.6, 1.3, 20, 'e'))
   + bug_leg(S1, 0, 1.5, 0.75, 1.15) + bug_leg(S2, 1, 2.5, 0.05) + bug_leg(S3, 2, 3.0, -0.70, 1.25))
cm.GAIT['bug_adult'] = [('head/%s/thighB%s%d' % (g, n, k), 'x', -0.55 * h, 0.03, 0.11 + 0.02 * k, 0.55, (k + (n == 'R')) % 2 * math.pi, {}) for k, (g, h) in enumerate(((S1, 0.75), (S2, 0.05), (S3, -0.70))) for n in 'LR']
HV1 = D(c=(150, 118, 76), n=0.2, d='bruise'); HV2 = D(c=(112, 82, 48), n=0.2, d='bruise'); HVH = D(c=(26, 16, 10), n=0.05); HVL = D(c=(212, 186, 112), n=0.1)
shape(id='insect_nest', pkg='insectnest', C='InsectNest', ppkg='plant42', pm='Plant42Model', W=256, H0=256, clear=OLDP, sty=D(a=HV1, b=HV2, h=HVH, l=HVL),
  parts=[A('base/hive', Z, (-12, -14, -11, 24, 16, 22, 'a'), (-10, -22, -9, 21, 15, 19, 'b'), (-7, -31, -8, 16, 16, 15, 'a'), (-2, -37, -4, 9, 12, 9, 'b'), (-17, -8, -4, 11, 10, 12, 'b'), (7, -10, -13, 11, 12, 11, 'b'))]
   + [A('base/hive/eggH%d' % i, R(x, y, z, 0, 0, 0), (-w, -w, -w, 2 * w, 2 * w, 2 * w, c)) for i, (x, y, z, w, c) in enumerate([(-5, -10, -10.5, 2.6, 'h'), (3, -18, -9.5, 2.3, 'h'), (-11, -15, 1, 2.4, 'h'), (11.5, -9, -9, 2.2, 'h'), (1, -27, -8, 1.9, 'h'), (8.5, -21, 3, 2.2, 'h'), (-3, -16, 9.5, 2.6, 'h'), (-9.5, -7, -9, 1.7, 'l'), (5, -9, -11.5, 1.8, 'l'), (9, -15, -8, 1.6, 'l'), (-4, -23, -9, 1.5, 'l'), (4, -11, 10, 1.9, 'l'), (-10, -11, 7, 1.7, 'l')])])

# ================================================================== whole-body transformations: the person disappears inside a new, far bigger body (tools/sizes.py MUT enlarges it)
def morph(sid, root, parts, sty, drop):
    """root replaces the human body at mut 1; drop = leftovers of the old, human-sized mutation"""
    sp = SPECS[sid]; keep = [p for p in sp['parts'] if p['path'].split('/')[-1] not in drop]
    hips = [c for p in keep if p['path'] == 'base' for c in p['cubes']]
    keep = [dict(p, cubes=[]) if p['path'] == 'base' else p for p in keep] + [A('base/hipsM', Z, *hips)]
    sp['parts'] = keep + parts; sp['sty'].update(sty); sp['W'] = 256
    human = sorted({'base/' + p['path'].split('/')[1] for p in keep if '/' in p['path']} | {'base/torso', 'base/thighL', 'base/thighR'})
    cm.VIS[sid] = [v for v in cm.VIS.get(sid, []) if v[0].split('/')[-1] not in drop] + [(root, 'mut == 1')] + [(h, 'mut != 1') for h in human]
    if sid not in IDS: IDS.append(sid)
def side(n): return 1 if n == 'L' else -1

# Dimitrescu: a pale dragon, long neck, tattered wings, tentacled back; her own upper body rises from its shoulders
DG = V(178, 170, 160, n=0.12); DG2 = V(128, 112, 108, n=0.14); DWM = D(c=(150, 132, 122), n=0.14, d='veins', vc=(104, 60, 60)); DBN = D(c=(206, 196, 174), n=0.08, d='spike'); DMO = D(c=(120, 30, 34), n=0.12, d='mouth'); DR = 'base/dragon'
def wingD(s): return [A(DR + '/wingD' + 'LR'[s < 0], R(6.5 * s, -7, -5, 0, 0.25 * s, -0.75 * s), (0 if s > 0 else -20, -1.1, -1.1, 20, 2.2, 2.2, 'd2'), (0 if s > 0 else -20, -0.3, 0, 20, 0.6, 15, 'dw')),
    A(DR + '/wingD%s/wingE%s' % (('LR'[s < 0],) * 2), R(19.5 * s, 0, 0, 0, -0.2 * s, 0.55 * s), (0 if s > 0 else -25, -0.8, -0.8, 25, 1.6, 1.6, 'd2'), (0 if s > 0 else -13, -0.25, 0, 13, 0.5, 16, 'dw'), (12 if s > 0 else -25, -0.25, 0, 13, 0.5, 10, 'dw'))]
dragon = [A(DR, 'PartPose.offset(0, -5, 0)', (-8, -7, -14, 16, 14, 18, 'dg'), (-6.5, -6, 3, 13, 12, 13, 'dg'), (-6, -9.6, -11, 12, 5, 16, 'd2')),
  A(DR + '/neckD', R(0, -2, -13, -0.45, 0, 0), (-4.4, -4.4, -13, 8.8, 8.8, 15, 'dg')), A(DR + '/neckD/headD', R(0, 0, -12, 0.65, 0, 0), (-4.8, -5, -9, 9.6, 8, 11, 'dg'), (-3.4, -2.6, -19, 6.8, 5, 11, 'dg'), (-3, 2, -18, 6, 0.8, 14, 'dm')),
  A(DR + '/neckD/headD/jawD', R(0, 3.2, -3, 0.35, 0, 0), (-3, 0, -14, 6, 2.2, 15, 'd2'), (-2.6, -0.6, -13, 5.2, 0.8, 12, 'dm')),
  A(DR + '/neckD/headD/teethD', Z, *[(x - 0.4, 2, z, 0.8, 2.6, 0.8, 'db') for x in (-2.9, 2.9) for z in (-18.4, -15.6, -12.8, -10)]), A(DR + '/neckD/headD/hornD', R(0, -4, 0, 0.5, 0, 0), (-4.2, -1.2, 0, 1.6, 1.6, 9, 'db'), (2.6, -1.2, 0, 1.6, 1.6, 9, 'db'))] \
 + [A(DR + '/tailD' + ''.join('/tailD%d' % j for j in range(1, k + 1)), R(0, -1 if k == 0 else 0, 14 if k == 0 else 11.4, -0.18 if k == 0 else 0.06, 0, 0), (-w / 2, -w / 2, 0, w, w, 12.6, 'dg')) for k, w in enumerate((9.6, 7.4, 5.4, 3.6, 2))] + wingD(1) + wingD(-1) \
 + [q for n in 'LR' for k, z in enumerate((-9, 11)) for q in (A(DR + '/legD%s%d' % (n, k), R(7 * side(n), 2, z, 0.3 - 0.5 * k, 0, -0.12 * side(n)), (-3, -2, -3.4, 6, 12, 6.8, 'dg')), A(DR + '/legD%s%d/shinD%s%d' % (n, k, n, k), R(0, 9, 0, -0.45 + 0.6 * k, 0, 0.12 * side(n)), (-2.2, 0, -2.4, 4.4, 9.6, 4.8, 'd2'), (-3, 8, -4.6, 6, 2.4, 7, 'dg')),
      A(DR + '/legD%s%d/shinD%s%d/clawD%s%d' % (n, k, n, k, n, k), Z, *[(x, 8.8, -8, 1.1, 1.6, 4, 'db') for x in (-2.8, -0.55, 1.7)]))] \
 + [A(DR + '/tentD%d' % k, R(x, -8.6, z, a, 0, b), (-0.8, 0, -0.8, 1.6, 10, 1.6, 'd2')) for k, (x, z, a, b) in enumerate(((-4, 2, 2.4, 0.6), (4, 3, 2.3, -0.6), (-3, 8, 2.1, 0.3), (3, 9, 2.0, -0.3)))] \
 + [A(DR + '/ladyD', R(0, -8, -6, 0.12, 0, 0), (-3, -7, -2, 6, 8, 4, 'pd'), (-3.8, -13, -2.3, 7.6, 7, 4.6, 'pd')), A(DR + '/ladyD/neckL', R(0, -13, 0, 0, 0, 0), (-1.3, -2, -1.3, 2.6, 3, 2.6, 'pd')), A(DR + '/ladyD/neckL/faceL', R(0, -1.6, 0, 0, 0, 0), (-3, -6.8, -3, 6, 6.8, 6, 'fc')),
    A(DR + '/ladyD/neckL/faceL/hairL', Z, (-3.5, -7.4, -3.2, 7, 2, 6.8, 'bk'), (-3.5, -6, 0.4, 7, 5.6, 3.2, 'bk'))] \
 + [q for n in 'LR' for q in (A(DR + '/ladyD/upperD' + n, R(4.4 * side(n), -12, 0, -0.35, 0, -0.75 * side(n)), (-1.5, 0, -1.5, 3, 9, 3, 'pd')), A(DR + '/ladyD/upperD%s/lowerD%s' % (n, n), R(0, 8.6, 0, -1.0, 0, 0), (-1.3, 0, -1.3, 2.6, 9, 2.6, 'bk')), A(DR + '/ladyD/upperD%s/lowerD%s/clawE%s' % (n, n, n), R(0, 8.6, 0, 0, 0, 0), *[(x, 0, -0.4, 0.8, 7, 0.8, 'db') for x in (-1.3, -0.4, 0.5)]))]
morph('dimitrescu', DR, dragon, D(dg=DG, d2=DG2, dw=DWM, db=DBN, dm=DMO, pd=PSK), ('wingL', 'wingR', 'dhorn', 'dtail'))
cm.SWING['dimitrescu'] = [(DR + '/neckD/headD/jawD', 0.3, 0.6, {42: 1, 43: 1, 44: 2, 45: 1})]
def legs4(paths, amp, atk): return [(p_, 'x', r_, 0.0, 0.05, amp, ph_, {m: a * (1 if '0' in p_[-1] else 0) for m, a in atk.items()}) for p_, r_, ph_ in paths]
cm.GAIT['dimitrescu'] = legs4([(DR + '/legDL0', 0.3, 0.0), (DR + '/legDR0', 0.3, 3.14), (DR + '/legDL1', -0.2, 3.14), (DR + '/legDR1', -0.2, 0.0)], 0.5, {43: -0.9}) \
  + [(DR + '/wingDL', 'z', -0.75, 0.12, 0.09, 0.1, 0.0, {42: 1.1, 43: -0.6}), (DR + '/wingDR', 'z', 0.75, -0.12, 0.09, -0.1, 0.0, {42: -1.1, 43: 0.6}), (DR + '/neckD', 'x', -0.45, 0.06, 0.07, 0.05, 1.0, {43: 0.5, 44: 0.7, 45: 0.3}),
     (DR + '/tailD', 'y', 0.0, 0.18, 0.06, 0.2, 0.5, {42: 0.8}), (DR + '/tailD/tailD1', 'y', 0.0, 0.2, 0.06, 0.2, 1.1, {}), (DR + '/tailD/tailD1/tailD2', 'y', 0.0, 0.22, 0.06, 0.2, 1.7, {})]

# Heisenberg: a walking scrapyard - four girder legs, furnace chest, one arm a drill, the other a circular saw, his face in the middle
SCR = D(c=(96, 92, 88), n=0.14, d='metal'); RUS = D(c=(122, 78, 50), n=0.18, d='metal'); STL = D(c=(160, 162, 164), n=0.1, d='metal'); HOT = D(c=(255, 132, 30), n=0.08); MR = 'base/mechan'
def disc(path, pose, r, t, c, n=3, ax='x'):
    f = (lambda q: (-t / 2, -q, -q, t, 2 * q, 2 * q, c)) if ax == 'x' else (lambda q: (-q, -q, -t / 2, 2 * q, 2 * q, t, c))
    nm = path.split('/')[-1]; q = r * 0.76
    return [A(path, pose, f(q))] + [A('%s/%s_%d' % (path, nm, k), R(*((0, 0, 0) + ((k * math.pi / 2 / n, 0, 0) if ax == 'x' else (0, 0, k * math.pi / 2 / n)))), f(q)) for k in range(1, n)]
mech = [A(MR, 'PartPose.offset(0, -13.4f, 0)', (-11, -9, -8, 22, 17, 16, 'mr'), (-8, 7, -6, 16, 6, 12, 'mm')), A(MR + '/plateA', R(0, -8, -6, -0.3, 0.1, 0.06), (-9, -4, -3, 18, 9, 4, 'mm')), A(MR + '/plateB', R(2, 3, -8, 0.15, -0.1, -0.12), (-11, -3, -1.6, 9, 9, 3, 'ms')), A(MR + '/plateC', R(0, -6, 7, 0.25, 0, 0.1), (-10, -5, -1, 20, 12, 4, 'mm')),
  A(MR + '/furnace', R(3.4, 2, -8, 0, 0, 0), (-4, -3.6, -1.2, 8, 7.2, 2, 'mh'))] + [A(MR + '/furnace/chainG%d' % k, Z, (-4 + 2.5 * k, -4, -1.8, 0.9, 8, 0.9, 'mm')) for k in range(4)] \
 + [A(MR + '/tankP%d' % k, R(x, -8, 5, -0.25, 0, 0.12 * x / 6), (-1.5, -13, -1.5, 3, 14, 3, 'mm'), (-1.9, -14, -1.9, 3.8, 1.6, 3.8, 'mr')) for k, x in enumerate((-7, -2.6, 3, 7.4))] \
 + disc(MR + '/gearA', R(-8, 4, -8.6, 0, 0, 0), 5, 1.6, 'ms', ax='z') + disc(MR + '/gearB', R(10.6, 1, 2, 0, 0, 0), 6, 1.6, 'mr') \
 + [A(MR + '/neckM', R(0, -11, -6, 0.1, 0, 0), (-4.6, -1, -2.6, 9.2, 5, 5.4, 'hc'), (-1.7, -3, -1.6, 3.4, 3, 3.2, 'hk')), A(MR + '/neckM/faceM', R(0, -2.4, 0, 0, 0, 0), (-3.2, -7, -3.3, 6.4, 7, 6.6, 'fc')), A(MR + '/neckM/faceM/hairM', Z, (-3.6, -7.6, -3, 7.2, 2, 7, 'gy'), (-3.6, -6, 0.6, 7.2, 6.6, 3.2, 'gy'))] \
 + [q for n in 'LR' for q in (A(MR + '/plateS' + n, R(12 * side(n), -8, 0, 0, 0, 0.25 * side(n)), (-5, -5, -7, 10, 10, 14, 'mm')), A(MR + '/hammerU' + n, R(14 * side(n), -4, -1, -0.55, 0, -0.3 * side(n)), (-3, -1, -3, 6, 17, 6, 'mr')), A(MR + '/hammerU%s/hammerF%s' % (n, n), R(0, 15, 0, -0.75, 0, 0), (-3.6, -1, -3.6, 7.2, 15, 7.2, 'mm'), (-4.2, 4, -4.2, 8.4, 3, 8.4, 'ms')))] \
 + [A(MR + '/hammerUR/hammerFR/drillM', R(0, 14, 0, 0, 0, 0), (-4, 0, -4, 8, 4, 8, 'ms'), (-3, 4, -3, 6, 4, 6, 'ms'), (-2, 8, -2, 4, 4, 4, 'ms'), (-1, 12, -1, 2, 5, 2, 'ms'))] + disc(MR + '/hammerUL/hammerFL/sawM', R(0, 18, 0, 0, 0, 0), 11, 1.4, 'ms', 4) \
 + [q for n in 'LR' for k, z in enumerate((-5, 6)) for q in (A(MR + '/plateT%s%d' % (n, k), R(8.6 * side(n), 6, z, -0.35 + 0.7 * k, 0, -0.55 * side(n)), (-2.6, -1, -2.6, 5.2, 14.6, 5.2, 'mr'), (-3.2, 10.6, -3.2, 6.4, 4, 6.4, 'mm')), A(MR + '/plateT%s%d/plateU%s%d' % (n, k, n, k), R(0, 12.6, 0, 0.35 - 0.7 * k, 0, 0.6 * side(n)), (-2, 0, -2, 4, 12, 4, 'mm'), (-3.6, 10, -5, 7.2, 3, 9, 'mr')))]
morph('heisenberg', MR, mech, D(mm=SCR, mr=RUS, ms=STL, mh=HOT, hk=HSK), ('slug', 'slugGun'))
cm.SPIN['heisenberg'] = [(MR + '/hammerUR/hammerFR/drillM', 'y', 0.6), (MR + '/hammerUL/hammerFL/sawM', 'x', 0.9), (MR + '/gearA', 'z', 0.12), (MR + '/gearB', 'x', -0.1)]
cm.GAIT['heisenberg'] = [(MR + '/plateT%s%d' % (n, k), 'x', -0.35 + 0.7 * k, 0.0, 0.05, 0.4, 0.0 if (n == 'L') == (k == 0) else 3.14, {}) for n in 'LR' for k in (0, 1)] \
  + [(MR + '/hammerUR', 'x', -0.55, 0.05, 0.05, 0.1, 0.0, {40: -0.8, 42: -0.9, 43: -1.6, 44: -1.2}), (MR + '/hammerUL', 'x', -0.55, 0.05, 0.05, 0.1, 3.14, {40: -0.8, 43: -1.6, 44: -1.2, 45: -0.7}), (MR + '/hammerUL/hammerFL', 'x', -0.75, 0.04, 0.05, 0.05, 1.0, {43: 0.6, 45: 0.5}), (MR + '/hammerUR/hammerFR', 'x', -0.75, 0.04, 0.05, 0.05, 1.0, {42: 0.6, 43: 0.6})]

# Moreau's fish waddles on its stumps and works its tail
cm.GAIT['moreau'] = [('base/fish/legF%s%d' % (n, k), 'x', 0.0, 0.0, 0.05, 0.6, 0.0 if (n == 'L') == (k == 0) else 3.14, {}) for n in 'LR' for k in (0, 1)] + [('base/fish/fBack', 'y', 0.0, 0.05, 0.06, 0.12, 0.0, {42: 0.2, 45: 0.2}), ('base/fish/fBack/fTail', 'y', 0.0, 0.12, 0.06, 0.25, 0.8, {42: 0.4, 45: 0.4})]
cm.GAIT['saddler'] = []

# ================================================================== bodies of later forms: each one its own skeleton, shown only in its form
def stage(sid, forms, parts, sty, gait, human_until):
    """forms = {root: form shown in}; the human-shaped body disappears from form `human_until` on"""
    sp = SPECS[sid]; body = [p for p in sp['parts'] if p['path'] == 'base']; hips = body[0]['cubes'] if body else [(-4.5, -1.5, -2, 9, 3, 4, 'hipM')]
    sp['parts'] = [A('base', 'PartPose.offset(0, 6, 0)'), A('base/hipsM', Z, *hips)] + [p for p in sp['parts'] if p['path'] != 'base'] + parts; 
    if sid != 'simmons': sp['parts'].append(A('base/torso/neck/head/hatBrim', 'PartPose.offset(0, -8, 0)'))
    sp['sty'].setdefault('hipM', D(c=(24, 22, 24), n=0.1)); sp['sty'].update(sty)
    cm.VIS[sid] = [v for v in cm.VIS.get(sid, []) if v[0] not in forms and v[0] not in ('base/hipsM', 'base/torso', 'base/thighL', 'base/thighR')] + [(r, 'form %s' % f) for r, f in forms.items()] + [(h, 'form < %d' % human_until) for h in ('base/hipsM', 'base/torso', 'base/thighL', 'base/thighR')]
    cm.GAIT[sid] = gait
    if sid not in IDS: IDS.append(sid)
def walk4(root, rests, amp, atk):   # diagonal gait of legF/legB; atk swings the front pair
    return [('%s/leg%s%s' % (root, fb, n), 'x', rests[fb], 0.0, 0.05, amp, 0.0 if (n == 'L') == (fb == 'F') else 3.14, atk if fb == 'F' else {}) for fb in 'FB' for n in 'LR']
def claws(xs, y, z, w, l, c): return [(x - w / 2, y, z - l, w, w * 1.3, l, c) for x in xs]
def eggs(path, *balls): return [A('%s/egg%s%d' % (path, path.split('/')[-1].capitalize(), k), Z, (x - rx, y - ry, z - rz, 2 * rx, 2 * ry, 2 * rz, c)) for k, (x, y, z, rx, ry, rz, c) in enumerate(balls)]

# Simmons (RE6): the Centaur (canine body, its head a bony human torso, a spear for a spine), the Giganotosaurus with an eyeball in its mouth, the Mega Fly
SMU = D(c=(124, 70, 62), n=0.14, d='veins', vc=(74, 32, 34)); SMB = D(c=(196, 182, 152), n=0.1, d='veins', vc=(140, 116, 92)); SCL = D(c=(66, 58, 56), n=0.14, d='bruise'); SFL = D(c=(168, 40, 38), n=0.14, d='veins', vc=(96, 14, 20)); SEY = D(c=(226, 176, 60), n=0.05, d='eye'); SMO = D(c=(96, 22, 28), n=0.12, d='mouth')
SFX = D(c=(58, 54, 58), n=0.12, d='bruise'); SFA = D(c=(112, 78, 66), n=0.14, d='veins', vc=(66, 34, 34)); SFE = D(c=(150, 24, 20), n=0.16, d='bruise'); SWG = D(c=(176, 164, 138), n=0.1, d='veins', vc=(92, 70, 58)); BSM, RXM, FLM = 'base/beast', 'base/rex', 'base/fly'
centaur = [A(BSM, 'PartPose.offset(0, -8, 0)', (-6, -6, -11, 12, 13, 13, 'mu'), (-4.4, -4.6, 0, 8.8, 9, 12, 'mu'), (-5, -5.6, 10, 10, 10, 8, 'mu')),
  A(BSM + '/ridge', Z, *[(-1 + 0.3 * (k % 2), -8.4 - 1.2 * (k % 3), -8 + 4 * k, 1.6, 5, 2, 'sb') for k in range(6)]), A(BSM + '/ribsB', Z, *[(s * 5.7 - 0.6, -3 + 0.6 * k, -8 + 3 * k, 1.2, 8 - k, 1.2, 'sb') for s in (1, -1) for k in range(4)]),
  A(BSM + '/spear', R(0, -6, 8, 0.75, 0, 0), (-1.1, -1.1, 0, 2.2, 2.2, 12, 'sb')), A(BSM + '/spear/spearT', R(0, 0, 11.4, 1.25, 0, 0), (-0.9, -0.9, 0, 1.8, 1.8, 12, 'sb'), (-0.45, -0.45, 11, 0.9, 0.9, 8, 'sb')),
  A(BSM + '/trunkB', R(0, -2, -8.5, 0.18, 0, 0), (-3.6, -7, -3, 7.2, 9, 6.6, 'mu'), (-5.2, -14, -3.2, 10.4, 8, 6.6, 'sb'), (-1, -13, -3.8, 2, 11, 1.2, 'mu')), A(BSM + '/trunkB/ribF', Z, *[(s * 2.8 - 1.7, -12.6 + 2 * k, -4, 3.4, 0.9, 1.2, 'sb') for s in (1, -1) for k in range(4)]),
  A(BSM + '/trunkB/faceB', R(0, -13.4, -0.6, 0.1, 0, 0), (-2.9, -6.6, -3, 5.8, 6.6, 6, 'fc')), A(BSM + '/trunkB/faceB/hairB', Z, (-3.1, -7, -2.4, 6.2, 1.4, 5.6, 'hr'), (-3.1, -6, 0.8, 6.2, 4, 2.4, 'hr'))] \
 + both(BSM + '/trunkB/stump%s', lambda s: R(5 * s, -13, 0, 0.3, 0, -0.9 * s), (-1.4, 0, -1.4, 2.8, 7, 2.8, 'sb'), (-0.6, 6, -0.6, 1.2, 5, 1.2, 'sb')) \
 + both(BSM + '/legF%s', lambda s: R(5.6 * s, 1, -7, 0.32, 0, -0.10 * s), (-2.6, -3, -3, 5.2, 14, 6, 'mu')) + both(BSM + '/legF%s/lowF%s', lambda s: R(0, 10, 0, -0.55, 0, 0.10 * s), (-1.8, 0, -2, 3.6, 13, 4, 'mu')) + both(BSM + '/legF%s/lowF%s/pawF%s', lambda s: R(0, 12, 0, 0.23, 0, 0), (-2.8, 0, -4.4, 5.6, 2.8, 7, 'mu'), *claws((-2, 0, 2), 0.9, -4, 1.1, 5, 'sb')) \
 + both(BSM + '/legB%s', lambda s: R(4.6 * s, 1, 14, -0.45, 0, -0.08 * s), (-2.8, -3.4, -3.4, 5.6, 13, 7, 'mu')) + both(BSM + '/legB%s/lowB%s', lambda s: R(0, 8.6, -0.6, 1.0, 0, 0), (-1.7, 0, -1.9, 3.4, 11, 3.8, 'mu')) + both(BSM + '/legB%s/lowB%s/hockB%s', lambda s: R(0, 10, 0, -0.75, 0, 0.08 * s), (-1.3, 0, -1.4, 2.6, 7.4, 2.8, 'mu'), (-2.3, 6, -4.6, 4.6, 2.4, 6.6, 'mu'), *claws((-1.6, 0, 1.6), 6.8, -4, 0.9, 3.6, 'sb'))
giga = [A(RXM, 'PartPose.offset(0, -10, 0)', (-7, -8, -11, 14, 16, 15, 'mu'), (-6, -6.6, 2, 12, 13, 12, 'mu')), A(RXM + '/scalesR', Z, *[(x, -9.6 + 0.8 * abs(x + 3) / 3, z, 6, 4, 6.6, 'sc') for x in (-7, -0.4) for z in (-10, -2.6, 5)]), A(RXM + '/fleshR', Z, (-6.4, -8.9, -5.4, 5, 3, 4, 'sf'), (1.6, -8.8, 2.4, 4.6, 3, 4, 'sf')),
  A(RXM + '/neckR', R(0, -3, -9, -0.42, 0, 0), (-5, -5, -11, 10, 11, 14, 'mu'), (-4, -6.4, -9, 8, 3, 9, 'sc')), A(RXM + '/neckR/headR', R(0, 0, -10, 0.5, 0, 0), (-5.4, -6, -9, 10.8, 9, 11, 'mu'), (-4, -4.6, -21, 8, 6, 13, 'mu'), (-4.6, -7, -8, 9.2, 2.4, 9, 'sc'), (-3.4, 1, -20, 6.8, 0.9, 18, 'mo')),
  A(RXM + '/neckR/headR/eggEyeR', Z, (-2.3, 0.4, -12.6, 4.6, 4.6, 4.6, 'ey')), A(RXM + '/neckR/headR/teethR', Z, *[(x - 0.45, 1, z, 0.9, 3 + (k % 2), 0.9, 'sb') for x in (-3.5, 3.5) for k, z in enumerate((-20.4, -17.8, -15.2, -12.6, -10, -7.4))], *[(x - 0.45, 1, -20.6, 0.9, 3.4, 0.9, 'sb') for x in (-1.5, 1.5)]),
  A(RXM + '/neckR/headR/jawR', R(0, 3, -2, 0.42, 0, 0), (-3.7, 0, -17, 7.4, 3, 18, 'mu'), (-3, -0.5, -16, 6, 0.9, 15, 'mo'), *[(x - 0.4, -2.6, z, 0.8, 3, 0.8, 'sb') for x in (-3, 3) for z in (-15.6, -12.4, -9.2, -6)])] \
 + [A(RXM + '/tailR' + ''.join('/tailR%d' % j for j in range(1, k + 1)), R(0, -2 if k == 0 else 0, 12 if k == 0 else 11, -0.10 if k == 0 else 0.03, 0, 0), (-w / 2, -w / 2, -1, w, w * 1.05, 13, 'mu'), (-w / 4, -w / 2 - 1.2, 1, w / 2, 2, 5, 'sc')) for k, w in enumerate((10, 7.8, 5.6, 3.8, 2.2))] \
 + both(RXM + '/armR%s', lambda s: R(6.6 * s, 3, -8, -0.5, 0, -0.35 * s), (-1.7, 0, -1.7, 3.4, 7, 3.4, 'mu')) + both(RXM + '/armR%s/foreR%s', lambda s: R(0, 6.4, 0, -0.9, 0, 0.2 * s), (-1.3, 0, -1.3, 2.6, 6, 2.6, 'mu'), *[(x, 5.4, -0.5, 0.8, 4, 0.9, 'sb') for x in (-1.2, 0.4)]) \
 + both(RXM + '/legB%s', lambda s: R(6.6 * s, 2, 5, -0.5, 0, -0.06 * s), (-3.8, -5, -5, 7.6, 17, 10, 'mu')) + both(RXM + '/legB%s/lowR%s', lambda s: R(0, 10.6, -0.6, 1.05, 0, 0), (-2.7, -1, -3, 5.4, 12, 6, 'mu')) + both(RXM + '/legB%s/lowR%s/hockR%s', lambda s: R(0, 10, 0, -0.95, 0, 0), (-2, -1, -2.2, 4, 9.4, 4.4, 'mu')) \
 + both(RXM + '/legB%s/lowR%s/hockR%s/toeR%s', lambda s: R(0, 7, 0, 0.4, 0, 0.06 * s), (-3.8, 0, -7, 7.6, 3, 10, 'mu'), *claws((-2.8, 0, 2.8), 0.6, -6, 1.5, 5, 'sb'))
megafly = [A(FLM, 'PartPose.offset(0, -10, 0)', (-1, -1, -1, 2, 2, 2, 'sa'))] + eggs(FLM, (0, 0, -2, 8.4, 8, 9.4, 'sx'), (0, -1, 7, 4.4, 4.4, 4, 'sa')) \
 + [A(FLM + '/abdF', R(0, 0, 9, -0.22, 0, 0), (-1, -1, 0, 2, 2, 2, 'sa'))] + eggs(FLM + '/abdF', (0, 1, 7, 8.8, 8.2, 8, 'sa'), (0, 1.4, 14, 8, 7.4, 7.6, 'sx'), (0, 2, 20, 6, 5.6, 7, 'sa'), (0, 2.6, 26, 3.4, 3.2, 5, 'sx')) \
 + [A(FLM + '/headF', R(0, 0.6, -11, 0.12, 0, 0), (-4, -5, -6.6, 8, 8.4, 7, 'sx')), A(FLM + '/headF/eggEyeL', Z, (2, -6, -6.4, 7, 9.6, 8, 'se')), A(FLM + '/headF/eggEyeR', Z, (-9, -6, -6.4, 7, 9.6, 8, 'se')),
    A(FLM + '/headF/probF', R(0, 3, -4.4, -0.25, 0, 0), (-1.6, -1, -1.6, 3.2, 7, 3.2, 'sa')), A(FLM + '/headF/probF/eggLip', Z, (-3, 5, -2.6, 6, 3, 5.2, 'sf')), A(FLM + '/bristles', Z, *[(x, -11.6 - (k % 2), z, 0.5, 5, 0.5, 'sx') for k, (x, z) in enumerate(((-4, -6), (-1.6, -3), (1.4, -7), (4, -4), (-3, 1), (2.6, 1.6), (0, 4)))])] \
 + both(FLM + '/wingF%s', lambda s: R(4.6 * s, -6.6, -2, 0.16, 0, -0.32 * s), (0, -0.2, -3, 40, 0.4, 15, 'sw'), (0, -0.7, -3.4, 38, 1.4, 1.4, 'sx'), (4, -0.45, 1.6, 28, 0.9, 0.9, 'sx'), (6, -0.45, 6, 22, 0.8, 0.8, 'sx')) \
 + [q for k, (z, yaw, pit) in enumerate(((-7, 0.62, 0), (-1.5, 0.0, 0), (4, -0.62, 0))) for q in both(FLM + '/legF%d%%s' % k, lambda s: R(5.4 * s, 4, z, -yaw, 0, -2.2 * s), (-1.5, 0, -1.5, 3, 12, 3, 'sx')) + both(FLM + '/legF%d%%s/tibF%d%%s' % (k, k), lambda s: R(0, 11.4, 0, 0, 0, 1.75 * s), (-1.1, 0, -1.1, 2.2, 13, 2.2, 'sa'))
    + both(FLM + '/legF%d%%s/tibF%d%%s/tarF%d%%s' % (k, k, k), lambda s: R(0, 12.6, 0, 0, 0, 0.42 * s), (-0.7, 0, -0.7, 1.4, 11, 1.4, 'sx'), (-0.5, 10, -2, 1, 1, 2.4, 'sb'))]
SPECS['simmons']['parts'] = [p for p in SPECS['simmons']['parts'] if p['path'].split('/')[-1] not in ('mass', 'lump', 'spines', 'jawmass')]; cm.VIS['simmons'] = []
stage('simmons', {BSM: '== 1', RXM: '== 2', FLM: '>= 3'}, centaur + giga + megafly, D(mu=SMU, sb=SMB, sc=SCL, sf=SFL, ey=SEY, mo=SMO, sx=SFX, sa=SFA, se=SFE, sw=SWG),
  walk4(BSM, dict(F=0.32, B=-0.45), 0.55, {1: -1.1, 40: -0.8, 44: 0.2}) + [(BSM + '/trunkB', 'x', 0.18, 0.04, 0.07, 0.06, 0.5, {1: 0.4, 41: -0.3, 40: 0.5}), (BSM + '/spear', 'x', 0.75, 0.06, 0.06, 0.05, 0.0, {44: 1.6, 41: 0.7}), (BSM + '/spear/spearT', 'x', 1.25, 0.05, 0.06, 0.05, 1.0, {44: -0.9})]
  + [(RXM + '/legBL', 'x', -0.5, 0.0, 0.05, 0.5, 0.0, {43: -0.9}), (RXM + '/legBR', 'x', -0.5, 0.0, 0.05, 0.5, 3.14, {}), (RXM + '/neckR', 'x', -0.42, 0.05, 0.06, 0.05, 0.0, {1: 0.5, 42: 0.75, 46: -0.45, 47: -0.35}), (RXM + '/neckR/headR/jawR', 'x', 0.42, 0.05, 0.05, 0.0, 0.0, {1: 0.4, 42: 0.5, 46: 0.6, 47: 0.6}),
     (RXM + '/neckR/headR', 'y', 0.0, 0.08, 0.04, 0.05, 0.0, {}), (RXM + '/tailR', 'y', 0.0, 0.14, 0.05, 0.18, 0.4, {45: 0.3}), (RXM + '/tailR/tailR1', 'y', 0.0, 0.16, 0.05, 0.18, 1.0, {}), (RXM + '/tailR/tailR1/tailR2', 'y', 0.0, 0.18, 0.05, 0.18, 1.6, {})]
  + [(FLM + '/wingFL', 'z', -0.32, 0.42, 2.1, 0.0, 0.0, {}), (FLM + '/wingFR', 'z', 0.32, -0.42, 2.1, 0.0, 0.0, {}), (FLM + '/headF', 'x', 0.12, 0.06, 0.08, 0.0, 0.0, {48: -0.5, 49: 0.4}), (FLM + '/headF/probF', 'x', -0.25, 0.1, 0.1, 0.0, 0.0, {48: -0.7}), (FLM + '/abdF', 'x', -0.22, 0.05, 0.07, 0.0, 0.0, {50: 0.5})]
  + [(FLM + '/legF%d%s' % (k, n), 'x', -y, 0.03, 0.09, 0.22, 0.0 if (k + (n == 'R')) % 2 else 3.14, {49: -0.9 if k == 0 else 0}) for k, y in enumerate((0.62, 0.0, -0.62)) for n in 'LR'], 1)

# Nemesis (RE3): after the acid the parasite drags the remains along - a mound of flesh on four stumps, the old head still in front, tentacles all over its back
NFL = D(c=(150, 74, 70), n=0.14, d='veins', vc=(92, 34, 40)); NF2 = D(c=(176, 128, 112), n=0.12, d='bruise'); NBN = D(c=(206, 194, 164), n=0.08, d='spike'); NSK = D(c=(150, 132, 118), n=0.1, d='bruise'); NPU = D(c=(226, 128, 132), n=0.1, d='veins', vc=(190, 60, 76)); NMO = D(c=(92, 18, 26), n=0.12, d='mouth')
NFC = face((158, 140, 124), (120, 104, 92), (226, 226, 214), mc=(200, 186, 150)); MND = 'base/mound'
def feeler(root, n, x, y, z, rx, rz, segs=4, l=8, w=2.6, c='nf'):
    return [A(root + ''.join('/%s%d' % (n, j) for j in range(k + 1)), R(x, y, z, rx, 0, rz) if k == 0 else R(0, l - 0.6, 0, -0.34, 0, 0), (-(w - 0.4 * k) / 2, 0, -(w - 0.4 * k) / 2, w - 0.4 * k, l, w - 0.4 * k, c)) for k in range(segs)]
def feel_gait(root, n, rx, amp, atk): return [(root + ''.join('/%s%d' % (n, j) for j in range(k + 1)), 'x', rx if k == 0 else -0.34, amp, 0.08 + 0.01 * k, 0.06, k * 0.8, atk if k < 2 else {}) for k in range(3)]
mound = [A(MND, 'PartPose.offset(0, 0, 0)', (-2, -2, -2, 4, 4, 4, 'nf'))] + eggs(MND, (0, -1, 1, 11.5, 10, 13, 'nf'), (1, -8, 5, 9, 8.6, 10, 'n2'), (-6.5, -4, -5, 6, 7, 7, 'nf'), (7, -2, -4, 5.4, 7.4, 7, 'nf'), (0, 3, 14, 8, 7, 9, 'n2')) \
 + [A(MND + '/ribsN', Z, *[(s * 9.6 - 0.7, -7 + k, -4 + 3.6 * k, 1.4, 11 - k, 1.4, 'nb') for s in (1, -1) for k in range(4)]), A(MND + '/neckN', R(0, -5, -11, 0.55, 0, 0), (-3, -4, -3, 6, 7, 6, 'nf')), A(MND + '/neckN/faceN', R(0, -3, -1, -0.35, 0, 0), (-3.5, -7, -3.6, 7, 7.4, 7, 'nk')), A(MND + '/neckN/faceN/teethN', Z, *[(-2.7 + 1.1 * k, -2.4, -4.2, 0.8, 1.8, 0.9, 'nb') for k in range(5)]),
    A(MND + '/mawN', Z, (-4, 0.5, -13.4, 8, 5, 3, 'nm')), A(MND + '/fangsN', Z, *[(x - 0.5, y, -14, 1, 2.8, 1.2, 'nb') for y in (-0.2, 3.4) for x in (-3, -1, 1, 3)])] \
 + both(MND + '/legF%s', lambda s: R(9 * s, 2, -7, -0.3, 0, -0.42 * s), (-3, -2, -3, 6, 12, 6, 'nf')) + both(MND + '/legF%s/lowF%s', lambda s: R(0, 9, 0, 0.1, 0, 0.40 * s), (-2.4, 0, -2.4, 4.8, 10, 4.8, 'n2'), *claws((-2, 0, 2), 8, -2, 1.2, 5, 'nb')) \
 + both(MND + '/legB%s', lambda s: R(8 * s, 4, 12, 0.25, 0, -0.36 * s), (-3, -2, -3, 6, 10, 6, 'nf')) + both(MND + '/legB%s/lowB%s', lambda s: R(0, 7.6, 0, -0.25, 0, 0.36 * s), (-2.4, 0, -2.4, 4.8, 8.6, 4.8, 'n2'), *claws((-1.6, 0.4), 7, -2, 1.1, 3.6, 'nb'))
MFE = [('feA', -5, -13, 2, 2.6, 0.7), ('feB', 5, -14, 3, 2.5, -0.7), ('feC', -7, -9, 10, 2.2, 1.1), ('feD', 8, -9, 9, 2.2, -1.1), ('feE', 0, -15, 9, 2.1, 0.1), ('feF', -3, -14, -3, 2.9, 0.35)]
for f in MFE: mound += feeler(MND, *f)
MOUND = D(nf=NFL, n2=NF2, nb=NBN, nk=NFC, nm=NMO); MGAIT = walk4(MND, dict(F=-0.3, B=0.25), 0.4, {1: -1.0}) + [g for f in MFE for g in feel_gait(MND, f[0], f[4], 0.16, {5: 0.9, 6: 0.8, 8: 0.7})] + [(MND + '/neckN', 'x', 0.55, 0.06, 0.07, 0.04, 0.0, {1: 0.3, 40: -0.6}), (MND + '/neckN/faceN', 'y', 0.0, 0.2, 0.05, 0.0, 0.0, {})]
SPECS['nemesis'] = dict(id='nemesis', pkg='nemesis', C='NemesisBody', ppkg='nemesis', pm='NemesisModel', W=128, H0=64, clear=[], sty=D(), parts=both('base/torso/arm%s/shed%s', lambda s: Z, (-2.7, -1.4, -2.7, 5.4, 6, 5.4, 'nf')) + tumours('base/torso', 'NM', ((-6.4, -10.4, 1, 3), (-3.4, -11, 3, 2.6), (3, -7, 3.4, 2.4))))
cm.VIS['nemesis'] = [(p, 'form >= 1') for p in ('base/torso/armL/shedL', 'base/torso/armR/shedR', 'base/torso/tumorNM')] + [('base/thighL/coatL', 'form == 0'), ('base/thighR/coatR', 'form == 0')]
SPECS['nemesis']['sty'].update(t=NFL, t2=NF2)
stage('nemesis', {MND: '>= 2'}, mound, MOUND, MGAIT, 2)
SPECS['re2r_nemesis']['H0'] = 64; stage('re2r_nemesis', {MND: '>= 2'}, mound, D(MOUND, nf=D(c=(128, 52, 52), n=0.14, d='veins', vc=(70, 20, 26)), n2=D(c=(98, 84, 82), n=0.12, d='bruise')), MGAIT, 2)

# RE3 Remake: a hound-like runner whose arms became forelegs, then the wall of flesh in the NEST-2 test range: a gaping maw between two huge claws, studded with pink pustules
HND, WLL = 'base/hound', 'base/hulk'; RFL = D(c=(138, 60, 56), n=0.14, d='veins', vc=(76, 22, 28)); RSK = D(c=(96, 82, 78), n=0.14, d='bruise'); RDK = D(c=(52, 34, 38), n=0.16, d='veins', vc=(24, 12, 18))
hound = [A(HND, 'PartPose.offset(0, -9, 0)', (-8, -8, -12, 16, 15, 14, 'nf'), (-6, -5, 0, 12, 11, 11, 'rs'), (-5, -4, 9, 10, 9, 8, 'nf'), (-6.6, -10.4, -9, 13.2, 5, 9, 'rs')), A(HND + '/spineH', Z, *[(-0.9, -11.6 + 0.5 * k, -8 + 3.4 * k, 1.8, 4.6, 1.8, 'nb') for k in range(7)]),
  A(HND + '/neckH', R(0, -2, -11, 0.2, 0, 0), (-4.4, -4, -5, 8.8, 9, 8, 'nf')), A(HND + '/neckH/faceH', R(0, 0, -4.6, 0.05, 0, 0), (-4, -4.6, -6.4, 8, 6, 8, 'rs'), (-3.4, 0.4, -7, 6.8, 1.6, 5, 'nm'), *[(-3.2 + 1.15 * k, 0.6, -7.4, 0.85, 2.6, 1, 'nb') for k in range(6)]), A(HND + '/neckH/faceH/jawH', R(0, 2, -1.4, 0.4, 0, 0), (-3.6, 0, -6, 7.2, 2.6, 8, 'nf'), *[(-3 + 1.2 * k, -2, -6.2, 0.85, 2.6, 1, 'nb') for k in range(5)]), A(HND + '/neckH/faceH/eggEyeH', Z, (1, -3, -7.2, 2, 1.7, 1.7, 'ne'))] \
 + both(HND + '/legF%s', lambda s: R(7.6 * s, -2, -7, -0.25, 0, -0.30 * s), (-3.6, -3, -3.6, 7.2, 15, 7.2, 'nf')) + both(HND + '/legF%s/lowF%s', lambda s: R(0, 11, 0, -0.1, 0, 0.30 * s), (-3, 0, -3, 6, 14, 6, 'rs')) + both(HND + '/legF%s/lowF%s/pawF%s', lambda s: R(0, 13, 0, 0.35, 0, 0), (-3.8, -0.5, -4.4, 7.6, 3.4, 7.4, 'nf'), *claws((-2.8, 0, 2.8), 0.4, -4, 1.4, 7, 'nb')) \
 + both(HND + '/legB%s', lambda s: R(4.8 * s, 1, 12, -0.4, 0, -0.10 * s), (-2.8, -3, -3.2, 5.6, 13, 6.4, 'nf')) + both(HND + '/legB%s/lowB%s', lambda s: R(0, 9, 0, 0.85, 0, 0.1 * s), (-2, 0, -2.2, 4, 10, 4.4, 'rs')) + both(HND + '/legB%s/lowB%s/hockH%s', lambda s: R(0, 9, 0, -0.45, 0, 0), (-1.8, 0, -1.8, 3.6, 7.6, 3.6, 'nf'), (-2.6, 6.6, -4.6, 5.2, 2.4, 6.6, 'nf'), *claws((-1.7, 0, 1.7), 7.2, -4, 1, 3.6, 'nb'))
HFE = [('hfA', -7, -9, -6, 2.3, 0.7), ('hfB', 7, -9, -6, 2.3, -0.7), ('hfC', -5, -9, 0, 1.9, 0.5), ('hfD', 5, -9, 0, 1.9, -0.5)]
for f in HFE: hound += feeler(HND, *f, segs=4, l=7, w=2.2)
hulk = [A(WLL, 'PartPose.offset(0, -2, 0)', (-3, -3, -3, 6, 6, 6, 'nf'))] + eggs(WLL, (0, 8, 5, 17, 11, 15, 'rd'), (0, -4, 3, 13.4, 13, 11, 'nf'), (0, -18, 2, 11, 10.5, 9.4, 'nf'), (-10, -16, 2, 7, 7.6, 7.6, 'rs'), (10, -16, 2, 7, 7.6, 7.6, 'rs')) \
 + [A(WLL + '/headW', R(0, -24, -4, 0.12, 0, 0), (-7, -9, -8, 14, 9, 13, 'nf'), (-6, -1.6, -8.6, 12, 2, 11, 'nm'), *[(-5.8 + 1.7 * k, -1, -9, 1.2, 4.6 + (k % 2) * 1.4, 1.3, 'nb') for k in range(7)]), A(WLL + '/headW/eggEyeW', Z, (2, -7.4, -9, 3, 2.6, 2.6, 'ne')),
    A(WLL + '/headW/jawW', R(0, 1, 0, 0.62, 0, 0), (-6.6, 0, -9, 13.2, 5, 13, 'nf'), (-5.6, -0.6, -8, 11.2, 1.2, 11, 'nm'), *[(-5.4 + 1.8 * k, -4.2, -9, 1.2, 5, 1.3, 'nb') for k in range(7)]),
    A(WLL + '/chestMaw', Z, (-5, -13, -9.4, 10, 12, 4, 'nm'), *[(s * 5.4 - 0.8, -13 + 2.8 * k, -11.4, 1.6, 1.4, 5, 'nb') for s in (1, -1) for k in range(5)]), A(WLL + '/hornsW', Z, *[(s * (4 + 3.4 * k) - 0.9, -31 + 3 * k, 5, 1.8, 9, 1.8, 'nb') for s in (1, -1) for k in range(3)])] \
 + eggs(WLL + '/pust', *[(x, y, z, r, r, r, 'np') for x, y, z, r in ((-8, -8, -6, 3.2), (9, -5, -5, 2.8), (-13, -19, -3, 2.8), (6, -24, -5, 2.4), (-4, 6, -9, 3.4), (12, 6, -6, 3), (13, -20, -2, 2.6))]) \
 + both(WLL + '/legF%s', lambda s: R(14 * s, -17, 0, -0.55, 0, -0.62 * s), (-4.4, -3, -4.4, 8.8, 20, 8.8, 'nf')) + both(WLL + '/legF%s/lowF%s', lambda s: R(0, 15, 0, -0.5, 0, 0.55 * s), (-3.8, 0, -3.8, 7.6, 19, 7.6, 'rs')) + both(WLL + '/legF%s/lowF%s/clawW%s', lambda s: R(0, 18, 0, 0.5, 0, 0), (-5, -1, -4.6, 10, 5, 8, 'nf'), *claws((-3.8, -1.3, 1.3, 3.8), 1, -3.6, 1.7, 11, 'nb'))
hulk.insert(1, A(WLL + '/pust', Z))
WFE = [('wfA', -9, -22, 6, 2.3, 0.8), ('wfB', 9, -22, 6, 2.3, -0.8), ('wfC', 0, -24, 9, 2.1, 0.0), ('wfD', -13, 10, 0, -0.9, 1.0), ('wfE', 13, 10, 0, -0.9, -1.0), ('wfF', -8, 12, -4, -1.15, 0.4), ('wfG', 8, 12, -4, -1.15, -0.4)]
for f in WFE: hulk += feeler(WLL, *f, segs=4, l=10, w=4.2)
stage('re3r_nemesis', {HND: '== 1', WLL: '>= 2'}, hound + hulk, D(nf=RFL, rs=RSK, rd=RDK, nb=NBN, nm=NMO, ne=D(c=(232, 226, 200), n=0.04, d='eye'), np=NPU),
  walk4(HND, dict(F=-0.25, B=-0.4), 0.6, {1: -1.2, 42: -1.0}) + [(HND + '/neckH', 'x', 0.2, 0.05, 0.08, 0.06, 0.0, {1: 0.3, 41: 0.4}), (HND + '/neckH/faceH/jawH', 'x', 0.4, 0.08, 0.06, 0.0, 0.0, {41: 0.5, 42: 0.4})] + [g for f in HFE for g in feel_gait(HND, f[0], f[4], 0.14, {5: 0.9, 6: 0.8, 8: 0.7})]
  + [(WLL + '/legF' + n, 'x', -0.55, 0.05, 0.05, 0.25, 0.0 if n == 'L' else 3.14, {1: -0.9 if n == 'R' else 0, 43: -1.5}) for n in 'LR'] + [(WLL + '/headW', 'x', 0.12, 0.06, 0.05, 0.0, 0.0, {41: 0.5, 43: -0.3, 44: -0.5}), (WLL + '/headW/jawW', 'x', 0.62, 0.1, 0.05, 0.0, 0.0, {41: 0.3, 44: 0.35})] + [g for f in WFE[:3] for g in feel_gait(WLL, f[0], f[4], 0.14, {5: 0.9, 6: 0.8, 8: 0.7})], 1)

# ================================================================== weapons that reached through the floor
def edit(sid, f): SPECS[sid]['parts'] = [q for q in map(f, SPECS[sid]['parts']) if q]; IDS.append(sid)
edit('re4r_krauser', lambda p: None if p['path'].endswith('/blade') else p)   # knife first; the arm blade is his mutation (mutBlade)
edit('re4r_el_gigante', lambda p: dict(p, pose=R(0, 1.5, 0, CARRY, 0, 0)) if p['path'].endswith('/club') else p)
edit('soldat', lambda p: dict(p, cubes=[(c[0], c[1] * 0.6, c[2], c[3], c[4] * 0.6) + tuple(c[5:]) for c in p['cubes']]) if '/drill' in p['path'] else p)

edit('colmillos', lambda p: None if p['path'].split('/')[-1] in ('spines', 'spines2', 'horns', 'tent') else p)   # a wolf ...
SPECS['colmillos']['parts'] += [A('body/chest/backT%d' % k, R(1.6 * x, -3, -7 + 1.5 * k, 2.5 - 0.25 * k, 0, 0.35 * x), (-0.55, 0, -0.55, 1.1, 9, 1.1, 'tn')) for k, x in enumerate((-1, 1, -0.6, 0.8))] + [A('body/chest/backT%d/tipT%d' % (k, k), R(0, 8.6, 0, -0.9, 0, 0), (-0.4, 0, -0.4, 0.8, 9, 0.8, 'tn')) for k in range(4)]
cm.VIS['colmillos'] = [('body/chest/backT%d' % k, 'move == 40') for k in range(4)]   # ... until the Plaga lashes out of its back

# J'avo (RE6) go armed: every other one with a submachine gun, the rest with a machete - until the arm itself mutates
JH = 'base/torso/armR/foreR/handR/'; SPECS['javo']['sty'].update(gn=D(c=(44, 46, 52), n=0.06), gm=D(c=(86, 90, 98), n=0.06), bd=D(c=(168, 172, 178), n=0.1, d='metal'), gp=D(c=(52, 38, 28), n=0.08))
SPECS['javo']['parts'] += [A(JH + 'smg', 'PartPose.offsetAndRotation(0, 2, -1, -1.5f, 0, 0)', (-0.8, -1.3, -6, 1.6, 2.4, 8, 'gn'), (-0.4, -0.8, -10, 0.8, 0.8, 4, 'gm'), (-0.6, 1, -4.4, 1.2, 4.6, 1.6, 'gn'), (-0.6, 0.8, -0.6, 1.2, 3, 1.4, 'gp'), (-0.5, -1, 2, 1, 1.4, 4, 'gm')),
                           grip('machete', (-0.6, -2, -0.6, 1.2, 3.4, 1.2, 'gp'), (-0.35, 1.2, -1.1, 0.7, 10, 2.2, 'bd'))]
cm.VIS['javo'] = cm.VIS['javo'] + [(JH + 'smg', 'e.getId() % 2 == 0 && (mut & 15) == 0'), (JH + 'machete', 'e.getId() % 2 != 0 && (mut & 15) == 0')]; IDS.append('javo')

# Mutated Jack (RE7 boat house): a storey-high heap of mould on two dragging arms, his own face stuck in front of it, orange nodules all over - the weak spots
JR = 'base/jmass'; JM = D(c=(52, 48, 48), n=0.14, d='veins', vc=(26, 22, 24)); JM2 = D(c=(98, 74, 66), n=0.14, d='veins', vc=(58, 34, 34)); JOR = D(c=(246, 142, 34), n=0.06, d='eye'); JFE = [('jfA', -6, -20, 6, 2.4, 0.7), ('jfB', 7, -19, 6, 2.4, -0.7), ('jfC', 0, -24, 5, 2.2, 0.0)]
jmass = [A(JR, 'PartPose.offset(0, -6, 0)', (-3, -3, -3, 6, 6, 6, 'jm'))] + eggs(JR, (0, 9, 4, 13, 12, 14, 'jm'), (0, -7, -1, 12.4, 12, 10.6, 'jm'), (2, -18, 3, 9.4, 8.4, 8.6, 'j2'), (0, 13, 15, 9, 8.6, 9, 'j2'), (-11, -11, -2, 6.6, 7.4, 7.2, 'j2'), (11.4, -12, -2, 7.4, 8, 7.4, 'jm')) \
 + [A(JR + '/neckJ', R(-1, -16, -8, 0.6, 0, 0.12), (-3.6, -6, -3.6, 7.2, 9, 7.2, 'j2')), A(JR + '/neckJ/faceJ', R(0, -5, -1, -0.5, 0, 0), (-4, -8.4, -4.2, 8, 8.6, 8.4, 'fc')), A(JR + '/neckJ/faceJ/hairJ', Z, (-4.5, -7.6, 0.8, 9, 6, 4, 'gh'), (-3, -1.6, -5, 6, 3, 2.2, 'gh')),
    A(JR + '/mawJ', Z, (-4.6, -8, -12.4, 9.2, 13, 4, 'jo'), *[(q * 4.8 - 0.8, -8 + 2.6 * k, -14.4, 1.6, 1.4, 5, 'jb') for q in (1, -1) for k in range(5)])] \
 + both(JR + '/legF%s', lambda q: R(13.6 * q, -12, -3, -0.5, 0, -0.42 * q), (-4, -3, -4, 8, 21, 8, 'jm')) + both(JR + '/legF%s/lowF%s', lambda q: R(0, 16.6, 0, -0.32, 0, 0.40 * q), (-3.4, 0, -3.4, 6.8, 19, 6.8, 'j2')) \
 + both(JR + '/legF%s/lowF%s/pawF%s', lambda q: R(0, 17.6, 0, 0.75, 0, 0), (-4, 0, -5, 8, 4, 8, 'jm'), *claws((-2.8, 0, 2.8), 1.4, -4, 1.3, 6, 'jb')) \
 + both(JR + '/armS%s', lambda q: R(8.6 * q, 1, -9, -0.95, 0, -0.55 * q), (-1.7, -1, -1.7, 3.4, 11, 3.4, 'sk')) + both(JR + '/armS%s/foreS%s', lambda q: R(0, 9.4, 0, -0.8, 0, 0.5 * q), (-1.4, 0, -1.4, 2.8, 10, 2.8, 'sk'), *[(x, 9, -0.4, 0.7, 4, 0.8, 'jb') for x in (-1.4, -0.35, 0.7)]) \
 + both(JR + '/legB%s', lambda q: R(8.6 * q, 14, 12, 0.25, 0, -0.3 * q), (-3.4, -3, -3.4, 6.8, 9, 6.8, 'jm')) + both(JR + '/legB%s/lowB%s', lambda q: R(0, 4.6, 0, -0.4, 0, 0.3 * q), (-2.8, 0, -4, 5.6, 6.6, 7, 'j2')) \
 + [A(JR + '/orbsJ', Z)] + eggs(JR + '/orbsJ', *[(x, y, z, r, r, r, 'jy') for x, y, z, r in ((-8, -1, -9.4, 3), (8.6, 5, -8.4, 3.4), (-12, -16, -6.6, 2.7), (8, -23, -2.4, 3), (-6.4, 14, -8, 2.9), (13, -4, 5, 3), (3, -14, -10.6, 2.4), (-9, 6, 11, 3.2))])
for f in JFE: jmass += feeler(JR, *f, segs=4, l=9, w=3, c='jm')
sp = SPECS['jack_baker']; sp['parts'] = [q for q in sp['parts'] if q['path'].split('/')[-1] not in ('maw', 'tendL', 'tendR')]; hips = [c for q in sp['parts'] if q['path'] == 'base' for c in q['cubes']]
sp['parts'] = [dict(q, cubes=[]) if q['path'] == 'base' else q for q in sp['parts']] + ([A('base/hipsM', Z, *hips)] if hips else []) + jmass; sp['sty'].update(jm=JM, j2=JM2, jo=D(c=(112, 22, 26), n=0.12, d='mouth'), jb=D(c=(206, 194, 164), n=0.08, d='spike'), jy=JOR); sp['W'] = 256
cm.VIS['jack_baker'] = [v for v in cm.VIS['jack_baker'] if v[0].split('/')[-1] not in ('maw', 'tendL', 'tendR', 'mass', 'lump')] + [(JR, 'mut == 2')] + [(h, 'mut != 2') for h in ('base/hipsM', 'base/torso', 'base/thighL', 'base/thighR')]
cm.GAIT['jack_baker'] = walk4(JR, dict(F=-0.5, B=0.25), 0.4, {}) + [(JR + '/neckJ', 'x', 0.6, 0.06, 0.06, 0.05, 0.0, {}), (JR + '/neckJ/faceJ', 'z', 0.0, 0.10, 0.04, 0.0, 0.0, {})] + [g for f in JFE for g in feel_gait(JR, f[0], f[4], 0.15, {})] + [(JR + '/armS' + n, 'x', -0.95, 0.12, 0.09, 0.05, 0.0 if n == 'L' else 1.7, {}) for n in 'LR']
IDS.append('jack_baker')

# Lady Dimitrescu's claws slide out of her fingertips only for the blows that use them
SPECS['dimitrescu']['sty']['cw'] = D(c=(196, 188, 172), n=0.08, d='spike')
SPECS['dimitrescu']['parts'] += [A('base/torso/arm%s/fore%s/hand%s/talons%s' % (n, n, n, n), R(0, 2.6, 0, -0.12, 0, 0), *[(-1.7 + 0.95 * k, 0, -0.5, 0.55, 12.5 - abs(k - 1.4) * 1.2, 1.0, 'cw') for k in range(4)]) for n in 'LR']
cm.VIS['dimitrescu'] = cm.VIS.get('dimitrescu', []) + [('base/torso/arm%s/fore%s/hand%s/talons%s' % (n, n, n, n), 'mut == 0 && (move == 40 || move == 48 || move == 50 || move == 51)') for n in 'LR']; IDS.append('dimitrescu')

# mould and Uroboros tentacle out of the right hand, there for that blow only (the nemesis rig has its own)
WHIP = 'base/torso/armR/foreR/handR'
def whip(sid, col, cond, n=5, l=8.5, w=2.6):
    sp = SPECS[sid]; sp['parts'] = [q for q in sp['parts'] if '/whip0' not in q['path']]; sp['sty']['wh'] = V(*col, n=0.14)
    sp['parts'] += [A(WHIP + ''.join('/whip%d' % j for j in range(k + 1)), R(0, 2 if k == 0 else l - 0.7, 0, 0.1, 0, 0), (-(w - 0.42 * k) / 2, 0, -(w - 0.42 * k) / 2, w - 0.42 * k, l, w - 0.42 * k, 'wh')) for k in range(n)]
    cm.VIS[sid] = cm.VIS.get(sid, []) + [(WHIP + '/whip0', cond)]
    if sid not in IDS: IDS.append(sid)
whip('eveline', (34, 32, 34), 'move == 42'); whip('wesker', (44, 34, 36), 'mut == 1 && move == 41', n=6, l=9, w=3.2)
# Mendez: the back limbs are as long as he is tall, three joints and a hook
mz = SPECS['mendez']; mz['parts'] = [q for q in mz['parts'] if '/bk' not in q['path']]; mz['sty']['bh'] = D(c=(206, 192, 164), n=0.08, d='spike')
mz['parts'] += both('base/torso/bk%s', lambda q: R(3 * q, -8, 3, 0.6, 0.35 * q, 0), (-1.5, -1.5, 0, 3, 3, 13, 'f2')) + both('base/torso/bk%s/s2', lambda q: R(0, 0, 12.4, -1.0, 0, 0), (-1.2, -1.2, 0, 2.4, 2.4, 15, 'f2')) + both('base/torso/bk%s/s2/s3', lambda q: R(0, 0, 14.4, -0.7, 0, 0), (-0.9, -0.9, 0, 1.8, 1.8, 7, 'f2'), (-0.5, -0.5, 6, 1, 1, 6, 'bh'))
if 'mendez' not in IDS: IDS.append('mendez')

# Miranda (RE8), spider shape: three pairs of black legs carry her and stab; the lower wings fold into them
mi = SPECS['miranda']; mi['parts'] = [q for q in mi['parts'] if '/spL' not in q['path'] and '/spR' not in q['path']]; mi['sty'].update(sl=V(38, 34, 38, n=0.14), sb=D(c=(118, 104, 92), n=0.08, d='spike'))
SPID = [(k, z, ry) for k, z, ry in ((0, 0, 0.75), (1, 2, 0.05), (2, 4, -0.65))]
for k, z, ry in SPID:
    P_ = 'base/sp%s' + str(k); mi['parts'] += both(P_, lambda q: R(3.4 * q, -7, z, 0, ry * q, -2.15 * q), (-1.6, 0, -1.6, 3.2, 21, 3.2, 'sl')) + both(P_ + '/sq%s' + str(k), lambda q: R(0, 20.2, 0, 0, 0, 1.75 * q), (-1.3, 0, -1.3, 2.6, 23, 2.6, 'sl')) + both(P_ + '/sq%s' + str(k) + '/sr%s' + str(k), lambda q: R(0, 22.2, 0, 0, 0, 0.3 * q), (-0.8, 0, -0.8, 1.6, 12, 1.6, 'sb'))
cm.VIS['miranda'] = [v for v in cm.VIS['miranda'] if '/sp' not in v[0] and '/wingC' not in v[0]] + [('base/torso/wingC' + n, 'mut == 1') for n in 'LR'] + [('base/sp%s%d' % (n, k), 'mut == 2') for n in 'LR' for k in range(3)]
cm.GAIT['miranda'] = [('base/sp%s%d' % (n, k), 'y', (1 if n == 'L' else -1) * ry, 0.03, 0.06, 0.32, k * 2.1 + (0 if n == 'L' else 3.14), {}) for n in 'LR' for k, z, ry in SPID]
if 'miranda' not in IDS: IDS.append('miranda')

if __name__ == '__main__':
    for i in sys.argv[1:] or IDS: vgen(SPECS[i])
    import json; json.dump({'VIS': cm.VIS, 'SPIN': cm.SPIN, 'SWING': cm.SWING, 'HOLD': cm.HOLD, 'GAIT': cm.GAIT}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'canon_vis.json'), 'w'), indent=1)
