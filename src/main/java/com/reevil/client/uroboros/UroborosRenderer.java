package com.reevil.client.uroboros;

import com.mojang.blaze3d.vertex.PoseStack;
import com.reevil.client.BioRenderer;
import com.reevil.entity.mrx.MrXEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;

public class UroborosRenderer extends BioRenderer<MrXEntity, UroborosModel> {
    public UroborosRenderer(EntityRendererProvider.Context ctx) {
        super(ctx, new UroborosModel(ctx.bakeLayer(UroborosModel.LAYER)), 1.6f, "uroboros");
    }

    @Override protected void scale(MrXEntity e, PoseStack ps, float partial) { ps.scale(1.0f, 1.0f, 1.0f); }
    @Override protected float getFlipDegrees(MrXEntity e) { return 0f; }
}
