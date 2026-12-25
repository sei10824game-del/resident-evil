"""Re-parent / re-dimension creatures whose wiki canon differs from the first implementation. Run before variants_canon.py."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from genfam import gen
J = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src/main/java/com/reevil/')
MRX = dict(pent='mrx.MrXEntity', pe='MrXEntity', pmod='mrx.MrXModel', pm='MrXModel', ret='MrXEntity', retimp='mrx.MrXEntity')
NOTR = '    @Override protected boolean canTransform() { return false; }\n    @Override public String getTextureSuffix() { return ""; }\n'
def A(hp, sp, dm, fr, kb=None, ar=None): return '.add(Attributes.MAX_HEALTH, %s).add(Attributes.MOVEMENT_SPEED, %s).add(Attributes.ATTACK_DAMAGE, %s).add(Attributes.FOLLOW_RANGE, %s)' % (hp, sp, dm, fr) + ('.add(Attributes.KNOCKBACK_RESISTANCE, %s)' % kb if kb else '') + ('.add(Attributes.ARMOR, %s)' % ar if ar else '')
VARIANT_INIT = '''    /** one-time random variant, kept in getMut() (synced to the client) */
    @Override
    public void aiStep() {
        if (!level().isClientSide && getPersistentStage() == 0) { setPersistentStage(1); initVariant(); }
        super.aiStep();
    }
'''
ONLY = sys.argv[1:]   # optional: rework just these ids
ITEMS = [
 (dict(id='gnezdo', C='Gnezdo', pk='gnezdo', **MRX, attrs=A(70.0, 0.3, 6.0, 28), scale='1.0f', shadow='0.5f', xp=40, imports='import com.reevil.entity.AttackMove;\n', extra=NOTR,
       doc='Gnezdo (RE6): a swarm of insects merged into a humanoid female figure; a Queen insect hides inside and is exposed once the swarm is torn apart.'), (0.6, 1.8)),
 (dict(id='daughter', C='Daughter', pk='daughter', **MRX, attrs=A(90.0, 0.36, 7.0, 32, 0.1), scale='1.0f', shadow='0.5f', xp=80, extra=NOTR.replace('getTextureSuffix() { return ""; }', 'getTextureSuffix() { return new String[]{"_bela", "_cassandra", "_daniela"}[Math.max(0, Math.min(2, getMut()))]; }') +
       VARIANT_INIT + '    private void initVariant() { setMut(random.nextInt(3)); }\n',
       doc='Dimitrescu daughters (RE8: Bela/Cassandra/Daniela): human + blowfly; swarm form shrugs off damage and lunges at the neck; in the cold they fall back to a sickle frenzy.'), (0.6, 1.9)),
 (dict(id='marguerite', C='Marguerite', pk='marguerite', **MRX, attrs=A(100.0, 0.32, 8.0, 32, 0.2), scale='1.0f', shadow='0.5f', xp=120, extra=NOTR,
       doc='Marguerite Baker (RE7): frail-looking woman with demonic eyes who controls insects; mutated, she grows huge limbs and an insect-hive abdomen.'), (0.7, 1.9)),
 (dict(id='soldat', C='Soldat', pk='soldat', **MRX, attrs=A(70.0, 0.26, 8.0, 36, 0.3), scale='1.0f', shadow='0.5f', xp=40, imports='import com.reevil.entity.AttackMove;\n', extra=NOTR + VARIANT_INIT +
       '''    /** Eins / Zwei / Jet / Panzer stored in getMut(). */
    private void initVariant() {
        int r = random.nextInt(10); setMut(r < 5 ? 0 : r < 8 ? 1 : r < 9 ? 2 : 3);
        double hp = switch (getMut()) { case 0 -> 70; case 1 -> 90; case 2 -> 80; default -> 260; };
        getAttribute(Attributes.MAX_HEALTH).setBaseValue(hp); setHealth((float) hp);
    }
''', doc='Soldat (RE8): cybernetic Cadou soldier with drill arms - Eins, Zwei, Jet (jetpack dash) and Panzer variants; the chest exhaust is the weak spot.'), (0.7, 2.0)),
 (dict(id='urias', C='Urias', pk='urias', pent='elgigante.ElGiganteEntity', pe='ElGiganteEntity', pmod='elgigante.ElGiganteModel', pm='ElGiganteModel', ret='MrXEntity', retimp='mrx.MrXEntity',
       attrs=A(600.0, 0.28, 14.0, 52, 0.95, 4.0), scale='1.3f', shadow='1.2f', xp=280, extra=NOTR,
       doc='Urias (RE8): troll-like Lycan with a war-hammer, enormous jumps and a habit of hurling columns.'), (1.2, 3.0)),
 (dict(id='adjule', C='Adjule', pk='adjule', pent='colmillos.ColmillosEntity', pe='ColmillosEntity', pmod='cerberus.CerberusModel', pm='CerberusModel', ret='CerberusEntity', retimp='cerberus.CerberusEntity',
       imports='import com.reevil.entity.AttackMove;\n', attrs=A(70.0, 0.34, 7.0, 30, 0.2), scale='1.1f', shadow='0.6f', xp=60, extra='',
       doc='Adjule (RE5): a dog parasitised by Type-2 Plagas; its head splits open so the parasite can devour prey.'), (0.8, 0.95)),
]
CHI = dict(pent='chimera.ChimeraEntity', pe='ChimeraEntity', pmod='chimera.ChimeraModel', pm='ChimeraModel')
ITEMS2 = [   # body-plan audit: these had the wrong rig (bat wings, licker tongues, plant stalks)
 (dict(id='drain_deimos', C='DrainDeimos', pk='draindeimos', **CHI, attrs=A(44.0, 0.33, 7.0, 30), scale='1.0f', shadow='0.6f', xp=20,
       doc='Drain Deimos (RE3): giant mutated flea. Wingless; crawls over walls and ceilings on long legs, rakes with sickle claws, grabs and drains its prey and plants its eggs.'), (1.0, 1.7)),
 (dict(id='brain_sucker', C='BrainSucker', pk='brainsucker', **CHI, attrs=A(40.0, 0.31, 6.0, 28), scale='1.0f', shadow='0.6f', xp=20,
       doc='Brain Sucker (RE3): two-headed relative of the Drain Deimos; claws left, right or both, grapples to feed and spits venom.'), (1.0, 1.7)),
 (dict(id='novistador', C='Novistador', pk='novistador', **CHI, attrs=A(40.0, 0.32, 6.0, 30), scale='1.0f', shadow='0.5f', xp=20,
       extra="""
    /** Invisible except for the instant it strikes or is struck. */
    @Override
    public void aiStep() {
        super.aiStep();
        if (level().isClientSide) return;
        setInvisible(isAlive() && !isMoving() && hurtTime <= 0);
    }
