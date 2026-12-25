package com.reevil.client.organic;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.geom.ModelPart;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;

/** The cube model of a creature read back in its rest pose: bones, boxes with their texture mapping, and what shape each box should become. Units: model pixels. */
public final class Rig {
    enum Kind { ORGANIC, BEVEL, BOX, TUBE, DISC, CLOTH, FIN }

    static final Pattern MACHINE = Pattern.compile("(?i).*(axe|saw|gun|blade|drill|sword|shovel|hammer|halberd|shield|club|staff|launcher|magnum|knife|bow$|pitch|sickle|torch|cage|device|tank|flamer|gatling|ammo|prop$|^jet|pack|shackle|chain|gear|mechan|^pz|^helm|armor|gauntlet|plate).*");
    static final Pattern POINTED = Pattern.compile("(?i).*(claw|horn|spike|fang|talon|spine|needle|thorn|stinger|^spk|mand|pinc|beak|chel).*");
    static final Pattern LIMB = Pattern.compile("(?i).*(arm|fore|thigh|shin|leg|limb|upper|lower|hock).*");
    static final Pattern HEAD = Pattern.compile("(?i).*(head|jaw|snout|hood|crown).*");

    static final Pattern SHEET = Pattern.compile("(?i).*(coat|skirt|cape|robe|flap|dress|apron|rags|sash|loin|mantle|hair|hood).*"), FINLIKE = Pattern.compile("(?i).*(fin|wing|dorsal|caudal|pec|pelv|anal|petal|leaf|ear|feather|crest|tailTip|mLet).*");

    /** extra anatomy: an ellipsoid added to (or carved out of) a bone's volume; local pixels */
    static final class Blob {
        final float x, y, z, rx, ry, rz; final boolean carve;
        float tilt, roll;   // rotation about x and z, for muscles that run diagonally
        Blob(float x, float y, float z, float rx, float ry, float rz, boolean carve) { this.x = x; this.y = y; this.z = z; this.rx = rx; this.ry = ry; this.rz = rz; this.carve = carve; }
        float sdf(float px, float py, float pz) {
            px -= x; py -= y; pz -= z;
            if (roll != 0) { float c = (float) Math.cos(roll), q = (float) Math.sin(roll), t = px * c + py * q; py = py * c - px * q; px = t; }
            if (tilt != 0) { float c = (float) Math.cos(tilt), q = (float) Math.sin(tilt), t = py * c + pz * q; pz = pz * c - py * q; py = t; }
            float ax = px / rx, ay = py / ry, az = pz / rz, k0 = (float) Math.sqrt(ax * ax + ay * ay + az * az), bx = ax / rx, by = ay / ry, bz = az / rz;
            return k0 < 1e-4f ? -Math.min(rx, Math.min(ry, rz)) : k0 * (k0 - 1) / (float) Math.sqrt(bx * bx + by * by + bz * bz);
        }
    }

    static final class Face {
        int axis; int sign; float u0, v0, u1, v1;      // texture rectangle, 0..1
        final float[] uc = new float[4], vc = new float[4];   // u = uc[0]*x + uc[1]*y + uc[2]*z + uc[3]
        float u(float x, float y, float z) { return uc[0] * x + uc[1] * y + uc[2] * z + uc[3]; }
        float v(float x, float y, float z) { return vc[0] * x + vc[1] * y + vc[2] * z + vc[3]; }
    }

    static final class Box {
        List<Integer> claws = List.of();
        int bone, index; String name; Kind kind;
        final float[] lo = {1e9f, 1e9f, 1e9f}, hi = {-1e9f, -1e9f, -1e9f};
        final Face[] faces = new Face[6];    // axis * 2 + (sign > 0 ? 1 : 0), null when degenerate
        final float[] c = new float[3], h = new float[3];   // centre / half size of the (extended) organic shape
        float r; int longAxis; int farEnd; boolean limb, skull, trunk, muzzle, gown, hem; float waist = 1, egg; Box shell; float shellDist; int hand;   // hand: 0 = no, else the side the palm faces
        float size(int a) { return hi[a] - lo[a]; }

        /** box surface parameterisation: which face covers this local point */
        Face faceAt(float x, float y, float z) {
            float bx = (x - (lo[0] + hi[0]) / 2) / Math.max(0.01f, size(0)), by = (y - (lo[1] + hi[1]) / 2) / Math.max(0.01f, size(1)), bz = (z - (lo[2] + hi[2]) / 2) / Math.max(0.01f, size(2));
            float ax = Math.abs(bx), ay = Math.abs(by), az = Math.abs(bz);
            int a = ax >= ay && ax >= az ? 0 : ay >= az ? 1 : 2;
            Face f = faces[a * 2 + ((a == 0 ? bx : a == 1 ? by : bz) > 0 ? 1 : 0)];
            if (f != null) return f;
            for (Face g : faces) if (g != null) return g;
            return null;
        }

