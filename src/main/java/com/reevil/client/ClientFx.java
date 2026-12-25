package com.reevil.client;

import com.reevil.ReConfig;
import com.reevil.ReEvilMod;
import com.reevil.entity.BioMonster;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ViewportEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Blood, dust and camera shake around creatures. Everything here happens on the client only. */
@Mod.EventBusSubscriber(modid = ReEvilMod.MODID, value = Dist.CLIENT)
public final class ClientFx implements BioMonster.Fx {
    private static float trauma; private static double shakeAt;

    static int blood(BioMonster e) {
        String id = BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).getPath().replaceFirst("^re\\dr_", "");
        if (id.matches("ivy|plant42")) return 0x5c7a24;
        if (id.contains("molded") || id.matches("uroboros|miranda|eveline|gnezdo")) return 0x17120f;
        if (id.matches(".*spider.*|web_spinner|grave_digger|drain_deimos|chimera|reaper|novistador|kipepeo|bug_.*|insect_nest|larva|.*moth")) return 0x9a8f2e;
        return 0x8a0a0a;
    }

    @SuppressWarnings("unchecked") private static <T extends BioMonster> void prepare(BioRenderer<T, ?> r, BioMonster e) { r.prepare((T) e); }

    private static void drop(BioMonster e, double x, double y, double z, double vx, double vy, double vz, int rgb) {
        if (BloodParticle.room()) Minecraft.getInstance().particleEngine.add(new BloodParticle((ClientLevel) e.level(), x, y, z, vx, vy, vz, rgb));
    }

    @Override
    public void hurt(BioMonster e, DamageSource src) {
        if (!ReConfig.BLOOD.get() || far(e, 40)) return;
        RandomSource r = e.getRandom(); Vec3 s = src.getSourcePosition(); double h = e.getBbHeight(), w = e.getBbWidth() * 0.45; int rgb = blood(e), n = 8 + (int) Math.min(14, h * 4);
        Vec3 d = s == null ? Vec3.ZERO : s.subtract(e.position()).multiply(1, 0, 1).normalize(); double y = s == null ? h * 0.6 : Mth.clamp(s.y + 1.2 - e.getY(), h * 0.35, h * 0.85);
        for (int i = 0; i < n; i++) {
            boolean back = i % 3 != 0; double side = back ? -1 : 0.6, v = 0.10 + 0.20 * r.nextDouble();   // most of it leaves on the far side
            drop(e, e.getX() + d.x * w * side, e.getY() + y + r.nextGaussian() * 0.12 * h * 0.5, e.getZ() + d.z * w * side, d.x * side * v + r.nextGaussian() * 0.06, 0.06 + r.nextDouble() * 0.20, d.z * side * v + r.nextGaussian() * 0.06, rgb);
        }
    }

    @Override
    public void tick(BioMonster e) {
        if (e.tickCount == 2 && Minecraft.getInstance().getEntityRenderDispatcher().getRenderer(e) instanceof BioRenderer<?, ?> r) prepare(r, e);
        if (far(e, 32)) return;
        RandomSource r = e.getRandom(); double h = e.getBbHeight(), w = e.getBbWidth();
        if (ReConfig.BLOOD.get()) {
            if (e.deathTime == 1) for (int i = 0; i < 16; i++) drop(e, e.getX() + r.nextGaussian() * w * 0.2, e.getY() + h * (0.3 + 0.5 * r.nextDouble()), e.getZ() + r.nextGaussian() * w * 0.2, r.nextGaussian() * 0.10, 0.05 + r.nextDouble() * 0.22, r.nextGaussian() * 0.10, blood(e));
            else if (e.isAlive() && e.getHealth() < e.getMaxHealth() * 0.4f && r.nextInt(10) == 0) drop(e, e.getX() + r.nextGaussian() * w * 0.25, e.getY() + h * (0.25 + 0.5 * r.nextDouble()), e.getZ() + r.nextGaussian() * w * 0.25, 0, 0, 0, blood(e));
        }
        // footfalls of the big ones
        if (h > 2.4 && e.onGround() && e.isAlive()) {
            float pos = e.walkAnimation.position() * 0.6662f / Mth.PI, before = (e.walkAnimation.position() - e.walkAnimation.speed()) * 0.6662f / Mth.PI;
            if (e.walkAnimation.speed() > 0.18f && Mth.floor(pos) != Mth.floor(before)) { shake(e, 0.10f + 0.035f * (float) h); dust(e, e.getX(), e.getZ(), 5, w * 0.35); }
        }
    }

    @Override
    public void impact(BioMonster e) {
        if (far(e, 32)) return;
        double h = e.getBbHeight(); shake(e, 0.16f + 0.07f * (float) h);
        if (e.motion instanceof Motion m) { Vec3 p = m.lowestTip(e); if (p != null && p.y - e.getY() < 0.7) dust(e, p.x, p.z, 10 + (int) (h * 5), 0.35); }
    }

    private static void dust(BioMonster e, double x, double z, int n, double spread) {
        BlockPos b = BlockPos.containing(x, e.getY() - 0.2, z); BlockState st = e.level().getBlockState(b); if (st.getRenderShape() == RenderShape.INVISIBLE) return; RandomSource r = e.getRandom();
        for (int i = 0; i < n; i++) e.level().addParticle(new BlockParticleOption(ParticleTypes.BLOCK, st), x + r.nextGaussian() * spread, e.getY() + 0.1, z + r.nextGaussian() * spread, r.nextGaussian() * 0.12, 0.12 + r.nextDouble() * 0.2, r.nextGaussian() * 0.12);
    }

    private static boolean far(BioMonster e, double d) { return Minecraft.getInstance().gameRenderer.getMainCamera().getPosition().distanceToSqr(e.position()) > d * d; }

    static void shake(BioMonster e, float power) {
        double d = Minecraft.getInstance().gameRenderer.getMainCamera().getPosition().distanceTo(e.position()), reach = 7 + 3 * e.getBbHeight();
        if (d < reach) trauma = Math.min(0.9f, trauma + power * (float) (1 - d / reach));
    }

    @SubscribeEvent
    public static void frame(net.minecraftforge.event.TickEvent.RenderTickEvent ev) { if (ev.phase == net.minecraftforge.event.TickEvent.Phase.START) com.reevil.client.organic.CreatureLook.frame(); }

    @SubscribeEvent
    public static void camera(ViewportEvent.ComputeCameraAngles ev) {
        if (trauma <= 0 || Minecraft.getInstance().level == null) return;
        double now = Minecraft.getInstance().level.getGameTime() + ev.getPartialTick(), dt = Mth.clamp(now - shakeAt, 0, 3); shakeAt = now;
        trauma = Math.max(0, trauma - (float) dt * 0.055f); float k = trauma * trauma * (float) (double) ReConfig.SHAKE.get() * 5f, t = (float) (now % 10000);
        ev.setPitch(ev.getPitch() + k * wave(t, 1.9f, 0)); ev.setYaw(ev.getYaw() + k * 0.7f * wave(t, 1.6f, 2)); ev.setRoll(ev.getRoll() + k * 0.8f * wave(t, 1.3f, 4));
    }
    private static float wave(float t, float f, float o) { return Mth.sin(t * f + o) * 0.6f + Mth.sin(t * f * 2.17f + o * 3) * 0.4f; }
}
