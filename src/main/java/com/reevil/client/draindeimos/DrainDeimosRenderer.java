package com.reevil.client.draindeimos;

import com.mojang.blaze3d.vertex.PoseStack;
import com.reevil.client.BioRenderer;
import com.reevil.entity.chimera.ChimeraEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;

public class DrainDeimosRenderer extends BioRenderer<ChimeraEntity, DrainDeimosModel> {
    public DrainDeimosRenderer(EntityRendererProvider.Context ctx) {
        super(ctx, new DrainDeimosModel(ctx.bakeLayer(DrainDeimosModel.LAYER)), 0.6f, "drain_deimos");
    }

    @Override protected void scale(ChimeraEntity e, PoseStack ps, float partial) { ps.scale(1.0f, 1.0f, 1.0f); }
    @Override protected float getFlipDegrees(ChimeraEntity e) { return 0f; }
}
