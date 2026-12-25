package com.reevil.client.huntergamma;

import com.mojang.blaze3d.vertex.PoseStack;
import com.reevil.client.BioRenderer;
import com.reevil.entity.hunter.HunterEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;

public class HunterGammaRenderer extends BioRenderer<HunterEntity, HunterGammaModel> {
    public HunterGammaRenderer(EntityRendererProvider.Context ctx) {
        super(ctx, new HunterGammaModel(ctx.bakeLayer(HunterGammaModel.LAYER)), 0.6f, "hunter_gamma");
    }

    @Override protected void scale(HunterEntity e, PoseStack ps, float partial) { ps.scale(1.0f, 1.0f, 1.0f); }
    @Override protected float getFlipDegrees(HunterEntity e) { return 0f; }
}