        /** signed distance of the rounded, slightly muscle-shaped volume; local coordinates */
        float sdf(float x, float y, float z) {
            if (shell != null) { float a = shell.sdf(x, y, z) - shellDist, e = round(x - c[0], y - c[1], z - c[2], 0.5f), m = Math.max(0.6f - Math.abs(a - e), 0) / 0.6f; return Math.max(a, e) + m * m * 0.15f; }
            float px = x - c[0], py = y - c[1], pz = z - c[2], s = 1;
            if (gown) {   // flares towards the hem, hangs in folds
                float t = hem ? 1 : Noise.clamp(py / h[1], -1, 1), an = (float) Math.atan2(pz, px); s = hem ? 1.04f : 0.93f + 0.09f * t; s += 0.035f * (t + 1) * (float) Math.sin(an * 9 + 1.5f * Math.sin(an * 2 + 1)); px /= s; pz /= s;
                if (!hem) {   // cut straight at waist and hem instead of closing like a balloon
                    float qx = Math.abs(px) - h[0] + r, qz = Math.abs(pz) - h[2] + r, mx = Math.max(qx, 0), mz = Math.max(qz, 0), a = (float) Math.sqrt(mx * mx + mz * mz) + Math.min(Math.max(qx, qz), 0) - r + 0.5f, b = Math.abs(py) - h[1] + 0.5f, ma = Math.max(a, 0), mb = Math.max(b, 0);
                    return ((float) Math.sqrt(ma * ma + mb * mb) + Math.min(Math.max(a, b), 0) - 0.5f) * Math.min(s, 1);
                }
            } else if (skull) {   // round cranium, narrower jaw, hollow under the back of the head
                float t = Noise.clamp(py / h[1], -1, 1), sx = t < 0 ? 1 - 0.05f * t * t : 1 - 0.27f * t * (float) Math.sqrt(t), sz = pz > 0 ? 1 - 0.30f * Math.max(0, t) : 1 - 0.04f * Math.max(0, t);
                px /= sx; pz /= sz; s = Math.min(sx, sz);
            } else if (muzzle) { float sx = 1 - 0.30f * Noise.smooth(0.6f, -1f, pz / h[2]); px /= sx; s = sx;
            } else if (trunk) {   // sloping shoulders, slimmer waist, deeper chest
                float t = Noise.clamp(py / h[1], -1, 1), ax = Math.min(1.1f, Math.abs(px) / h[0]), sx = 1.02f - 0.15f * waist * Noise.smooth(-0.5f, 0.9f, t), sz = 1.07f - 0.15f * waist * Noise.smooth(-0.6f, 0.7f, t);
                py -= ax * ax * h[1] * 0.13f * Noise.smooth(0.1f, -1f, t); px /= sx; pz /= sz; s = Math.min(1, Math.min(sx, sz));
            }
            if (limb) {   // fuller towards the joint it hangs from, slimmer at the far end
                float t = (longAxis == 0 ? px : longAxis == 1 ? py : pz) / h[longAxis] * farEnd;
                t = t < -1.2f ? -1.2f : Math.min(t, 1.2f);
                s = 1.03f + 0.07f * (1 - (t + 0.35f) * (t + 0.35f)) - 0.11f * Noise.smooth(-0.2f, 1.1f, t);
                if (longAxis != 0) px /= s; if (longAxis != 1) py /= s; if (longAxis != 2) pz /= s;
            }
            return round(px, py, pz, 0) * Math.min(s, 1);
        }
        private float round(float px, float py, float pz, float grow) {
            float d = box(px, py, pz, grow); if (egg == 0 || grow > 0) return d;
            float ax = px / h[0], ay = py / h[1], az = pz / h[2], k = (float) Math.sqrt(ax * ax + ay * ay + az * az); ax /= h[0]; ay /= h[1]; az /= h[2];
            return d + egg * (k * (k - 1) / Math.max(1e-4f, (float) Math.sqrt(ax * ax + ay * ay + az * az)) - d);   // half way to an ellipsoid: bellies, shells and muscles instead of crates
        }
        private float box(float px, float py, float pz, float grow) {
            float r = grow > 0 ? 0.4f : this.r, qx = Math.abs(px) - h[0] - grow + r, qy = Math.abs(py) - h[1] - grow + r, qz = Math.abs(pz) - h[2] - grow + r;
            float mx = Math.max(qx, 0), my = Math.max(qy, 0), mz = Math.max(qz, 0);
            return (float) Math.sqrt(mx * mx + my * my + mz * mz) + Math.min(Math.max(qx, Math.max(qy, qz)), 0) - r;
        }
    }

