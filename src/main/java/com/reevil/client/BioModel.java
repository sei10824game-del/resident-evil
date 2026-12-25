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

    protected BioModel(ModelPart root) { this.root = root; }

    /** Register a bone by logical name. path: slash separated child names from root, e.g. "body/head". */
    protected ModelPart reg(String name, String path) {
        ModelPart p = root;
        for (String s : path.split("/")) p = p.getChild(s);
        bones.put(name, p); names.add(name); paths.add(path); order.add(p);
        rest.put(name, new float[]{p.x, p.y, p.z, p.xRot, p.yRot, p.zRot, 1f, 1f, 1f});
        return p;
    }

    protected ModelPart bone(String name) { return bones.get(name); }

    private static final java.util.regex.Pattern SOLE = java.util.regex.Pattern.compile("(?i).*/((foot|paw|hand|shin|toe)[^/]*|[fh]l[LR](/[^/]*)*)");
    private boolean grounded;
    /** Several rigs were built with legs longer than the hip is high: raise the whole body until the lowest foot or hand of the rest pose stands on the floor (y = 24). */
    private void ground() {
        grounded = true; float[] low = {0};
        root.visit(new PoseStack(), (pose, path, i, c) -> {
            if (!SOLE.matcher(path).matches()) return;
            for (int k = 0; k < 8; k++) low[0] = Math.max(low[0], new org.joml.Vector4f(((k & 1) == 0 ? c.minX : c.maxX) / 16f, ((k & 2) == 0 ? c.minY : c.maxY) / 16f, ((k & 4) == 0 ? c.minZ : c.maxZ) / 16f, 1).mul(pose.pose()).y * 16f - 24f);
        });
        if (low[0] < 0.5f) return;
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
        baseAnim(e, limbSwing, limbSwingAmount, age, headYaw, headPitch);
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