""", doc='Novistador (RE4): man-sized upright insect with clawed arms and short wings; optical camouflage, wall crawling, acid vomit and leaping kicks.'), (0.8, 1.8)),
 (dict(id='hunter_gamma', C='HunterGamma', pk='huntergamma', pent='hunter.HunterEntity', pe='HunterEntity', pmod='hunter.HunterModel', pm='HunterModel',
       imports='import net.minecraftforge.common.ForgeMod;\n', attrs=A(70.0, 0.3, 6.0, 28, None, 3.0) + '.add(ForgeMod.SWIM_SPEED.get(), 2.0)', scale='1.0f', shadow='0.6f', xp=22,
       extra="""
    @Override protected boolean canEnrage() { return false; }
    @Override protected boolean acrobatic() { return false; }
    @Override public String getTextureSuffix() { return ""; }
    @Override public boolean canBreatheUnderwater() { return true; }
""", doc='Hunter Gamma (RE3): squat amphibian Hunter with moist translucent skin and an enormous toothless maw that swallows people whole; no tongue. Fire is its weakness.'), (0.8, 1.6)),
 (dict(id='quick_molded', C='QuickMolded', pk='quickmolded', pent='licker.LickerEntity', pe='LickerEntity', pmod='licker.LickerModel', pm='LickerModel',
       imports='import com.reevil.entity.ai.BioCombatGoal;\n' + ''.join('import net.minecraft.world.entity.ai.goal.%s;\n' % g for g in ('FloatGoal', 'LookAtPlayerGoal', 'RandomLookAroundGoal', 'WaterAvoidingRandomStrollGoal', 'target.HurtByTargetGoal', 'target.NearestAttackableTargetGoal')) + 'import net.minecraft.world.entity.player.Player;\n',
       attrs=A(14.0, 0.408, 3.6, 26), scale='1.0f', shadow='0.5f', xp=10,
       extra="""
    /** it sees its prey, unlike the Licker whose four-legged rig it moves on */
    @Override
    protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this));
        goalSelector.addGoal(2, new BioCombatGoal(this, 1.0));
        goalSelector.addGoal(7, new WaterAvoidingRandomStrollGoal(this, 0.8));
        goalSelector.addGoal(8, new LookAtPlayerGoal(this, Player.class, 10f));
        goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        targetSelector.addGoal(1, new HurtByTargetGoal(this));
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    @Override protected boolean canBeta() { return false; }
    @Override protected boolean canCeiling() { return false; }
    @Override public String getTextureSuffix() { return ""; }