    final List<String> paths = new ArrayList<>();
    final List<ModelPart> parts = new ArrayList<>();
    final List<Integer> parent = new ArrayList<>();
    final List<Matrix4f> bind = new ArrayList<>(), inverse = new ArrayList<>();
    final List<Box> boxes = new ArrayList<>();
    final List<List<Blob>> blobs = new ArrayList<>();
    boolean human, jaw;
    /** claws of the Mr. X family (clawA-D) only grow when it mutates; until then the hand has fingers */
    private boolean sprouts;
    Box skull;
    public final int n;

    final String creature;
    private final Physique.Body body;

    public Rig(ModelPart root, String creature) {
        this.creature = creature; Physique.pose(root, creature); body = Physique.of(creature);
        add(root, "", -1, new Matrix4f());
        // ModelPart hides its cubes and children: visit() hands both out with their path
        root.visit(new PoseStack(), (pose, path, i, cube) -> {
            int b = bone(root, path);
            Box box = new Box(); box.bone = b; box.name = path.substring(path.lastIndexOf('/') + 1); if (creature.equals("chimera")) box.name = box.name.replace("blade", "claw");   // a hook of chitin, not a sword
            Capture cap = new Capture(); cube.compile(new PoseStack().last(), cap, 0, 0, 1, 1, 1, 1);
            for (int q = 0; q + 3 < cap.v.size(); q += 4) {
                float[][] v = {cap.v.get(q), cap.v.get(q + 1), cap.v.get(q + 2), cap.v.get(q + 3)};
                for (float[] p : v) for (int a = 0; a < 3; a++) { box.lo[a] = Math.min(box.lo[a], p[a]); box.hi[a] = Math.max(box.hi[a], p[a]); }
                Face f = face(v); if (f != null) box.faces[f.axis * 2 + (f.sign > 0 ? 1 : 0)] = f;
            }
            if (body != null) {   // this creature's own thickness, texture and all
                float[] g = Physique.girth(body, path);
                for (int a = 0; a < 3; a++) { box.lo[a] *= g[a]; box.hi[a] *= g[a]; for (Face f : box.faces) if (f != null) { f.uc[a] /= g[a]; f.vc[a] /= g[a]; } }
            }
            classify(box); boxes.add(box);
        });
        n = parts.size(); boxes.removeIf(b -> b.size(b.longAxis) < 0.35f);   // stubs of parts this creature does not have
        for (Matrix4f m : bind) inverse.add(new Matrix4f(m).invert());
        organic = new boolean[n]; for (Box b : boxes) if (b.kind == Kind.ORGANIC) organic[b.bone] = true;
        for (int i = 0; i < n; i++) blobs.add(new ArrayList<>());
        for (String q : paths) sprouts |= q.endsWith("handR/clawD");
        anatomy();
        if (body != null) for (int i = 0; i < n; i++) { Physique.Bone o = body.bones.get(paths.get(i)); if (o != null) for (float[] v : o.blobs) { Blob q = new Blob(v[0], v[1], v[2], v[3], v[4], v[5], v[8] > 0); q.tilt = v[6]; q.roll = v[7]; blobs.get(i).add(q); } }
        if (skull != null) for (Box b : boxes) if (b.name.equals("helm") && b.kind == Kind.ORGANIC) { for (int a = 0; a < 3; a++) skull.h[a] *= 0.72f; skull.r *= 0.72f; break; }   // must not show through the iron
        fuseEnds();
    }

    /** texel rectangle "x y w h" of the front of a human head, "-" when there is none (tools) */
    public String headRect(int w, int h) {
        for (Box b : boxes) if (b.skull && b.faces[4] != null) { Face f = b.faces[4]; return Math.round(f.u0 * w) + " " + Math.round(f.v0 * h) + " " + Math.round((f.u1 - f.u0) * w) + " " + Math.round((f.v1 - f.v0) * h); }
        return "-";
    }

    private int bone(ModelPart root, String path) {
        int i = paths.indexOf(path); if (i >= 0) return i;
        String[] seg = path.split("/"); ModelPart p = root; int b = 0; StringBuilder sb = new StringBuilder();
        for (String s : seg) {
            if (s.isEmpty()) continue;
            sb.append('/').append(s); p = p.getChild(s);
            int k = paths.indexOf(sb.toString());
            b = k >= 0 ? k : add(p, sb.toString(), b, bind.get(b));
        }
        return b;
    }

    private int add(ModelPart p, String path, int par, Matrix4f pm) {
        paths.add(path); parts.add(p); parent.add(par); bind.add(local(p, new Matrix4f(pm), 1f));
        return parts.size() - 1;
    }

