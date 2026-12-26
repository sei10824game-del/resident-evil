"""Canonical sizes. (height m, girth G where 1.0 = average human build, Gm = how broad the model's own cubes already are).
Generates entity/CreatureSizes.java: hitbox + extra render scale on top of each renderer's own scale. Run: python3 tools/sizes.py
After changing a body (tools/physique.py) measure again: SHOT=-Dshot.sizes=true tools/shots.sh /tmp/x | grep ^SIZE > m.txt; python3 tools/sizes.py m.txt
(stores the height each body has at scale 1 in tools/heights.json, so everybody ends up exactly as tall as the table says)."""
import json, os, re, sys
J = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src/main/java/com/reevil/')
NATIVE = {'mrx': 2.31, 'nem': 2.4, 'gan': 2.63, 'zom': 2.0}   # visual height (blocks) of each rig at scale 1
RIGOF = {}
for r, ids in {'mrx': 'wesker jill heisenberg jack_baker verdugo ustanak dimitrescu sturm urias ndesu ogroman mendez el_gigante executioner_majini gnezdo daughter marguerite soldat mr_x re2r_mr_x re4r_el_gigante re4r_verdugo reaper napad haos uroboros moreau mia',
               'nem': 'nemesis re2r_nemesis re3r_nemesis miranda saddler simmons eveline',
               'gan': 'ganado zealot salvador chainsaw_majini majini gatling_majini javo molded quick_molded blade_molded arm_molded molded_fang molded_eyeless krauser re4r_ganado re4r_krauser',
               'zom': 'zombie re1r_zombie re2r_zombie re3r_zombie pale_head re3r_pale_head armadura re4r_armadura iron_maiden re4r_iron_maiden regenerador re4r_regenerador fat_molded'}.items():
    for i in ids.split(): RIGOF[i] = r
