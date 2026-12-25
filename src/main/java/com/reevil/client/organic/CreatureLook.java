package com.reevil.client.organic;

import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.platform.TextureUtil;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.blaze3d.vertex.VertexFormat;
import com.mojang.logging.LogUtils;
import com.reevil.ReConfig;
import com.reevil.ReEvilMod;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.client.renderer.texture.AbstractTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;

import java.lang.reflect.Method;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** Runtime side of the organic look: builds the mesh and paints its material on a worker thread the first time a creature is seen in some state; until then the closest finished look or the plain cube model is drawn. */
public final class CreatureLook {
    public static ShaderInstance shader;   // set by the RegisterShadersEvent handler
    private static final ExecutorService POOL = Executors.newFixedThreadPool(2, r -> { Thread t = new Thread(r, "reevil-look"); t.setDaemon(true); t.setPriority(Thread.MIN_PRIORITY); return t; });
    private static final Map<String, Skin> SKINS = new ConcurrentHashMap<>();
    private static final float[] LOD = {1f, 1.7f, 3.1f};
    private static int serial;
    private static final java.util.concurrent.atomic.AtomicInteger JOBS = new java.util.concurrent.atomic.AtomicInteger();

    private final Rig rig;
    private final String creature;
    private final boolean[] hidden;
    /** 10 bytes per texel (two maps, one smaller level each): about 400 MB of video memory */
    private static final long BUDGET = 40_000_000; private static long texels;
    private final float voxel;
    private final Map<String, SkinMesh> meshes = new ConcurrentHashMap<>();
    private final Map<ResourceLocation, Skin> last = new HashMap<>();
    private Skin current;
    private boolean checked;
    public int lod;

    /** call while the model is still in its rest pose */
    public CreatureLook(ModelPart root, String creature) {
        this.creature = creature; rig = new Rig(root, creature); hidden = new boolean[rig.n]; voxel = SkinMesh.voxelFor(rig, 3600);
    }

    /** looks still being built (screenshots wait for them) */
    public static boolean busy() { return JOBS.get() > 0; }

    public static boolean enabled() { return ReConfig.ORGANIC.get(); }

    /** draws the smooth body chosen by renderType; false = not ready, draw the cubes instead */
    public boolean render(PoseStack ps, VertexConsumer vc, int light, int overlay, float r, float g, float b, float a) {
        if (current == null) return false;
        drawn += current.mesh.quads(); rig.hidden(hidden); current.mesh.render(rig, hidden, ps, vc, light, overlay, r, g, b, a);
        return true;
    }

    public int tipCount() { return rig.tips().size(); }
    public float tipStrength(int i) { return rig.tips().get(i).strength; }

    /** both ends {ax, ay, az, bx, by, bz} of every trail edge under the pose the model was last drawn with; NaN = part not shown */
    public void tips(org.joml.Matrix4f pose, float[] out) {
        org.joml.Matrix4f[] m = SkinMesh.globals(rig, pose); rig.hidden(hidden); org.joml.Vector3f v = new org.joml.Vector3f(); int k = 0;
        for (Rig.Tip t : rig.tips()) for (int e = 0; e < 2; e++) {
            float[] p = e == 0 ? t.a : t.b; m[t.bone].transformPosition(v.set(p[0] / 16, p[1] / 16, p[2] / 16));
            out[k++] = hidden[t.bone] ? Float.NaN : v.x; out[k++] = v.y; out[k++] = v.z;
        }
    }

    private static int drawn; private static float strain = 1;
    /** once per frame: crowds get simpler bodies so they cost about 5 ms at most (a close-up body is 0.7 ms) */
    public static void frame() { strain = step(strain, drawn); drawn = 0; }
    /** for the screenshot tool */
    public static String load() { return "quads=" + drawn + " strain=" + strain + " looks=" + SKINS.size() + " texels=" + texels; }
    static float step(float strain, int quads) { return Noise.clamp(quads > 60_000 ? strain * 1.06f : quads < 36_000 ? strain * 0.98f : strain, 1, 8); }

    /** distance (blocks) -> level of detail, relative to how coarse this body is */
    public void lodFor(double distance, float scale) {
        double d = distance * strain / (ReConfig.DETAIL.get() * Noise.clamp(voxel * scale / 0.75f, 0.7f, 5f));
        lod = d < 13 ? 0 : d < 30 ? 1 : 2;
    }

    /** picks mesh and material for the pose the model is in; the creature shader, the plain HD texture while a shader pack is active, or null = not ready */
    public RenderType renderType(ResourceLocation tex) {
        long key = rig.hidden(hidden); String state = creature + "|" + tex + "|" + key + "|"; Skin s = skin(tex, key, state, lod);
        if (!s.upload()) {
            Skin alt = null; for (int l = 0; l < LOD.length && alt == null; l++) { Skin o = SKINS.get(state + l); if (o != null && o.upload()) alt = o; }
            s = alt != null ? alt : last.get(tex);
        }
        current = s; if (s == null || s.dead) { current = null; return null; }
        last.put(tex, s); s.used = System.currentTimeMillis();
        return useShader() ? s.fancy : s.plain;
    }

    private Skin skin(ResourceLocation tex, long key, String state, int lod) {
        Skin s = SKINS.get(state + lod); if (s != null) return s;
        Skin n = new Skin(); n.used = System.currentTimeMillis(); SKINS.put(state + lod, n); boolean[] h = hidden.clone();
        JOBS.incrementAndGet();
        POOL.execute(() -> { try { n.build(this, tex, h, key, lod); } catch (Throwable t) { LogUtils.getLogger().error("reevil: could not build the look of {}", creature, t); } finally { JOBS.decrementAndGet(); } });
        if (texels > BUDGET) {   // forget what has not been on screen for the longest time
            String old = null; long min = n.used - 30_000; for (var e : SKINS.entrySet()) if (e.getValue().used < min && e.getValue().fancy != null) { min = e.getValue().used; old = e.getKey(); }
            if (old != null) SKINS.remove(old).release();
        }
        return n;
    }

