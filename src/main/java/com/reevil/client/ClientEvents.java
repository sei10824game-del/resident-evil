package com.reevil.client;

import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.reevil.ReEvilMod;
import com.reevil.client.organic.CreatureLook;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManagerReloadListener;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RegisterClientReloadListenersEvent;
import net.minecraftforge.client.event.RegisterShadersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Shader and reload hooks (mod bus). */
@Mod.EventBusSubscriber(modid = ReEvilMod.MODID, value = Dist.CLIENT, bus = Mod.EventBusSubscriber.Bus.MOD)
public final class ClientEvents {
    @SubscribeEvent
    public static void shaders(RegisterShadersEvent e) throws java.io.IOException {
        e.registerShader(new ShaderInstance(e.getResourceProvider(), new ResourceLocation(ReEvilMod.MODID, "creature"), DefaultVertexFormat.NEW_ENTITY), s -> CreatureLook.shader = s);
    }
    @SubscribeEvent
    public static void reload(RegisterClientReloadListenersEvent e) { e.registerReloadListener((ResourceManagerReloadListener) rm -> CreatureLook.clearMaterials()); }
    private ClientEvents() {}
}
