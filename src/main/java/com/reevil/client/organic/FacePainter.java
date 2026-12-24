package com.reevil.client.organic;

import java.util.Arrays;

/** A high resolution face (eyes, brows, lips or bared teeth, sun glasses, maws ...) in place of the 7x7 painted one, keeping its skin tone, fringe, beard and stains. */
final class FacePainter {
    enum Eye { NORMAL, DEAD, GLOW, ROUND, SHADES, NONE }
    enum Mouth { CLOSED, TEETH, GRIN, MAW, UPPER }

    static final class Style { Eye eye; Mouth mouth; int iris; float glow; boolean brows, gore; Style(Eye e, Mouth m, int iris, float glow, boolean brows, boolean gore) { eye = e; mouth = m; this.iris = iris; this.glow = glow; this.brows = brows; this.gore = gore; } }

    /** null = keep the painted texture (masks, helmets, animal heads) */
    static Style style(String creature, boolean jaw) {
        String c = creature.replaceFirst("^re\\dr_", "");
        if (c.contains("molded")) return new Style(Eye.NONE, Mouth.MAW, 0, 0, false, false);
        return switch (c) {
            case "ganado", "majini" -> new Style(Eye.GLOW, Mouth.CLOSED, 0xff7a28, 0.55f, true, true);
            case "javo" -> new Style(Eye.GLOW, Mouth.TEETH, 0xffa030, 0.7f, false, true);
            case "jill" -> new Style(Eye.NORMAL, Mouth.CLOSED, 0x5b86c0, 0, true, false);
            case "mia" -> new Style(Eye.NORMAL, Mouth.CLOSED, 0x6a5138, 0, true, false);
            case "krauser" -> new Style(Eye.NORMAL, Mouth.CLOSED, 0x7ea3c8, 0, true, false);
            case "simmons" -> new Style(Eye.NORMAL, Mouth.CLOSED, 0x3f5f9a, 0, true, false);
            case "mendez", "saddler" -> new Style(Eye.NORMAL, Mouth.CLOSED, 0xb04a30, 0.25f, true, false);
            case "jack_baker" -> new Style(Eye.NORMAL, Mouth.TEETH, 0xc8c08a, 0.1f, true, true);
            case "dimitrescu", "daughter" -> new Style(Eye.NORMAL, Mouth.CLOSED, 0xf0c040, 0.4f, true, false);
            case "marguerite", "miranda" -> new Style(Eye.NORMAL, Mouth.CLOSED, 0xf0d040, 0.45f, true, false);
            case "eveline" -> new Style(Eye.DEAD, Mouth.CLOSED, 0x202028, 0, true, false);
            case "wesker", "heisenberg" -> new Style(Eye.SHADES, Mouth.CLOSED, 0, 0, true, false);
            case "zombie", "pale_head", "lisa_trevor" -> new Style(Eye.DEAD, jaw ? Mouth.UPPER : Mouth.TEETH, 0xa8b0a8, 0, false, true);
            case "crimson_head" -> new Style(Eye.GLOW, jaw ? Mouth.UPPER : Mouth.TEETH, 0xffd020, 0.8f, false, true);
            case "tyrant" -> new Style(Eye.DEAD, jaw ? Mouth.UPPER : Mouth.CLOSED, 0xd8d8d0, 0, false, false);
            case "mr_x" -> new Style(Eye.DEAD, Mouth.CLOSED, 0xb8c0c4, 0, false, false);
            case "nemesis" -> new Style(Eye.DEAD, Mouth.TEETH, 0xe0dcc8, 0.15f, false, true);
            case "birkin" -> new Style(Eye.GLOW, Mouth.TEETH, 0xff9020, 0.8f, false, true);
            case "regenerador", "iron_maiden" -> new Style(Eye.ROUND, Mouth.GRIN, 0xff3020, 0.9f, false, false);
            case "el_gigante", "ndesu" -> new Style(Eye.NORMAL, Mouth.TEETH, 0x6a4a28, 0, true, false);
            case "ogroman", "urias" -> new Style(Eye.GLOW, Mouth.TEETH, 0xffc830, 0.7f, true, false);
            case "verdugo", "soldat" -> new Style(Eye.GLOW, Mouth.GRIN, 0xff2818, 0.95f, false, false);
            default -> null;
        };
    }

