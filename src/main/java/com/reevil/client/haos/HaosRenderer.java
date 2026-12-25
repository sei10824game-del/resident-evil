package com.reevil.client.haos;

import com.mojang.blaze3d.vertex.PoseStack;
import com.reevil.client.BioRenderer;
import com.reevil.entity.mrx.MrXEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;

public class HaosRenderer extends BioRenderer<MrXEntity, HaosModel> {
    public HaosRenderer(EntityRendererProvider.Context ctx) {
        super(ctx, new HaosModel(ctx.bakeLayer(HaosModel.LAYER)), 2.2f, "haos");
    }

    @Override protected void scale(MrXEntity e, PoseStack ps, float partial) { ps.scale(1.0f, 1.0f, 1.0f); }
    @Override protected float getFlipDegrees(MrXEntity e) { return 0f; }
}
