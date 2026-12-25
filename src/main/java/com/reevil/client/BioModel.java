package com.reevil.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.reevil.anim.AnimClip;
import com.reevil.entity.BioMonster;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;

import java.util.HashMap;
import java.util.Map;

/**
 * Base model. Subclass: build parts in a static createBodyLayer(), call reg(name, "path/to/part") in the ctor,
 * override baseAnim() for idle/walk (set ABSOLUTE rotations, always reset every part you touch),
 * and override clip(moveId) to return the keyframed AnimClip for each attack move id (see BioMonster move ids).
 * Clip offsets are added on top of baseAnim by applyClip(); Motion then smooths, blends and enlivens the result.
 */
public abstract class BioModel<T extends BioMonster> extends EntityModel<T> {
    protected final ModelPart root;
    private final Map<String, ModelPart> bones = new HashMap<>();
    /** Initial (rest) pose cache so clips are always additive over the rest pose and never accumulate. */
    private final Map<String, float[]> rest = new HashMap<>();
    private final java.util.List<String> names = new java.util.ArrayList<>(), paths = new java.util.ArrayList<>(); private final java.util.List<ModelPart> order = new java.util.ArrayList<>();
    private Motion.Bones motionBones; private Motion motion;

    /** smooth body + HD material, set by BioRenderer */
    com.reevil.client.organic.CreatureLook look;
    /** vertex alpha for the creature shader: 1 .. 0.5 = unhurt .. torn open, below = dissolving */
    float bodyState = 1f;
    /** false once the red hurt flash is over (vanilla keeps corpses red) */
    boolean flash;
    /** 0 = healthy .. 1 = dying, and body height in blocks */
    float hurt, tall = 1.9f;
    /** pose stack the body was last drawn with */
    final org.joml.Matrix4f drawn = new org.joml.Matrix4f();
    Motion motion() { return motion; }

    /** {cadence, arms, legs, body, head, limp} on top of the rig's walk cycle: a brute does not walk like a girl; and which group each bone belongs to */
    private final float[] gait; private byte[] group;

    protected BioModel(ModelPart root) {
        String pkg = creature();
        com.reevil.client.organic.Physique.pose(root, pkg); gait = com.reevil.client.organic.Physique.gait(pkg); this.root = root;
    }
    /** the package is named after the creature */
    private String creature() { String pkg = getClass().getPackageName(); return pkg.substring(pkg.lastIndexOf('.') + 1); }
    private void ownGait() {
        if (group == null) {
            group = new byte[order.size()];
            for (int i = 0; i < group.length; i++) { String q = names.get(i).toLowerCase(); group[i] = (byte) (q.matches(".*(thigh|shin|foot|toes|coat).*") ? q.matches("right.*|.*[^a-z]r|.*(thigh|shin|foot|toes|coat)r") ? 6 : 2 : q.matches(".*(arm|fore|hand|finger).*") ? 1 : q.matches(".*(head|neck|jaw).*") ? 4 : q.matches("base|body|torso|waist|chest|hips") ? 3 : 0); }
        }
        for (int i = 0; i < group.length; i++) {
            int g = group[i]; if (g == 0) continue; float k = g == 6 ? gait[2] * gait[5] : gait[g]; if (k == 1) continue;
            ModelPart p = order.get(i); float[] r = rest.get(names.get(i)); p.xRot = r[3] + (p.xRot - r[3]) * k; p.yRot = r[4] + (p.yRot - r[4]) * (g == 4 ? 1 : k); p.zRot = r[5] + (p.zRot - r[5]) * k;
        }
    }

    /** Register a bone by logical name. path: slash separated child names from root, e.g. "body/head". */
    protected ModelPart reg(String name, String path) {
        ModelPart p = root;
        for (String s : path.split("/")) p = p.getChild(s);
        bones.put(name, p); names.add(name); paths.add(path); order.add(p);
        rest.put(name, new float[]{p.x, p.y, p.z, p.xRot, p.yRot, p.zRot, 1f, 1f, 1f});
        return p;
    }

    protected ModelPart bone(String name) { return bones.get(name); }

