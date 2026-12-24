package com.reevil.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import com.reevil.entity.BioMonster;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import java.util.List;
import java.util.regex.Pattern;

/**
 * What a creature's animation remembers between frames. Runs after the authored pose (base + clip) and turns it into motion: a smooth clip clock,
 * cross-fades whenever the action changes, breathing and small restless movements, leaning into turns, recoil from the side a hit came from,
 * and springs that let tails, whips, coats, hair and jaws lag behind and swing out.
 */
final class Motion {
    private static final Pattern WHIP = Pattern.compile("(?i).*(tail|whip|tent|tongue|uro|worm|chain|feeler|barbel|tend|stem|prob\\d?$|slug$|thread|^ant\\d?$|^t\\d$).*"),
            CLOTH = Pattern.compile("(?i).*(coat|hair|skirt|robe|cape|dress|apron|flap|rags|sash|mantle|loin|beard|strap|bandan|sack|sac[lr]?$|drip|belly|mass|crest|feather|bob|cage).*"),
            LEG = Pattern.compile("(?i).*(leg|thigh|shin|foot|hind).*");

    /** the animated bones of one model, shared by all creatures it draws */
    static final class Bones {
        final ModelPart[] p; final int[] soft; final float[] k, c, turn, trail; int torso = -1, neck = -1, head = -1, jaw = -1; float upright = 1;
        Bones(List<String> names, List<String> paths, List<ModelPart> parts) {
            int n = names.size(); p = parts.toArray(new ModelPart[0]); int[] s = new int[n]; k = new float[n]; c = new float[n]; turn = new float[n]; trail = new float[n]; int m = 0;
            String[] order = {"torso", "chest", "waist", "body", "abdomen", "thorax", "base"};
            for (int i = 0; i < n; i++) {
                String q = names.get(i), leaf = paths.get(i).substring(paths.get(i).lastIndexOf('/') + 1); int deep = paths.get(i).split("/").length;
                if (leaf.equals("head") && head < 0) head = i; if (leaf.equals("neck") && neck < 0) neck = i; if (leaf.equals("jaw") && jaw < 0) jaw = i;
                if (WHIP.matcher(q).matches() || WHIP.matcher(leaf).matches()) { k[i] = 0.42f / (1 + 0.10f * deep); c[i] = 0.42f; turn[i] = 0.55f; trail[i] = 0.5f; s[m++] = i; }
                else if (CLOTH.matcher(q).matches() || CLOTH.matcher(leaf).matches()) { k[i] = 0.40f; c[i] = 0.40f; turn[i] = 0.30f; trail[i] = 1.5f; s[m++] = i; }
                else if (leaf.equals("jaw")) { k[i] = 0.9f; c[i] = 0.7f; s[m++] = i; }
                else if (leaf.equals("head")) { k[i] = 1.1f; c[i] = 1.25f; turn[i] = 0.12f; s[m++] = i; }
            }
            for (String o : order) for (int i = 0; i < n && torso < 0; i++) if (paths.get(i).substring(paths.get(i).lastIndexOf('/') + 1).equals(o)) torso = i;
            if (torso >= 0) for (String q : paths) if (q.startsWith(paths.get(torso) + "/") && LEG.matcher(q).matches()) { upright = 0.35f; break; }   // the legs would swing with it
            soft = java.util.Arrays.copyOf(s, m);
        }
    }

    static Motion of(BioMonster e, Bones b) {
        Motion m = e.motion instanceof Motion x && x.bones == b ? x : null;
        if (m == null) e.motion = m = new Motion(b);
        return m;
    }

    final Bones bones;
    private final float[] last, from, cur, vel;
    private float age = Float.NaN, dt, clock, fade = 1, fadeLen = 1, yaw, turn, speed, vy, seed; private int action; private double px, py, pz;
    private Motion(Bones b) { bones = b; last = new float[b.p.length * 6]; from = new float[last.length]; cur = new float[b.p.length * 3]; vel = new float[cur.length]; }

