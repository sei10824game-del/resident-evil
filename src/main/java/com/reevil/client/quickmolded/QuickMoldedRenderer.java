package com.reevil.client.quickmolded;

import com.mojang.blaze3d.vertex.PoseStack;
import com.reevil.client.BioRenderer;
import com.reevil.entity.licker.LickerEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;

public class QuickMoldedRenderer extends BioRenderer<LickerEntity, QuickMoldedModel> {
    public QuickMoldedRenderer(EntityRendererProvider.Context ctx) {
        super(ctx, new QuickMoldedModel(ctx.bakeLayer(QuickMoldedModel.LAYER)), 0.5f, "quick_molded");
    }

    @Override protected void scale(LickerEntity e, PoseStack ps, float partial) { ps.scale(1.0f, 1.0f, 1.0f); }
    @Override protected float getFlipDegrees(LickerEntity e) { return 0f; }
}
