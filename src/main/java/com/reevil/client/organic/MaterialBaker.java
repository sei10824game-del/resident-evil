package com.reevil.client.organic;

import java.util.regex.Pattern;

/**
 * Turns the hand painted 16x style texture into an HD material: smoothed, organically warped colour with pores / weave / fur / scales / wet fibres ...
 * evaluated in body space (so nothing breaks at box edges), plus a second map with normal xy, gloss and glow. Pure int[] ARGB maths: runs on a worker thread and in the offline viewer.
 */
public final class MaterialBaker {
    static final int SKIN = 0, FLESH = 1, CLOTH = 2, LEATHER = 3, FUR = 4, SCALE = 5, CHITIN = 6, METAL = 7, MOLD = 8, PLANT = 9, BONE = 10, HAIR = 11, WET = 12;

    /** result, laid out like the patches of the mesh: colour (A: 0 = hole, else 64..255 = blotch noise for wounds) and material (R,G = normal xy, B = gloss, A = 255 - glow) */
    public static final class Baked { public int w, h; public int[] color, material; }

    private static final Pattern SCALY = Pattern.compile("hunter|hunter_beta|yawn|alligator"), WETSKIN = Pattern.compile("neptune|del_lago|moreau|hunter_gamma|napad"), RAW = Pattern.compile("licker|brain_sucker"),
            FURRY = Pattern.compile("lycan|colmillos|cerberus|adjule|giant_moth|crow"), CHITINOUS = Pattern.compile("giant_spider|web_spinner|small_spider|grave_digger|drain_deimos|chimera|reaper|novistador|kipepeo|bug_.*|verdugo|insect_nest|larva"),
            MOLDY = Pattern.compile(".*molded.*|uroboros"), PLANTY = Pattern.compile("plant42|ivy"), ARMOURED = Pattern.compile("armadura|sturm"),
            NAKED = Pattern.compile("regenerador|iron_maiden|el_gigante|birkin|ndesu|ogroman|simmons|haos|pale_head|tyrant|gnezdo|salazar|garrador"), COATED = Pattern.compile("mr_x|nemesis|wesker|krauser|heisenberg|mendez|ustanak|soldat");
    private static final Pattern P_HAIR = Pattern.compile("(?i).*(hair|beard).*"), P_CLOTH = Pattern.compile("(?i).*(hat|coat|dress|skirt|robe|apron|vest|cape|sash|belt|strap|bandolier|collar|rags|sack|hood|mask|loin|bandana|mantle|flap).*"),
            P_BONE = Pattern.compile("(?i).*(claw|horn|spike|fang|teeth|tooth|talon|spine|ribs|bone|spk|beak|crown).*"), P_WET = Pattern.compile("(?i).*(tumor|heart|brain|muscle|maw|tongue|tent|whip|plaga|sac|bulb|lump|mass|worm|w[AB]\\d|uro|plag|gill).*"),
            P_BARE = Pattern.compile("(?i).*(head|neck|hand|jaw|ear|finger|thumb|face|snout|palm).*"), P_EYE = Pattern.compile("(?i).*eye.*");

    static int material(String creature, String part) {
        String c = creature.replaceFirst("^re\\dr_", "");
        if (P_HAIR.matcher(part).matches()) return HAIR;
        if (Rig.MACHINE.matcher(part).matches()) return METAL;
        if (PLANTY.matcher(c).matches()) return PLANT;
        if (P_BONE.matcher(part).matches()) return BONE;
        if (part.startsWith("furnace")) return METAL;
        if (part.startsWith("tumor") || part.startsWith("orb")) return WET;
        if (P_WET.matcher(part).matches()) return FLESH;
        if (MOLDY.matcher(c).matches()) return MOLD;
        if (SCALY.matcher(c).matches()) return SCALE;
        if (WETSKIN.matcher(c).matches()) return WET;
        if (RAW.matcher(c).matches()) return FLESH;
        if (CHITINOUS.matcher(c).matches()) return CHITIN;
        if (ARMOURED.matcher(c).matches()) return METAL;
        if (P_CLOTH.matcher(part).matches()) return COATED.matcher(c).matches() ? LEATHER : CLOTH;
        if (FURRY.matcher(c).matches()) return FUR;
        if (P_BARE.matcher(part).matches() || NAKED.matcher(c).matches()) return SKIN;
        return COATED.matcher(c).matches() ? LEATHER : CLOTH;
    }

    /** one painted face of a box: denoised texels {r, g, b, alpha} and which of them glow */
    private static final class Grid { int x0, y0, w, h; float[][] tx; boolean[] glow; boolean empty; float[][] eye; /* per glowing texel: centre and half size of its patch */ }