    /** advance the clocks; call before posing */
    void begin(BioMonster e, float now) {
        float partial = now - e.tickCount; dt = now - age; boolean fresh = !(dt >= 0 && dt < 12); if (fresh) { dt = 0; seed = (e.getId() * 0.6180339f % 1) * 100; }
        age = now; int id = e.getMoveId(), act = e.deathTime > 0 ? -1 : id * 64 + e.getForm(); float want = e.getMoveTick() + partial;
        if (act != action || fresh) {
            if (!fresh) { System.arraycopy(last, 0, from, 0, last.length); fade = 0; fadeLen = act < 0 ? 4 : id > 0 ? 3.5f : 6; } else { fade = fadeLen = 1; }
            action = act; clock = want;
        } else { clock += dt; float err = want - clock; clock = Math.abs(err) > 3 ? want : clock + err * Math.min(1, dt * 0.2f); }
        fade = Math.min(fadeLen, fade + dt);
        float y = Mth.rotLerp(partial, e.yBodyRotO, e.yBodyRot); double x = Mth.lerp(partial, e.xo, e.getX()), h = Mth.lerp(partial, e.yo, e.getY()), z = Mth.lerp(partial, e.zo, e.getZ());
        if (fresh) { yaw = y; turn = speed = vy = 0; } else if (dt > 0) {
            float a = 1 - (float) Math.exp(-dt * 0.45f), r = y * Mth.DEG_TO_RAD; turn += (Mth.clamp(Mth.wrapDegrees(y - yaw) / dt, -40, 40) - turn) * a;
            double fwd = (-(x - px) * Mth.sin(r) + (z - pz) * Mth.cos(r)) / dt; speed += ((float) Mth.clamp(fwd, -0.8, 0.8) - speed) * a; vy += ((float) Mth.clamp((h - py) / dt, -0.9, 0.9) - vy) * a; yaw = y;
        }
        px = x; py = h; pz = z; restart = fresh;
    }
    private boolean restart;

    /** clip position 0..1 */
    float progress(int duration) { return duration <= 0 ? 0 : Mth.clamp(clock / duration, 0, 1); }

    /** turn the authored pose into the final one */
    void finish(BioMonster e, float hurt, float tall) {
        ModelPart[] p = bones.p; float s = fade >= fadeLen ? 1 : fade / fadeLen; s = s * s * (3 - 2 * s); boolean dead = e.deathTime > 0;
        for (int i = 0; i < p.length; i++) {
            ModelPart b = p[i]; int k = i * 6;
            if (s < 1) {
                b.xRot = from[k] + near(b.xRot - from[k]) * s; b.yRot = from[k + 1] + near(b.yRot - from[k + 1]) * s; b.zRot = from[k + 2] + near(b.zRot - from[k + 2]) * s;
                b.x = Mth.lerp(s, from[k + 3], b.x); b.y = Mth.lerp(s, from[k + 4], b.y); b.z = Mth.lerp(s, from[k + 5], b.z);
            }
            last[k] = b.xRot; last[k + 1] = b.yRot; last[k + 2] = b.zRot; last[k + 3] = b.x; last[k + 4] = b.y; last[k + 5] = b.z;
        }
        if (!dead) alive(e, e.getMoveId() > 0 ? 0.35f : 1f, hurt, tall);
        springs(dead);
    }