# id: (T, G, Gm)
T = {
 'el_gigante': (7.0, 1.6, 1.4), 're4r_el_gigante': (7.0, 1.5, 1.0), 'ogroman': (9.0, 1.9, 1.5), 'executioner_majini': (2.35, 1.35, 1.33), 'ndesu': (2.9, 1.5, 1.0), 'sturm': (3.0, 1.9, 1.7), 'urias': (3.3, 1.7, 1.25),
 'dimitrescu': (2.9, 1.2, 0.9), 'mendez': (2.4, 1.3, 1.25), 'mr_x': (2.3, 1.3, 1.0), 're2r_mr_x': (2.4, 1.35, 1.2), 'nemesis': (2.5, 1.35, 1.0), 're2r_nemesis': (2.5, 1.35, 1.0), 're3r_nemesis': (2.6, 1.4, 1.1), 'ustanak': (2.6, 1.4, 1.0),
 'verdugo': (2.5, 0.95, 0.8), 're4r_verdugo': (2.6, 1.0, 1.0), 'jack_baker': (1.9, 1.35, 1.3), 'salvador': (1.96, 1.3, 1.0), 'chainsaw_majini': (1.82, 1.25, 1.0), 'iron_maiden': (2.26, 1.25, 1.3), 're4r_iron_maiden': (2.3, 1.3, 1.4),
 'regenerador': (2.26, 1.0, 1.0), 're4r_regenerador': (2.3, 1.0, 1.0), 'armadura': (2.0, 1.2, 1.0), 're4r_armadura': (2.1, 1.25, 1.1), 'fat_molded': (2.3, 1.9, 1.45), 'gatling_majini': (1.9, 1.2, 1.0),
 'wesker': (1.83, 1.0, 1.0), 'jill': (1.7, 0.95, 1.0), 'heisenberg': (1.85, 1.1, 1.0), 'simmons': (1.87, 1.0, 1.0), 'marguerite': (1.68, 0.95, 1.0), 'daughter': (2.0, 0.95, 1.0), 'gnezdo': (1.7, 0.9, 0.9),
 'krauser': (1.9, 1.1, 1.0), 're4r_krauser': (1.95, 1.15, 1.0), 'saddler': (1.9, 1.2, 1.3), 'miranda': (1.7, 1.0, 1.0), 'eveline': (1.56, 0.9, 1.0), 'soldat': (1.9, 1.1, 1.1),
 'ganado': (1.8, 1.0, 1.0), 're4r_ganado': (1.85, 1.05, 1.0), 'zealot': (1.8, 1.0, 1.0), 'majini': (1.8, 1.0, 1.0), 'javo': (1.85, 1.0, 1.0), 'molded': (2.1, 0.95, 1.0), 'blade_molded': (2.0, 1.0, 1.0), 'arm_molded': (2.3, 1.3, 1.0), 'molded_fang': (2.1, 0.95, 1.0), 'molded_eyeless': (2.1, 0.95, 1.0),
 'reaper': (2.13, 1.1, 1.1), 'napad': (2.3, 1.6, 1.6), 'haos': (7.0, 1.5, 1.5), 'uroboros': (3.6, 1.8, 1.8), 'moreau': (1.75, 1.05, 1.05), 'mia': (1.7, 0.95, 1.0),
 'zombie': (1.8, 1.0, 1.0), 're1r_zombie': (1.8, 1.0, 1.0), 're2r_zombie': (1.8, 1.0, 1.0), 're3r_zombie': (1.8, 1.0, 1.0), 'pale_head': (2.1, 0.95, 1.0), 're3r_pale_head': (2.2, 0.95, 1.0),
}
MANUAL = {'del_lago': (6.0, 5.0, 5.5 / 2.6, 5.5 / 2.6), 'neptune': (1.8, 1.5, 1.4, 1.4),
  # measured model bounds (tools/ModelBounds.java) vs canon: alligator 10 m, chimera 6.1 ft, Yawn 40 ft, doberman 70 cm, wolf ~1.7 m, hunters ~1.8 m
  'alligator': (1.9, 1.9, 2.35, 2.35), 'chimera': (1.0, 1.9, 1.45, 1.45), 'yawn': (2.2, 1.8, 1.56, 1.56), 'cerberus': (0.6, 0.95, 0.65, 0.65), 'colmillos': (0.6, 0.95, 0.67, 0.67), 'adjule': (0.6, 0.95, 0.73, 0.73),
  'hunter': (0.95, 1.6, 0.95, 0.95), 'hunter_beta': (0.9, 1.8, 0.76, 0.76), 're1r_hunter': (1.0, 1.8, 0.92, 0.92), 're3r_hunter_beta': (1.1, 1.65, 1.0, 1.0), 'lycan': (0.8, 2.1, 0.8, 0.8),
  # body-plan audit (measured with -Dshot.sizes=true)
  'drain_deimos': (1.1, 1.3, 1.0, 1.0), 'brain_sucker': (1.1, 1.3, 1.0, 1.0), 'novistador': (0.8, 1.8, 1.0, 1.0), 'hunter_gamma': (1.1, 1.4, 1.04, 1.04), 'quick_molded': (0.9, 1.2, 0.6, 0.6), 'garrador': (0.9, 2.2, 0.68, 0.68), 'crow': (0.4, 0.45, 0.65, 0.65),
  'plant42': (3.0, 6.0, 1.0, 1.0), 'ivy': (1.6, 2.0, 0.86, 0.86), 'salazar': (4.4, 9.0, 1.6, 1.6), 're4r_salazar': (4.4, 6.4, 1.5, 1.5), 'insect_nest': (1.4, 1.85, 1.0, 1.0), 'licker': (0.9, 1.15, 0.6, 0.6), 're2r_licker': (1.0, 1.3, 0.52, 0.52)}
# bodies of later stages: 'creature:m1' = mutation 1, 'creature:f2' = form 2 -> (hitW, hitH, render scale on top of the first body's scale)
MUT = {'jack_baker:m2': (3.6, 5.0, 1.9), 'dimitrescu:m1': (4.2, 5.8, 1.6), 'heisenberg:m1': (4.6, 8.6, 3.4), 'moreau:m1': (5.6, 6.0, 2.8), 'saddler:m1': (3.0, 5.6, 2.4),
  'simmons:f1': (2.2, 3.4, 1.6), 'simmons:f2': (3.8, 6.0, 3.1), 'simmons:f3': (4.2, 4.6, 3.0), 'nemesis:f2': (3.0, 3.6, 1.25), 're2r_nemesis:f2': (2.8, 3.4, 1.35), 're3r_nemesis:f1': (2.4, 3.4, 1.15), 're3r_nemesis:f2': (5.0, 8.2, 1.9)}