    private final Rig rig; private final Rig.Box b; private final Style st; private final boolean mirrored, women; final boolean clean;
    private final int fw, fh; private final float[][] tx; final float[] skin; private final float[] hair, iris, out = new float[8], cell = new float[3];

    FacePainter(Rig rig, Style st, int[] src, int w, int h) {
        this.rig = rig; this.st = st; b = rig.skull; Rig.Face f = b.faces[4];
        int x0 = Math.round(f.u0 * w), y0 = Math.round(f.v0 * h); fw = Math.max(1, Math.round((f.u1 - f.u0) * w)); fh = Math.max(1, Math.round((f.v1 - f.v0) * h));
        mirrored = f.uc[0] < 0; women = rig.creature.matches("(re\\dr_)?(dimitrescu|daughter|jill|mia|miranda|marguerite|eveline)"); clean = !st.gore && (st.eye == Eye.NORMAL || st.eye == Eye.SHADES);
        // ---- palette: clean the little face, keep fringe, beard and stains
        tx = new float[fw * fh][]; for (int i = 0; i < tx.length; i++) { int p = src[(y0 + i / fw) * w + x0 + i % fw]; tx[i] = new float[]{p >> 16 & 255, p >> 8 & 255, p & 255}; }
        skin = skin(tx, fw, fh); hair = tx[fw / 2].clone(); boolean fringe = dist(hair, skin) > 60; if (!fringe) for (int c = 0; c < 3; c++) hair[c] = skin[c] * 0.34f;
        float[][] was = tx.clone();
        for (int y = fh / 4; y < fh; y++) for (int x = 0; x < fw; x++) {
            float[] t = was[y * fw + x]; float v = (y + 0.5f) / fh, mx = Math.max(t[0], Math.max(t[1], t[2])), sat = (mx - Math.min(t[0], Math.min(t[1], t[2]))) / (mx + 1); boolean inner = x > 0 && x < fw - 1;
            boolean red = t[0] > 1.8f * Math.max(t[1], t[2]) && dist(skin, t) > 40;
            if (st.mouth == Mouth.MAW || v < 0.72f && inner && dist(t, skin) > 38 && !(fringe && y > 0 && dist(t, was[(y - 1) * fw + x]) < 24 && dist(t, hair) < 30) || v >= 0.6f && red && inner || sat > 0.7f && mx > 180 && !red) tx[y * fw + x] = null;
        }
        for (int y = 0; y < fh; y++) for (int x = 0; x < fw; x++) if (tx[y * fw + x] == null) {
            float[] r = null; for (int d = 1; d < fw && r == null; d++) for (int s = -1; s <= 1; s += 2) { int q = x + s * d; if (r == null && q >= 0 && q < fw && tx[y * fw + q] != null && tx[y * fw + q].length == 3 && dist(tx[y * fw + q], skin) < 90) r = tx[y * fw + q]; }
            float[] base = r == null ? skin : r; tx[y * fw + x] = new float[]{base[0], base[1], base[2], 1};
        }
        iris = new float[]{st.iris >> 16 & 255, st.iris >> 8 & 255, st.iris & 255};
    }

