package com.reevil.client.brainsucker;

import com.mojang.blaze3d.vertex.PoseStack;
import com.reevil.client.BioRenderer;
import com.reevil.entity.chimera.ChimeraEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;

public class BrainSuckerRenderer extends BioRenderer<ChimeraEntity, BrainSuckerModel> {
    public BrainSuckerRenderer(EntityRendererProvider.Context ctx) {
        super(ctx, new BrainSuckerModel(ctx.bakeLayer(BrainSuckerModel.LAYER)), 0.6f, "brain_sucker");
    }

    @Override protected void scale(ChimeraEntity e, PoseStack ps, float partial) { ps.scale(1.0f, 1.0f, 1.0f); }
    @Override protected float getFlipDegrees(ChimeraEntity e) { return 0f; }
}