    public static boolean useShader() { return shader != null && ReConfig.HD_SHADER.get() && !shaderPack(); }

    public static void clearMaterials() { for (Skin s : SKINS.values()) s.release(); SKINS.clear(); }

    private static Method packInUse; private static Object irisApi; private static boolean irisLooked;
    private static boolean shaderPack() {   // Oculus / Iris replace the vanilla programs: ours would be lit wrongly
        if (!irisLooked) {
            irisLooked = true;
            try { Class<?> c = Class.forName("net.irisshaders.iris.api.v0.IrisApi"); irisApi = c.getMethod("getInstance").invoke(null); packInUse = c.getMethod("isShaderPackInUse"); } catch (Throwable t) { packInUse = null; }
        }
        try { return packInUse != null && (boolean) packInUse.invoke(irisApi); } catch (Throwable t) { return false; }
    }

    /** source PNG as ARGB */
    private static int[] read(ResourceManager rm, ResourceLocation tex, int[] size) throws Exception {
        try (var in = rm.open(tex); NativeImage img = NativeImage.read(in)) {
            int w = size[0] = img.getWidth(), h = size[1] = img.getHeight(); int[] p = new int[w * h];
            for (int i = 0; i < p.length; i++) p[i] = swap(img.getPixelRGBA(i % w, i / w));
            return p;
        }
    }
    private static int swap(int c) { return c & 0xff00ff00 | (c & 255) << 16 | c >> 16 & 255; }

    private static final class Skin {
        SkinMesh mesh; RenderType fancy, plain; ResourceLocation c, m; NativeImage[] cm, mm; volatile boolean ready, dead; long used, area;

        void build(CreatureLook look, ResourceLocation tex, boolean[] hidden, long key, int lod) throws Exception {
            int[] s = new int[2], p = read(Minecraft.getInstance().getResourceManager(), tex, s);
            synchronized (look.rig) { if (!look.checked) { look.rig.dropInvisible(p, s[0], s[1]); look.checked = true; } }
            mesh = look.meshes.computeIfAbsent(key + "|" + lod, k -> SkinMesh.build(look.rig, hidden, look.voxel * LOD[lod]));
            MaterialBaker.Baked b = MaterialBaker.bake(look.rig, look.creature, p, s[0], s[1], mesh);
            cm = mips(b.color, b.w, b.h); mm = mips(b.material, b.w, b.h); ready = true;
        }

        boolean upload() {
            if (fancy != null) return !dead;
            if (!ready || dead) return false;
            String n = "hd/" + serial++; c = new ResourceLocation(ReEvilMod.MODID, n); m = new ResourceLocation(ReEvilMod.MODID, n + "_m");
            var tm = Minecraft.getInstance().getTextureManager(); tm.register(c, new Baked(cm)); tm.register(m, new Baked(mm)); cm = mm = null;
            texels += area = (long) mesh.tw * mesh.th; fancy = Types.creature(c, m); plain = RenderType.entityCutoutNoCull(c);
            return true;
        }

        void release() { dead = true; texels -= area; area = 0; if (c != null) { var tm = Minecraft.getInstance().getTextureManager(); tm.release(c); tm.release(m); } }

        /** the patches have a one texel border, so exactly one smaller level is free of bleeding */
        static NativeImage[] mips(int[] p, int w, int h) {
            NativeImage[] o = new NativeImage[2];
            for (int l = 0; l < 2; l++) {
                if (l > 0) p = MaterialBaker.half(p, w, h); int lw = w >> l, lh = h >> l; o[l] = new NativeImage(lw, lh, false);
                for (int i = 0; i < lw * lh; i++) o[l].setPixelRGBA(i % lw, i / lw, swap(p[i]));
            }
            return o;
        }
    }

    private static final class Baked extends AbstractTexture {
        Baked(NativeImage[] mips) {
            TextureUtil.prepareImage(getId(), mips.length - 1, mips[0].getWidth(), mips[0].getHeight());
            for (int l = 0; l < mips.length; l++) mips[l].upload(l, 0, 0, 0, 0, mips[l].getWidth(), mips[l].getHeight(), true, true, true, true);
            setFilter(true, true);
        }
        @Override public void load(ResourceManager rm) { }
    }

    private static final class Types extends RenderType {
        private Types() { super("", DefaultVertexFormat.NEW_ENTITY, VertexFormat.Mode.QUADS, 0, false, false, () -> { }, () -> { }); }
        static RenderType creature(ResourceLocation color, ResourceLocation mat) {
            return create("reevil_creature", DefaultVertexFormat.NEW_ENTITY, VertexFormat.Mode.QUADS, 262144, true, false, CompositeState.builder()
                    .setShaderState(new ShaderStateShard(() -> shader)).setTextureState(new TextureStateShard(color, true, true))
                    .setTexturingState(new TexturingStateShard("reevil_material", () -> { Minecraft.getInstance().getTextureManager().getTexture(mat).setFilter(true, true); RenderSystem.setShaderTexture(3, mat); }, () -> { }))
                    .setTransparencyState(NO_TRANSPARENCY).setCullState(NO_CULL).setLightmapState(LIGHTMAP).setOverlayState(OVERLAY).createCompositeState(true));
        }
    }
}