    private void alive(BioMonster e, float calm, float hurt, float tall) {
        ModelPart[] p = bones.p; float t = age + seed * 7, big = Mth.clamp(tall / 2f, 0.5f, 3f);
        float breath = Mth.sin(t * (0.10f + 0.10f * hurt) / Mth.sqrt(big)), up = bones.upright;
        // recoil away from the hit
        float since = age - e.flinchAt, f = 0, g = 0, amp = 0.42f / (0.6f + 0.25f * tall * tall) * (calm < 1 ? 0.55f : 1), dir = e.flinchYaw * Mth.DEG_TO_RAD;
        if (since >= 0 && since < 14) { f = kick(since) * Math.min(amp, 0.38f); g = kick(since - 1) * Math.min(amp, 0.38f); }
        if (bones.torso >= 0) {
            ModelPart b = p[bones.torso]; b.xRot += up * (breath * (0.012f + 0.02f * hurt) * calm + Mth.clamp(speed * 0.45f, -0.08f, 0.16f) * calm) - f * Mth.cos(dir) * up;
            b.zRot += up * (-Mth.clamp(turn * 0.011f, -0.20f, 0.20f) * calm + 0.018f * drift(t * 0.031f) * calm) + f * Mth.sin(dir) * up; b.yRot += up * 0.02f * drift(t * 0.027f + 40) * calm;
            float w = 1 + breath * (0.010f + 0.012f * hurt) * calm; b.xScale *= w; b.zScale *= w;
        }
        if (bones.neck >= 0) p[bones.neck].xRot -= g * 0.3f * Mth.cos(dir);
        if (bones.head >= 0) {
            ModelPart b = p[bones.head]; b.xRot += (0.035f * drift(t * 0.043f + 10) - breath * 0.012f) * calm - g * 0.9f * Mth.cos(dir); b.yRot += 0.07f * drift(t * 0.037f + 20) * calm; b.zRot += (0.045f * drift(t * 0.029f + 30) - Mth.clamp(turn * 0.006f, -0.1f, 0.1f)) * calm + g * 0.9f * Mth.sin(dir);
        }
        if (bones.jaw >= 0) p[bones.jaw].xRot += Math.max(0, breath) * (0.02f + 0.10f * hurt) * calm + Math.abs(g) * 0.8f;
    }
    private static float kick(float t) { return t <= 0 ? 0 : t < 1.3f ? t / 1.3f : (float) Math.exp(-(t - 1.3f) * 0.34f) * Mth.cos((t - 1.3f) * 0.5f); }

    private void springs(boolean dead) {
        float left = dt; boolean set = restart;
        do {
            float h = Math.min(left, 0.5f); left -= h;
            for (int i : bones.soft) {
                ModelPart b = bones.p[i]; int k = i * 3;
                for (int a = 0; a < 3; a++) {
                    float t = a == 0 ? b.xRot : a == 1 ? b.yRot : b.zRot; if (a == 0 && !dead) t += bones.trail[i] * (Mth.clamp(speed, -0.05f, 0.35f) - 0.35f * vy);
                    if (set) { cur[k + a] = t; vel[k + a] = 0; continue; }
                    float o = near(cur[k + a] - t); o = Mth.clamp(o, -1.1f, 1.1f); if (a == 1 && !dead) o -= turn * Mth.DEG_TO_RAD * bones.turn[i] * h;
                    vel[k + a] += (-bones.k[i] * o - bones.c[i] * vel[k + a]) * h; cur[k + a] = t + o + vel[k + a] * h;
                }
            }
        } while (left > 1e-4f);
        for (int i : bones.soft) { ModelPart b = bones.p[i]; b.xRot = cur[i * 3]; b.yRot = cur[i * 3 + 1]; b.zRot = cur[i * 3 + 2]; }
    }

    // ------------------------------------------------------------------ trails of claws, blades and fists
    private static final int KEEP = 24; private static final float LIFE = 3.2f;
    private float[][] ring; private float[] when; private int head;