    /** same transform as ModelPart.translateAndRotate; unit 1 = pixels, 1/16 = blocks */
    static Matrix4f local(ModelPart p, Matrix4f m, float unit) {
        m.translate(p.x * unit, p.y * unit, p.z * unit);
        if (p.xRot != 0 || p.yRot != 0 || p.zRot != 0) m.rotate(new Quaternionf().rotationZYX(p.zRot, p.yRot, p.xRot));
        if (p.xScale != 1 || p.yScale != 1 || p.zScale != 1) m.scale(p.xScale, p.yScale, p.zScale);
        return m;
    }

    private static Face face(float[][] v) {
        Face f = new Face();
        float nx = Math.abs(v[0][5]), ny = Math.abs(v[0][6]), nz = Math.abs(v[0][7]);
        f.axis = nx > ny && nx > nz ? 0 : ny > nz ? 1 : 2; f.sign = v[0][5 + f.axis] > 0 ? 1 : -1;
        f.u0 = f.v0 = 1e9f; f.u1 = f.v1 = -1e9f;
        for (float[] p : v) { f.u0 = Math.min(f.u0, p[3]); f.u1 = Math.max(f.u1, p[3]); f.v0 = Math.min(f.v0, p[4]); f.v1 = Math.max(f.v1, p[4]); }
        f.uc[3] = v[0][3]; f.vc[3] = v[0][4];
        for (int a = 0; a < 3; a++) {
            if (a == f.axis) continue;
            float lo = 1e9f, hi = -1e9f; for (float[] p : v) { lo = Math.min(lo, p[a]); hi = Math.max(hi, p[a]); }
            if (hi - lo < 1e-4f) return null;
            float mid = (lo + hi) / 2, uh = 0, ul = 0, vh = 0, vl = 0;
            for (float[] p : v) if (p[a] > mid) { uh += p[3] / 2; vh += p[4] / 2; } else { ul += p[3] / 2; vl += p[4] / 2; }
            f.uc[a] = (uh - ul) / (hi - lo); f.vc[a] = (vh - vl) / (hi - lo);
            f.uc[3] -= f.uc[a] * v[0][a]; f.vc[3] -= f.vc[a] * v[0][a];
        }
        return f;
    }

    private static void classify(Box b) {
        float x = b.size(0), y = b.size(1), z = b.size(2), min = Math.min(x, Math.min(y, z)), max = Math.max(x, Math.max(y, z)), mid = x + y + z - min - max;
        b.longAxis = y >= x && y >= z ? 1 : z >= x ? 2 : 0;
        b.farEnd = Math.abs(b.hi[b.longAxis]) >= Math.abs(b.lo[b.longAxis]) ? 1 : -1;
        b.limb = LIMB.matcher(b.name).matches() && max > 1.5f * mid;
        boolean lopsided = Math.max(Math.abs(b.hi[b.longAxis]), Math.abs(b.lo[b.longAxis])) > 2 * Math.min(Math.abs(b.hi[b.longAxis]), Math.abs(b.lo[b.longAxis])) || b.lo[b.longAxis] >= 0 || b.hi[b.longAxis] <= 0;
        if (b.name.toLowerCase().matches(".*(brim|hat|skirt|dress|robe|hem|coat|collar).*") && y <= 1.6f && Math.min(x, z) >= 5) b.kind = Kind.DISC;
        else if (min > 0.05f && min <= 1.35f && mid >= 3 && min < y - 0.01f && SHEET.matcher(b.name).matches()) b.kind = Kind.CLOTH;
        else if (min > 0.05f && min <= 2.6f && min <= 0.45f * mid && FINLIKE.matcher(b.name).matches()) b.kind = Kind.FIN;
        else if (POINTED.matcher(b.name).matches() && !MACHINE.matcher(b.name).matches() && lopsided && mid <= 3.1f && max >= 1.5f * mid && min > 0.2f) { b.kind = Kind.TUBE; b.r = 0.1f; }
        else if (min > 0.2f && mid <= 1.35f && max >= 2.5f) { b.kind = Kind.TUBE; b.r = 1f; }
        else if (min <= 1.3f) { b.kind = min > 0.45f && !MACHINE.matcher(b.name).matches() ? Kind.BEVEL : Kind.BOX; b.r = min * 0.40f; }   // paws, toes, teeth, plates: soft edges
        else if (min > 5 && b.name.matches("(helm|cage).*") || min > 2.5f && b.name.matches("(cuirass|pauldron|greave|gauntlet|tasset).*")) { b.kind = Kind.ORGANIC; b.r = min / 2 * (b.name.startsWith("cu") ? 0.55f : 0.7f); }   // hammered iron grown together with the body
        else if (MACHINE.matcher(b.name).matches()) { b.kind = Kind.BEVEL; b.r = Math.min(0.9f, min * 0.16f); }
        else {
            b.kind = Kind.ORGANIC;
            b.r = min / 2 * (HEAD.matcher(b.name).matches() ? 0.72f : b.name.toLowerCase().startsWith("foot") ? 0.6f : 0.82f);
        }
        for (int a = 0; a < 3; a++) { b.c[a] = (b.lo[a] + b.hi[a]) / 2; b.h[a] = Math.max(0.01f, b.size(a) / 2); }
    }