    /** o: r g b height gloss glow at a head-local point on the front of the skull; cw = 0..1 how calm the skin is */
    void at(float lx, float ly, float lz, float[] o) {
        float hx = b.h[0], asp = b.h[1] / hx, ey = 0.0f, my = rig.jaw ? 0.86f : 0.56f;
        {
            float wx = (lx - b.c[0]) / hx, fx = mirrored ? -wx : wx, fy = (ly - (b.lo[1] + b.hi[1]) / 2) / (b.size(1) / 2);
            float su = (fx + 1) / 2 * fw - 0.5f + 0.35f * Noise.n3(lx * 1.3f, ly * 1.3f, 4), sv = (fy + 1) / 2 * fh - 0.5f + 0.35f * Noise.n3(lx * 1.3f + 9, ly * 1.3f, 8);
            float[] c = sample(tx, fw, fh, su, sv); detail(st, hair, c, lx, ly, lz, out, cell); if (clean) MaterialBaker.calm(out);
            float r = c[0] * out[1], g = c[1] * out[2], bl = c[2] * out[3], hh = out[0], gloss = out[4], glow = 0;
            float Y = fy * asp, ax = Math.abs(fx), side = Math.signum(wx), jit = st.eye == Eye.DEAD || st.eye == Eye.GLOW ? 1 : 0.2f;
            // shading under brow, beside the nose, below the cheekbones
            float ecx = 0.42f, ecy = (ey + jit * 0.02f * side) * asp, dx = ax - ecx, dy = Y - ecy;
            float hollow = (float) Math.exp(-(dx * dx / 0.075f + dy * dy / 0.030f)) * (st.eye == Eye.DEAD || st.eye == Eye.ROUND ? 0.72f : st.eye == Eye.GLOW ? 0.55f : 0.30f);
            if (st.eye == Eye.NONE) hollow = 0;
            float gaunt = (float) Math.exp(-((ax - 0.66f) * (ax - 0.66f) / 0.03f + (fy - 0.45f) * (fy - 0.45f) / 0.06f)) * (st.gore ? 0.35f : 0.12f), nose = (float) Math.exp(-((ax - 0.16f) * (ax - 0.16f) / 0.004f + (fy - 0.18f) * (fy - 0.18f) / 0.07f)) * 0.20f;
            float fold = (float) Math.exp(-Math.pow((ax - 0.24f - (fy - 0.3f) * 0.55f) / 0.035f, 2)) * Noise.smooth(0.28f, 0.36f, fy) * Noise.smooth(0.72f, 0.55f, fy) * 0.28f;
            float k = (1 - hollow) * (1 - gaunt) * (1 - nose) * (1 - fold); r *= k * (1 + hollow * 0.18f); g *= k * (1 - hollow * 0.08f); bl *= k;
            if (st.mouth != Mouth.MAW) { float n = (float) Math.exp(-(Math.pow((ax - 0.075f) / 0.035f, 2) + Math.pow((fy - 0.35f) / 0.035f, 2))); r *= 1 - 0.8f * n; g *= 1 - 0.85f * n; bl *= 1 - 0.85f * n; hh -= n * 0.3f; }
            // ---- eyes
            if (st.eye == Eye.SHADES) {
                boolean round = rig.creature.contains("heisenberg"); float q = round ? (float) Math.sqrt(dx * dx + dy * dy) / 0.23f : (float) Math.pow(Math.pow(Math.abs(dx) / 0.33f, 4) + Math.pow(Math.abs(dy - 0.02f) / (0.17f - dx * 0.10f), 4), 0.25);
                float lens = Noise.smooth(1.04f, 0.96f, q), rim = Noise.smooth(1.16f, 1.10f, q) - lens, bridge = Noise.smooth(0.035f, 0.02f, Math.abs(Y - ecy + 0.05f)) * (ax < 0.16f || ax > 0.7f ? 1 : 0), m = Math.max(lens, Math.max(rim, bridge));
                float sheen = lens * Noise.smooth(0.05f, 0.0f, Math.abs(dx + dy * 0.8f + 0.06f)) * 60; r = Noise.lerp(r, 9 + sheen, m); g = Noise.lerp(g, 9 + sheen, m); bl = Noise.lerp(bl, 12 + sheen, m); gloss = Noise.lerp(gloss, 0.98f, m); hh = Noise.lerp(hh, 0.45f, m);
            } else if (st.eye == Eye.ROUND) {
                float d = (float) Math.sqrt(dx * dx + dy * dy * 1.15f), e = Noise.smooth(0.125f, 0.085f, d), halo = Noise.smooth(0.24f, 0.08f, d);
                r = Noise.lerp(r * (1 - halo * 0.6f), iris[0], e); g = Noise.lerp(g * (1 - halo * 0.85f), iris[1] + 120 * Noise.smooth(0.05f, 0, d), e); bl = Noise.lerp(bl * (1 - halo * 0.85f), iris[2] + 60 * Noise.smooth(0.05f, 0, d), e); glow = e * st.glow; gloss = Math.max(gloss, e); hh -= halo * 0.2f;
            } else if (st.eye != Eye.NONE) {
                float ew = st.eye == Eye.DEAD ? 0.215f : 0.225f, eh = (st.eye == Eye.GLOW ? 0.092f : st.eye == Eye.DEAD ? 0.10f : 0.098f), t = dx / ew, lid = 1 - t * t, tilt = -0.10f * dx;
                float up = dy - tilt + eh * lid, lo = eh * 0.80f * lid - (dy - tilt), in = Math.min(up, lo), m = Math.abs(t) < 1 ? Noise.smooth(-0.004f, 0.018f, in) : 0;
                float line = Math.abs(t) < 1.12f ? (float) Math.exp(-Math.pow((up + 0.004f) / 0.020f, 2)) : 0, bag = (float) Math.exp(-Math.pow((dy - tilt - eh * 1.55f * Math.max(0.2f, lid)) / 0.022f, 2)) * (Math.abs(t) < 1 ? 1 : 0);
                float gx = (ax - ecx) * side - (st.eye == Eye.DEAD ? 0.03f * side : 0) , gy = dy + 0.004f, d = (float) Math.sqrt(gx * gx + gy * gy), ir = st.eye == Eye.DEAD ? 0.078f : 0.082f;
                float vein = Noise.smooth(0.86f, 0.97f, Noise.ridge(fx * 15, fy * 11, 2)) * (st.eye == Eye.NORMAL ? 0.25f : 0.8f), shade = Noise.clamp(0.55f + Math.min(up, 0.09f) * 5.5f, 0.5f, 1);
                float er = 226, eg = 218, eb = 206; if (st.eye == Eye.DEAD) { er = 206; eg = 202; eb = 176; } if (st.eye == Eye.GLOW) { er = 118; eg = 46; eb = 34; }
                er = Noise.lerp(er, 150, vein); eg = Noise.lerp(eg, 34, vein); eb = Noise.lerp(eb, 30, vein);
                float ii = Noise.smooth(ir, ir - 0.016f, d), ring = 1 - 0.55f * Noise.smooth(ir * 0.6f, ir, d), pup = Noise.smooth(0.040f, 0.026f, st.eye == Eye.GLOW ? (float) Math.sqrt(gx * gx * 3 + gy * gy * 0.5f) : d) * (st.eye == Eye.DEAD ? 0.35f : 1);
                er = Noise.lerp(er, iris[0] * ring, ii); eg = Noise.lerp(eg, iris[1] * ring, ii); eb = Noise.lerp(eb, iris[2] * ring, ii); er *= 1 - pup * 0.95f; eg *= 1 - pup * 0.95f; eb *= 1 - pup * 0.95f;
                float hl = Noise.smooth(0.022f, 0.012f, (float) Math.sqrt((gx + 0.028f) * (gx + 0.028f) + (gy + 0.030f) * (gy + 0.030f))) * 180; er = er * shade + hl; eg = eg * shade + hl; eb = eb * shade + hl;
                r *= 1 - 0.75f * line - 0.22f * bag; g *= 1 - 0.80f * line - 0.28f * bag; bl *= 1 - 0.80f * line - 0.26f * bag;
                r = Noise.lerp(r, er, m); g = Noise.lerp(g, eg, m); bl = Noise.lerp(bl, eb, m); gloss = Noise.lerp(gloss, 0.97f, m); glow = m * ii * (1 - pup) * st.glow; hh = Noise.lerp(hh + bag * 0.12f - line * 0.15f, 0.1f, m);
                if (st.brows) { float bt = (ax - 0.17f) / 0.50f, by = Y - ecy + 0.215f + 0.05f * (float) Math.sin(bt * 3.0) - (women ? 0 : 0.045f * (1 - bt)), bm = bt > 0 && bt < 1 ? Noise.smooth(0.050f * (1.1f - 0.7f * bt), 0.012f, Math.abs(by)) * (0.72f + 0.28f * Noise.n3(fx * 34 + fy * 22, fy * 9, 1)) : 0; r = Noise.lerp(r, hair[0] * 0.62f, bm); g = Noise.lerp(g, hair[1] * 0.58f, bm); bl = Noise.lerp(bl, hair[2] * 0.56f, bm); hh += bm * 0.15f; }
            }
            // ---- mouth
            switch (st.mouth) {
                case CLOSED -> {
                    float mw = 0.36f, t = fx / mw, body = 1 - t * t, line = Y - my * asp - 0.014f * (float) Math.cos(fx * 16) * (body > 0 ? 1 : 0), upper = body > 0 ? Noise.smooth(-0.075f * body - 0.004f, -0.05f * body, line) * Noise.smooth(0.006f, -0.006f, line) : 0, lower = body > 0 ? Noise.smooth(0.095f * body + 0.004f, 0.07f * body, line) * Noise.smooth(-0.006f, 0.006f, line) : 0, cut = Math.abs(t) < 1.05f ? (float) Math.exp(-Math.pow(line / 0.013f, 2)) : 0;
                    boolean painted = women && !rig.creature.contains("eveline") && !rig.creature.contains("marguerite"); float lr = painted ? 128 : r * 0.94f, lg = painted ? 18 : g * 0.66f, lb = painted ? 28 : bl * 0.66f, lm = Math.max(upper, lower);
                    r = Noise.lerp(r, lr * (upper > lower ? 0.85f : 1.05f), lm); g = Noise.lerp(g, lg * (upper > lower ? 0.85f : 1.05f), lm); bl = Noise.lerp(bl, lb * (upper > lower ? 0.85f : 1.05f), lm); r *= 1 - 0.85f * cut; g *= 1 - 0.9f * cut; bl *= 1 - 0.9f * cut; gloss = Math.max(gloss, lm * (painted ? 0.8f : 0.45f)); hh += lm * 0.22f - cut * 0.3f;
                }
                case TEETH, GRIN, UPPER, MAW -> {
                    boolean maw = st.mouth == Mouth.MAW, grin = st.mouth == Mouth.GRIN, top = st.mouth == Mouth.UPPER; float mw = maw ? 0.70f : grin ? 0.78f : 0.44f, mh = maw ? 0.50f : grin ? 0.15f : top ? 0.22f : 0.15f, cy = (maw ? 0.30f : my) * asp - (grin ? 0.28f * fx * fx : 0) + (maw ? 0 : 0.012f * Noise.n3(fx * 6, 3, 1)) + (top ? 0.14f : 0);
                    float t = fx / mw, half = mh * (float) Math.sqrt(Math.max(0, 1 - Math.pow(Math.abs(t), maw ? 2.2 : 3))) * (1 + 0.12f * Noise.n3(fx * 9, 7, 2)), v = Y - cy, in = half - Math.abs(v), m = Math.abs(t) < 1 ? Noise.smooth(-0.006f, 0.012f, in) : 0, lip = Math.abs(t) < 1.15f ? (float) Math.exp(-Math.pow((in + 0.022f) / 0.026f, 2)) : 0;
                    float pitch = maw ? 0.125f : grin ? 0.098f : 0.092f, id = (float) Math.floor(fx / pitch + (v > 0 ? 0.5f : 0)), tc = Math.abs((fx / pitch + (v > 0 ? 0.5f : 0)) - id - 0.5f) * 2, len = (maw ? 0.62f : grin ? 0.92f : 0.90f) * (0.78f + 0.22f * Noise.hash((int) id, v > 0 ? 1 : 0, 5)), dep = half <= 0 ? 1 : 1 - Math.abs(v) / half;   // dep: 0 at the lip, 1 at the bite line
                    float wdt = maw || grin ? 1 - dep / len : 0.93f, tooth = dep < len && tc < wdt ? Noise.smooth(0, 0.14f, wdt - tc) * Noise.smooth(0, 0.12f, len - dep) : 0; if (Noise.hash((int) id, v > 0 ? 3 : 2, 9) > (st.gore ? 0.90f : 0.97f)) tooth = 0;
                    float stain = 0.72f + 0.2f * Noise.hash((int) id, 4, v > 0 ? 1 : 0) - 0.35f * Noise.smooth(0.35f, 0, dep), gum = Noise.smooth(0.24f, 0.10f, dep) * 0.8f;
                    float tr = 224 * stain, tg = 210 * stain, tb = 166 * stain, br = maw ? 22 : 46, bg = maw ? 6 : 8, bb = maw ? 8 : 10; br = Noise.lerp(br, 128, gum); bg = Noise.lerp(bg, 38, gum); bb = Noise.lerp(bb, 40, gum);
                    r = Noise.lerp(r * (1 - lip * 0.45f), Noise.lerp(br, tr, tooth), m); g = Noise.lerp(g * (1 - lip * 0.70f), Noise.lerp(bg, tg, tooth), m); bl = Noise.lerp(bl * (1 - lip * 0.70f), Noise.lerp(bb, tb, tooth), m); gloss = Noise.lerp(Math.max(gloss, lip * 0.6f), tooth > 0.3f ? 0.75f : 0.9f, m); hh = Noise.lerp(hh + lip * 0.25f, tooth * 0.45f - 0.35f, m);
                }
            }
            if (st.gore) {   // dried blood around the mouth and running down the chin
                float d = Noise.smooth(0.42f, 0.0f, (float) Math.sqrt(fx * fx * 0.9f + Math.pow(Math.max(0, my - 0.05f - fy) * 1.7f, 2)) - 0.18f) * Noise.smooth(-0.05f, 0.35f, Noise.fbm(lx * 1.4f, ly * 0.6f, 11) + (fy > my ? 0.18f : -0.06f)); d *= 0.8f * (1 - glow) * (fy > 0.25f ? 1 : 0);
                r = Noise.lerp(r, 84, d); g = Noise.lerp(g, 8, d); bl = Noise.lerp(bl, 8, d); gloss = Math.max(gloss, d * 0.9f);
            }
            o[0] = r; o[1] = g; o[2] = bl; o[3] = hh; o[4] = gloss; o[5] = glow;
        }
    }

