package com.reevil.gametest;

import com.mojang.blaze3d.platform.NativeImage;
import com.reevil.ReEvilMod;
import com.reevil.entity.AttackMove;
import com.reevil.entity.BioMonster;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.GameType;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Dev only (excluded from the jar): real in-game screenshots. Run the client with -Dreevil.autoshot=<jobs file> -Dreevil.shotdir=<dir>
 * (e.g. under xvfb with LIBGL_ALWAYS_SOFTWARE=1). Each jobs line: "<id> <mut> <form> <moveId|0> <clipPercent> [healthFraction]"; the creature is spawned
 * in front of the player (AI off, the move played through the real server tick), photographed, removed; the game exits after the last job.
 */
@Mod.EventBusSubscriber(modid = ReEvilMod.MODID, value = Dist.CLIENT)
public final class DevShots {
    private static List<String[]> jobs;
    private static int idx, wait, phase, tries, frame, left;
    private static Entity cur;

    @SubscribeEvent
    public static void tick(TickEvent.ClientTickEvent e) throws Exception {
        String file = System.getProperty("reevil.autoshot");
        Minecraft mc = Minecraft.getInstance();
        if (file == null || e.phase != TickEvent.Phase.END || mc.player == null || mc.getSingleplayerServer() == null) return;
        if (jobs == null) { jobs = new ArrayList<>(); for (String l : Files.readAllLines(Path.of(file))) if (!l.isBlank()) jobs.add(l.trim().split("\\s+")); wait = 60; }
        mc.options.hideGui = true;   // no boss bars / hotbar in the pictures
        if (wait-- > 0) return;
        if (idx >= jobs.size()) { mc.stop(); return; }
        String[] j = jobs.get(idx);
        var server = mc.getSingleplayerServer();
        if (phase == 0) {          // spawn + start the move
            server.execute(() -> {
                ServerPlayer p = server.getPlayerList().getPlayers().get(0);
                p.setGameMode(GameType.SPECTATOR); p.setInvulnerable(true);   // free camera: floats above terrain
                var type = BuiltInRegistries.ENTITY_TYPE.get(new ResourceLocation(ReEvilMod.MODID, j[0]));
                Entity en = type.create(p.serverLevel());
                double d = Math.min(24, Math.max(2.5, Math.max(en.getBbHeight(), en.getBbWidth()) * 2.3 + 1.5));   // frame small and huge creatures alike
                if (en instanceof BioMonster sb && sb.canonSize() != null) d = Math.min(24, d * Math.max(1f, Math.max(sb.canonSize()[2], sb.canonSize()[3])));   // the model renders larger than its hitbox
                d /= Double.parseDouble(System.getProperty("reevil.shotzoom", "1"));
                var lv = p.serverLevel();
                lv.getEntitiesOfClass(BioMonster.class, p.getBoundingBox().inflate(96)).forEach(Entity::discard);   // natural spawns / earlier jobs
                double x = Math.floor(p.getX()) + 0.5, z = Math.floor(p.getZ()) + 0.5;
                double y = lv.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) x, (int) z);
                double ey = lv.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) x, (int) (z + d));
                en.moveTo(x, ey, z + d, 180f, 0f);
                if (en instanceof net.minecraft.world.entity.LivingEntity le) { le.yBodyRot = 180f; le.yBodyRotO = 180f; le.yHeadRot = 180f; le.yHeadRotO = 180f; }   // face the camera
                if (en instanceof BioMonster b) {
                    b.setNoAi(true); b.setMut(Integer.parseInt(j[1])); b.setForm(Integer.parseInt(j[2]));
                    b.addTag("reevil_iso");
                }
                lv.addFreshEntity(en);
                double cy = Math.max(y, ey) + 1.62 + en.getBbHeight() * 0.35;   // look over the dunes
                p.teleportTo(lv, x, cy - 1.62, z, 0f, (float) Math.toDegrees(Math.atan2(-(ey + en.getBbHeight() * 0.5 - cy), d)));
                if (j.length > 5 && en instanceof BioMonster b) b.setHealth(b.getMaxHealth() * Float.parseFloat(j[5]));   // optional 6th column: health fraction (passives such as mutations then trigger on the real tick)
                cur = en;
                if (j.length > 6 && j[6].equals("crowd")) for (int i = 1, n = Integer.parseInt(j[4]); i < n; i++) if (type.create(lv) instanceof BioMonster b) { b.moveTo(x + (i % 7 - 3) * 1.6, ey, z + d + 1.5 + i / 7 * 2, 180f, 0f); b.addTag("reevil_iso"); lv.addFreshEntity(b); }
            });
            phase = 1; tries = 0; wait = j.length > 5 ? 50 : 8;
        } else if (phase == 1) {   // the body is built in the background: start the move once it is there
            if (com.reevil.client.organic.CreatureLook.busy()) return;
            int mv = Integer.parseInt(j[3]);
            server.execute(() -> { if (mv > 0 && cur instanceof BioMonster b) for (AttackMove m : b.allMoves()) if (m.id == mv) { b.startMove(m); break; } });
            // optional 7th column: "hurt" / "die" = struck from the front, photographed <clipPercent> ticks later; "crowd" = that many creatures with a villager among them, 100 ticks later; "raid" = it walks from the left through a village house at a pig on the right; "burst" = a picture every 2nd tick for <clipPercent> ticks
            String act = j.length > 6 ? j[6] : "";
            if (act.equals("hurt") || act.equals("die")) server.execute(() -> { ServerPlayer p = server.getPlayerList().getPlayers().get(0); cur.hurt(p.damageSources().playerAttack(p), act.equals("die") ? 1e6f : 1f); });
            if (act.equals("raid")) server.execute(() -> raid((BioMonster) cur));
            frame = 0; left = act.isEmpty() ? 0 : Integer.parseInt(j[4]); phase = 2; wait = act.isEmpty() ? 3 : act.equals("burst") ? 1 : act.equals("crowd") ? 100 : left;
            if (act.equals("crowd")) server.execute(() -> { var v = net.minecraft.world.entity.EntityType.VILLAGER.create(cur.level()); v.moveTo(cur.getX(), cur.getY(), cur.getZ() + 2); v.setInvulnerable(true); cur.level().addFreshEntity(v); for (BioMonster b : cur.level().getEntitiesOfClass(BioMonster.class, cur.getBoundingBox().inflate(40))) b.setTarget(v); });
        } else if (phase == 2) {   // let the move run to the requested point, then capture
            if (com.reevil.client.organic.CreatureLook.busy() && tries++ < 3) { phase = 1; wait = 20; return; }   // the move showed new parts
            int pct = left > 0 ? 0 : Integer.parseInt(j[4]);
            if (cur instanceof BioMonster b && b.isMoving() && b.getMoveDuration() > 0 && b.getMoveTick() * 100 < pct * b.getMoveDuration()) return;
            boolean burst = j.length > 6 && j[6].equals("burst") && (left -= 2) > 0; if (!burst) phase = 3;
            File dir = new File(System.getProperty("reevil.shotdir", "shots")); dir.mkdirs();
            String name = j[0] + "_m" + j[3] + "_u" + j[1] + "_f" + j[2] + (j.length > 5 ? "_h" + j[5] : "") + (j.length > 6 ? "_" + j[6] + (j[6].equals("burst") ? String.format("%02d", frame++) : j[4]) : "") + ".png";
            if (j.length > 6 && j[6].equals("crowd")) System.out.println("[REEVIL-SHOT] " + name + " " + com.reevil.client.organic.CreatureLook.load() + " fps=" + mc.getFps());
            Screenshot.grab(dir, name, mc.getMainRenderTarget(), c -> {});
            wait = burst ? 1 : 6;
        } else {                   // clean up
            server.execute(() -> { if (cur != null) cur.discard();
                if (site != null) for (var pig : cur.level().getEntitiesOfClass(net.minecraft.world.entity.animal.Animal.class, new net.minecraft.world.phys.AABB(site).inflate(60))) pig.discard();
                if (site != null) for (var q : net.minecraft.core.BlockPos.betweenClosed(site.offset(-4, 0, -4), site.offset(4, 6, 4))) cur.level().removeBlock(q, false); site = null; });
            phase = 0; idx++; wait = 6;
        }
    }
    private static net.minecraft.core.BlockPos site;
    private static void raid(BioMonster b) {
        var lv = (net.minecraft.server.level.ServerLevel) b.level(); var o = b.blockPosition(); site = o;
        lv.players().get(0).teleportTo(lv, o.getX() + 15, o.getY() + 9, o.getZ() - 11, 54f, 24f); lv.setDayTime(3000);
        for (int x = -4; x <= 4; x++) for (int z = -4; z <= 4; z++) for (int y = 0; y <= 6; y++) {
            boolean wall = Math.abs(x) == 4 || Math.abs(z) == 4;
            lv.setBlockAndUpdate(o.offset(x, y, z), (y >= 5 ? net.minecraft.world.level.block.Blocks.SPRUCE_PLANKS : !wall ? net.minecraft.world.level.block.Blocks.AIR : y == 2 && (x + z) % 3 == 0 ? net.minecraft.world.level.block.Blocks.GLASS : y == 0 ? net.minecraft.world.level.block.Blocks.COBBLESTONE : net.minecraft.world.level.block.Blocks.OAK_PLANKS).defaultBlockState());
        }
        var pig = net.minecraft.world.entity.EntityType.PIG.create(lv); pig.moveTo(o.getX() + 16, o.getY(), o.getZ()); pig.setNoAi(true); pig.setInvulnerable(true); lv.addFreshEntity(pig);
        b.moveTo(o.getX() - 11, o.getY(), o.getZ() + 0.5, -90f, 0f); b.removeTag("reevil_iso"); b.setNoAi(false); b.setTarget(pig);
    }
}