    /** which bones are switched off right now (invisible, or shrunk to nothing by the model); returns a key of the hidden set */
    public long hidden(boolean[] out) {
        long key = 1469598103934665603L;
        for (int b = 0; b < n; b++) {
            ModelPart p = parts.get(b); int up = parent.get(b);
            out[b] = !p.visible || Math.abs(p.xScale) < 0.02f || Math.abs(p.yScale) < 0.02f || up >= 0 && out[up];
            if (out[b] && organic[b]) key = (key ^ b + 1) * 1099511628211L;
        }
        return key;
    }
    private boolean[] organic;

    /** parts painted fully transparent are not there at all (call once, before building meshes) */
    public void dropInvisible(int[] argb, int w, int h) {
        boxes.removeIf(b -> {
            for (Face f : b.faces) if (f != null) for (int y = Math.round(f.v0 * h); y < Math.round(f.v1 * h); y++) for (int x = Math.round(f.u0 * w); x < Math.round(f.u1 * w); x++) if (x >= 0 && y >= 0 && x < w && y < h && argb[y * w + x] >>> 24 > 100) return false;
            return true;
        });
    }

    private static final Pattern HUMAN_NOT = Pattern.compile("re\\dr_hunter.*|hunter.*|licker|re2r_licker|chimera|neptune|yawn|alligator|cerberus|colmillos|adjule|.*spider|web_spinner|.*moth|crow|plant42|ivy|larva|bug_.*|insect_nest|reaper|novistador|kipepeo|drain_deimos|brain_sucker|grave_digger|del_lago|moreau|napad|haos|uroboros|quick_molded");
    /** built from few big boxes: rounded further */
    private static final Pattern BULKY = Pattern.compile("drain_deimos|brain_sucker|novistador|hunter_gamma|quick_molded|reaper|napad|haos|uroboros|ndesu|moreau");

