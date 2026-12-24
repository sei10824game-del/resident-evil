package com.reevil.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Camera;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.ParticleRenderType;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.client.particle.TextureSheetParticle;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

/** Droplet that flies, lands and stays as a flat stain. Sprites (particles/blood.json): 0-1 drops, 2-5 splats. */
final class BloodParticle extends TextureSheetParticle {
    static SpriteSet sprites;
    private static int alive;
    private boolean landed, counted = true; private float turn, lift; private final float full;

    BloodParticle(ClientLevel level, double x, double y, double z, double vx, double vy, double vz, int rgb) {
        super(level, x, y, z);
        xd = vx; yd = vy; zd = vz; gravity = 1.1f; friction = 0.97f; hasPhysics = true; lifetime = 60; alive++;
        float shade = 0.75f + 0.35f * random.nextFloat(); setColor((rgb >> 16 & 255) / 255f * shade, (rgb >> 8 & 255) / 255f * shade, (rgb & 255) / 255f * shade); alpha = 0.95f;
        quadSize = 0.03f + 0.045f * random.nextFloat() * random.nextFloat(); full = quadSize; setSprite(sprites.get(random.nextInt(2), 5));
    }

    static boolean room() { return sprites != null && alive < 700; }

    @Override
    public void remove() { if (counted) { counted = false; alive--; } super.remove(); }

    @Override
    public void tick() {
        if (!landed) { super.tick(); if (onGround && !removed) land(); return; }
        xo = x; yo = y; zo = z;
        if (age++ >= lifetime) { remove(); return; }
        alpha = 0.92f * Mth.clamp((lifetime - age) / 50f, 0, 1);
        if (age % 20 == 0 && level.getBlockState(BlockPos.containing(x, y - 0.05, z)).isAir()) remove();
    }

    private void land() {
        landed = true; age = 0; lifetime = 160 + random.nextInt(160); turn = random.nextFloat() * Mth.TWO_PI; lift = 0.006f + 0.012f * random.nextFloat(); xd = yd = zd = 0; roll = oRoll = 0;
        quadSize = full * (3.2f + 3.5f * random.nextFloat());
        for (int i = 0; i < 4; i++) if (level.getBlockState(BlockPos.containing(x + (i < 2 ? quadSize : -quadSize), y - 0.05, z + ((i & 1) == 0 ? quadSize : -quadSize))).isAir()) { quadSize *= 0.45f; break; }   // no stains hanging over an edge
        setSprite(sprites.get(2 + random.nextInt(4), 5));
    }

    @Override
    public void render(VertexConsumer vc, Camera cam, float partial) {
        if (!landed) { super.render(vc, cam, partial); return; }
        Vec3 c = cam.getPosition(); float px = (float) (x - c.x), py = (float) (y - c.y) + lift, pz = (float) (z - c.z), s = quadSize * Math.min(1, 0.35f + (age + partial) * 0.14f); int light = getLightColor(partial);
        for (int i = 0; i < 4; i++) {
            float a = turn + Mth.HALF_PI * i + Mth.PI / 4;   // counter-clockwise seen from above
            vc.vertex(px + Mth.cos(a) * s * 1.414f, py, pz - Mth.sin(a) * s * 1.414f).uv(i == 0 || i == 3 ? getU1() : getU0(), i < 2 ? getV0() : getV1()).color(rCol, gCol, bCol, alpha).uv2(light).endVertex();
        }
    }

    @Override
    public ParticleRenderType getRenderType() { return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT; }
}
