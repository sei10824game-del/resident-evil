package com.reevil.client.moreau;

import com.mojang.blaze3d.vertex.PoseStack;
import com.reevil.client.BioRenderer;
import com.reevil.entity.mrx.MrXEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;

public class MoreauRenderer extends BioRenderer<MrXEntity, MoreauModel> {
    public MoreauRenderer(EntityRendererProvider.Context ctx) {
        super(ctx, new MoreauModel(ctx.bakeLayer(MoreauModel.LAYER)), 0.6f, "moreau");
    }

    @Override protected void scale(MrXEntity e, PoseStack ps, float partial) { ps.scale(1.0f, 1.0f, 1.0f); }
    @Override protected float getFlipDegrees(MrXEntity e) { return 0f; }
}