    /** remember where the tips are in the world right now, then draw the ribbons they swept; entry = the matrix the entity is drawn with, at = its interpolated position */
    void trails(BioMonster e, com.reevil.client.organic.CreatureLook look, Matrix4f entry, Matrix4f pose, Vec3 at, MultiBufferSource buf, boolean draw) {
        int n = look.tipCount(); if (n == 0) return;
        if (ring == null || ring[0].length != n * 6) { ring = new float[KEEP][n * 6]; when = new float[KEEP]; java.util.Arrays.fill(when, -99); origin = at; }
        if (at.distanceToSqr(origin) > 400) { origin = at; java.util.Arrays.fill(when, -99); }
        float ox = (float) (at.x - origin.x), oy = (float) (at.y - origin.y), oz = (float) (at.z - origin.z);
        if (age - when[head] > 0.12f || when[head] > age) {
            head = (head + 1) % KEEP; float[] w = ring[head]; look.tips(pose, w); when[head] = age; Matrix4f inv = new Matrix4f(entry).invert(); Vector3f v = new Vector3f();
            for (int i = 0; i < w.length; i += 3) { if (Float.isNaN(w[i])) continue; inv.transformPosition(v.set(w[i], w[i + 1], w[i + 2])); w[i] = v.x + ox; w[i + 1] = v.y + oy; w[i + 2] = v.z + oz; }
        }
        if (!draw || e.getMoveId() == 0) return;
        VertexConsumer vc = null;
        for (int s = 0; s < KEEP - 1; s++) {
            int i = (head - s + KEEP) % KEEP, j = (i - 1 + KEEP) % KEEP; float a0 = 1 - (age - when[i]) / LIFE, a1 = 1 - (age - when[j]) / LIFE, gap = when[i] - when[j]; if (a0 <= 0 || gap <= 0 || gap > 4) break; a1 = Math.max(0, a1);
            for (int t = 0; t < n; t++) {
                float[] p = ring[i], q = ring[j]; int k = t * 6; if (Float.isNaN(p[k]) || Float.isNaN(q[k])) continue;
                float dx = p[k + 3] - q[k + 3], dy = p[k + 4] - q[k + 4], dz = p[k + 5] - q[k + 5], v = Mth.sqrt(dx * dx + dy * dy + dz * dz) / gap / Math.max(0.8f, e.getBbHeight() * 0.5f), f = Mth.clamp((v - 0.16f) * 3.2f, 0, 1) * look.tipStrength(t) * 0.42f; if (f < 0.01f) continue;
                if (vc == null) vc = buf.getBuffer(RenderType.lightning());
                put(vc, entry, p, k, ox, oy, oz, 0); put(vc, entry, p, k + 3, ox, oy, oz, f * a0 * a0); put(vc, entry, q, k + 3, ox, oy, oz, f * a1 * a1); put(vc, entry, q, k, ox, oy, oz, 0);
            }
        }
    }
    private Vec3 origin = Vec3.ZERO;
    private static void put(VertexConsumer vc, Matrix4f m, float[] p, int k, float ox, float oy, float oz, float a) { vc.vertex(m, p[k] - ox, p[k + 1] - oy, p[k + 2] - oz).color(0.92f, 0.88f, 0.84f, a).endVertex(); }

    /** world position of the lowest tip, null = unknown */
    Vec3 lowestTip(BioMonster e) {
        if (ring == null || age - when[head] > 2) return null; float[] w = ring[head]; int best = -1;
        for (int i = 3; i < w.length; i += 6) if (!Float.isNaN(w[i - 3]) && (best < 0 || w[i + 1] < w[best + 1])) best = i;
        return best < 0 ? null : origin.add(w[best], w[best + 1], w[best + 2]);
    }

    /** shortest way round */
    private static float near(float a) { return a > Mth.PI || a < -Mth.PI ? a - Mth.TWO_PI * Math.round(a / Mth.TWO_PI) : a; }
    /** slow wandering value, -1..1 */
    private static float drift(float t) { return (Mth.sin(t * 6.28f) + Mth.sin(t * 6.28f * 1.618f + 1.3f) * 0.7f + Mth.sin(t * 6.28f * 0.383f + 4.1f)) / 2.7f; }
}