    private final Rig rig; private final int[] src; private final int w, h; private final Grid[][] grids; private final int[] mat; private final boolean[] headBox, painted; private final FacePainter painter; private final boolean calm, slit;
    private final float[] out = new float[8], cell = new float[3], res = new float[7], mix = new float[7], face = new float[6];

    private MaterialBaker(Rig rig, String creature, int[] src, int w, int h) {
        slit = creature.matches(".*(hunter|yawn|alligator|neptune|cerberus|lycan|napad|colmillos|adjule).*"); this.rig = rig; this.src = src; this.w = w; this.h = h; int n = rig.boxes.size(); grids = new Grid[n][6]; mat = new int[n]; headBox = new boolean[n];
        painted = new boolean[n];
        for (int i = 0; i < n; i++) { String q = rig.boxes.get(i).name; painted[i] = q.matches("csaw|(plate|gear|tank|furnace|hammer[UF]|mechan).*"); mat[i] = rig.boxes.get(i).shell != null && !q.toLowerCase().matches(".*(cap|mask|hood|band).*") ? HAIR : material(creature, q); headBox[i] = Rig.HEAD.matcher(q).matches(); rig.boxes.get(i).index = i; }
        FacePainter.Style st = rig.skull == null || rig.skull.faces[4] == null || Math.abs(rig.skull.faces[4].uc[0]) < 1e-7f ? null : FacePainter.style(creature, rig.jaw);
        painter = st == null ? null : new FacePainter(rig, st, src, w, h); calm = painter != null && painter.clean;
        if (painter != null) for (int i = 0; i < n; i++) if ((mat[i] == CLOTH || mat[i] == LEATHER) && !P_CLOTH.matcher(rig.boxes.get(i).name).matches()) {   // bare arms and chests
            float[] c = new float[3]; int m = 0; for (int f = 0; f < 6; f++) if (rig.boxes.get(i).faces[f] != null) for (float[] t : grid(i, f).tx) if (t[3] > 100) { for (int a = 0; a < 3; a++) c[a] += t[a]; m++; }
            for (int a = 0; a < 3; a++) c[a] /= Math.max(1, m); if (FacePainter.dist(c, painter.skin) < 27) mat[i] = SKIN;
        }
    }

    public static Baked bake(Rig rig, String creature, int[] src, int w, int h, SkinMesh m) { synchronized (rig) { return new MaterialBaker(rig, creature, src, w, h).run(m); } }

    /** smooth young skin: far less mottling, veins and wrinkles */
    static void calm(float[] o) { o[0] *= 0.35f; for (int i = 1; i < 4; i++) o[i] = 1 + (o[i] - 1) * 0.35f; }