    /** Humanoid bodies get a skull, a face, shoulders, a waist, calves and fingers. Everything is derived from the boxes, so every variant keeps its own build. */
    private void anatomy() {
        boolean hands = false, legs = false, shoes = false; Box chest = null;
        for (Box b : boxes) {
            String q = b.name.toLowerCase();
            hands |= q.matches(".*hand.*"); legs |= q.matches(".*(shin|leg).*");
            shoes |= q.matches(".*(foot|toe|boot|shoe|hoof).*"); jaw |= q.equals("jaw");
            if (b.kind != Kind.ORGANIC) continue;
            if (q.equals("head") && Math.abs(b.size(0) - b.size(2)) <= 0.35f * b.size(0) && Math.abs(b.size(1) - b.size(0)) <= 0.45f * b.size(0) && (skull == null || b.size(0) * b.size(1) * b.size(2) > skull.size(0) * skull.size(1) * skull.size(2))) skull = b;
            if (q.matches("torso|chest|body") && b.size(1) >= b.size(2) && b.size(0) > b.size(2) && (chest == null || b.size(0) * b.size(1) > chest.size(0) * chest.size(1))) chest = b;
        }
        for (Box b : boxes) if (b.kind == Kind.ORGANIC && b.name.startsWith("tumor")) b.egg = 0.85f;
        float egg = body != null && body.egg >= 0 ? body.egg : BULKY.matcher(creature).matches() ? 0.55f : 0;
        for (Box b : boxes) if (b.kind == Kind.ORGANIC) { if (b.name.startsWith("egg")) b.egg = 1; else if (egg > 0 && b.size(0) * b.size(1) * b.size(2) > 30) b.egg = Math.max(b.egg, b.limb ? egg * 0.55f : egg); }
        human = hands && legs && skull != null && !HUMAN_NOT.matcher(creature).matches();
        if (!human) { skull = null; return; }
        boolean gown = false; for (Box b : boxes) if (b.kind == Kind.ORGANIC && b.name.toLowerCase().matches(".*(skirt|dress|gown|robe).*") && Math.min(b.size(0), b.size(2)) > 4) { gown = b.gown = true; b.r = Math.min(b.h[0], b.h[2]) * 0.95f; b.r = Math.min(b.r, b.h[1]); }
        face(skull);
        boolean own = body != null && body.own;   // sculpted by hand: no stock muscles on top
        if (chest != null) {
            chest.trunk = true; boolean hips = false; for (Box b : boxes) hips |= b.name.toLowerCase().matches(".*(base|pelvis|hip|waist|belly|abdomen).*"); if (!hips) chest.waist = 0.25f; float x = chest.h[0], y = chest.h[1], z = chest.h[2], cx = chest.c[0], cy = chest.c[1], cz = chest.c[2]; List<Blob> l = blobs.get(chest.bone);
            if (!own) for (int s = -1; s <= 1; s += 2) {
                l.add(new Blob(cx + s * 0.44f * x, cy - 0.48f * y, cz - 0.80f * z, 0.44f * x, 0.25f * y, 0.36f * z, false));   // chest
                l.add(new Blob(cx + s * 0.46f * x, cy - 0.40f * y, cz + 0.80f * z, 0.40f * x, 0.32f * y, 0.32f * z, false));   // shoulder blades
                l.add(new Blob(cx + s * 0.34f * x, cy - 0.94f * y, cz + 0.12f * z, 0.46f * x, 0.13f * y, 0.62f * z, false));   // neck muscles
            }
        }
        for (Box b : boxes) for (Box o : boxes) if (b.kind == Kind.DISC && o.kind == Kind.ORGANIC && o.bone == b.bone && b.name.toLowerCase().matches(".*(coat|skirt|dress|gown).*")) { b.kind = Kind.ORGANIC; b.hem = b.gown = true; b.h[1] = Math.max(0.85f, b.h[1]); b.r = b.h[1] * 0.9f; float cx = bind.get(b.bone).m30() + b.c[0]; if (Math.abs(cx) > 0.5f) { b.h[0] += 0.7f; b.c[0] -= Math.signum(cx) * 0.7f; } }
        for (Box b : boxes) if (!b.hem && b.kind == Kind.ORGANIC && b.name.toLowerCase().matches(".*coat.*") && b.size(0) > 3.5f && b.size(1) > 6) {
            float cx = bind.get(b.bone).m30() + b.c[0]; b.gown = true; b.limb = false; b.r = Math.min(b.h[0], b.h[2]) * 0.62f;
            if (Math.abs(cx) > 0.5f) { b.h[0] += 0.7f; b.c[0] -= Math.signum(cx) * 0.7f; }
        }
        for (Box b : boxes) {
            if (b.gown) continue;
            if (b.kind != Kind.ORGANIC || b.longAxis != 1) { if (b.kind == Kind.ORGANIC) hand(b); continue; }
            String q = b.name.toLowerCase(); float x = b.h[0], y = b.h[1], z = b.h[2], cx = b.c[0], cy = b.c[1], cz = b.c[2]; List<Blob> l = blobs.get(b.bone);
            if (y < 1.4f * x) { hand(b); continue; }
            if (own && !(q.matches(".*shin.*") && !shoes) && !(gown && q.matches(".*(shin|thigh).*"))) continue;
            if (gown && q.matches(".*(shin|thigh).*")) { b.h[0] *= 0.72f; b.h[2] *= 0.72f; b.r *= 0.72f; continue; }
            if (q.matches(".*shin.*")) {
                if (!shoes) { l.add(new Blob(cx, cy + 0.86f * y, cz - 0.62f * z, 0.92f * x, 0.17f * y, 1.25f * z, false)); l.add(new Blob(cx, cy + 0.74f * y, cz - 0.25f * z, 0.80f * x, 0.22f * y, 0.95f * z, false)); }
                l.add(new Blob(cx, cy - 0.42f * y, cz + 0.42f * z, 0.80f * x, 0.46f * y, 0.78f * z, false)); l.add(new Blob(cx, cy - 0.93f * y, cz - 0.55f * z, 0.62f * x, 0.17f * y, 0.52f * z, false)); }
            else if (q.matches(".*thigh.*")) l.add(new Blob(cx, cy - 0.70f * y, cz + 0.36f * z, 0.96f * x, 0.42f * y, 0.80f * z, false));
            else if (q.matches(".*arm.*") && !q.contains("fore")) l.add(new Blob(cx + Math.signum(bind.get(b.bone).m30() + cx) * 0.12f * x, cy - 0.68f * y, cz, 1.10f * x, 0.36f * y, 1.14f * z, false));
        }
    }

    private void hand(Box b) {
        if (!b.name.toLowerCase().matches(".*hand.*") || b.size(0) > 9 || Math.max(b.size(0), b.size(2)) > 2.2f * Math.min(b.size(0), b.size(2))) return;
        String path = paths.get(b.bone);
        for (Box o : boxes) if (paths.get(o.bone).startsWith(path + "/") && o.name.toLowerCase().endsWith("fingers")) { b.r = Math.min(b.h[0], b.h[1]) * 0.8f; o.kind = Kind.BOX; o.hand = 2; return; }   // an articulated finger plate: drawn as four fingers
        List<Integer> grown = new ArrayList<>();
        for (Box o : boxes) if (o != b && o.name.toLowerCase().matches(".*(claw|finger|thumb|talon|blade|hand).*")) { if (o.bone == b.bone) return; if (paths.get(o.bone).startsWith(path + "/")) grown.add(o.bone); }
        if (!grown.isEmpty() && !sprouts) return;
        b.claws = grown; for (int c : grown) organic[c] = true;   // part of the look key: fingers and claws replace each other
        b.hand = bind.get(b.bone).m30() > 0 ? -1 : 1;
        float len = b.size(1); b.lo[1] = b.lo[1] - 0f; b.h[1] = len * 0.32f; b.c[1] = b.lo[1] + b.h[1]; b.h[0] *= 0.66f; b.h[2] *= 0.96f; b.r = Math.min(b.h[0], b.h[1]) * 0.85f; b.limb = false;
    }

