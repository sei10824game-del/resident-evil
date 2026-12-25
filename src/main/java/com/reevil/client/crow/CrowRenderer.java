package com.reevil.client.crow;

import com.reevil.client.BioRenderer;
import com.reevil.entity.crow.CrowEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;

public class CrowRenderer extends BioRenderer<CrowEntity, CrowModel> {
    public CrowRenderer(EntityRendererProvider.Context ctx) {
        super(ctx, new CrowModel(ctx.bakeLayer(CrowModel.LAYER)), 0.25f, "crow");
    }

    /** Death flop is authored in CrowModel; disable the vanilla sideways flip. */
    @Override
    protected float getFlipDegrees(CrowEntity e) { return 0f; }
}
