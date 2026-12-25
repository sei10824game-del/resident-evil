package com.reevil.client;

import com.reevil.ReEvilMod;
import com.reevil.client.organic.CreatureLook;
import com.reevil.entity.BioMonster;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.resources.ResourceLocation;

public class BioRenderer<T extends BioMonster, M extends BioModel<T>> extends MobRenderer<T, M> {
    private final String tex;
    private final CreatureLook look;

    /** texBase e.g. "zombie" -> textures/entity/zombie.png ; forms use getTextureName(). */
    public BioRenderer(EntityRendererProvider.Context ctx, M model, float shadow, String texBase) {
        super(ctx, model, shadow);
        this.tex = texBase;
        look = new CreatureLook(model.root, texBase); model.look = look;
    }

    /** start building the look before the creature comes into view, so it never pops up as cubes */
    public void prepare(T e) {
        if (!CreatureLook.enabled()) return;
        float[] sz = e.canonSize(); look.lodFor(Math.sqrt(entityRenderDispatcher.distanceToSqr(e)), sz == null ? 1f : Math.max(sz[2], sz[3]));
        model.setupAnim(e, 0f, 0f, e.tickCount, 0f, 0f); look.renderType(getTextureLocation(e));
    }

    /** canonical size: extra scale on top of the creature's own renderer scale (heights and builds from CreatureSizes) */
    @Override
    public void render(T e, float yaw, float partial, com.mojang.blaze3d.vertex.PoseStack ps, net.minecraft.client.renderer.MultiBufferSource buf, int light) {
        float[] sz = e.canonSize();
        look.lodFor(Math.sqrt(entityRenderDispatcher.distanceToSqr(e)), sz == null ? 1f : Math.max(sz[2], sz[3]));
        model.bodyState = bodyState(e, partial); model.flash = e.hurtTime > 5 || e.deathTime > 0 && e.deathTime < 4;
        model.hurt = 1f - net.minecraft.util.Mth.clamp(e.getHealth() / Math.max(1f, e.getMaxHealth()), 0f, 1f); model.tall = e.getBbHeight();
        org.joml.Matrix4f entry = new org.joml.Matrix4f(ps.last().pose());
        ps.pushPose();
        if (sz != null) ps.scale(sz[2], sz[3], sz[2]);
        super.render(e, yaw, partial, ps, buf, light);
        ps.popPose();
        if (!e.isInvisible() && model.motion() != null) model.motion().trails(e, look, entry, model.drawn, e.getPosition(partial), buf, com.reevil.ReConfig.TRAILS.get());
    }

    private float bodyState(T e, float partial) {
        if (e.deathTime > 0) { float melt = Math.max(0f, (e.deathTime + partial - (BioMonster.CORPSE_TICKS - 22)) / 22f); if (melt > 0f) return 0.5f - 0.4f * Math.min(1f, melt); }
        return 1f - 0.5f * net.minecraft.util.Mth.clamp((1f - e.getHealth() / Math.max(1f, e.getMaxHealth())) * 1.1f - 0.1f, 0f, 1f);
    }

    @Override
    protected net.minecraft.client.renderer.RenderType getRenderType(T e, boolean visible, boolean translucent, boolean glowing) {
        if (visible && CreatureLook.enabled()) { net.minecraft.client.renderer.RenderType t = look.renderType(getTextureLocation(e)); if (t != null) return t; }
        return super.getRenderType(e, visible, translucent, glowing);
    }

    @Override
    public ResourceLocation getTextureLocation(T e) {
        String suffix = e.getTextureSuffix();
        return new ResourceLocation(ReEvilMod.MODID, "textures/entity/" + tex + suffix + ".png");
    }
}
