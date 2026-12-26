import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.reevil.client.organic.MaterialBaker;
import com.reevil.client.organic.Rig;
import com.reevil.client.organic.SkinMesh;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.builders.LayerDefinition;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.File;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.nio.file.*;
import java.util.*;
import java.util.regex.*;

/**
 * Offline look check: software-renders every creature model (rest pose, back 3/4 + front 3/4) with its texture to PNG, no GL / no game needed.
 * The entity is constructor-less but carries its real type, so CanonVisuals / CanonClips (mutation parts, swung tails, 40+ move clips) apply as in game.
 * usage (repo root, after ./gradlew classes): tools/shots.sh <outDir> [nameFilter] [mut] [form] [moveId] [clip%]
 */
public class ModelShot {
    static final int S = Integer.getInteger("shot.size", 320);
    static final boolean CUBES = Boolean.getBoolean("shot.cubes");   // -Dshot.cubes=true: the classic cube look
    static class Q implements VertexConsumer {
        List<float[]> v = new ArrayList<>();
        public void vertex(float x, float y, float z, float r, float g, float b, float a, float u, float w, int o, int l, float nx, float ny, float nz) { v.add(new float[]{x, y, z, u, w, nx, ny, nz, r}); }
        public VertexConsumer vertex(double x, double y, double z) { return this; }
        public VertexConsumer color(int r, int g, int b, int a) { return this; }
        public VertexConsumer uv(float u, float w) { return this; }
        public VertexConsumer overlayCoords(int u, int w) { return this; }
        public VertexConsumer uv2(int u, int w) { return this; }
        public VertexConsumer normal(float x, float y, float z) { return this; }
        public void endVertex() { }
        public void defaultColor(int r, int g, int b, int a) { }
        public void unsetDefaultColor() { }
    }