""", doc='Quick Molded (RE7): lean Molded that scuttles on all fours, dodges and pounces.'), (0.9, 0.95)),
 (dict(id='reaper', C='Reaper', pk='reaper', **MRX, attrs=A(110.0, 0.32, 8.0, 30, 0.4, 4.0), scale='1.0f', shadow='0.7f', xp=40, extra=NOTR,
       doc='Reaper (RE5): man-sized upright cockroach bred by accident; scythe arms that kill in one embrace, a hard shell, soft white sacs and a cloak of gas.'), (0.8, 2.13)),
 (dict(id='napad', C='Napad', pk='napad', **MRX, attrs=A(120.0, 0.32, 9.0, 30, 0.7, 4.0), scale='1.0f', shadow='0.9f', xp=40, extra=NOTR,
       doc='Napad (RE6): complete mutation from a J\'avo chrysalis; hulking ape-like brute in a rock-hard shell that rams, smashes and throws. The shell breaks away to soft flesh on its back.'), (1.3, 2.3)),
 (dict(id='haos', C='Haos', pk='haos', **MRX, attrs=A(420.0, 0.24, 12.0, 40, 1.0, 6.0), scale='1.0f', shadow='2.2f', xp=300, extra=NOTR,
       doc='HAOS (RE6): colossal pale humanoid torso with several arms on a train of tentacles; smashes, sweeps, grabs and crushes.'), (3.4, 7.0)),
 (dict(id='uroboros', C='Uroboros', pk='uroboros', **MRX, attrs=A(450.0, 0.24, 11.0, 36, 1.0, 4.0), scale='1.0f', shadow='1.6f', xp=300, extra=NOTR,
       doc='Uroboros Mkono (RE5): a host swallowed by a hulking mass of black tentacles with one enormous arm; only fire and its glowing cysts hurt it.'), (2.0, 3.6)),
 (dict(id='moreau', C='Moreau', pk='moreau', **MRX, imports='import net.minecraftforge.common.ForgeMod;\n', attrs=A(320.0, 0.27, 10.0, 40, 0.9, 4.0) + '.add(ForgeMod.SWIM_SPEED.get(), 2.5)', scale='1.0f', shadow='0.6f', xp=200,
       extra=NOTR + '    @Override public boolean canBreatheUnderwater() { return true; }\n',
       doc='Salvatore Moreau (RE8): hunchback in a ragged cloak and a crown of bone; loses control and swells into a bloated many-eyed fish that floods the ground with acid.'), (0.9, 1.75)),
]
def run():
    me = open(J + 'registry/ModEntities.java').read()
    for f, (w, h) in ITEMS + ITEMS2:
        if ONLY and f['id'] not in ONLY: continue
        gen(f)
        pat = re.compile(r'(ENTITIES\.register\("%s",\s*\(\) -> EntityType\.Builder\.of\([A-Za-z]+::new, MobCategory\.MONSTER\)\.sized\()[0-9.]+f, [0-9.]+f' % f['id'])
        me, n = pat.subn(r'\g<1>%sf, %sf' % (w, h), me); assert n == 1, f['id']
        print('reworked', f['id'])
    open(J + 'registry/ModEntities.java', 'w').write(me)
    if ONLY: return
    # kipepeo: smaller flock butterflies
    kp = open(J + 'registry/ModEntities.java').read()
    kp = re.sub(r'(ENTITIES\.register\("kipepeo",\s*\(\) -> EntityType\.Builder\.of\([A-Za-z]+::new, MobCategory\.MONSTER\)\.sized\()[0-9.]+f, [0-9.]+f', r'\g<1>0.7f, 0.6f', kp)
    open(J + 'registry/ModEntities.java', 'w').write(kp)
    r = J + 'client/kipepeo/KipepeoRenderer.java'; s = open(r).read(); s = re.sub(r'ps\.scale\([0-9.]+f, [0-9.]+f, [0-9.]+f\)', 'ps.scale(0.6f, 0.6f, 0.6f)', s); open(r, 'w').write(s)
    r = J + 'client/soldat/SoldatRenderer.java'; s = open(r).read(); s = re.sub(r'ps\.scale\([^;]*\);', 'float k = e.getMut() == 3 ? 1.3f : 1.0f; ps.scale(k, k, k);', s); open(r, 'w').write(s)
run()
