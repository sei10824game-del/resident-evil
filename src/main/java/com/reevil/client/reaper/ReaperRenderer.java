package com.reevil.client.reaper;

import com.mojang.blaze3d.vertex.PoseStack;
import com.reevil.client.BioRenderer;
import com.reevil.entity.mrx.MrXEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;

public class ReaperRenderer extends BioRenderer<MrXEntity, ReaperModel> {
    public ReaperRenderer(EntityRendererProvider.Context ctx) {
        super(ctx, new ReaperModel(ctx.bakeLayer(ReaperModel.LAYER)), 0.7f, "reaper");
    }

    @Override protected void scale(MrXEntity e, PoseStack ps, float partial) { ps.scale(1.0f, 1.0f, 1.0f); }
    @Override protected float getFlipDegrees(MrXEntity e) { return 0f; }
}
