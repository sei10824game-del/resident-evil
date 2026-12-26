package com.reevil.gametest;

import com.reevil.entity.BioMonster;
import com.reevil.registry.ModEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

import java.util.Set;
import java.util.TreeSet;

/** Dev-only smoke tests (excluded from the jar): every creature fights a mock player for 600 ticks; fails if no attack ever started or the mob dies of its own accord. */
@GameTestHolder("reevil")
@PrefixGameTestTemplate(false)
public class CreatureTests {
    private static void run(GameTestHelper h, EntityType<? extends BioMonster> type, boolean water, int dist) { run(h, type, water, dist, 1f); }

    private static void run(GameTestHelper h, EntityType<? extends BioMonster> type, boolean water, int dist, float hpFrac) {
        int wd = Math.max(4, (int) Math.ceil(type.getHeight()) + 4); // pool deep enough for big swimmers (Del Lago)
        for (int x = 0; x < 24; x++) for (int z = 0; z < 24; z++) {
            h.setBlock(new BlockPos(x, 0, z), Blocks.STONE);
            boolean edge = x == 0 || z == 0 || x == 23 || z == 23;
            for (int y = 1; y <= wd + 2; y++) h.setBlock(new BlockPos(x, y, z), edge || y == wd + 2 ? Blocks.STONE : water && y <= wd ? Blocks.WATER : Blocks.AIR); // walled cell: water leaking from neighbouring pools drowns mobs
        }
        BioMonster mob = (BioMonster) h.spawn(type, new BlockPos(12, water ? 2 : 1, water ? 12 - dist : 12 + dist));
        mob.addTag("reevil_iso"); mob.addTag("reevil_gentle");   // giants stay inside their cell
        Player p = h.makeMockPlayer();
        Vec3 ppos = h.absoluteVec(new Vec3(12, 1, 12));
        p.moveTo(ppos.x, ppos.y, ppos.z);
        Set<Integer> seen = new TreeSet<>(); float[] hp = {0}; StringBuilder losses = new StringBuilder();
        h.runAfterDelay(3, () -> { mob.hurt(mob.damageSources().generic(), 1f); if (hpFrac < 1f) mob.setHealth(Math.max(2f, mob.getMaxHealth() * hpFrac)); });
        for (int t = 1; t <= 600; t++) {
            final int tick = t;
            h.runAfterDelay(t, () -> {
                p.setHealth(20f);
                if (tick % 10 == 0) for (net.minecraft.world.entity.animal.IronGolem g : mob.level().getEntitiesOfClass(net.minecraft.world.entity.animal.IronGolem.class, mob.getBoundingBox().inflate(48))) if (!g.getTags().contains("reevil_iso")) g.discard(); // world-gen village golems kill mod mobs -> flaky
                p.moveTo(ppos.x, ppos.y, ppos.z);
                if (mob.getHealth() < hp[0]) losses.append(' ').append(tick).append(':').append(hp[0] - mob.getHealth()).append(' ').append(mob.getLastDamageSource()).append(" by ").append(mob.getLastDamageSource() == null ? null : mob.getLastDamageSource().getEntity()).append(" move ").append(mob.getMoveId()).append(" mut ").append(Integer.toHexString(mob.getMut())).append(" at ").append(mob.position().subtract(ppos)).append(" in ").append(BlockPos.betweenClosedStream(mob.getBoundingBox()).filter(b -> mob.level().getBlockState(b).isSuffocating(mob.level(), b)).map(b -> b.subtract(BlockPos.containing(ppos)).toShortString() + "=" + mob.level().getBlockState(b).getBlock()).toList()); hp[0] = mob.getHealth();
                if (mob.isAlive()) {
                    if (tick % 10 == 0) mob.setTarget(p);
                    if (mob.getMoveId() > 0) seen.add(mob.getMoveId());
                }
            });
        }
        h.runAfterDelay(601, () -> {
            System.out.println("[REEVIL-TEST] " + (hpFrac < 1f ? "LOWHP " : "") + type.builtInRegistryHolder().key().location() + " moves seen=" + seen + " tgt=" + mob.getTarget() + " d=" + (int) mob.distanceTo(p) + " dim=" + mob.getBbWidth() + "x" + mob.getBbHeight() + " alive=" + mob.isAlive() + " hp=" + mob.getHealth());
            if (!mob.isAlive()) h.fail("died unprovoked:" + losses);
            else if (seen.isEmpty()) h.fail("never started an attack");
            else h.succeed();
        });
    }