    private Baked run(SkinMesh m) {
        Baked o = new Baked(); o.w = m.tw; o.h = m.th; o.color = new int[o.w * o.h]; o.material = new int[o.w * o.h]; java.util.Arrays.fill(o.material, 0xff808000);
        float[] hgt = new float[64 * 64], gloss = new float[64 * 64], c = new float[3], nn = new float[3]; Rig.Box[] cand = new Rig.Box[24]; org.joml.Vector3f v = new org.joml.Vector3f();
        for (int b = 0; b < rig.n; b++) for (int q = m.qRange[b]; q < m.qRange[b + 1]; q++) {
            int P = q * 12, pw = m.patch[q * 4 + 2], ph = m.patch[q * 4 + 3], X = m.patch[q * 4], Y = m.patch[q * 4 + 1], nc = 0; float[] p = m.qpos, nr = m.qnor;
            float eu = Math.max(0.05f, (m.edge(q, 0, 1) + m.edge(q, 3, 2)) / 2), ev = Math.max(0.05f, (m.edge(q, 0, 3) + m.edge(q, 1, 2)) / 2), Su = (pw - 2) / eu, Sv = (ph - 2) / ev;
            boolean body = m.qbox[q] < 0;
            if (body) {   // boxes near enough to show on this quad
                float best = 1e9f; for (int a = 0; a < 3; a++) c[a] = (p[P + a] + p[P + 3 + a] + p[P + 6 + a] + p[P + 9 + a]) / 4;
                for (int pass = 0; pass < 2; pass++) for (int nb : m.near[b]) { rig.inverse.get(nb).transformPosition(v.set(c[0], c[1], c[2])); for (Rig.Box x : rig.boxes) if (x.bone == nb && x.kind == Rig.Kind.ORGANIC) { float d = x.sdf(v.x, v.y, v.z); if (pass == 0) best = Math.min(best, d); else if (d < best + 1.2f + (eu + ev) * 0.5f && nc < cand.length) cand[nc++] = x; } }
            } else { cand[0] = rig.boxes.get(m.qbox[q]); nc = 1; }
            for (int y = 0; y < ph; y++) for (int x = 0; x < pw; x++) {
                float s = (x - 0.5f) / (pw - 2), t = (y - 0.5f) / (ph - 2), w0 = (1 - s) * (1 - t), w1 = s * (1 - t), w2 = s * t, w3 = (1 - s) * t;
                for (int a = 0; a < 3; a++) { c[a] = p[P + a] * w0 + p[P + 3 + a] * w1 + p[P + 6 + a] * w2 + p[P + 9 + a] * w3; nn[a] = body ? nr[P + a] * w0 + nr[P + 3 + a] * w1 + nr[P + 6 + a] * w2 + nr[P + 9 + a] * w3 : 0; }
                float bx = c[0], by = c[1], bz = c[2];
                if (body) blend(cand, nc, bx, by, bz, nn);
                else { rig.bind.get(b).transformPosition(v.set(bx, by, bz)); float lx = bx, ly = by, lz = bz; bx = v.x; by = v.y; bz = v.z; part(cand[0], m.qface[q], lx, ly, lz, 0, 0, 0, bx, by, bz, mix); }
                int i = (Y + y) * o.w + X + x; float blotch = Noise.clamp(0.5f + 0.72f * (Noise.n3(bx * 0.55f, by * 0.55f, bz * 0.55f) * 0.55f + Noise.n3(bx * 1.3f + 7, by * 1.3f, bz * 1.3f) * 0.3f + Noise.n3(bx * 2.9f, by * 2.9f + 3, bz * 2.9f) * 0.15f), 0, 1);
                o.color[i] = (mix[6] < 0.5f ? 0 : 64 + (int) (191 * blotch)) << 24 | c8(mix[0]) << 16 | c8(mix[1]) << 8 | c8(mix[2]); o.material[i] = 255 - c8(mix[5] * 255) << 24; hgt[y * pw + x] = mix[3]; gloss[y * pw + x] = mix[4];
            }
            // normals from the height field, cavities darken the colour a little
            for (int y = 0; y < ph; y++) for (int x = 0; x < pw; x++) {
                float h0 = hgt[y * pw + x], l = hgt[y * pw + Math.max(0, x - 1)], r = hgt[y * pw + Math.min(pw - 1, x + 1)], t = hgt[Math.max(0, y - 1) * pw + x], d = hgt[Math.min(ph - 1, y + 1) * pw + x]; boolean ex = x == 0 || x == pw - 1, ey = y == 0 || y == ph - 1;
                float nx = (l - r) * Su * (ex ? 1.1f : 0.55f), ny = (t - d) * Sv * (ey ? 1.1f : 0.55f), k = 1f / (float) Math.sqrt(1 + nx * nx + ny * ny), cav = ex || ey ? 1 : Noise.clamp(1 + (h0 - (l + r + t + d) / 4) * 0.8f * Math.min(Su, Sv), 0.72f, 1.18f);
                int i = (Y + y) * o.w + X + x, pc = o.color[i];
                o.color[i] = pc & 0xff000000 | c8((pc >> 16 & 255) * cav) << 16 | c8((pc >> 8 & 255) * cav) << 8 | c8((pc & 255) * cav);
                o.material[i] = o.material[i] & 0xff000000 | c8(127.5f + 127.5f * nx * k) << 16 | c8(127.5f + 127.5f * ny * k) << 8 | c8(255 * gloss[y * pw + x]);
            }
        }
        return o;
    }

