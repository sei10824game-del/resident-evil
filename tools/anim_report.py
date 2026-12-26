"""Reads the attack audit:  SHOT="-Dshot.anim=true -Dshot.animout=DIR" tools/shots.sh OUT [ids];  cat DIR/*.txt > audit.txt;  python3 tools/anim_report.py audit.txt
Lists attacks that hardly move the body and attacks named after a limb (tentacle, wing, tail, leg ...) that never bend that limb."""
import re, sys
LIMB = re.compile(r'tentacle|tail|(?<![a-z])wing_|limb|tendril|spine|sting|vine|tongue|plaga|proboscis|spear|scissor|rib_|leg_(?!sweep|drag)')
BODY = re.compile(r'^(base|body|waist|hips|torso|chest|abdomen|neck|head|jaw|(arm|fore|hand|thigh|shin|foot)[LR]|(left|right)[A-Z]\w+)$')
n = bad = 0
for l in open(sys.argv[1]):
    m = re.match(r'ANIM (\S+) (m\d f\d) (\d+) (\S+) dur=\d+ hits=(\S+) .*dmg=(\S+) far=(\S+) .* hit=(\S+) .* bent=(.*)$', l)
    assert m, l
    n += 1; who, stage, i, name, hits, dmg, far, hit, bent = m.groups()
    weak = float(far) < 0.18 or float(dmg) > 0 and hits != '[]' and float(hit) < 0.12
    idle = LIMB.search(name) and not [p for p in bent.strip().split(',') if p and not BODY.match(p)]
    if weak or idle: bad += 1; print(who, stage, i, name, 'hardly moves' if weak else 'limb does not move: ' + bent.strip())
print(n, 'attacks,', bad, 'to look at'); sys.exit(bad > 0)