    private static void flat(GameTestHelper h) {
        for (int x = 0; x < 24; x++) for (int z = 0; z < 24; z++) {
            h.setBlock(new BlockPos(x, 0, z), Blocks.STONE);
            boolean edge = x == 0 || z == 0 || x == 23 || z == 23;   // loose zombies used to wander into the neighbouring test
            for (int y = 1; y <= 6; y++) h.setBlock(new BlockPos(x, y, z), edge || y == 6 ? Blocks.STONE : Blocks.AIR);   // roof: the cells lie underground, gravel used to fall in and suffocate the creature
        }
    }
    private static void fight(GameTestHelper h, net.minecraft.world.entity.LivingEntity a, net.minecraft.world.entity.LivingEntity b, boolean expectDamage) {
        float ha = a.getMaxHealth(), hb = b.getMaxHealth();
        h.runAfterDelay(400, () -> {
            boolean dmg = a.getHealth() < ha || b.getHealth() < hb || !a.isAlive() || !b.isAlive();
            System.out.println("[REEVIL-TEST] FACTION " + a.getType() + " vs " + b.getType() + " dmg=" + dmg + " tgtA=" + (a instanceof net.minecraft.world.entity.Mob ma ? ma.getTarget() : null) + " distAB=" + a.distanceTo(b) + " hpB=" + b.getHealth());
            if (dmg == expectDamage) h.succeed(); else h.fail("dmg=" + dmg);
        });
    }
    @GameTest(template = "empty", timeoutTicks = 500) public static void factionCross(GameTestHelper h) {
        flat(h); fight(h, h.spawn(ModEntities.ZOMBIE.get(), new BlockPos(8, 1, 12)), h.spawn(ModEntities.GANADO.get(), new BlockPos(14, 1, 12)), true); }
    @GameTest(template = "empty", timeoutTicks = 500) public static void factionSame(GameTestHelper h) {
        flat(h); fight(h, h.spawn(ModEntities.ZOMBIE.get(), new BlockPos(8, 1, 12)), h.spawn(ModEntities.HUNTER.get(), new BlockPos(14, 1, 12)), false); }
    @GameTest(template = "empty", timeoutTicks = 500) public static void factionVanilla(GameTestHelper h) {
        flat(h); fight(h, h.spawn(ModEntities.ZOMBIE.get(), new BlockPos(8, 1, 12)), h.spawn(net.minecraft.world.entity.EntityType.ZOMBIE, new BlockPos(12, 1, 12)), true); }
    @GameTest(template = "empty", timeoutTicks = 500) public static void factionVanillaAttacks(GameTestHelper h) {
        flat(h); fight(h, h.spawn(ModEntities.GANADO.get(), new BlockPos(8, 1, 12)), h.spawn(net.minecraft.world.entity.EntityType.IRON_GOLEM, new BlockPos(14, 1, 12)), true); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void zombie(GameTestHelper h) { run(h, ModEntities.ZOMBIE.get(), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void crimsonHead(GameTestHelper h) { run(h, ModEntities.CRIMSON_HEAD.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void cerberus(GameTestHelper h) { run(h, ModEntities.CERBERUS.get(), false, 8); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void crow(GameTestHelper h) { run(h, ModEntities.CROW.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void hunter(GameTestHelper h) { run(h, ModEntities.HUNTER.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void chimera(GameTestHelper h) { run(h, ModEntities.CHIMERA.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void giantSpider(GameTestHelper h) { run(h, ModEntities.GIANT_SPIDER.get(), false, 7); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void webSpinner(GameTestHelper h) { run(h, ModEntities.WEB_SPINNER.get(), false, 5); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void neptune(GameTestHelper h) { run(h, ModEntities.NEPTUNE.get(), true, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void yawn(GameTestHelper h) { run(h, ModEntities.YAWN.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void plant42(GameTestHelper h) { run(h, ModEntities.PLANT42.get(), false, 5); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void tyrant(GameTestHelper h) { run(h, ModEntities.TYRANT.get(), false, 5); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void lisaTrevor(GameTestHelper h) { run(h, ModEntities.LISA_TREVOR.get(), false, 6); }

    @GameTest(template = "empty", timeoutTicks = 700) public static void hunterLow(GameTestHelper h) { run(h, ModEntities.HUNTER.get(), false, 6, 0.3f); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void giantSpiderLow(GameTestHelper h) { run(h, ModEntities.GIANT_SPIDER.get(), false, 7, 0.25f); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void yawnLow(GameTestHelper h) { run(h, ModEntities.YAWN.get(), false, 6, 0.4f); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void plant42Low(GameTestHelper h) { run(h, ModEntities.PLANT42.get(), false, 5, 0.4f); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void tyrantLow(GameTestHelper h) { run(h, ModEntities.TYRANT.get(), false, 5, 0.5f); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void tyrantLow2(GameTestHelper h) { run(h, ModEntities.TYRANT.get(), false, 5, 0.2f); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void lisaLow(GameTestHelper h) { run(h, ModEntities.LISA_TREVOR.get(), false, 6, 0.4f); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void neptuneLow(GameTestHelper h) { run(h, ModEntities.NEPTUNE.get(), true, 6, 0.5f); } // <30% hp = intended retreat form, so test at 50%
    @GameTest(template = "empty", timeoutTicks = 700) public static void zombieLow(GameTestHelper h) { run(h, ModEntities.ZOMBIE.get(), false, 4, 0.2f); }

    @GameTest(template = "empty", timeoutTicks = 700) public static void licker(GameTestHelper h) { run(h, ModEntities.LICKER.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void mrX(GameTestHelper h) { run(h, ModEntities.MR_X.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void mrXLow(GameTestHelper h) { run(h, ModEntities.MR_X.get(), false, 6, 0.45f); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void birkin(GameTestHelper h) { run(h, ModEntities.BIRKIN.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void birkinG2(GameTestHelper h) { run(h, ModEntities.BIRKIN.get(), false, 6, 0.6f); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void birkinG3(GameTestHelper h) { run(h, ModEntities.BIRKIN.get(), false, 6, 0.25f); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void alligator(GameTestHelper h) { run(h, ModEntities.ALLIGATOR.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void alligatorWet(GameTestHelper h) { run(h, ModEntities.ALLIGATOR.get(), true, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void ivy(GameTestHelper h) { run(h, ModEntities.IVY.get(), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void ivyLow(GameTestHelper h) { run(h, ModEntities.IVY.get(), false, 4, 0.4f); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void giantMoth(GameTestHelper h) { run(h, ModEntities.GIANT_MOTH.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void larva(GameTestHelper h) { run(h, ModEntities.LARVA.get(), false, 5); }

    @GameTest(template = "empty", timeoutTicks = 700) public static void nemesis(GameTestHelper h) { run(h, ModEntities.NEMESIS.get(), false, 8); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void nemesisF1(GameTestHelper h) { run(h, ModEntities.NEMESIS.get(), false, 6, 0.55f); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void nemesisF2(GameTestHelper h) { run(h, ModEntities.NEMESIS.get(), false, 6, 0.2f); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void graveDigger(GameTestHelper h) { run(h, ModEntities.GRAVE_DIGGER.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void drainDeimos(GameTestHelper h) { run(h, ModEntities.DRAIN_DEIMOS.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void brainSucker(GameTestHelper h) { run(h, ModEntities.BRAIN_SUCKER.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void paleHead(GameTestHelper h) { run(h, ModEntities.PALE_HEAD.get(), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void hunterBeta(GameTestHelper h) { run(h, ModEntities.HUNTER_BETA.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void hunterGamma(GameTestHelper h) { run(h, ModEntities.HUNTER_GAMMA.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void ganado(GameTestHelper h) { run(h, ModEntities.GANADO.get(), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void ganadoLow(GameTestHelper h) { run(h, ModEntities.GANADO.get(), false, 4, 0.45f); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void salvador(GameTestHelper h) { run(h, ModEntities.SALVADOR.get(), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void garrador(GameTestHelper h) { run(h, ModEntities.GARRADOR.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void colmillos(GameTestHelper h) { run(h, ModEntities.COLMILLOS.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void novistador(GameTestHelper h) { run(h, ModEntities.NOVISTADOR.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void regenerador(GameTestHelper h) { run(h, ModEntities.REGENERADOR.get(), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void ironMaiden(GameTestHelper h) { run(h, ModEntities.IRON_MAIDEN.get(), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void elGigante(GameTestHelper h) { run(h, ModEntities.EL_GIGANTE.get(), false, 8); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void delLago(GameTestHelper h) { run(h, ModEntities.DEL_LAGO.get(), true, 8); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void majini(GameTestHelper h) { run(h, ModEntities.MAJINI.get(), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void zealot(GameTestHelper h) { run(h, ModEntities.ZEALOT.get(), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void chainsawMajini(GameTestHelper h) { run(h, ModEntities.CHAINSAW_MAJINI.get(), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void armadura(GameTestHelper h) { run(h, ModEntities.ARMADURA.get(), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void kipepeo(GameTestHelper h) { run(h, ModEntities.KIPEPEO.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void reaper(GameTestHelper h) { run(h, ModEntities.REAPER.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void verdugo(GameTestHelper h) { run(h, ModEntities.VERDUGO.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void wesker(GameTestHelper h) { run(h, ModEntities.WESKER.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void adjule(GameTestHelper h) { run(h, ModEntities.ADJULE.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void ndesu(GameTestHelper h) { run(h, ModEntities.NDESU.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void executionerMajini(GameTestHelper h) { run(h, ModEntities.EXECUTIONER_MAJINI.get(), false, 8); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void krauser(GameTestHelper h) { run(h, ModEntities.KRAUSER.get(), false, 9); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void saddler(GameTestHelper h) { run(h, ModEntities.SADDLER.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void saddlerLow(GameTestHelper h) { run(h, ModEntities.SADDLER.get(), false, 6, 0.5f); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void simmons(GameTestHelper h) { run(h, ModEntities.SIMMONS.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void salazar(GameTestHelper h) { run(h, ModEntities.SALAZAR.get(), false, 5); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void uroboros(GameTestHelper h) { run(h, ModEntities.UROBOROS.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void mendez(GameTestHelper h) { run(h, ModEntities.MENDEZ.get(), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void ogroman(GameTestHelper h) { run(h, ModEntities.OGROMAN.get(), false, 8); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void jill(GameTestHelper h) { run(h, ModEntities.JILL.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void ustanak(GameTestHelper h) { run(h, ModEntities.USTANAK.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void napad(GameTestHelper h) { run(h, ModEntities.NAPAD.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void javo(GameTestHelper h) { run(h, ModEntities.JAVO.get(), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void javoLow(GameTestHelper h) { run(h, ModEntities.JAVO.get(), false, 4, 0.5f); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void gatlingMajini(GameTestHelper h) { run(h, ModEntities.GATLING_MAJINI.get(), false, 9); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void molded(GameTestHelper h) { run(h, ModEntities.MOLDED.get(), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void moldedLow(GameTestHelper h) { run(h, ModEntities.MOLDED.get(), false, 4, 0.5f); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void fatMolded(GameTestHelper h) { run(h, ModEntities.FAT_MOLDED.get(), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void jackBaker(GameTestHelper h) { run(h, ModEntities.JACK_BAKER.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void eveline(GameTestHelper h) { run(h, ModEntities.EVELINE.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void lycan(GameTestHelper h) { run(h, ModEntities.LYCAN.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void dimitrescu(GameTestHelper h) { run(h, ModEntities.DIMITRESCU.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void daughter(GameTestHelper h) { run(h, ModEntities.DAUGHTER.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void heisenberg(GameTestHelper h) { run(h, ModEntities.HEISENBERG.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void sturm(GameTestHelper h) { run(h, ModEntities.STURM.get(), false, 8); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void urias(GameTestHelper h) { run(h, ModEntities.URIAS.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void soldat(GameTestHelper h) { run(h, ModEntities.SOLDAT.get(), false, 9); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void moreau(GameTestHelper h) { run(h, ModEntities.MOREAU.get(), true, 8); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void marguerite(GameTestHelper h) { run(h, ModEntities.MARGUERITE.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void miranda(GameTestHelper h) { run(h, ModEntities.MIRANDA.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void haos(GameTestHelper h) { run(h, ModEntities.HAOS.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void gnezdo(GameTestHelper h) { run(h, ModEntities.GNEZDO.get(), false, 5); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void pbZombie(GameTestHelper h) { run(h, ModEntities.ZOMBIE.get(), false, 0); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void pbHunter(GameTestHelper h) { run(h, ModEntities.HUNTER.get(), false, 0); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void pbMrX(GameTestHelper h) { run(h, ModEntities.MR_X.get(), false, 0); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void pbPlant42(GameTestHelper h) { run(h, ModEntities.PLANT42.get(), false, 0); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void pbLicker(GameTestHelper h) { run(h, ModEntities.LICKER.get(), false, 0); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void pbNemesis(GameTestHelper h) { run(h, ModEntities.NEMESIS.get(), false, 0); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void pbCerberus(GameTestHelper h) { run(h, ModEntities.CERBERUS.get(), false, 0); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void pbYawn(GameTestHelper h) { run(h, ModEntities.YAWN.get(), false, 0); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void pbTyrant(GameTestHelper h) { run(h, ModEntities.TYRANT.get(), false, 0); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void pbGarrador(GameTestHelper h) { run(h, ModEntities.GARRADOR.get(), false, 0); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void pbElGigante(GameTestHelper h) { run(h, ModEntities.EL_GIGANTE.get(), false, 0); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void pbWesker(GameTestHelper h) { run(h, ModEntities.WESKER.get(), false, 0); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re1rZombie(GameTestHelper h) { run(h, ModEntities.RE1R_ZOMBIE.get(), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re1rHunter(GameTestHelper h) { run(h, ModEntities.RE1R_HUNTER.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re2rZombie(GameTestHelper h) { run(h, ModEntities.RE2R_ZOMBIE.get(), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re2rLicker(GameTestHelper h) { run(h, ModEntities.RE2R_LICKER.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re2rMrX(GameTestHelper h) { run(h, ModEntities.RE2R_MR_X.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re3rZombie(GameTestHelper h) { run(h, ModEntities.RE3R_ZOMBIE.get(), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re3rNemesis(GameTestHelper h) { run(h, ModEntities.RE3R_NEMESIS.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re3rPaleHead(GameTestHelper h) { run(h, ModEntities.RE3R_PALE_HEAD.get(), false, 5); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re3rHunterBeta(GameTestHelper h) { run(h, ModEntities.RE3R_HUNTER_BETA.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re4rGanado(GameTestHelper h) { run(h, ModEntities.RE4R_GANADO.get(), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re4rElGigante(GameTestHelper h) { run(h, ModEntities.RE4R_EL_GIGANTE.get(), false, 8); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re4rVerdugo(GameTestHelper h) { run(h, ModEntities.RE4R_VERDUGO.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re4rRegenerador(GameTestHelper h) { run(h, ModEntities.RE4R_REGENERADOR.get(), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re4rKrauser(GameTestHelper h) { run(h, ModEntities.RE4R_KRAUSER.get(), false, 5); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re4rSalazar(GameTestHelper h) { run(h, ModEntities.RE4R_SALAZAR.get(), false, 6); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re4rArmadura(GameTestHelper h) { run(h, ModEntities.RE4R_ARMADURA.get(), false, 5); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re4rIronMaiden(GameTestHelper h) { run(h, ModEntities.RE4R_IRON_MAIDEN.get(), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void birkinLow(GameTestHelper h) { run(h, ModEntities.BIRKIN.get(), false, 6, 0.1f); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void javoLow2(GameTestHelper h) { run(h, ModEntities.JAVO.get(), false, 5, 0.25f); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void sturmLow(GameTestHelper h) { run(h, ModEntities.STURM.get(), false, 6, 0.4f); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void gnezdoLow(GameTestHelper h) { run(h, ModEntities.GNEZDO.get(), false, 4, 0.3f); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void margueriteLow(GameTestHelper h) { run(h, ModEntities.MARGUERITE.get(), false, 5, 0.4f); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void dimitrescuLow(GameTestHelper h) { run(h, ModEntities.DIMITRESCU.get(), false, 5, 0.25f); }
    /** a creature locked on a far player must turn on the enemy chewing on it. */
    @GameTest(template = "empty", timeoutTicks = 300) public static void retarget(GameTestHelper h) {
        flat(h);
        BioMonster mob = (BioMonster) h.spawn(ModEntities.ZOMBIE.get(), new BlockPos(12, 1, 8));
        net.minecraft.world.entity.LivingEntity near = (net.minecraft.world.entity.LivingEntity) h.spawn(net.minecraft.world.entity.EntityType.PIG, new BlockPos(12, 1, 11)); ((net.minecraft.world.entity.Mob) near).setNoAi(true);   // prey must not be isolated (never a target) and not a golem (cleared away by the other cells)
        Player p = h.makeMockPlayer(); Vec3 pp = h.absoluteVec(new Vec3(12, 1, 22)); p.moveTo(pp.x, pp.y, pp.z);
        for (int t = 1; t <= 120; t++) h.runAfterDelay(t, () -> { if (mob.isAlive() && t0(mob)) mob.setTarget(p); });
        h.runAfterDelay(160, () -> { var tg = mob.getTarget(); System.out.println("[REEVIL-TEST] RETARGET target=" + tg + " nearHp=" + near.getHealth());
            if (tg == near || near.getHealth() < near.getMaxHealth()) h.succeed(); else h.fail("still on far target, zombie alive=" + mob.isAlive()); });
    }
    private static boolean t0(BioMonster m) { return m.tickCount < 6; }
    /** Every creature plays every one of its moves (base + canon extras, conditions ignored) against a target: any exception in a move hook crashes the run. */
    @GameTest(template = "empty", timeoutTicks = 4000) public static void allMoves(GameTestHelper h) {
        flat(h);
        Player p = h.makeMockPlayer(); Vec3 pp = h.absoluteVec(new Vec3(12, 1, 12)); p.moveTo(pp.x, pp.y, pp.z);
        java.util.Map<BioMonster, java.util.Iterator<com.reevil.entity.AttackMove>> todo = new java.util.LinkedHashMap<>();
        int n = 0, total = 0;
        for (EntityType<?> t : net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE) {
            if (!net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(t).getNamespace().equals("reevil")) continue;
            if (!(h.spawn(t, new BlockPos(2 + (n % 10) * 2, 1, 2 + (n / 10) * 2)) instanceof BioMonster mob)) continue;
            n++; mob.addTag("reevil_iso"); mob.setNoAi(true); mob.setInvulnerable(true);
            java.util.List<com.reevil.entity.AttackMove> mv = new java.util.ArrayList<>(mob.allMoves());
            total += mv.size(); todo.put(mob, mv.iterator());
        }
        final int count = n, moves = total;
        for (int t = 1; t < 3900; t++) h.runAfterDelay(t, () -> {
            p.setHealth(20f); p.moveTo(pp.x, pp.y, pp.z);
            todo.entrySet().removeIf(en -> {
                BioMonster mob = en.getKey();
                if (mob.isMoving()) return false;
                if (!en.getValue().hasNext()) { mob.discard(); return true; }
                mob.setTarget(p); mob.startMove(en.getValue().next());
                return false;
            });
        });
        h.succeedWhen(() -> { if (!todo.isEmpty()) throw new net.minecraft.gametest.framework.GameTestAssertException(todo.size() + " creatures still running moves"); System.out.println("[REEVIL-TEST] ALLMOVES creatures=" + count + " moves=" + moves); });
    }
    private static void evade(GameTestHelper h, net.minecraft.world.entity.EntityType<? extends BioMonster> type, String name) {
        flat(h);
        BioMonster mob = (BioMonster) h.spawn(type, new BlockPos(12, 1, 12));
        mob.addTag("reevil_iso");
        net.minecraft.world.entity.monster.Zombie foe = (net.minecraft.world.entity.monster.Zombie) h.spawn(net.minecraft.world.entity.EntityType.ZOMBIE, new BlockPos(12, 1, 10));
        foe.setNoAi(true);
        int[] avoided = {0};
        for (int i = 1; i <= 20; i++) h.runAfterDelay(i * 25, () -> {
            mob.setTarget(null); mob.cancelMove();
            net.minecraft.world.phys.Vec3 look = net.minecraft.world.phys.Vec3.directionFromRotation(0, mob.getYRot());
            foe.moveTo(mob.getX() + look.x * 1.5, mob.getY(), mob.getZ() + look.z * 1.5);
            float before = mob.getHealth(); mob.hurt(mob.damageSources().mobAttack(foe), 5f);
            if (mob.getHealth() >= before) avoided[0]++;
        });
        h.runAfterDelay(560, () -> { System.out.println("[REEVIL-TEST] EVADE " + name + " avoided=" + avoided[0] + "/20"); if (avoided[0] >= 3) h.succeed(); else h.fail("avoided " + avoided[0]); });
    }
    @GameTest(template = "empty", timeoutTicks = 600) public static void weskerDodges(GameTestHelper h) { evade(h, ModEntities.WESKER.get(), "wesker"); }
    @GameTest(template = "empty", timeoutTicks = 600) public static void krauserParries(GameTestHelper h) { evade(h, ModEntities.KRAUSER.get(), "krauser"); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re7QuickMolded(GameTestHelper h) { run(h, ent("quick_molded"), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re7BladeMolded(GameTestHelper h) { run(h, ent("blade_molded"), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re7ArmMolded(GameTestHelper h) { run(h, ent("arm_molded"), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re7MoldedFang(GameTestHelper h) { run(h, ent("molded_fang"), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re7MoldedEyeless(GameTestHelper h) { run(h, ent("molded_eyeless"), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re7BugAdult(GameTestHelper h) { run(h, ent("bug_adult"), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re7BugLarge(GameTestHelper h) { run(h, ent("bug_large"), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re7InsectNest(GameTestHelper h) { run(h, ent("insect_nest"), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re7SmallSpider(GameTestHelper h) { run(h, ent("small_spider"), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re7Mia(GameTestHelper h) { run(h, ent("mia"), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re7Re2rNemesis(GameTestHelper h) { run(h, ent("re2r_nemesis"), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re7Re3rNemesis(GameTestHelper h) { run(h, ent("re3r_nemesis"), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void re7JackBaker(GameTestHelper h) { run(h, ent("jack_baker"), false, 4); }
    @GameTest(template = "empty", timeoutTicks = 700) public static void jackLowHp(GameTestHelper h) { run(h, ent("jack_baker"), false, 4, 0.25f); }
    @SuppressWarnings("unchecked") private static EntityType<? extends BioMonster> ent(String id) { return (EntityType<? extends BioMonster>) net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.get(new net.minecraft.resources.ResourceLocation("reevil", id)); }
    @GameTest(template = "empty", timeoutTicks = 100) public static void corpseDestructible(GameTestHelper h) {
        h.setBlock(new BlockPos(2, 0, 2), Blocks.STONE);
        com.reevil.entity.zombie.ZombieEntity z = (com.reevil.entity.zombie.ZombieEntity) h.spawn(ModEntities.ZOMBIE.get(), new BlockPos(2, 1, 2));
        z.die(z.damageSources().generic());
        h.runAfterDelay(5, () -> { z.hurt(z.damageSources().generic(), 100f); });
        h.runAfterDelay(15, () -> { if (!z.isAlive() || z.isRemoved()) h.succeed(); else h.fail("corpse survived hp=" + z.getHealth()); });
    }
    /** a pack coming from one side ends up around its prey and varies its attacks */
    @GameTest(template = "empty", timeoutTicks = 500) public static void packSurrounds(GameTestHelper h) {
        flat(h);
        Player p = h.makeMockPlayer(); Vec3 pp = h.absoluteVec(new Vec3(12, 1, 6)); p.moveTo(pp.x, pp.y, pp.z);
        java.util.List<BioMonster> pack = new java.util.ArrayList<>(); double[] widest = {0}; int[] last = new int[4], starts = {0}, repeats = {0}; boolean[] busy = new boolean[4];
        for (int i = 0; i < 4; i++) { BioMonster m = (BioMonster) h.spawn(ent("cerberus"), new BlockPos(9 + 2 * i, 1, 20)); m.addTag("reevil_iso"); pack.add(m); }
        for (int t = 1; t <= 400; t++) h.runAfterDelay(t, () -> {
            p.setHealth(20f); p.moveTo(pp.x, pp.y, pp.z);
            for (int i = 0; i < 4; i++) {
                BioMonster a = pack.get(i); a.setTarget(p);
                if (a.isMoving() && !busy[i]) { starts[0]++; if (last[i] == a.getMoveId()) repeats[0]++; last[i] = a.getMoveId(); }
                busy[i] = a.isMoving();
                for (BioMonster b : pack) if (a.distanceTo(p) < 5 && b.distanceTo(p) < 5) widest[0] = Math.max(widest[0], Math.abs(net.minecraft.util.Mth.wrapDegrees(Math.toDegrees(Math.atan2(a.getZ() - pp.z, a.getX() - pp.x) - Math.atan2(b.getZ() - pp.z, b.getX() - pp.x)))));
            }
        });
        h.runAfterDelay(401, () -> { System.out.println("[REEVIL-TEST] PACK spread=" + (int) widest[0] + " attacks=" + starts[0] + " repeats=" + repeats[0]); if (widest[0] > 80 && starts[0] >= 8 && repeats[0] * 2 < starts[0]) h.succeed(); else h.fail("spread " + widest[0] + " attacks " + starts[0] + " repeats " + repeats[0]); });
    }
    @GameTest(template = "empty", timeoutTicks = 120) public static void corpseFades(GameTestHelper h) {
        flat(h);
        BioMonster m = (BioMonster) h.spawn(ent("hunter"), new BlockPos(12, 1, 12)); m.hurt(m.damageSources().genericKill(), 1e6f);
        h.runAfterDelay(40, () -> { if (m.isRemoved()) h.fail("corpse vanished too early"); });
        h.runAfterDelay(BioMonster.CORPSE_TICKS + 5, () -> { if (m.isRemoved()) h.succeed(); else h.fail("corpse stays"); });
    }
    /** Moreau turns into the giant fish: body and hitbox grow together, back at the edge of the table nothing changes for others */
    @GameTest(template = "empty", timeoutTicks = 60) public static void transformedBodyGrows(GameTestHelper h) {
        flat(h);
        BioMonster m = (BioMonster) h.spawn(ent("moreau"), new BlockPos(12, 1, 12)), z = (BioMonster) h.spawn(ent("wesker"), new BlockPos(5, 1, 5));
        float before = m.getBbHeight(), other = z.getBbHeight(); m.setMut(1); z.setMut(1);
        h.runAfterDelay(5, () -> { if (before < 2f && m.getBbHeight() > 3f && m.isAlive() && z.getBbHeight() == other) h.succeed(); else h.fail("height " + before + " -> " + m.getBbHeight() + ", wesker " + other + " -> " + z.getBbHeight()); });
    }
    /** a finisher (beheading, swallowing) kills only prey that is already weak enough */
    @GameTest(template = "empty", timeoutTicks = 60) public static void finisherNeedsWeakPrey(GameTestHelper h) {
        flat(h);
        BioMonster g = (BioMonster) h.spawn(ent("hunter_gamma"), new BlockPos(12, 1, 12));
        var strong = h.spawn(EntityType.PIG, new BlockPos(12, 1, 13)); var weak = h.spawn(EntityType.PIG, new BlockPos(13, 1, 12)); weak.setHealth(weak.getMaxHealth() * 0.4f);
        var fx = com.reevil.entity.CanonMoves.execute(0.5f, 4); fx.run(g, strong); fx.run(g, weak);
        if (strong.isAlive() && !weak.isAlive()) h.succeed(); else h.fail("strong=" + strong.getHealth() + " weak=" + weak.getHealth());
    }
    /** a thrown boulder is visible in flight, hurts, and leaves nothing behind */
    @GameTest(template = "empty", timeoutTicks = 120) public static void boulderFliesAndShatters(GameTestHelper h) {
        flat(h);
        BioMonster g = (BioMonster) h.spawn(ent("ndesu"), new BlockPos(5, 1, 12)); g.setNoAi(true);
        var pig = h.spawn(EntityType.IRON_GOLEM, new BlockPos(15, 1, 12)); pig.setNoAi(true);
        com.reevil.entity.CanonMoves.shot("rock", 12f).run(g, pig);
        java.util.function.IntSupplier rocks = () -> h.getLevel().getEntitiesOfClass(net.minecraft.world.entity.Display.BlockDisplay.class, g.getBoundingBox().inflate(24)).size();
        if (rocks.getAsInt() == 0) h.fail("no visible rock");
        h.runAfterDelay(80, () -> { if (rocks.getAsInt() == 0 && pig.getHealth() < pig.getMaxHealth()) h.succeed(); else h.fail("rocks left=" + rocks.getAsInt() + " hp=" + pig.getHealth()); });
    }
    /** giants walk straight through a wall towards their prey, whatever their height */
    @GameTest(template = "empty", timeoutTicks = 300) public static void giantsBreakWalls(GameTestHelper h) { breakWall(h, "uroboros", 0, 0); }
    @GameTest(template = "empty", timeoutTicks = 300) public static void giantsBreakWalls2(GameTestHelper h) { breakWall(h, "nemesis", 0, 2); }
    @GameTest(template = "empty", timeoutTicks = 300) public static void giantsBreakWalls3(GameTestHelper h) { breakWall(h, "saddler", 1, 0); }
    private static void breakWall(GameTestHelper h, String id, int mut, int form) {
        flat(h);
        for (int z = 1; z < 23; z++) for (int y = 1; y <= 5; y++) h.setBlock(new BlockPos(11, y, z), Blocks.OAK_PLANKS);
        BioMonster g = (BioMonster) h.spawn(ent(id), new BlockPos(6, 1, 12)); g.setMut(mut); g.setForm(form); g.addTag("reevil_iso");
        var pig = h.spawn(EntityType.PIG, new BlockPos(20, 1, 12)); pig.setNoAi(true); pig.setInvulnerable(true);
        for (int t = 1; t < 280; t += 5) h.runAfterDelay(t, () -> g.setTarget(pig));
        h.runAfterDelay(280, () -> {
            int gone = 0; for (int z = 1; z < 23; z++) for (int y = 1; y <= 5; y++) if (h.getBlockState(new BlockPos(11, y, z)).isAir()) gone++;
            boolean floor = true; for (int z = 1; z < 23; z++) floor &= h.getBlockState(new BlockPos(11, 0, z)).is(Blocks.STONE);
            double x = g.getX() - h.absolutePos(BlockPos.ZERO).getX();
            if (gone >= 6 && gone < 80 && floor && x > 12) h.succeed(); else h.fail(id + " broken blocks=" + gone + " floor=" + floor + " x=" + x + " move=" + g.getMoveId());
        });
    }
    /** every transformed body fights with several attacks of its own and with none of the human shape's */
    @GameTest(template = "empty", timeoutTicks = 60) public static void transformedBodiesOwnAttacks(GameTestHelper h) {
        flat(h);
        String[] stages = {"simmons 0 1 centaur_claw", "simmons 0 2 devour", "simmons 0 3 toxic_glob", "nemesis 0 2 body_slam", "re2r_nemesis 0 2 rib_scissor", "re3r_nemesis 0 1 foreclaw_swipe", "re3r_nemesis 0 2 claw_sweep", "dimitrescu 1 0 dragon_bite",
            "heisenberg 1 0 saw_sweep", "moreau 1 0 lunge_bite", "krauser 1 0 double_roundhouse", "re4r_krauser 1 0 lunging_stab", "mendez 1 0 talon_rake", "jack_baker 2 0 arm_smash_combo", "saddler 1 0 leg_trample"};
        java.util.Set<String> human = java.util.Set.of("punch", "jab_hook", "haymaker", "throat_choke", "kick", "stomp_kick", "claw", "staff_punch", "rocket_launcher", "machine_gun_burst", "flamethrower", "knife_slash", "bow_shot", "hammer_swing", "hammer_toss", "shovel_swing", "crushing_grab_slam", "barrage_swing");
        for (String st : stages) {
            String[] a = st.split(" "); BioMonster m = (BioMonster) h.spawn(ent(a[0]), new BlockPos(12, 1, 12)); m.setNoAi(true); m.setMut(Integer.parseInt(a[1])); m.setForm(Integer.parseInt(a[2]));
            var names = m.allMoves().stream().filter(v -> com.reevil.entity.CanonMoves.can(m, v)).map(v -> v.name).toList(); m.discard();
            if (names.size() < 3 || !names.contains(a[3]) || names.stream().anyMatch(human::contains)) { h.fail(st + ": " + names); return; }
        }
        h.succeed();
    }
    /** the mould and the C-virus carry no Plaga; a cultist's neck hatches the bladed one */
    @GameTest(template = "empty", timeoutTicks = 200) public static void onlyPlagaHostsHatch(GameTestHelper h) {
        flat(h);
        java.util.Map<String, BioMonster> all = new java.util.HashMap<>(); int k = 0;
        for (String id : new String[]{"molded", "molded_fang", "molded_eyeless", "blade_molded", "arm_molded", "javo", "zealot"}) { BioMonster m = (BioMonster) h.spawn(ent(id), new BlockPos(3 + 3 * k++, 1, 12)); m.addTag("reevil_iso"); all.put(id, m); }
        for (int t = 1; t < 120; t++) h.runAfterDelay(t, () -> all.values().forEach(m -> { m.setHealth(m.getMaxHealth() * 0.45f); m.invulnerableTime = 0; m.hurt(m.damageSources().generic(), 4f); }));
        h.runAfterDelay(170, () -> { for (var e : all.entrySet()) if (e.getValue().getForm() != (e.getKey().equals("zealot") ? 2 : 0)) { h.fail(e.getKey() + " form " + e.getValue().getForm()); return; } h.succeed(); });
    }
}