    private static final java.util.regex.Pattern SOLE = java.util.regex.Pattern.compile("(?i).*/((left|right|[lr])?(foot|shin|toe|tars|hand|[fh][lr]?paw)[^/]*|[fh]l[LR](/[^/]*)*)"), FOUR = java.util.regex.Pattern.compile("(?i).*(licker|quickmolded|haos).*");
    private boolean grounded;
    /** Several rigs were built with legs longer than the hip is high: put the lowest foot of the rest pose on the floor (y = 24); knuckles count only for those that walk on them. */
    private void ground() {
        grounded = true; float[] low = {-99}; String pkg = creature(); boolean own = gait != null;
        root.visit(new PoseStack(), (pose, path, i, c) -> {
            if (!SOLE.matcher(path).matches() || path.toLowerCase().contains("hand") && !FOUR.matcher(pkg).matches()) return;
            float[] g = com.reevil.client.organic.Physique.girth(pkg, path);
            for (int k = 0; k < 8; k++) low[0] = Math.max(low[0], new org.joml.Vector4f(((k & 1) == 0 ? c.minX : c.maxX) * g[0] / 16f, ((k & 2) == 0 ? c.minY : c.maxY) * g[1] / 16f, ((k & 4) == 0 ? c.minZ : c.maxZ) * g[2] / 16f, 1).mul(pose.pose()).y * 16f - 24f);
        });
        if (low[0] < -90 || low[0] < 0.5f && !(own && low[0] < -0.5f)) return;
        for (int i = 0; i < names.size(); i++) if (paths.get(i).indexOf('/') < 0) rest.get(names.get(i))[1] -= low[0];
    }

    /** Reset all registered bones to rest pose. Call at the start of setupAnim. */
    protected void resetPose() {
        if (!grounded) ground();
        for (Map.Entry<String, ModelPart> e : bones.entrySet()) {
            float[] r = rest.get(e.getKey()); ModelPart p = e.getValue();
            p.x = r[0]; p.y = r[1]; p.z = r[2]; p.xRot = r[3]; p.yRot = r[4]; p.zRot = r[5];
            p.xScale = 1; p.yScale = 1; p.zScale = 1;
        }
    }

    /** Add the clip sample at normalized time t on top of the current pose. */
    protected void applyClip(AnimClip clip, float t) {
        if (clip == null) return;
        for (String name : clip.bones()) {
            ModelPart p = bones.get(name);
            if (p == null) continue;
            float[] s = clip.sample(name, t);
            p.xRot += s[0]; p.yRot += s[1]; p.zRot += s[2];
            p.x += s[3]; p.y += s[4]; p.z += s[5];
            p.xScale *= s[6]; p.yScale *= s[7]; p.zScale *= s[8];
        }
    }

    /** Normalized progress 0..1 of the entity's current attack move, on the smoothed clock. */
    protected float moveProgress(T e, float partial) { return motion.progress(e.getMoveDuration()); }

    /** Attack clip for a move id (1..n), or null. */
    protected AnimClip clip(T e, int moveId) { return null; }

    /** Idle/walk/look pose, absolute values. Called after resetPose(). */
    protected abstract void baseAnim(T e, float limbSwing, float limbSwingAmount, float age, float headYaw, float headPitch);

    @Override
    public void setupAnim(T e, float limbSwing, float limbSwingAmount, float age, float headYaw, float headPitch) {
        if (motionBones == null) motionBones = new Motion.Bones(names, paths, order);
        motion = Motion.of(e, motionBones); motion.begin(e, age);
        resetPose();
        if (gait != null) limbSwing *= gait[0];
        baseAnim(e, limbSwing, limbSwingAmount, age, headYaw, headPitch);
        if (gait != null) ownGait();
        int id = e.getMoveId();
        if (id > 0) {
            float partial = age - e.tickCount;
            AnimClip cc = id >= 40 ? com.reevil.client.canon.CanonClips.get(e, id) : null;
            applyClip(cc != null ? cc : clip(e, id), moveProgress(e, partial));
        }
        extraAnim(e, limbSwing, limbSwingAmount, age, headYaw, headPitch);
        motion.finish(e, hurt, tall);
        com.reevil.client.canon.CanonVisuals.apply(root, e, age, limbSwing * 0.66f, Math.min(1f, limbSwingAmount));
    }

    /** Hook after clip application (e.g. death pose, form-specific tweaks). */
    protected void extraAnim(T e, float limbSwing, float limbSwingAmount, float age, float headYaw, float headPitch) {}

    @Override
    public void renderToBuffer(PoseStack ps, VertexConsumer vc, int light, int overlay, float r, float g, float b, float a) {
        drawn.set(ps.last().pose());
        if (!flash) overlay = net.minecraft.client.renderer.texture.OverlayTexture.NO_OVERLAY;
        if (look != null && com.reevil.client.organic.CreatureLook.enabled() && look.render(ps, vc, light, overlay, r, g, b, a >= 1f && com.reevil.client.organic.CreatureLook.useShader() ? bodyState : a)) return;
        root.render(ps, vc, light, overlay, r, g, b, a);
    }
}