    private final float[] dist = new float[24]; private final org.joml.Vector3f lp = new org.joml.Vector3f(), ln = new org.joml.Vector3f();
    /** the body: neighbouring boxes run into each other over half a pixel along an uneven line, with a shadow in the seam */
    private void blend(Rig.Box[] cand, int n, float x, float y, float z, float[] nn) {
        float best = 1e9f;
        for (int i = 0; i < n; i++) { rig.inverse.get(cand[i].bone).transformPosition(lp.set(x, y, z)); dist[i] = cand[i].sdf(lp.x, lp.y, lp.z) + (n > 1 ? 0.22f * Noise.n3(x * 0.8f + cand[i].index * 13, y * 0.8f, z * 0.8f) : 0) - (cand[i].shell != null ? 0.5f : 0); best = Math.min(best, dist[i]); }
        float sum = 0, big = 0; int first = -1; boolean seam = false; java.util.Arrays.fill(mix, 0);
        for (int i = 0; i < n; i++) {
            float wt = 1 - (dist[i] - best) / 0.5f; if (wt <= 0.02f) continue;
            wt = wt * wt * (3 - 2 * wt); rig.inverse.get(cand[i].bone).transformPosition(lp.set(x, y, z)); rig.inverse.get(cand[i].bone).transformDirection(ln.set(nn[0], nn[1], nn[2]));
            part(cand[i], -1, lp.x, lp.y, lp.z, ln.x, ln.y, ln.z, x, y, z, res);
            for (int k = 0; k < 7; k++) mix[k] += res[k] * wt; sum += wt; big = Math.max(big, wt);
            if (first < 0) first = mat[cand[i].index]; else seam |= first != mat[cand[i].index];
        }
        float dark = seam ? 1 - 0.45f * (1 - big / sum) : 1;
        for (int k = 0; k < 7; k++) mix[k] /= sum; for (int k = 0; k < 3; k++) mix[k] *= dark;
    }