    private void face(Box b) {
        Vector3f d = new Vector3f();
        for (Box o : boxes) {
            String q = o.name.toLowerCase(); if (o == b || o.kind != Kind.ORGANIC) continue;
            if (q.equals("jaw")) o.muzzle = true;
            // hair, caps and masks painted on slabs around the head become a shell that follows the skull
            Matrix4f m = new Matrix4f(inverse.get(b.bone)).mul(bind.get(o.bone)); m.transformPosition(d.zero());
            boolean same = d.length() < 0.01f && Math.abs(m.m00() - 1) + Math.abs(m.m11() - 1) + Math.abs(m.m22() - 1) < 0.01f, around = o.lo[1] > b.lo[1] - 2.5f && o.hi[1] <= b.hi[1] + 0.6f && o.size(0) > 0.8f * b.size(0) && o.size(0) < 1.6f * b.size(0) && o.hi[2] < b.hi[2] + 2 && o.lo[2] > b.lo[2] - 2;
            if (same && around && !MACHINE.matcher(o.name).matches() && (o.bone == b.bone || q.matches("(hair|cap|hood|mask|beard|bandana).*"))) { o.shell = b; o.shellDist = Noise.clamp(o.h[0] - b.h[0], 0.35f, 1.1f); }
        }
        b.skull = true; b.r = Math.min(b.h[0], Math.min(b.h[1], b.h[2])) * 0.86f;
        if (creature.matches(".*molded.*")) blobs.get(b.bone).add(new Blob(b.c[0], b.c[1] + 0.30f * b.h[1], b.c[2] - 1.05f * b.h[2], 0.62f * b.h[0], 0.42f * b.h[1], 0.32f * b.h[2], true));
        if (creature.matches(".*molded.*|uroboros|garrador|gnezdo|haos|armadura|re4r_armadura")) return;   // no human face under there
        float x = b.h[0], y = b.h[1], z = b.h[2], cx = b.c[0], cy = b.c[1], cz = b.c[2]; List<Blob> l = blobs.get(b.bone);
        l.add(new Blob(cx, cy + 0.13f * y, cz - 0.97f * z, 0.115f * x, 0.24f * y, 0.17f * z, false));
        l.add(new Blob(cx, cy + 0.27f * y, cz - 1.06f * z, 0.15f * x, 0.10f * y, 0.13f * z, false));
        l.add(new Blob(cx, cy - 0.20f * y, cz - 0.88f * z, 0.62f * x, 0.11f * y, 0.15f * z, false));
        if (!jaw) l.add(new Blob(cx, cy + 0.84f * y, cz - 0.78f * z, 0.30f * x, 0.15f * y, 0.18f * z, false));
        for (int s = -1; s <= 1; s += 2) {
            l.add(new Blob(cx + s * 0.55f * x, cy + 0.24f * y, cz - 0.72f * z, 0.24f * x, 0.13f * y, 0.22f * z, false));
            l.add(new Blob(cx + s * 0.97f * x, cy + 0.06f * y, cz + 0.08f * z, 0.11f * x, 0.24f * y, 0.17f * z, false));
            l.add(new Blob(cx + s * 0.42f * x, cy + 0.0f * y, cz - 1.02f * z, 0.24f * x, 0.13f * y, 0.15f * z, true));
        }
    }

    /** most of b's end face at out along axis a lies inside o */
    private boolean covers(Box b, Box o, int a, float out, Vector3f p) {
        int u = (a + 1) % 3, v = (a + 2) % 3, hit = 0; float[] q = new float[3];
        for (int g = 0; g < 9; g++) {
            q[a] = out; q[u] = b.lo[u] + b.size(u) * (0.2f + 0.3f * (g % 3)); q[v] = b.lo[v] + b.size(v) * (0.2f + 0.3f * (g / 3));
            inverse.get(o.bone).transformPosition(bind.get(b.bone).transformPosition(p.set(q[0], q[1], q[2])));
            if (p.x > o.lo[0] - .2f && p.x < o.hi[0] + .2f && p.y > o.lo[1] - .2f && p.y < o.hi[1] + .2f && p.z > o.lo[2] - .2f && p.z < o.hi[2] + .2f) hit++;
        }
        return hit >= 6;
    }