# how much of the standing height is left in the stance: 1 = upright
BENT = dict(molded_fang=.84, molded=.95, arm_molded=.92, verdugo=.82, re4r_verdugo=.76, ndesu=.9, ogroman=.82, el_gigante=.95, re4r_el_gigante=.85, re3r_nemesis=.94, nemesis=.97, re1r_zombie=.93, zombie=.96, re3r_zombie=.95, pale_head=.93, re3r_pale_head=.86,
            regenerador=.96, re4r_regenerador=.93, re4r_iron_maiden=.94, executioner_majini=.95, marguerite=.93, zealot=.95, re4r_ganado=.93, ganado=.97, majini=.93, javo=.90, urias=.96, daughter=.97, jack_baker=.97, gnezdo=.96, moreau=.9, armadura=1, reaper=.97)
HF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'heights.json'); HEIGHT = json.load(open(HF)) if os.path.exists(HF) else {}
if len(sys.argv) > 1:   # measured heights were taken with the scales of the current CreatureSizes.java
    now = {m[0]: float(m[1]) for m in re.findall(r'Map.entry\("([a-z0-9_]+)", new float\[\]\{[0-9.]+f, [0-9.]+f, [0-9.]+f, ([0-9.]+)f', open(J + 'entity/CreatureSizes.java').read())}
    for l in open(sys.argv[1]):
        m = re.match(r'SIZE (\S+) head=(\S+) h=(\S+)', l)
        if m and m.group(1) in T: HEIGHT[m.group(1)] = round(float(m.group(3 if m.group(2) == 'NaN' else 2)) / now[m.group(1)], 4)
    json.dump(HEIGHT, open(HF, 'w'), indent=0, sort_keys=True)

def k0(i):
    pk = i.replace('_', ''); C = ''.join(x.capitalize() for x in i.split('_'))
    try: r = open(J + 'client/%s/%sRenderer.java' % (pk, C)).read()
    except Exception: return 1.0
    m = re.search(r'ps\.scale\(([0-9.]+)f', r); return float(m.group(1)) if m else 1.0

rows = []
for i, (t, g, gm) in T.items():
    t = round(t * BENT.get(i, 1), 2)
    if i in HEIGHT: rows.append((i, max(0.55, round(0.3 * t * g, 2)), t, round(t / HEIGHT[i], 3), round(t / HEIGHT[i], 3))); continue   # broad and slim come from the body itself
    sy = t / NATIVE[RIGOF[i]]; k = k0(i)
    if i == 'soldat': k = 1.0
    rows.append((i, max(0.55, round(0.3 * t * g, 2)), t, round(sy * g / gm / k, 3), round(sy / k, 3)))
for i, (w, h, ex, ey) in MANUAL.items(): rows.append((i, w, h, ex, ey))
L = ['package com.reevil.entity;', '', 'import java.util.Map;', '', '/** Generated by tools/sizes.py from canonical heights/builds: {hitW, hitH, extra render scale XZ, extra render scale Y} (extra scale multiplies the renderer\'s own scale). */',
     'public final class CreatureSizes {', '    private CreatureSizes() {}', '    public static final Map<String, float[]> SIZES = Map.ofEntries(']
L.append(',\n'.join('        Map.entry("%s", new float[]{%sf, %sf, %sf, %sf})' % r for r in rows))
L += ['    );', '    /** bodies of later stages, key creature:stage, same layout */', '    private static final Map<String, float[]> STAGES = Map.ofEntries(']
base = {r[0]: r for r in rows}
L.append(',\n'.join('        Map.entry("%s", new float[]{%sf, %sf, %sf, %sf})' % (i, w, h, round(base.get(i.split(':')[0], (0, 0, 0, 1, 1))[4] * k, 3), round(base.get(i.split(':')[0], (0, 0, 0, 1, 1))[4] * k, 3)) for i, (w, h, k) in MUT.items()))
L += ['    );', '    public static float[] of(String id) { return SIZES.get(id); }', '    /** stage ("m1", "f2") -> size */', '    public static Map<String, float[]> stages(String id) {', '        Map<String, float[]> m = new java.util.HashMap<>();', '        STAGES.forEach((k, v) -> { if (k.startsWith(id + ":")) m.put(k.substring(id.length() + 1), v); });', '        return m;', '    }', '}']
open(J + 'entity/CreatureSizes.java', 'w').write('\n'.join(L) + '\n')
print(len(rows), 'sizes')