    /** o: r g b height gloss glow alpha of one box at a local point; fi = the face to use, -1 = blend the faces by the normal */
    private void part(Rig.Box b, int fi, float x, float y, float z, float nx, float ny, float nz, float px, float py, float pz, float[] o) {
        int id = b.index, k = mat[id]; boolean head = headBox[id]; float r = 0, g = 0, bl = 0, al = 0, lit = 0, dark = 0, sum = 0; float warp = k == METAL ? 0.15f : head ? 0.28f : 0.55f;
        float du = warp * 1.25f * Noise.n3(px * 0.9f + 3, py * 0.9f, pz * 0.9f + 9) + warp * 0.5f * Noise.n3(px * 2.3f, py * 2.3f + 5, pz * 2.3f), dv = warp * 1.25f * Noise.n3(px * 0.9f + 31, py * 0.9f + 17, pz * 0.9f) + warp * 0.5f * Noise.n3(px * 2.3f + 41, py * 2.3f, pz * 2.3f + 3);
        for (int a = 0; a < 3; a++) {
            float na = a == 0 ? nx : a == 1 ? ny : nz, wt; int f = a * 2 + (na > 0 ? 1 : 0);
            if (fi >= 0) { if (fi / 2 != a) continue; f = fi; wt = 1; } else { wt = na * na; wt *= wt * wt; if (wt < 0.004f) continue; }
            if (b.faces[f] == null) { f ^= 1; if (b.faces[f] == null) continue; wt *= 0.2f; }
            Grid t = grid(id, f); Rig.Face q = b.faces[f]; if (t.empty && fi < 0) { wt *= 0.001f; }
            float su = Noise.clamp(q.u(x, y, z) * w - t.x0, 0, t.w) - 0.5f + du, sv = Noise.clamp(q.v(x, y, z) * h - t.y0, 0, t.h) - 0.5f + dv; int ix = Noise.floor(su), iy = Noise.floor(sv); float tu = Noise.smooth(0.34f, 0.66f, su - ix), tv = Noise.smooth(0.34f, 0.66f, sv - iy);
            int xa = clampi(ix, t.w), xb = clampi(ix + 1, t.w), ya = clampi(iy, t.h) * t.w, yb = clampi(iy + 1, t.h) * t.w; float ws = 0, rr = 0, gg = 0, bb = 0;
            for (int i = 0; i < 4; i++) { float[] e = t.tx[(i < 2 ? ya : yb) + ((i & 1) == 0 ? xa : xb)]; float we = ((i & 1) == 0 ? 1 - tu : tu) * (i < 2 ? 1 - tv : tv) ; rr += e[0] * we; gg += e[1] * we; bb += e[2] * we; ws += we; }
            int cx = clampi(Math.round(su), t.w), cy = clampi(Math.round(sv), t.h);
            r += rr / ws * wt; g += gg / ws * wt; bl += bb / ws * wt; al += (t.tx[cy * t.w + cx][3] > 100 ? 1 : 0) * wt; sum += wt;
            if (t.glow[cy * t.w + cx]) {   // the glowing patch becomes one round eye with a pupil in a dark socket
                float[] e = t.eye[cy * t.w + cx]; float ex = (su - du * 0.8f - e[0]) / e[2], ey = (sv - dv * 0.8f - e[1]) / e[3], d = (float) Math.sqrt(ex * ex + ey * ey), pupil = Noise.smooth(0.34f, 0.18f, (float) Math.sqrt(ex * ex * (slit ? 5 : 1) + ey * ey * (slit ? 0.35f : 1)));
                lit += wt * Noise.smooth(1.0f, 0.82f, d) * (1.25f - 0.5f * d * d); dark += wt * Math.max(Noise.smooth(0.80f, 1.0f, d) * 0.75f, pupil);
            }
        }
        if (sum <= 0) { sum = 1; al = 1; }
        r /= sum; g /= sum; bl /= sum; lit /= sum; dark /= sum;
        // what is this point made of
        float mx = Math.max(r, Math.max(g, bl)), mn = Math.min(r, Math.min(g, bl)), sat = mx < 1 ? 0 : (mx - mn) / mx, raw = r > 48 ? Noise.smooth(1.7f, 2.5f, r / (Math.max(g, bl) + 1)) : 0;
        if (k == METAL && !painted[id] && sat > 0.3f && r > bl * 1.35f && r > g) k = 20;   // wooden shafts and grips
        if (k != BONE && k != METAL && k != SKIN && k != HAIR && head && mx > 176 && sat < 0.36f) k = BONE;
        float along = b.longAxis == 0 ? x : b.longAxis == 1 ? y : z, seed = b.bone * 7.31f, c1 = (b.longAxis == 0 ? y : b.longAxis == 1 ? z : x) + seed, c2 = (b.longAxis == 0 ? z : b.longAxis == 1 ? x : y) + seed;
        if (k == HAIR && b.shell != null) { c1 = (float) Math.atan2(x - b.shell.c[0], z - b.shell.c[2]) * 3.2f; c2 = seed; along = y; }   // combed down from the crown
        detail(k, px, py, pz, along, c1, c2, out, cell); if (calm && k == SKIN) calm(out);
        if (raw > 0 && k != METAL && k != PLANT && !(calm && k == CLOTH)) {
            float hh = out[0], rr = out[1], gg = out[2], bb = out[3], sp = out[4]; detail(FLESH, px, py, pz, along, c1, c2, out, cell);
            out[0] = Noise.lerp(hh, out[0], raw); out[1] = Noise.lerp(rr, out[1], raw); out[2] = Noise.lerp(gg, out[2], raw); out[3] = Noise.lerp(bb, out[3], raw); out[4] = Noise.lerp(sp, out[4], raw);
        }
        // grime gathers low on the body and in broad patches
        float grime = 1 - (calm ? 0.05f : 0.13f) * Noise.smooth(0.05f, 0.75f, Noise.fbm(px * 0.21f + 50, py * 0.21f, pz * 0.21f)) - (k == CLOTH || k == LEATHER ? 0.14f * Noise.smooth(12, 24, py) : 0);
        r *= out[1] * grime; g *= out[2] * grime; bl *= out[3] * grime;
        float lum = 0.3f * r + 0.59f * g + 0.11f * bl, keep = raw > 0.5f ? 1f : 0.9f;   // slightly less candy-coloured
        r = lum + (r - lum) * keep; g = lum + (g - lum) * keep; bl = lum + (bl - lum) * keep;
        if (lit > 0 || dark > 0) { float m = Math.max(lit, 1 - dark); r = Math.min(255, r * m * 1.1f + 16 * lit); g *= m; bl *= m; r *= 1 - dark * 0.9f; g *= 1 - dark * 0.9f; bl *= 1 - dark * 0.9f; out[0] = lit * 0.3f; out[4] = 0.95f; lit *= 1 - dark; }
        o[0] = r; o[1] = g; o[2] = bl; o[3] = out[0]; o[4] = out[4]; o[5] = Math.min(0.82f, lit); o[6] = fi < 0 ? 1 : al / sum;
        if (painter != null && b == rig.skull && nz < -0.05f) {
            float f = Noise.smooth(-0.12f, -0.42f, nz) * Noise.smooth(1.02f, 0.9f, (y - b.c[1]) / b.h[1]); if (f <= 0) return;
            painter.at(x, y, z, face); for (int i = 0; i < 6; i++) o[i] = Noise.lerp(o[i], face[i], f);
        }
    }