    /** Rounded ends would pinch the body at every joint: push an end that is covered by a connected box into that box. */
    private void fuseEnds() {
        Vector3f p = new Vector3f();
        float[][] ext = new float[boxes.size()][6];
        for (int i = 0; i < boxes.size(); i++) {
            Box b = boxes.get(i); if (b.kind != Kind.ORGANIC) continue;
            for (Box o : boxes) {
                if (o == b || o.kind != Kind.ORGANIC || !(o.bone == b.bone || parent.get(o.bone) == b.bone || parent.get(b.bone) == o.bone)) continue;
                for (int a = 0; a < 3; a++) {
                    boolean lo = covers(b, o, a, b.lo[a] - 0.35f, p), hi = covers(b, o, a, b.hi[a] + 0.35f, p); if (lo == hi) continue;   // both ends inside: o is worn over b (plate, vest), nothing to push into
                    int s = a * 2 + (hi ? 1 : 0); if (b.skull && s != 2 || b.hand != 0 && s == 3) continue;
                    ext[i][s] = Math.min(b.r * 0.75f, b.size(a) * 0.3f);
                }
            }
        }
        for (int i = 0; i < boxes.size(); i++) for (int a = 0; a < 3; a++) {
            Box b = boxes.get(i); b.c[a] += (ext[i][a * 2 + 1] - ext[i][a * 2]) / 2; b.h[a] += (ext[i][a * 2 + 1] + ext[i][a * 2]) / 2;
        }
    }

    /** the edges that leave a motion trail when they swing: claws, blades, fists, tail and tentacle ends */
    static final class Tip { int bone; final float[] a = new float[3], b = new float[3]; float strength; }
    private List<Tip> tips;
    List<Tip> tips() {
        if (tips != null) return tips;
        List<Tip> l = new ArrayList<>(); Pattern weapon = Pattern.compile("(?i).*(axe|saw|blade|sword|hammer|scythe|sickle|shovel|halberd|club|knife|pitch|staff|claw|talon|stinger).*"), rope = Pattern.compile("(?i).*(tail|whip|tent|tongue|uro).*"), hand = Pattern.compile("(?i).*(hand|fist|paw).*");
        for (int pass = 0; pass < 2; pass++) for (int i = 0; i < n && l.size() < 14; i++) {
            String path = paths.get(i), q = path.substring(path.lastIndexOf('/') + 1); boolean w = weapon.matcher(q).matches(), r = rope.matcher(q).matches(), h = hand.matcher(q).matches();
            if (pass == 0 ? !w && !r : !h) continue;
            boolean covered = false; for (Tip t : l) covered |= paths.get(t.bone).startsWith(path + "/") || paths.get(t.bone).equals(path);
            if (r) for (Box b : boxes) covered |= paths.get(b.bone).startsWith(path + "/");
            if (covered) continue;
            Box big = null; for (Box b : boxes) if (b.bone == i && (big == null || b.size(b.longAxis) > big.size(big.longAxis))) big = b;
            if (big == null) continue;
            for (Box b : boxes) {
                if (b.bone != i || b != big && !(q.toLowerCase().contains("claw") && b.size(b.longAxis) > 0.6f * big.size(big.longAxis))) continue;
                Tip t = new Tip(); t.bone = i; t.strength = w ? 1 : r ? 0.7f : 0.45f; int a = b.longAxis; float len = b.size(a);
                for (int c = 0; c < 3; c++) t.a[c] = t.b[c] = (b.lo[c] + b.hi[c]) / 2;
                t.b[a] = b.farEnd > 0 ? b.hi[a] : b.lo[a]; t.a[a] = t.b[a] - b.farEnd * len * (w ? 0.65f : 0.5f); if (l.size() < 14) l.add(t);
            }
        }
        return tips = l;
    }

    /** collects x,y,z (pixels), u,v, normal */
    static final class Capture implements VertexConsumer {
        final List<float[]> v = new ArrayList<>();
        @Override public void vertex(float x, float y, float z, float r, float g, float b, float a, float u, float w, int o, int l, float nx, float ny, float nz) { v.add(new float[]{x * 16, y * 16, z * 16, u, w, nx, ny, nz}); }
        @Override public VertexConsumer vertex(double x, double y, double z) { return this; }
        @Override public VertexConsumer color(int r, int g, int b, int a) { return this; }
        @Override public VertexConsumer uv(float u, float w) { return this; }
        @Override public VertexConsumer overlayCoords(int u, int w) { return this; }
        @Override public VertexConsumer uv2(int u, int w) { return this; }
        @Override public VertexConsumer normal(float x, float y, float z) { return this; }
        @Override public void endVertex() { }
        @Override public void defaultColor(int r, int g, int b, int a) { }
        @Override public void unsetDefaultColor() { }
    }
}