    private static void detail(Style st, float[] hair, float[] c, float x, float y, float z, float[] out, float[] cell) {
        MaterialBaker.detail(st.mouth == Mouth.MAW ? MaterialBaker.MOLD : c[0] > 1.7f * Math.max(c[1], c[2]) && c[0] > 60 ? MaterialBaker.FLESH : dist(c, hair) < 26 && !(st.eye == Eye.DEAD) ? MaterialBaker.HAIR : MaterialBaker.SKIN, x, y, z, y, x, z, out, cell);
    }

    private static float[] sample(float[][] t, int w, int h, float u, float v) {
        int x = Noise.floor(u), y = Noise.floor(v); float fx = Noise.smooth(0.1f, 0.9f, u - x), fy = Noise.smooth(0.1f, 0.9f, v - y); int xa = cl(x, w), xb = cl(x + 1, w), ya = cl(y, h) * w, yb = cl(y + 1, h) * w; float[] o = new float[3];
        for (int c = 0; c < 3; c++) o[c] = Noise.lerp(Noise.lerp(t[ya + xa][c], t[ya + xb][c], fx), Noise.lerp(t[yb + xa][c], t[yb + xb][c], fx), fy);
        return o;
    }

    /** typical face colour: the median of the brighter half of the middle rows */
    private static float[] skin(float[][] t, int w, int h) {
        java.util.List<float[]> l = new java.util.ArrayList<>(); for (int y = h / 5; y < h * 4 / 5; y++) for (int x = 0; x < w; x++) l.add(t[y * w + x]);
        l.sort((a, b) -> Float.compare(a[0] + a[1] + a[2], b[0] + b[1] + b[2])); l = l.subList(l.size() * 2 / 5, l.size() * 9 / 10); float[] o = new float[3];
        for (int c = 0; c < 3; c++) { float[] v = new float[l.size()]; for (int i = 0; i < v.length; i++) v[i] = l.get(i)[c]; Arrays.sort(v); o[c] = v[v.length / 2]; }
        return o;
    }
    static float dist(float[] a, float[] b) { float r = a[0] - b[0], g = a[1] - b[1], l = a[2] - b[2]; return (float) Math.sqrt(r * r + g * g + l * l); }
    private static int cl(int v, int n) { return v < 0 ? 0 : Math.min(v, n - 1); }
    private static int c8(float v) { return v < 0 ? 0 : v > 255 ? 255 : (int) (v + 0.5f); }
}