    /** software version of assets/reevil/shaders/core/creature.fsh; mat == null: plain cubes with the raw texture */
    static BufferedImage shot(List<float[]> vs, int[] tex, int[] mat, int tw, int th, double yawDeg) {
        double yaw = Math.toRadians(yawDeg), pit = Math.toRadians(12), cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pit), sp = Math.sin(pit);
        float[][] p = new float[vs.size()][];
        float[] lo = {1e9f, 1e9f}, hi = {-1e9f, -1e9f};
        for (int i = 0; i < p.length; i++) {
            float[] a = vs.get(i);
            double x = a[0] * cy + a[2] * sy, z = -a[0] * sy + a[2] * cy, y = a[1] * cp - z * sp, z2 = a[1] * sp + z * cp;
            double nx = a[5] * cy + a[7] * sy, nz = -a[5] * sy + a[7] * cy, ny = a[6] * cp - nz * sp, nz2 = a[6] * sp + nz * cp;
            p[i] = new float[]{(float) x, (float) y, (float) z2, a[3], a[4], (float) nx, (float) ny, (float) nz2, a[8]};
            for (int k = 0; k < 2; k++) { lo[k] = Math.min(lo[k], p[i][k]); hi[k] = Math.max(hi[k], p[i][k]); }
        }
        float sc = (S - 16) / Math.max(hi[0] - lo[0], hi[1] - lo[1]), ox = (S - (hi[0] + lo[0]) * sc) / 2, oy = (S - (hi[1] + lo[1]) * sc) / 2;
        BufferedImage img = new BufferedImage(S, S, BufferedImage.TYPE_INT_RGB);
        for (int i = 0; i < S * S; i++) img.setRGB(i % S, i / S, 0x8090a0);
        float[] zb = new float[S * S]; Arrays.fill(zb, 1e9f);
        float[] L0 = norm(-0.45f, -0.75f, -0.55f), L1 = norm(0.75f, -0.35f, -0.35f);
        for (int q = 0; q + 3 < p.length; q += 4) for (int[] t : new int[][]{{0, 1, 2}, {0, 2, 3}}) {
            float[] a = p[q + t[0]], b = p[q + t[1]], c = p[q + t[2]];
            float ax = a[0] * sc + ox, ay = a[1] * sc + oy, bx = b[0] * sc + ox, by = b[1] * sc + oy, cx = c[0] * sc + ox, cyy = c[1] * sc + oy;
            float den = (by - cyy) * (ax - cx) + (cx - bx) * (ay - cyy);
            if (Math.abs(den) < 1e-6) continue;
            float du1 = b[3] - a[3], dv1 = b[4] - a[4], du2 = c[3] - a[3], dv2 = c[4] - a[4], det = du1 * dv2 - du2 * dv1; float[] T = new float[3], B = new float[3];
            if (Math.abs(det) > 1e-12) for (int k = 0; k < 3; k++) { T[k] = ((b[k] - a[k]) * dv2 - (c[k] - a[k]) * dv1) / det; B[k] = ((c[k] - a[k]) * du1 - (b[k] - a[k]) * du2) / det; }
            T = norm(T[0], T[1], T[2]); B = norm(B[0], B[1], B[2]);
            int x0 = (int) Math.max(0, Math.min(ax, Math.min(bx, cx))), x1 = (int) Math.min(S - 1, Math.max(ax, Math.max(bx, cx)) + 1);
            int y0 = (int) Math.max(0, Math.min(ay, Math.min(by, cyy))), y1 = (int) Math.min(S - 1, Math.max(ay, Math.max(by, cyy)) + 1);
            for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) {
                float w0 = ((by - cyy) * (x + .5f - cx) + (cx - bx) * (y + .5f - cyy)) / den, w1 = ((cyy - ay) * (x + .5f - cx) + (ax - cx) * (y + .5f - cyy)) / den, w2 = 1 - w0 - w1;
                if (w0 < 0 || w1 < 0 || w2 < 0) continue;
                float z = w0 * a[2] + w1 * b[2] + w2 * c[2];
                if (z >= zb[y * S + x]) continue;
                int rgb = 0xffc08040, m = 0xff808000;
                if (tex != null) {
                    float fu = (w0 * a[3] + w1 * b[3] + w2 * c[3]) * tw, fv = (w0 * a[4] + w1 * b[4] + w2 * c[4]) * th;
                    int i = Math.floorMod((int) fv, th) * tw + Math.floorMod((int) fu, tw);
                    rgb = tex[i]; if (mat != null) { if ((rgb >>> 24) > 40) rgb = bil(tex, tw, th, fu, fv); m = bil(mat, tw, th, fu, fv); }
                    if ((rgb >>> 24) < 40) continue;
                }
                float[] N = norm(w0 * a[5] + w1 * b[5] + w2 * c[5], w0 * a[6] + w1 * b[6] + w2 * c[6], w0 * a[7] + w1 * b[7] + w2 * c[7]);
                float mx = (m >> 16 & 255) / 127.5f - 1, my = (m >> 8 & 255) / 127.5f - 1, gloss = (m & 255) / 255f, glow = 1 - (m >>> 24) / 255f, occ = w0 * a[8] + w1 * b[8] + w2 * c[8], nz = (float) Math.sqrt(Math.max(0.05, 1 - mx * mx - my * my));
                N = norm(N[0] * nz + T[0] * mx + B[0] * my, N[1] * nz + T[1] * mx + B[1] * my, N[2] * nz + T[2] * mx + B[2] * my);
                float d0 = Math.max(0, dot(L0, N)), d1 = Math.max(0, dot(L1, N)), diff = Math.min(1, (d0 + d1) * 0.62f + 0.36f), sh = 9 + 61 * gloss * gloss;
                float spec = (float) (Math.pow(Math.max(0, dot(N, norm(L0[0], L0[1], L0[2] - 1))), sh) + 0.7 * Math.pow(Math.max(0, dot(N, norm(L1[0], L1[1], L1[2] - 1))), sh)), fres = (float) Math.pow(1 - Math.max(0, Math.min(1, -N[2])), 4);
                float hl = mat == null ? 0 : (spec * gloss * gloss * 0.55f + fres * (0.05f + 0.2f * gloss)) * occ; int out = 0;
                for (int k = 16; k >= 0; k -= 8) { float bc = (rgb >> k & 255) / 255f, v = bc * diff * (occ + (1 - occ) * glow) + hl * (0.85f * 0.55f + (bc * 1.6f + 0.1f) * 0.45f); v = v * (1 - glow) + bc * 1.35f * glow; out |= (int) (255 * Math.max(0, Math.min(1, v))) << k; }
                zb[y * S + x] = z; img.setRGB(x, y, out);
            }
        }
        return img;
    }
    static int bil(int[] t, int w, int h, float u, float v) {
        u -= .5f; v -= .5f; int x = (int) Math.floor(u), y = (int) Math.floor(v), o = 0; float fx = u - x, fy = v - y;
        int x0 = Math.max(0, Math.min(w - 1, x)), x1 = Math.max(0, Math.min(w - 1, x + 1)), y0 = Math.max(0, Math.min(h - 1, y)), y1 = Math.max(0, Math.min(h - 1, y + 1));
        int a = t[y0 * w + x0], b = t[y0 * w + x1], c = t[y1 * w + x0], d = t[y1 * w + x1];
        for (int k = 24; k >= 0; k -= 8) o |= (int) (((a >>> k & 255) * (1 - fx) + (b >>> k & 255) * fx) * (1 - fy) + ((c >>> k & 255) * (1 - fx) + (d >>> k & 255) * fx) * fy + .5f) << k;
        return o;
    }
    static float dot(float[] a, float[] b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
    static float[] norm(float x, float y, float z) { float l = (float) Math.sqrt(x * x + y * y + z * z) + 1e-9f; return new float[]{x / l, y / l, z / l}; }

    static ModelPart part(ModelPart p, String path) { for (String s : path.split("/")) { if (!p.hasChild(s)) return null; p = p.getChild(s); } return p; }

    /** a real registered EntityType for the creature, so id-keyed client code (CanonVisuals, CanonClips) sees the world-less entity as itself */
    static net.minecraft.world.entity.EntityType<?> typeFor(String id) throws Exception {
        var reg = net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE; var rl = new net.minecraft.resources.ResourceLocation("reevil", id);
        if (reg.containsKey(rl)) return reg.get(rl);
        for (Class<?> k = reg.getClass(); k != null; k = k.getSuperclass()) for (Field f : k.getDeclaredFields()) {   // the registry is frozen after bootstrap: reopen it
            if (f.getName().equals("frozen") || f.getName().equals("locked")) { f.setAccessible(true); f.setBoolean(reg, false); }
            if (f.getName().equals("unregisteredIntrusiveHolders")) { f.setAccessible(true); if (f.get(reg) == null) f.set(reg, new IdentityHashMap<>()); }
        }
        return net.minecraft.core.Registry.register(reg, rl, net.minecraft.world.entity.EntityType.Builder.createNothing(net.minecraft.world.entity.MobCategory.MONSTER).build(id));
    }

    /** -Dshot.sizes=true: size of the body as drawn (blocks = metres) next to the hitbox, and every attack */
    static void sizes(String id, Path src, Path renderer, Rig rig, int[] px, int tw, int th, com.reevil.entity.BioMonster e) throws Exception {
        rig.dropInvisible(px, tw, th); boolean[] hid = new boolean[rig.n]; rig.hidden(hid);
        PoseStack ps = new PoseStack(); float[] cs = e.canonSize(); if (cs != null) ps.scale(cs[2], cs[3], cs[2]);
        Class<?> rc = Class.forName("com.reevil.client." + src.relativize(renderer).toString().replace(".java", "").replace('/', '.')); Object r = unsafe.allocateInstance(rc);
        find: for (Class<?> k = rc; k != Object.class; k = k.getSuperclass()) for (Method m : k.getDeclaredMethods()) if (m.getName().equals("scale") && m.getParameterCount() == 3 && !m.isBridge()) { m.setAccessible(true); m.invoke(r, e, ps, 0f); break find; }
        org.joml.Matrix4f at = new org.joml.Matrix4f(ps.last().pose());
        Q q = new Q(); SkinMesh.build(rig, hid, SkinMesh.voxelFor(rig, 3600) * 1.7f).render(rig, hid, ps, q, 0, 0, 1, 1, 1, 1);
        float[] lo = {1e9f, 1e9f, 1e9f}, hi = {-1e9f, -1e9f, -1e9f}; for (float[] v : q.v) for (int i = 0; i < 3; i++) { lo[i] = Math.min(lo[i], v[i]); hi[i] = Math.max(hi[i], v[i]); }
        float top = Float.NaN; Field sf = Rig.class.getDeclaredField("skull"), pf = Rig.class.getDeclaredField("parts"), rf = Rig.class.getDeclaredField("parent"); sf.setAccessible(true); pf.setAccessible(true); rf.setAccessible(true); Object sk = sf.get(rig);
        if (sk != null) {   // top of the head without hats and raised weapons, measured from the ground
            Class<?> bc = sk.getClass(); Field bf = bc.getDeclaredField("bone"), cf = bc.getDeclaredField("c"), hf = bc.getDeclaredField("h"); bf.setAccessible(true); cf.setAccessible(true); hf.setAccessible(true);
            List<Integer> chain = new ArrayList<>(); for (int k = bf.getInt(sk); k >= 0; k = ((List<Integer>) rf.get(rig)).get(k)) chain.add(0, k);
            float ground = new org.joml.Vector4f(0, 1.5f, 0, 1).mul(ps.last().pose()).y; for (int k : chain) ((List<ModelPart>) pf.get(rig)).get(k).translateAndRotate(ps);
            float[] c = (float[]) cf.get(sk), h = (float[]) hf.get(sk); top = -1e9f; for (int k = 0; k < 8; k++) top = Math.max(top, ground - new org.joml.Vector4f((c[0] + ((k & 1) * 2 - 1) * h[0]) / 16, (c[1] + ((k >> 1 & 1) * 2 - 1) * h[1]) / 16, (c[2] + ((k >> 2) * 2 - 1) * h[2]) / 16, 1).mul(ps.last().pose()).y);
        }
        StringBuilder b = new StringBuilder(); try { for (var m : e.allMoves()) b.append(' ').append(m.id).append(':').append(m.name).append('(').append(m.damage).append(',').append(m.maxRange).append(')'); } catch (Throwable x) { b.append(" moves? ").append(x); }
        float floor = new org.joml.Vector4f(0, 1.5f, 0, 1).mul(at).y;
        System.out.printf("%nSIZE %s head=%.2f h=%.2f sunk=%.2f w=%.2f d=%.2f hit=%s moves%s%n", id, top, floor - lo[1], hi[1] - floor, hi[0] - lo[0], hi[2] - lo[2], cs == null ? "type" : cs[0] + "x" + cs[1], b);
    }

    static Object mdl;
    /**
     * -Dshot.anim=true: plays every attack of every stage tick by tick and measures what the visible body does. Columns, all in body heights:
     * bent = parts that turn in their own joint by more than 20 degrees or appear for the blow; far = furthest a part gets from where the idle animation has it at the same moment, all = mean over the whole body, hit = the same furthest part on the hit tick, fwd = how much further forward the body reaches, snap = biggest step in one tick.
     */
    static void anim(String id, Rig rig, com.reevil.client.BioModel model, com.reevil.entity.BioMonster e) throws Exception {
        Field pf = Rig.class.getDeclaredField("parts"), rf = Rig.class.getDeclaredField("parent"), bf = Rig.class.getDeclaredField("boxes"); pf.setAccessible(true); rf.setAccessible(true); bf.setAccessible(true);
        List<ModelPart> parts = (List<ModelPart>) pf.get(rig); List<Integer> parent = (List<Integer>) rf.get(rig); List<?> boxes = (List<?>) bf.get(rig);
        Class<?> bc = Class.forName("com.reevil.client.organic.Rig$Box"); Field fb = bc.getDeclaredField("bone"), fc = bc.getDeclaredField("c"), fh = bc.getDeclaredField("h"); fb.setAccessible(true); fc.setAccessible(true); fh.setAccessible(true);
        var ed = e.getEntityData(); net.minecraft.network.syncher.EntityDataAccessor<Integer>[] acc = new net.minecraft.network.syncher.EntityDataAccessor[3]; String[] fn = {"DATA_MOVE", "DATA_MOVE_TICK", "DATA_MOVE_DUR"};
        for (int i = 0; i < 3; i++) { Field f = com.reevil.entity.BioMonster.class.getDeclaredField(fn[i]); f.setAccessible(true); acc[i] = (net.minecraft.network.syncher.EntityDataAccessor<Integer>) f.get(null); }
        Method setup = null; for (Method sm : model.getClass().getMethods()) if (sm.getName().equals("setupAnim") && sm.getParameterCount() == 6 && sm.getParameterTypes()[0] == com.reevil.entity.BioMonster.class) setup = sm;
        Set<String> seen = new HashSet<>(); StringBuilder out = new StringBuilder(); Path file = Paths.get(System.getProperty("shot.animout", "build/anim"), id + ".txt"); Files.createDirectories(file.getParent());
        for (int form = 0; form < 4; form++) for (int mut = 0; mut < 4; mut++) {
            try { e.setMut(mut); } catch (NullPointerException x) { } try { e.setForm(form); } catch (NullPointerException x) { }
            List<com.reevil.entity.AttackMove> moves; try { moves = e.allMoves(); } catch (Throwable x) { System.out.println("ANIMERR " + id + " " + x); return; }
            int age = 100; for (int i = 0; i < 3; i++) ed.set(acc[i], 0); e.tickCount = age; setup.invoke(model, e, 0f, 0f, (float) age, 0f, 0f);
            boolean[] hid = new boolean[rig.n]; rig.hidden(hid); StringBuilder sig = new StringBuilder(Arrays.toString(hid));
            List<com.reevil.entity.AttackMove> ok = new ArrayList<>(); for (var m : moves) { boolean c = true; try { if (m.id >= 40) c = com.reevil.entity.CanonMoves.can(e, m); } catch (Throwable x) { } if (c) { ok.add(m); sig.append(m.id).append(','); } }
            if (!seen.add(sig.toString())) continue;
            for (var m : ok) {
                int n = boxes.size(), a0 = age; float[][] rest = null, prev = null; List<float[][]> idle = new ArrayList<>(), idleRot = new ArrayList<>(); float[] bent = new float[rig.n]; float far = 0, all = 0, hit = 0, snap = 0, fwd = 0, H = 1, z0 = 0; int peak = 0; String who = "";
                int lead = 12;
                for (int run = 0; run < 2; run++) { e.motion = null; age = a0;
                for (int t = -lead; t <= m.duration + 10; t++) {
                    boolean on = run == 1 && t >= 0 && t < m.duration; ed.set(acc[0], on ? m.id : 0); ed.set(acc[1], on ? t : 0); ed.set(acc[2], on ? m.duration : 0); e.tickCount = ++age;
                    setup.invoke(model, e, 0f, 0f, (float) age, 0f, 0f); boolean[] h2 = new boolean[rig.n]; rig.hidden(h2);
                    PoseStack[] at = new PoseStack[rig.n]; float[][] p = new float[n][]; float front = 1e9f, lo = 1e9f, hi = -1e9f;
                    for (int i = 0; i < n; i++) {
                        int b = fb.getInt(boxes.get(i)); if (h2[b] || hid[b]) continue;
                        if (at[b] == null) { List<Integer> chain = new ArrayList<>(); for (int k = b; k >= 0; k = parent.get(k)) chain.add(0, k); PoseStack ps = new PoseStack(); for (int k : chain) parts.get(k).translateAndRotate(ps); at[b] = ps; }
                        float[] c = (float[]) fc.get(boxes.get(i)), h = (float[]) fh.get(boxes.get(i)); if (h[0] * h[1] * h[2] < 0.05f) continue;
                        var v = new org.joml.Vector4f(c[0] / 16, c[1] / 16, c[2] / 16, 1).mul(at[b].last().pose()); p[i] = new float[]{v.x, v.y, v.z}; front = Math.min(front, v.z); lo = Math.min(lo, v.y); hi = Math.max(hi, v.y);
                    }
                    float[][] ro = new float[rig.n][]; for (int k = 0; k < rig.n; k++) { ModelPart q = parts.get(k); ro[k] = new float[]{q.xRot, q.yRot, q.zRot}; }
                    if (run == 0) { idle.add(p); idleRot.add(ro); continue; }
                    if (t >= 0) for (int k = 0; k < rig.n; k++) if (!h2[k]) bent[k] = Math.max(bent[k], hid[k] ? 1f : dist(ro[k], idleRot.get(t + lead)[k]));
                    rest = idle.get(t + lead);
                    if (t == -1) { z0 = front; H = Math.max(0.2f, hi - lo); }
                    if (t >= 0) {
                        float mx = 0, sum = 0; int cnt = 0, w = -1; for (int i = 0; i < n; i++) if (p[i] != null && rest[i] != null) { float d = dist(p[i], rest[i]); sum += d; cnt++; if (d > mx) { mx = d; w = i; } if (prev[i] != null) snap = Math.max(snap, dist(p[i], prev[i])); }
                        if (mx > far) { far = mx; peak = t; who = pathsOf(rig).get(fb.getInt(boxes.get(w))); } all = Math.max(all, sum / Math.max(1, cnt)); for (int q : m.hitTicks) if (Math.abs(q - t) <= 1) hit = Math.max(hit, mx); fwd = Math.max(fwd, z0 - front);
                    }
                    prev = p;
                } }
                out.append(String.format("ANIM %s m%d f%d %d %s dur=%d hits=%s range=%.1f-%.1f dmg=%.1f far=%.2f all=%.2f hit=%.2f fwd=%.2f snap=%.2f peak=%d by=%s bent=%s%n", id, mut, form, m.id, m.name, m.duration, Arrays.toString(m.hitTicks).replace(" ", ""), m.minRange, m.maxRange, m.damage, far / H, all / H, hit / H, fwd / H, snap / H, peak, who, java.util.stream.IntStream.range(0, rig.n).filter(k -> bent[k] > 0.35f).mapToObj(k -> pathsOf(rig).get(k)).map(x -> x.substring(x.lastIndexOf('/') + 1)).collect(java.util.stream.Collectors.joining(","))));
            }
        }
        Files.writeString(file, out);
    }
    static List<String> pathsOf(Rig r) { try { Field f = Rig.class.getDeclaredField("paths"); f.setAccessible(true); return (List<String>) f.get(r); } catch (ReflectiveOperationException x) { throw new RuntimeException(x); } }
    static float dist(float[] a, float[] b) { float x = a[0] - b[0], y = a[1] - b[1], z = a[2] - b[2]; return (float) Math.sqrt(x * x + y * y + z * z); }

    static Map<String, Integer> vars;
    static sun.misc.Unsafe unsafe;
    static int bad, pct;

    public static void main(String[] a) throws Exception {
        Field uf = sun.misc.Unsafe.class.getDeclaredField("theUnsafe"); uf.setAccessible(true); unsafe = (sun.misc.Unsafe) uf.get(null);
        net.minecraft.SharedConstants.tryDetectVersion(); net.minecraft.server.Bootstrap.bootStrap();
        Path src = Paths.get("src/main/java/com/reevil/client"), texDir = Paths.get("src/main/resources/assets/reevil/textures/entity");
        vars = Map.of("mut", a.length > 2 ? Integer.parseInt(a[2]) : 0, "form", a.length > 3 ? Integer.parseInt(a[3]) : 0, "move", a.length > 4 ? Integer.parseInt(a[4]) : 0);
        pct = a.length > 5 ? Integer.parseInt(a[5]) : 50;
        String setup = Files.readString(src.resolve("ClientSetup.java"));
        Map<String, Path> renderers = new HashMap<>();
        try (var st = Files.walk(src)) { st.filter(f -> f.toString().endsWith("Renderer.java")).forEach(f -> renderers.put(f.getFileName().toString().replace(".java", ""), f)); }
        Pattern rp = Pattern.compile("new (\\w+Model)\\(ctx\\.bakeLayer[^;]*?\"(\\w+)\"\\s*\\)");
        Matcher reg = Pattern.compile("registerEntityRenderer\\(ModEntities\\.(\\w+)\\.get\\(\\), (\\w+)::new").matcher(setup);
        Set<String> renderTex = new HashSet<>(); // texture bases owned by some renderer, so "zombie_x" is not mistaken for a suffix of "zombie" when "zombie_x" is its own creature
        for (Path r : renderers.values()) { Matcher m = rp.matcher(Files.readString(r)); if (m.find()) renderTex.add(m.group(2)); }
        new File(a[0]).mkdirs();
        int part0 = Integer.getInteger("shot.part", 0), parts = Integer.getInteger("shot.parts", 1), count = 0; long quads = 0;
        while (reg.find()) {
            String id = reg.group(1).toLowerCase(Locale.ROOT);
            if (a.length > 1 && !(a[1].contains(",") ? Arrays.asList(a[1].split(",")).contains(id) : id.contains(a[1]))) continue;
            if (count++ % parts != part0) continue;
            try {
                Path r = renderers.get(reg.group(2));
                String txt = Files.readString(r);
                Matcher m = rp.matcher(txt);
                if (!m.find()) throw new IllegalStateException("no model in " + r);
                Matcher im = Pattern.compile("import (com\\.reevil\\.client\\.[\\w.]*\\." + m.group(1) + ");").matcher(txt);
                String cls = im.find() ? im.group(1) : "com.reevil.client." + src.relativize(r.getParent()).toString().replace('/', '.') + "." + m.group(1);
                LayerDefinition ld = (LayerDefinition) Class.forName(cls).getMethod("createBodyLayer").invoke(null);
                ModelPart root = ld.bakeRoot();
                Rig rig = new Rig(root, m.group(2));   // rest pose, before the model animates it
                // every texture this renderer can pick (base + suffixed forms) must have the layer's aspect ratio, else the UVs land on the wrong pixels
                Field mf = LayerDefinition.class.getDeclaredField("material"); mf.setAccessible(true); Object mat = mf.get(ld);
                Field wf = mat.getClass().getDeclaredField("xTexSize"), hf = mat.getClass().getDeclaredField("yTexSize"); wf.setAccessible(true); hf.setAccessible(true);
                int lw = wf.getInt(mat), lh = hf.getInt(mat);
                try (var ds = Files.newDirectoryStream(texDir, m.group(2) + "*.png")) { for (Path x : ds) {
                    String fn = x.getFileName().toString().replace(".png", "");
                    String own = ""; for (String rb : renderTex) if ((fn.equals(rb) || fn.startsWith(rb + "_")) && rb.length() > own.length()) own = rb;
                    if (!own.equals(m.group(2))) continue;
                    BufferedImage im2 = ImageIO.read(x.toFile());
                    if (im2.getWidth() * lh != im2.getHeight() * lw) { System.out.println("TEXSIZE " + id + ": " + fn + ".png is " + im2.getWidth() + "x" + im2.getHeight() + " but the model layer is " + lw + "x" + lh); bad++; }
                } }
                // real setupAnim on a constructor-less entity (no world needed): idle pose + the model's own hide/scale logic
                Object ent = null;
                Matcher em = Pattern.compile("import (com\\.reevil\\.entity\\.[\\w.]+Entity);").matcher(txt);
                if (em.find()) try {
                    Class<?> ec;   // the creature's own entity class (it may override what its renderer's generic parent shows, e.g. hasHat)
                    try { ec = Class.forName("com.reevil.entity." + id.replace("_", "") + "." + reg.group(2).replace("Renderer", "Entity")); } catch (ClassNotFoundException x) { ec = Class.forName(em.group(1)); }
                    Object e = unsafe.allocateInstance(ec); ent = e;
                    Field tf = net.minecraft.world.entity.Entity.class.getDeclaredField("type"); tf.setAccessible(true); tf.set(e, typeFor(id));
                    Field df = net.minecraft.world.entity.Entity.class.getDeclaredField("entityData"); df.setAccessible(true);
                    Field pf = net.minecraft.world.entity.Entity.class.getDeclaredField("position"); pf.setAccessible(true); pf.set(e, net.minecraft.world.phys.Vec3.ZERO);
                    if (id.equals("neptune") || id.equals("del_lago")) { Field wt = net.minecraft.world.entity.Entity.class.getDeclaredField("wasTouchingWater"); wt.setAccessible(true); wt.set(e, true); }   // asks the level otherwise
                    df.set(e, new net.minecraft.network.syncher.SynchedEntityData((net.minecraft.world.entity.Entity) e));
                    Method dm = null;
                    for (Class<?> k = ec; dm == null; k = k.getSuperclass()) try { dm = k.getDeclaredMethod("defineSynchedData"); } catch (NoSuchMethodException x) { }
                    dm.setAccessible(true); dm.invoke(e);
                    try { ((com.reevil.entity.BioMonster) e).setMut(vars.get("mut")); } catch (NullPointerException poseless) { }   // the value is stored; only the hitbox refresh needs a real entity
                    try { ((com.reevil.entity.BioMonster) e).setForm(vars.get("form")); } catch (NullPointerException poseless) { }
                    if (e instanceof com.reevil.entity.tyrant.TyrantEntity t) t.getEntityData().set(com.reevil.entity.tyrant.TyrantEntity.DATA_DORMANT, false);
                    if (vars.get("move") > 0) {   // attack pose: move id at pct% of its clip
                        var ed = ((net.minecraft.world.entity.Entity) e).getEntityData(); int dur = ((com.reevil.entity.BioMonster) e).allMoves().stream().filter(mv -> mv.id == vars.get("move")).mapToInt(mv -> mv.duration).findFirst().orElse(100); int[] val = {vars.get("move"), pct * dur / 100, dur}; String[] fn = {"DATA_MOVE", "DATA_MOVE_TICK", "DATA_MOVE_DUR"};
                        for (int i = 0; i < 3; i++) { Field f = com.reevil.entity.BioMonster.class.getDeclaredField(fn[i]); f.setAccessible(true); ed.set((net.minecraft.network.syncher.EntityDataAccessor<Integer>) f.get(null), val[i]); }
                    }
                    Object model = mdl = Class.forName(cls).getConstructor(ModelPart.class).newInstance(root);
                    for (Method sm : model.getClass().getMethods()) if (sm.getName().equals("setupAnim") && sm.getParameterCount() == 6 && sm.getParameterTypes()[0] == com.reevil.entity.BioMonster.class) { sm.invoke(model, e, 0f, 0f, 0f, 0f, 0f); break; }
                } catch (Throwable x) { System.out.println("bind pose only: " + id + " " + (x.getCause() != null ? x.getCause() : x)); }
                Path t = texDir.resolve(m.group(2) + ".png");
                if (!Files.exists(t)) try (var ds = Files.newDirectoryStream(texDir, m.group(2) + "_*.png")) { for (Path x : ds) if (!Files.exists(t) || x.compareTo(t) < 0) t = x; }
                BufferedImage tex = Files.exists(t) ? ImageIO.read(t.toFile()) : null;
                int tw = tex == null ? 1 : tex.getWidth(), th = tex == null ? 1 : tex.getHeight(); int[] px = tex == null ? null : tex.getRGB(0, 0, tw, th, null, 0, tw), mt = null;
                if (Boolean.getBoolean("shot.heads")) { System.out.println("HEAD " + id + " " + t.getFileName() + " " + rig.headRect(tw, th)); continue; }
                Q q = new Q();
                long t0 = System.nanoTime();
                if (Boolean.getBoolean("shot.anim")) { rig.dropInvisible(px, tw, th); anim(id, rig, (com.reevil.client.BioModel) mdl, (com.reevil.entity.BioMonster) ent); continue; }
                if (Boolean.getBoolean("shot.sizes")) { sizes(id, src, renderers.get(reg.group(2)), rig, px, tw, th, (com.reevil.entity.BioMonster) ent); continue; }
                if (CUBES || tex == null) root.render(new PoseStack(), q, 0, 0);
                else {
                    rig.dropInvisible(px, tw, th);
                    boolean[] hid = new boolean[rig.n]; rig.hidden(hid);
                    SkinMesh mesh = SkinMesh.build(rig, hid, SkinMesh.voxelFor(rig, 3600) * Float.parseFloat(System.getProperty("shot.lod", "1"))); quads += mesh.nq;
                    mesh.render(rig, hid, new PoseStack(), q, 0, 0, 1, 1, 1, 1);
                    long t1 = System.nanoTime();
                    MaterialBaker.Baked bk = MaterialBaker.bake(rig, m.group(2), px, tw, th, mesh); px = bk.color; mt = bk.material; tw = bk.w; th = bk.h;
                    System.out.println(id + " quads=" + mesh.nq + " mesh=" + (t1 - t0) / 1000000 + "ms material=" + (System.nanoTime() - t1) / 1000000 + "ms " + tw + "x" + th);
                }
                BufferedImage out = new BufferedImage(S * 2, S, BufferedImage.TYPE_INT_RGB);
                out.getGraphics().drawImage(shot(q.v, px, mt, tw, th, 150), 0, 0, null);
                out.getGraphics().drawImage(shot(q.v, px, mt, tw, th, Integer.getInteger("shot.yaw", -35)), S, 0, null);
                out.getGraphics().drawString(id + (tex == null ? " NO TEXTURE" : ""), 4, 12);
                ImageIO.write(out, "png", new File(a[0], id + ".png"));
            } catch (Throwable e) { bad++; System.out.println("FAIL " + id + " " + (e.getCause() != null ? e.getCause() : e)); }
        }
        System.out.println("bad=" + bad);
        if (bad > 0) System.exit(1);
    }
}
