package com.reevil.anim;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Keyframed additive animation. Values are OFFSETS from the model's base pose, rotations in DEGREES,
 * positions in model units (pixels). Time t is normalized 0..1 over the whole move.
 * Author like: AnimClip.create().bone("rightArm").rot(0f,0,0,0).rot(0.3f,-120,0,20).rot(0.45f,40,0,-10,Ease.OUT).rot(1f,0,0,0).done().build()
 * Between two keys the ease of the LATER key is used.
 */
public final class AnimClip {
    public enum Ease { LINEAR, SMOOTH, IN, OUT, SNAP }

    public static final class Key {
        final float t; final float x, y, z; final Ease ease;
        Key(float t, float x, float y, float z, Ease ease) { this.t = t; this.x = x; this.y = y; this.z = z; this.ease = ease; }
        float get(int axis) { return axis == 0 ? x : axis == 1 ? y : z; }
    }

    public static final class Track {
        final List<Key> rot = new ArrayList<>();
        final List<Key> pos = new ArrayList<>();
        final List<Key> scale = new ArrayList<>();
    }

    private final Map<String, Track> tracks = new HashMap<>();

    private AnimClip() {}

    public static Builder create() { return new Builder(); }

    public boolean has(String bone) { return tracks.containsKey(bone); }

    /** @return {rotX,rotY,rotZ (radians), posX,posY,posZ, scaleX,scaleY,scaleZ (multiplier, 1 = none)} or null if bone not animated. */
    public float[] sample(String bone, float t) {
        Track tr = tracks.get(bone);
        if (tr == null) return null;
        float[] r = eval(tr.rot, t, 0f);
        float[] p = eval(tr.pos, t, 0f);
        float[] s = eval(tr.scale, t, 1f);
        return new float[]{(float) Math.toRadians(r[0]), (float) Math.toRadians(r[1]), (float) Math.toRadians(r[2]), p[0], p[1], p[2], s[0], s[1], s[2]};
    }

    public Iterable<String> bones() { return tracks.keySet(); }

    private static float[] eval(List<Key> keys, float t, float rest) {
        if (keys.isEmpty()) return new float[]{rest, rest, rest};
        Key first = keys.get(0);
        if (t <= first.t) return new float[]{first.x, first.y, first.z};
        for (int i = 1; i < keys.size(); i++) {
            Key b = keys.get(i);
            if (t > b.t) continue;
            Key a = keys.get(i - 1), before = i > 1 ? keys.get(i - 2) : null, after = i + 1 < keys.size() ? keys.get(i + 1) : null;
            float span = b.t - a.t, u = span <= 1e-6f ? 1f : (t - a.t) / span; float[] o = new float[3];
            // flowing curves run through smooth keys instead of stopping at each one
            boolean in = before != null && b.ease == Ease.SMOOTH && a.ease == Ease.SMOOTH, out = after != null && b.ease == Ease.SMOOTH && after.ease == Ease.SMOOTH;
            float e = ease(b.ease, u), hit = before != null && (a.ease == Ease.SNAP || a.ease == Ease.IN) ? swing(t - a.t, span) * (rest == 0f ? 0.13f : 0f) : 0f;
            for (int c = 0; c < 3; c++) {
                float va = a.get(c), vb = b.get(c);
                if (in || out) {
                    float m0 = in ? tangent(before.get(c), va, vb, a.t - before.t, span) * span : 0f, m1 = out ? tangent(va, vb, after.get(c), span, after.t - b.t) * span : 0f, u2 = u * u, u3 = u2 * u;
                    o[c] = (2 * u3 - 3 * u2 + 1) * va + (u3 - 2 * u2 + u) * m0 + (3 * u2 - 2 * u3) * vb + (u3 - u2) * m1;
                } else o[c] = va + (vb - va) * e;
                if (hit != 0f) o[c] += hit * Math.max(-150f, Math.min(150f, va - before.get(c)));   // follow-through of a strike
            }
            return o;
        }
        Key last = keys.get(keys.size() - 1);
        return new float[]{last.x, last.y, last.z};
    }

    /** slope at the middle of three keys; 0 at a turning point, never overshoots (Fritsch-Carlson) */
    private static float tangent(float a, float b, float c, float h0, float h1) {
        if (h0 <= 1e-6f || h1 <= 1e-6f) return 0f;
        float d0 = (b - a) / h0, d1 = (c - b) / h1; if (d0 * d1 <= 0f) return 0f;
        float w0 = 2 * h1 + h0, w1 = h1 + 2 * h0; return (w0 + w1) / (w0 / d0 + w1 / d1);
    }

    /** overshoot and rebound after an impact, 0 at both ends */
    private static float swing(float t, float span) { float u = t / Math.min(0.24f, span); return u >= 1f ? 0f : (float) Math.sin(u * Math.PI * 2) * (1 - u); }

    /** self-check: keys are hit exactly, smooth runs never leave the range of their keys; java -ea com.reevil.anim.AnimClip */
    public static void main(String[] args) {
        AnimClip c = create().bone("a").rot(0, 0, 0, 0).rot(0.3f, 30, 0, 0).rot(0.5f, 90, 0, 0).rot(0.6f, -40, 0, 0, Ease.SNAP).rot(1, 0, 0, 0).done().build(); double r = Math.PI / 180;
        float[][] want = {{0, 0}, {0.3f, 30}, {0.5f, 90}, {0.6f, -40}, {1, 0}};
        for (float[] w : want) if (Math.abs(c.sample("a", w[0])[0] - w[1] * r) > 1e-3) throw new AssertionError("key " + w[0]);
        float prev = -1; for (float t = 0; t <= 0.5f; t += 0.01f) { float v = c.sample("a", t)[0]; if (v < prev - 1e-4 || v > 90 * r + 1e-4) throw new AssertionError("not monotone at " + t); prev = v; }
        System.out.println("AnimClip ok");
    }

    private static float ease(Ease e, float u) {
        switch (e) {
            case SMOOTH: return u * u * (3 - 2 * u);
            case IN: return u * u;
            case OUT: return 1 - (1 - u) * (1 - u);
            case SNAP: return u * u * u * u - 0.35f * u * (1 - u) * (1 - u);   // small pull-back first
            default: return u;
        }
    }

    public static final class Builder {
        private final AnimClip clip = new AnimClip();
        public BoneBuilder bone(String name) { return new BoneBuilder(this, clip.tracks.computeIfAbsent(name, k -> new Track())); }
        public AnimClip build() { return clip; }
    }

    public static final class BoneBuilder {
        private final Builder parent; private final Track track;
        BoneBuilder(Builder p, Track t) { parent = p; track = t; }
        public BoneBuilder rot(float t, float x, float y, float z) { return rot(t, x, y, z, Ease.SMOOTH); }
        public BoneBuilder rot(float t, float x, float y, float z, Ease e) { track.rot.add(new Key(t, x, y, z, e)); return this; }
        public BoneBuilder pos(float t, float x, float y, float z) { return pos(t, x, y, z, Ease.SMOOTH); }
        public BoneBuilder pos(float t, float x, float y, float z, Ease e) { track.pos.add(new Key(t, x, y, z, e)); return this; }
        public BoneBuilder scale(float t, float x, float y, float z) { return scale(t, x, y, z, Ease.SMOOTH); }
        public BoneBuilder scale(float t, float x, float y, float z, Ease e) { track.scale.add(new Key(t, x, y, z, e)); return this; }
        public Builder done() { return parent; }
    }
}