    private Grid grid(int id, int fi) {
        Grid t = grids[id][fi]; if (t != null) return t;
        Rig.Box b = rig.boxes.get(id); Rig.Face f = b.faces[fi]; t = grids[id][fi] = new Grid(); boolean head = headBox[id], eye = P_EYE.matcher(b.name).matches();
        t.x0 = clampi(Math.round(f.u0 * w), w); t.y0 = clampi(Math.round(f.v0 * h), h); t.w = Math.min(w - t.x0, Math.max(1, Math.round(f.u1 * w) - t.x0)); t.h = Math.min(h - t.y0, Math.max(1, Math.round(f.v1 * h) - t.y0));
        t.tx = new float[t.w * t.h][]; t.glow = new boolean[t.w * t.h]; int lit = 0;
        // denoise: average each texel with its similar neighbours, keep real features
        for (int y = 0; y < t.h; y++) for (int x = 0; x < t.w; x++) {
            int p = src[(t.y0 + y) * w + t.x0 + x]; float r = p >> 16 & 255, g = p >> 8 & 255, bl = p & 255, sr = r * 2, sg = g * 2, sb = bl * 2, n = 2;
            for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
                int qx = x + i, qy = y + j; if (qx < 0 || qy < 0 || qx >= t.w || qy >= t.h || (i | j) == 0) continue;
                int q = src[(t.y0 + qy) * w + t.x0 + qx]; float dr = (q >> 16 & 255) - r, dg = (q >> 8 & 255) - g, db = (q & 255) - bl;
                if ((q >>> 24) > 100 && dr * dr + dg * dg + db * db < 34 * 34) { sr += r + dr; sg += g + dg; sb += bl + db; n++; }
            }
            t.tx[y * t.w + x] = new float[]{sr / n, sg / n, sb / n, p >>> 24};
            float mx = Math.max(r, Math.max(g, bl)), mn = Math.min(r, Math.min(g, bl));
            if ((p >>> 24) > 100 && (head || eye) && mx > 196 && (mx - mn) / mx > 0.55f && r >= mx - 40) { t.glow[y * t.w + x] = true; lit++; }
        }
        t.empty = true; for (float[] e : t.tx) t.empty &= e[3] <= 100;
        if (!t.empty) for (int i = 0; i < t.tx.length; i++) if (t.tx[i][3] <= 100) {   // holes take the colour next to them
            int best = 0, bd = 1 << 30; for (int q = 0; q < t.tx.length; q++) if (t.tx[q][3] > 100) { int dx = q % t.w - i % t.w, dy = q / t.w - i / t.w, d = dx * dx + dy * dy; if (d < bd) { bd = d; best = q; } }
            for (int a = 0; a < 3; a++) t.tx[i][a] = t.tx[best][a];
        }
        if (lit > (eye ? 64 : 8) || !eye && lit > t.w * t.h / 5 || painter != null && !eye) java.util.Arrays.fill(t.glow, false);   // a red mask is not an eye
        t.eye = new float[t.glow.length][]; int[] stack = new int[t.glow.length];
        for (int i = 0; i < t.glow.length; i++) if (t.glow[i] && t.eye[i] == null) {
            float[] e = new float[4]; int n = 0, x0 = 99999, x1 = -1, y0 = 99999, y1 = -1; stack[n++] = i; t.eye[i] = e;
            while (n > 0) { int q = stack[--n], x = q % t.w, y = q / t.w; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); for (int d = 0; d < 4; d++) { int nx = x + (d == 0 ? 1 : d == 1 ? -1 : 0), ny = y + (d == 2 ? 1 : d == 3 ? -1 : 0), o = ny * t.w + nx; if (nx >= 0 && ny >= 0 && nx < t.w && ny < t.h && t.glow[o] && t.eye[o] == null) { t.eye[o] = e; stack[n++] = o; } } }
            e[0] = (x0 + x1) / 2f; e[1] = (y0 + y1) / 2f; e[2] = (x1 - x0 + 1) / 2f; e[3] = (y1 - y0 + 1) / 2f;
        }
        return t;
    }

    /** out: height (texels), colour multiplier r g b, gloss. p = body space, (al, c1, c2) = along / across the limb. */
    static void detail(int k, float x, float y, float z, float al, float c1, float c2, float[] out, float[] cell) {
        float hgt = 0, r = 1, g = 1, b = 1, gloss = 0.15f, n;
        switch (k) {
            case SKIN -> {
                float mot = Noise.fbm(x * 0.55f, y * 0.55f, z * 0.55f), pore = Noise.n3(x * 5.2f, y * 5.2f, z * 5.2f), wr = Noise.ridge(x * 0.7f + 9, y * 1.5f, z * 0.7f), vein = Noise.smooth(0.90f, 0.985f, Noise.ridge(x * 0.38f + 20, y * 0.24f, z * 0.38f));
                hgt = pore * 0.035f - wr * wr * 0.10f + vein * 0.09f; n = 1 + mot * 0.10f + pore * 0.03f - wr * wr * 0.08f;
                r = n * (1 - 0.17f * vein + Math.max(0, mot) * 0.05f); g = n * (1 - 0.13f * vein); b = n * (1 - 0.02f * vein + Math.max(0, -mot) * 0.05f); gloss = 0.30f + pore * 0.05f + mot * 0.08f;
            }
            case WET -> {
                float mot = Noise.fbm(x * 0.35f, y * 0.5f, z * 0.35f), fine = Noise.n3(x * 4.4f, y * 4.4f, z * 4.4f); hgt = fine * 0.03f + mot * 0.08f; n = 1 + mot * 0.13f + fine * 0.04f; r = g = b = n; gloss = 0.78f;
            }
            case FLESH -> {
                float fib = Noise.n3(c1 * 3.4f, al * 0.42f, c2 * 3.4f), fine = Noise.n3(c1 * 7f, al * 0.9f, c2 * 7f), clot = Noise.fbm(x * 0.8f + 7, y * 0.8f, z * 0.8f);
                hgt = fib * 0.12f + fine * 0.05f + clot * 0.10f; n = 1 + fib * 0.17f + fine * 0.07f + clot * 0.12f; r = n * 1.02f; g = n * (0.93f + Math.max(0, fib) * 0.25f); b = n * (0.93f + Math.max(0, fib) * 0.2f); gloss = 0.85f + clot * 0.12f;
            }
            case CLOTH -> {
                float weave = Noise.n3(c1 * 7f + c2 * 7f, al * 1.4f, 5f) + Noise.n3(c1 * 1.4f + c2 * 1.4f, al * 7f, 9f), fold = Noise.ridge(x * 0.34f + 5, y * 0.17f, z * 0.34f + 2), crease = Noise.fbm(x * 0.9f, y * 0.45f + 3, z * 0.9f), th = Noise.n3(c1 * 4.5f + c2 * 4.5f, al * 4.5f, 1.7f);
                hgt = weave * 0.02f + fold * 0.22f + crease * 0.10f; n = 0.95f + weave * 0.03f + th * 0.05f + fold * 0.10f + crease * 0.10f; r = g = b = n; gloss = 0.03f;
            }
            case LEATHER -> {
                Noise.cell(x * 2.7f, y * 2.7f, z * 2.7f, cell); float grain = Noise.smooth(0, 0.22f, cell[1]), fold = Noise.ridge(x * 0.3f + 5, y * 0.15f, z * 0.3f + 2), crease = Noise.fbm(x * 0.8f, y * 0.4f + 3, z * 0.8f);
                hgt = grain * 0.022f + fold * 0.24f + crease * 0.10f; n = 0.93f + grain * 0.03f + fold * 0.20f + crease * 0.12f; r = n; g = n * 0.99f; b = n * 0.98f; gloss = 0.36f + fold * 0.18f + crease * 0.1f;
            }
            case FUR, HAIR -> {
                float bend = Noise.n3(x * 0.5f, y * 0.5f, z * 0.5f) * 1.1f, str = Noise.n3(c1 * 4.6f + bend, al * 0.55f, c2 * 4.6f + bend), lock = Noise.n3(c1 * 1.5f + bend, al * 0.35f, c2 * 1.5f), tip = Noise.n3(c1 * 7.5f, al * 1.1f, c2 * 7.5f);
                hgt = str * 0.15f + lock * 0.18f + tip * 0.05f; n = 0.97f + str * 0.22f + lock * 0.14f + tip * 0.08f; r = g = b = n; gloss = k == HAIR ? 0.42f : 0.14f + Math.max(0, str) * 0.1f;
            }
            case SCALE -> {
                float s = 1.05f + 0.25f * Noise.n3(x * 0.12f, y * 0.12f, z * 0.12f); Noise.cell(x * s, y * s, z * s, cell); float edge = Noise.smooth(0.0f, 0.30f, cell[1]), dome = 1 - cell[0];
                hgt = edge * 0.20f + dome * 0.10f; n = 0.70f + edge * 0.30f + (cell[2] - 0.5f) * 0.22f + Noise.n3(x * 5, y * 5, z * 5) * 0.04f; r = g = b = n; gloss = 0.18f + 0.42f * edge;
            }
            case CHITIN -> {
                float ring = (float) Math.sin(al * 2.1f + Noise.n3(x * 0.6f, y * 0.6f, z * 0.6f) * 1.4f), pit = Noise.n3(x * 4.2f, y * 4.2f, z * 4.2f), broad = Noise.fbm(x * 0.4f, y * 0.4f, z * 0.4f);
                hgt = ring * 0.05f - Math.max(0, pit - 0.45f) * 0.22f + broad * 0.08f; n = 1 + ring * 0.05f + broad * 0.12f - Math.max(0, pit - 0.45f) * 0.35f; r = g = b = n; gloss = 0.72f + broad * 0.15f;
            }
            case METAL -> {
                float scr = Noise.n3(c1 * 1.2f, al * 9f, c2 * 1.2f), scr2 = Noise.smooth(0.965f, 1f, Noise.ridge(x * 0.7f, y * 0.8f + z * 0.5f, 3f)), dent = Noise.fbm(x * 0.45f, y * 0.45f, z * 0.45f), rust = Noise.smooth(0.12f, 0.62f, Noise.fbm(x * 0.5f + 30, y * 0.5f, z * 0.5f + 8));
                hgt = scr * 0.018f + dent * 0.13f - scr2 * 0.1f + rust * Noise.n3(x * 4f, y * 4f, z * 4f) * 0.07f; n = 0.97f + scr * 0.05f + dent * 0.09f + scr2 * 0.35f; r = n * (1 + 0.10f * rust); g = n * (1 - 0.17f * rust); b = n * (1 - 0.32f * rust); gloss = 0.85f - 0.62f * rust;
            }
            case 20 -> { float gr = Noise.n3(c1 * 3.5f, al * 0.35f, c2 * 3.5f); hgt = gr * 0.08f; n = 1 + gr * 0.18f; r = g = b = n; gloss = 0.12f; }
            case MOLD -> {
                float a = Noise.ridge(x * 0.8f, y * 0.42f, z * 0.8f), c = Noise.ridge(x * 1.7f + 4, y * 0.9f, z * 1.7f), blob = Noise.fbm(x * 1.2f, y * 1.2f, z * 1.2f);
                hgt = a * 0.30f + c * 0.14f + blob * 0.12f; n = 0.72f + a * 0.36f + c * 0.22f + blob * 0.12f; r = n; g = n; b = n * 1.03f; gloss = 0.45f + a * 0.35f;
            }
            case PLANT -> {
                float fib = Noise.n3(c1 * 2.6f, al * 0.25f, c2 * 2.6f), vein = Noise.smooth(0.88f, 0.98f, Noise.ridge(x * 0.6f, y * 0.35f, z * 0.6f)), mot = Noise.fbm(x * 0.6f, y * 0.6f, z * 0.6f);
                hgt = fib * 0.12f + vein * 0.12f; n = 0.97f + fib * 0.14f + mot * 0.14f; r = n * (1 + vein * 0.18f); g = n * (1 + vein * 0.08f); b = n * (1 - vein * 0.05f); gloss = 0.34f + mot * 0.1f;
            }
            case BONE -> {
                float cr = Noise.smooth(0.93f, 1f, Noise.ridge(x * 0.9f, y * 0.7f, z * 0.9f)), st = Noise.fbm(x * 0.7f, y * 0.7f, z * 0.7f), gr = Noise.n3(c1 * 3f, al * 0.5f, c2 * 3f);
                hgt = gr * 0.04f - cr * 0.1f; n = 0.96f + st * 0.12f + gr * 0.05f - cr * 0.28f; r = n; g = n * (0.98f + Math.min(0, st) * 0.08f); b = n * (0.95f + Math.min(0, st) * 0.22f); gloss = 0.42f;
            }
            default -> { }
        }
        out[0] = hgt; out[1] = r; out[2] = g; out[3] = b; out[4] = Noise.clamp(gloss, 0, 1);
    }

    /** next mip level: 2x2 box filter, colour weighted by alpha */
    public static int[] half(int[] p, int w, int h) {
        int[] o = new int[(w / 2) * (h / 2)];
        for (int y = 0; y < h / 2; y++) for (int x = 0; x < w / 2; x++) {
            float a = 0, r = 0, g = 0, b = 0, s = 0;
            for (int i = 0; i < 4; i++) { int c = p[(y * 2 + (i >> 1)) * w + x * 2 + (i & 1)]; float q = 1; a += c >>> 24; r += (c >> 16 & 255) * q; g += (c >> 8 & 255) * q; b += (c & 255) * q; s += q; }
            o[y * (w / 2) + x] = Math.round(a / 4) << 24 | c8(r / s) << 16 | c8(g / s) << 8 | c8(b / s);
        }
        return o;
    }

    private static int clampi(int v, int n) { return v < 0 ? 0 : Math.min(v, n - 1); }
    private static int c8(float v) { return v < 0 ? 0 : v > 255 ? 255 : (int) (v + 0.5f); }
}
