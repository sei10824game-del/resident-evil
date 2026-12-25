package com.reevil.client.organic;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * Smooth skinned body generated from a creature's boxes: every bone's volume is melted into its neighbours around the joint (smooth union),
 * polygonised with surface nets on one shared lattice, weighted to the bones and given ambient occlusion. Thin / mechanical boxes keep crisp primitives.
 * Vertices are grouped by the bone that owns them so hidden parts can be skipped while drawing.
 */
public final class SkinMesh {
    // per vertex: influences [first[v], first[v + 1]) ; per influence: bone, weight, bone-local position (blocks) and normal, pre-multiplied by the weight
    int[] first, ibone; float[] data; float[] ao;
    int[] quads; float[] uvs;
    int[] vRange, qRange;   // per bone
    public int nv, nq;
    private float[] out;

    // ------------------------------------------------------------------ drawing
    private static Matrix4f[] pool = new Matrix4f[0];

    static Matrix4f[] globals(Rig rig, Matrix4f pose) {
        if (pool.length < rig.n) { pool = new Matrix4f[rig.n + 32]; for (int i = 0; i < pool.length; i++) pool[i] = new Matrix4f(); }
        for (int b = 0; b < rig.n; b++) {
            int p = rig.parent.get(b);
            Rig.local(rig.parts.get(b), pool[b].set(p < 0 ? pose : pool[p]), 1 / 16f);
        }
        return pool;
    }

    public int quads() { return nq; }

    public void render(Rig rig, boolean[] hidden, PoseStack ps, VertexConsumer vc, int light, int overlay, float r, float g, float b, float a) {
        Matrix4f[] m = globals(rig, ps.last().pose());
        if (out == null) out = new float[nv * 6];
        float[] o = out;
        for (int bone = 0; bone < rig.n; bone++) {
            if (hidden[bone]) continue;
            for (int v = vRange[bone]; v < vRange[bone + 1]; v++) {
                float x = 0, y = 0, z = 0, nx = 0, ny = 0, nz = 0;
                for (int i = first[v]; i < first[v + 1]; i++) {
                    Matrix4f t = m[ibone[i]]; float w = data[i * 7 + 6]; int d = i * 7;
                    float px = data[d], py = data[d + 1], pz = data[d + 2], qx = data[d + 3], qy = data[d + 4], qz = data[d + 5];
                    x += w * (t.m00() * px + t.m10() * py + t.m20() * pz + t.m30()); y += w * (t.m01() * px + t.m11() * py + t.m21() * pz + t.m31()); z += w * (t.m02() * px + t.m12() * py + t.m22() * pz + t.m32());
                    nx += w * (t.m00() * qx + t.m10() * qy + t.m20() * qz); ny += w * (t.m01() * qx + t.m11() * qy + t.m21() * qz); nz += w * (t.m02() * qx + t.m12() * qy + t.m22() * qz);
                }
                float l = 1f / (float) Math.sqrt(nx * nx + ny * ny + nz * nz + 1e-12f); int k = v * 6;
                o[k] = x; o[k + 1] = y; o[k + 2] = z; o[k + 3] = nx * l; o[k + 4] = ny * l; o[k + 5] = nz * l;
            }
            for (int q = qRange[bone]; q < qRange[bone + 1]; q++) for (int c = 0; c < 4; c++) {
                int v = quads[q * 4 + c], k = v * 6, t = (q * 4 + c) * 2; float s = ao[v];
                vc.vertex(o[k], o[k + 1], o[k + 2], r * s, g * s, b * s, a, uvs[t], uvs[t + 1], overlay, light, o[k + 3], o[k + 4], o[k + 5]);
            }
        }
    }

    // ------------------------------------------------------------------ texture layout
    /** what the baker needs per quad: box index (-1 = blended body), face, corner positions (body: rest pose; box: bone-local) and normals, texture patch {x, y, w, h} */
    int[] qbox, qface, patch; float[] qpos, qnor; int[][] near; public int tw, th;

    float edge(int q, int a, int b) { int i = q * 12 + a * 3, j = q * 12 + b * 3; float x = qpos[i] - qpos[j], y = qpos[i + 1] - qpos[j + 1], z = qpos[i + 2] - qpos[j + 2]; return (float) Math.sqrt(x * x + y * y + z * z); }

    /** every quad gets its own power-of-two patch with a one texel border, packed in rows */
    private void layout(Rig rig, float voxel) {
        patch = new int[nq * 4]; long total; float d = Noise.clamp(6.5f / (float) Math.pow(voxel, 0.75), 1.2f, 7f);
        do {
            total = 0;
            for (int q = 0; q < nq; q++) {
                float k = qbox[q] < 0 && qface[q] == 4 ? d * 3.4f : d;
                patch[q * 4 + 2] = fit(Math.max(edge(q, 0, 1), edge(q, 3, 2)) * k); patch[q * 4 + 3] = fit(Math.max(edge(q, 0, 3), edge(q, 1, 2)) * k); total += (long) patch[q * 4 + 2] * patch[q * 4 + 3];
            }
            d *= 0.8f;
        } while (total > 1_300_000 && d > 0.5f);
        tw = 256; while ((long) tw * tw < total) tw *= 2;
        Integer[] o = new Integer[nq]; for (int i = 0; i < nq; i++) o[i] = i;
        Arrays.sort(o, (a, b) -> patch[b * 4 + 3] != patch[a * 4 + 3] ? patch[b * 4 + 3] - patch[a * 4 + 3] : patch[b * 4 + 2] - patch[a * 4 + 2]);
        int x = 0, y = 0, row = 0;
        for (int q : o) { int w = patch[q * 4 + 2]; if (x + w > tw) { x = 0; y += row; row = 0; } patch[q * 4] = x; patch[q * 4 + 1] = y; x += w; row = Math.max(row, patch[q * 4 + 3]); }
        th = Math.max(8, y + row); uvs = new float[nq * 8];
        for (int q = 0; q < nq; q++) for (int c = 0; c < 4; c++) {
            uvs[(q * 4 + c) * 2] = (patch[q * 4] + (c == 1 || c == 2 ? patch[q * 4 + 2] - 1 : 1)) / (float) tw; uvs[(q * 4 + c) * 2 + 1] = (patch[q * 4 + 1] + (c >= 2 ? patch[q * 4 + 3] - 1 : 1)) / (float) th;
        }
    }
    private static int fit(float texels) { return texels <= 8 ? 8 : texels <= 18 ? 16 : texels <= 40 ? 32 : 64; }

    // ------------------------------------------------------------------ building
    public static SkinMesh build(Rig rig, boolean[] hidden, float voxel) { return new Builder(rig, hidden, voxel).run(); }

    /** voxel size that spends about the given number of quads on this body */
    public static float voxelFor(Rig rig, int quads) {
        float area = 0;
        for (Rig.Box b : rig.boxes) if (b.kind == Rig.Kind.ORGANIC) area += 2 * (b.size(0) * b.size(1) + b.size(1) * b.size(2) + b.size(0) * b.size(2)) * 0.6f;
        return Noise.clamp((float) Math.sqrt(area / quads), 0.55f, 5f);
    }

    private static final class Link { int bone; float x, y, z, r; }

    private static final class Builder {
        final Rig rig; final boolean[] hidden; final float voxel; float k;
        final List<List<Rig.Box>> soft = new ArrayList<>();
        final List<List<Link>> links = new ArrayList<>();
        // growing output
        final IntList qbox = new IntList(), qface = new IntList(); final FloatList qpos = new FloatList(), qnor = new FloatList(), vnor = new FloatList(); Rig.Box prim;
        final IntList first = new IntList(), ibone = new IntList(), quads = new IntList(); final FloatList data = new FloatList(), ao = new FloatList();
        final int[] vRange, qRange;
        // field state of the current bone
        int cur; List<Link> nb; final float[] dist = new float[32]; int[] order;

        Builder(Rig rig, boolean[] hidden, float voxel) {
            this.rig = rig; this.hidden = hidden; this.voxel = voxel; vRange = new int[rig.n + 1]; qRange = new int[rig.n + 1];
            for (int i = 0; i < rig.n; i++) { soft.add(new ArrayList<>()); links.add(new ArrayList<>()); }
            List<Float> th = new ArrayList<>();
            for (Rig.Box b : rig.boxes) if (b.kind == Rig.Kind.ORGANIC && !hidden[b.bone]) { soft.get(b.bone).add(b); th.add(Math.min(b.h[0], Math.min(b.h[1], b.h[2]))); }
            th.sort(null); k = th.isEmpty() ? 1 : Noise.clamp(0.75f * th.get(th.size() / 2), 0.5f, 5f);
            Vector3f j = new Vector3f();
            for (int c = 1; c < rig.n; c++) {
                if (soft.get(c).isEmpty()) continue;
                int p = rig.parent.get(c); while (p >= 0 && soft.get(p).isEmpty()) p = rig.parent.get(p);
                if (p < 0) p = touching(c);   // legs hanging from an empty root still belong to the hips
                if (p < 0) continue;
                rig.bind.get(c).transformPosition(j.set(0, 0, 0));
                Rig.Box big = soft.get(c).get(0); for (Rig.Box b : soft.get(c)) if (b.h[0] * b.h[1] * b.h[2] > big.h[0] * big.h[1] * big.h[2]) big = b;
                float s = 0; for (int a = 0; a < 3; a++) if (a != big.longAxis) s += big.h[a] * big.h[a];
                float r = 1.35f * (float) Math.sqrt(s);
                for (int d = 0; d < 2; d++) { Link l = new Link(); l.bone = d == 0 ? p : c; l.x = j.x; l.y = j.y; l.z = j.z; l.r = r; if (links.get(d == 0 ? c : p).size() < 30) links.get(d == 0 ? c : p).add(l); }
            }
        }

        /** the bone whose volume reaches closest to the joint of c, -1 = free floating */
        int touching(int c) {
            Vector3f j = rig.bind.get(c).transformPosition(new Vector3f()), p = new Vector3f(); int best = -1; float bd = 1.6f;
            for (int o = 0; o < rig.n; o++) {
                if (soft.get(o).isEmpty()) continue; boolean below = false; for (int u = o; u >= 0; u = rig.parent.get(u)) below |= u == c; if (below || o > c && touches(o, c)) continue;
                rig.inverse.get(o).transformPosition(p.set(j)); for (Rig.Box b : soft.get(o)) { float d = b.sdf(p.x, p.y, p.z); if (d < bd) { bd = d; best = o; } }
            }
            return best;
        }
        /** both hang free and o comes later: it will link itself to c */
        boolean touches(int o, int c) { int p = rig.parent.get(o); while (p >= 0 && soft.get(p).isEmpty()) p = rig.parent.get(p); return p < 0 && !rig.paths.get(o).toLowerCase().matches(".*(body|torso|chest|abdomen|thorax|trunk).*"); }

        SkinMesh run() {
            for (int b = 0; b < rig.n; b++) {
                vRange[b] = first.n; qRange[b] = quads.n / 4;
                if (hidden[b]) continue;
                begin(b);
                if (!soft.get(b).isEmpty()) skin(b);
                for (Rig.Box x : rig.boxes) if (x.bone == b) { prim = x; if (x.hand != 0) { if (x.claws.stream().allMatch(c -> hidden[c])) fingers(x); } else if (x.kind != Rig.Kind.ORGANIC) solid(x); }
            }
            vRange[rig.n] = first.n; qRange[rig.n] = quads.n / 4;
            SkinMesh m = new SkinMesh(); m.nv = first.n; m.nq = quads.n / 4; first.add(ibone.n);
            m.first = first.done(); m.ibone = ibone.done(); m.data = data.done(); m.ao = ao.done(); m.quads = quads.done(); m.vRange = vRange; m.qRange = qRange;
            m.qbox = qbox.done(); m.qface = qface.done(); m.qpos = qpos.done(); m.qnor = qnor.done(); m.near = new int[rig.n][];
            for (int b = 0; b < rig.n; b++) { List<Link> l = links.get(b); int[] a = m.near[b] = new int[l.size() + 1]; a[0] = b; for (int i = 0; i < l.size(); i++) a[i + 1] = l.get(i).bone; }
            m.layout(rig, voxel);
            return m;
        }

        void begin(int b) {
            cur = b; nb = links.get(b);
            Integer[] o = new Integer[nb.size() + 1]; for (int i = 0; i < o.length; i++) o[i] = i;
            Arrays.sort(o, (p, q) -> Integer.compare(p == 0 ? b : nb.get(p - 1).bone, q == 0 ? b : nb.get(q - 1).bone));   // same blending order seen from either side of a joint
            order = new int[o.length]; for (int i = 0; i < o.length; i++) order[i] = o[i];
        }

        float boxes(int bone, float x, float y, float z) {
            Matrix4f t = rig.inverse.get(bone); float d = 1e6f;
            float px = t.m00() * x + t.m10() * y + t.m20() * z + t.m30(), py = t.m01() * x + t.m11() * y + t.m21() * z + t.m31(), pz = t.m02() * x + t.m12() * y + t.m22() * z + t.m32();
            for (Rig.Box b : soft.get(bone)) d = smin(d, b.sdf(px, py, pz));
            for (Rig.Blob b : rig.blobs.get(bone)) {
                float e = b.sdf(px, py, pz), q = 0.75f * Math.min(b.rx, Math.min(b.ry, b.rz)) + 0.15f, w;
                if (b.carve) { w = Math.max(q - Math.abs(-e - d), 0) / q; d = Math.max(d, -e) + w * w * q / 4; } else { w = Math.max(q - Math.abs(e - d), 0) / q; d = Math.min(d, e) - w * w * q / 4; }
            }
            return d;
        }
        float smin(float a, float b) { float h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * h * k / 6; }

        /** signed distance of the current bone's body including the stumps of its neighbours inside each joint sphere; dist[0] = own, dist[i + 1] = neighbour i */
        float field(float x, float y, float z) {
            dist[0] = boxes(cur, x, y, z);
            for (int i = 0; i < nb.size(); i++) {
                Link l = nb.get(i); float dx = x - l.x, dy = y - l.y, dz = z - l.z, s = (float) Math.sqrt(dx * dx + dy * dy + dz * dz) - l.r;
                dist[i + 1] = s > k * 1.5f ? 1e5f : Math.max(s, boxes(l.bone, x, y, z));
            }
            float f = 1e6f; for (int i : order) f = smin(f, dist[i]);
            return f + Noise.n3(x * 0.43f, y * 0.43f, z * 0.43f) * 0.09f * Math.min(k, 2f);
        }

        final Vector3f g = new Vector3f();
        void gradient(float x, float y, float z, float e) {
            float a = field(x + e, y - e, z - e), b = field(x - e, y - e, z + e), c = field(x - e, y + e, z - e), d = field(x + e, y + e, z + e);
            g.set(a - b - c + d, -a - b + c + d, -a + b - c + d);
            float l = g.length(); if (l < 1e-6f) g.set(0, -1, 0); else g.mul(1 / l);
        }

        void skin(int b) {
            float[] lo = {1e9f, 1e9f, 1e9f}, hi = {-1e9f, -1e9f, -1e9f}; float thin = 1e9f; Vector3f p = new Vector3f();
            for (Rig.Box x : soft.get(b)) {
                thin = Math.min(thin, 2 * Math.min(x.h[0], Math.min(x.h[1], x.h[2])));
                for (int c = 0; c < 8; c++) {
                    rig.bind.get(b).transformPosition(p.set(x.c[0] + ((c & 1) * 2 - 1) * x.h[0], x.c[1] + ((c >> 1 & 1) * 2 - 1) * x.h[1], x.c[2] + ((c >> 2) * 2 - 1) * x.h[2]));
                    for (int a = 0; a < 3; a++) { lo[a] = Math.min(lo[a], p.get(a)); hi[a] = Math.max(hi[a], p.get(a)); }
                }
            }
            for (Rig.Blob x : rig.blobs.get(b)) if (!x.carve) for (int c = 0; c < 8; c++) {
                rig.bind.get(b).transformPosition(p.set(x.x + ((c & 1) * 2 - 1) * x.rx, x.y + ((c >> 1 & 1) * 2 - 1) * x.ry, x.z + ((c >> 2) * 2 - 1) * x.rz)); for (int a = 0; a < 3; a++) { lo[a] = Math.min(lo[a], p.get(a)); hi[a] = Math.max(hi[a], p.get(a)); }
            }
            float h = voxel, fine = voxel > 2.5f * voxelFor(rig, 3600) ? 0.85f : 0.60f; while (h > fine * thin && h > voxel * 0.45f) h /= 2;   // far away thin limbs need not be round
            float m = k / 6 + 0.4f + h * 1.01f;
            int x0 = Noise.floor((lo[0] - m) / h), y0 = Noise.floor((lo[1] - m) / h), z0 = Noise.floor((lo[2] - m) / h);
            int nx = Noise.floor((hi[0] + m) / h) + 2 - x0, ny = Noise.floor((hi[1] + m) / h) + 2 - y0, nz = Noise.floor((hi[2] + m) / h) + 2 - z0;
            float[] val = new float[nx * ny * nz];
            for (int z = 0; z < nz; z++) for (int y = 0; y < ny; y++) for (int x = 0; x < nx; x++) val[(z * ny + y) * nx + x] = field((x + x0) * h, (y + y0) * h, (z + z0) * h);
            int[] cell = new int[val.length]; Arrays.fill(cell, -1);
            float[] tmp = new float[1024 * 3]; int nt = 0;
            for (int z = 0; z < nz - 1; z++) for (int y = 0; y < ny - 1; y++) for (int x = 0; x < nx - 1; x++) {
                int i = (z * ny + y) * nx + x, mask = 0;
                for (int c = 0; c < 8; c++) if (val[i + (c & 1) + (c >> 1 & 1) * nx + (c >> 2) * nx * ny] < 0) mask |= 1 << c;
                if (mask == 0 || mask == 255) continue;
                float sx = 0, sy = 0, sz = 0; int cnt = 0;
                for (int c = 0; c < 8; c++) for (int a = 0; a < 3; a++) {
                    int d = c | 1 << a; if (d == c || (mask >> c & 1) == (mask >> d & 1)) continue;
                    float v0 = val[i + (c & 1) + (c >> 1 & 1) * nx + (c >> 2) * nx * ny], v1 = val[i + (d & 1) + (d >> 1 & 1) * nx + (d >> 2) * nx * ny], t = v0 / (v0 - v1);
                    sx += (c & 1) + (a == 0 ? t : 0); sy += (c >> 1 & 1) + (a == 1 ? t : 0); sz += (c >> 2) + (a == 2 ? t : 0); cnt++;
                }
                float px = (x + x0 + sx / cnt) * h, py = (y + y0 + sy / cnt) * h, pz = (z + z0 + sz / cnt) * h;
                for (int it = 0; it < 2; it++) { float f = field(px, py, pz); gradient(px, py, pz, h * 0.2f); f = Noise.clamp(f, -h * 0.5f, h * 0.5f); px -= g.x * f; py -= g.y * f; pz -= g.z * f; }
                if (nt * 3 + 3 > tmp.length) tmp = Arrays.copyOf(tmp, tmp.length * 2);
                tmp[nt * 3] = px; tmp[nt * 3 + 1] = py; tmp[nt * 3 + 2] = pz; cell[i] = nt++;
            }
            made = new int[nt]; Arrays.fill(made, -1);
            int[] st = {1, nx, nx * ny}; int[] q = new int[4];
            for (int z = 1; z < nz - 1; z++) for (int y = 1; y < ny - 1; y++) for (int x = 1; x < nx - 1; x++) {
                int i = (z * ny + y) * nx + x; boolean in = val[i] < 0;
                for (int a = 0; a < 3; a++) {
                    if (in == val[i + st[a]] < 0) continue;
                    int u = st[(a + 1) % 3], v = st[(a + 2) % 3];
                    q[0] = cell[i]; q[1] = cell[i - u]; q[2] = cell[i - u - v]; q[3] = cell[i - v];
                    if (q[0] < 0 || q[1] < 0 || q[2] < 0 || q[3] < 0) continue;
                    if (!in) { int t = q[1]; q[1] = q[3]; q[3] = t; }
                    float cx = 0, cy = 0, cz = 0; for (int c : q) { cx += tmp[c * 3] / 4; cy += tmp[c * 3 + 1] / 4; cz += tmp[c * 3 + 2] / 4; }
                    field(cx, cy, cz);
                    // a bone keeps a margin of the surface its neighbour owns, tucked underneath: closes the cracks that skinning and LOD would open
                    boolean mine = true; for (int j = 0; j < nb.size() && mine; j++) mine = dist[0] < dist[j + 1] + Math.max(1.4f * h, 0.45f * k);
                    if (!mine) continue;
                    for (int c = 0; c < 4; c++) if (made[q[c]] < 0) made[q[c]] = vertex(tmp[q[c] * 3], tmp[q[c] * 3 + 1], tmp[q[c] * 3 + 2], h);
                    texture(b, cx, cy, cz, q, tmp);
                    for (int c : q) quads.add(made[c]);
                }
            }
        }

        /** remember where the quad lies in the rest pose: the baker paints it from there */
        void texture(int b, float cx, float cy, float cz, int[] q, float[] pos) {
            Vector3f p = new Vector3f(); boolean face = false;
            if (rig.skull != null && rig.skull.bone == b) { rig.inverse.get(b).transformPosition(p.set(cx, cy, cz)); face = p.z < rig.skull.c[2] - 0.45f * rig.skull.h[2] && Math.abs(rig.skull.sdf(p.x, p.y, p.z)) < 0.8f; }
            qbox.add(-1); qface.add(face ? 4 : 0);
            for (int c : q) { for (int a = 0; a < 3; a++) { qpos.add(pos[c * 3 + a]); qnor.add(vnor.a[made(c) * 3 + a]); } }
        }
        int[] made; int made(int c) { return made[c]; }

        int vertex(float x, float y, float z, float h) {
            gradient(x, y, z, h * 0.35f); float gx = g.x, gy = g.y, gz = g.z, occ = 0;
            for (int s = 0; s < 3; s++) { float d = (s == 0 ? 0.7f : s == 1 ? 1.6f : 3.4f) * Math.min(1.6f, 0.5f + k * 0.4f), f = field(x + gx * d, y + gy * d, z + gz * d); occ += Math.max(0, d - f) / d * (s == 0 ? 0.45f : s == 1 ? 0.35f : 0.25f); }
            field(x, y, z); float over = 0; for (int j = 0; j < nb.size(); j++) over = Math.max(over, dist[0] - dist[j + 1]);
            if (over > 0) { over = Math.min(0.40f * over, 0.6f * k); x -= gx * over; y -= gy * over; z -= gz * over; }
            int id = first.n; first.add(ibone.n); ao.add(Noise.clamp(1 - occ * 1.1f, 0.42f, 1f)); vnor.add(gx); vnor.add(gy); vnor.add(gz);
            float[] w = new float[nb.size() + 1]; float sum = w[0] = 1;
            for (int j = 0; j < nb.size(); j++) { Link l = nb.get(j); w[j + 1] = Noise.smooth(0, 1, 1 - (dist[j + 1] - dist[0]) / (0.6f * l.r)); if (w[j + 1] < 0.01f) w[j + 1] = 0; sum += w[j + 1]; }
            for (int j = 0; j < w.length; j++) if (w[j] > 0) influence(j == 0 ? cur : nb.get(j - 1).bone, w[j] / sum, x, y, z, gx, gy, gz);
            return id;
        }

        void influence(int bone, float w, float x, float y, float z, float nx, float ny, float nz) {
            Vector3f p = rig.inverse.get(bone).transformPosition(new Vector3f(x, y, z)), n = rig.inverse.get(bone).transformDirection(new Vector3f(nx, ny, nz));
            ibone.add(bone); data.add(p.x / 16); data.add(p.y / 16); data.add(p.z / 16); data.add(n.x); data.add(n.y); data.add(n.z); data.add(w);
        }

        // ---- crisp primitives, in bone-local pixels
        float ox, oy, oz;
        int local(float x, float y, float z, float nx, float ny, float nz) {
            int id = first.n; first.add(ibone.n); ao.add(1f); vnor.add(0); vnor.add(0); vnor.add(0);
            ibone.add(cur); data.add((x + ox) / 16); data.add((y + oy) / 16); data.add((z + oz) / 16);
            float l = (float) Math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9f; data.add(nx / l); data.add(ny / l); data.add(nz / l); data.add(1f);
            return id;
        }
        void quad(Rig.Face f, int[] v, float[][] p) {
            if (f == null) return;
            qbox.add(rig.boxes.indexOf(prim)); int k = 0; while (prim.faces[k] != f) k++; qface.add(k);
            for (int i = 0; i < 4; i++) { quads.add(v[i]); for (int a = 0; a < 3; a++) { qpos.add(p[i][a]); qnor.add(0); } }
        }

        /** small details painted for a flat box side would hover over the rounded body: sink them back onto it */
        void settle(Rig.Box b) {
            ox = oy = oz = 0;
            if (soft.get(cur).isEmpty() || Math.max(b.size(0), Math.max(b.size(1), b.size(2))) > 9 || Rig.MACHINE.matcher(b.name).matches()) return;
            Matrix4f m = rig.bind.get(cur); Vector3f p = new Vector3f(); float min = 1e9f;
            for (int c = 0; c < 8; c++) { m.transformPosition(p.set((c & 1) == 0 ? b.lo[0] : b.hi[0], (c & 2) == 0 ? b.lo[1] : b.hi[1], (c & 4) == 0 ? b.lo[2] : b.hi[2])); min = Math.min(min, field(p.x, p.y, p.z)); }
            if (min < -0.1f || min > 2.5f) return;
            m.transformPosition(p.set((b.lo[0] + b.hi[0]) / 2, (b.lo[1] + b.hi[1]) / 2, (b.lo[2] + b.hi[2]) / 2)); gradient(p.x, p.y, p.z, 0.3f);
            rig.inverse.get(cur).transformDirection(g).mul(-(min + 0.3f)); ox = g.x; oy = g.y; oz = g.z;
        }

        void solid(Rig.Box b) {
            if (b.kind == Rig.Kind.BOX || b.kind == Rig.Kind.TUBE || b.kind == Rig.Kind.BEVEL && !Rig.MACHINE.matcher(b.name).matches()) settle(b); else ox = oy = oz = 0;
            switch (b.kind) { case TUBE -> tube(b); case DISC -> disc(b); case BEVEL -> bevel(b); case CLOTH -> sheet(b, false); case FIN -> sheet(b, true); default -> box(b); }
        }

        void box(Rig.Box b) {
            for (Rig.Face f : b.faces) {
                if (f == null) continue;
                int a = f.axis, u = (a + 1) % 3, w = (a + 2) % 3; int[] v = new int[4]; float[][] p = new float[4][3];
                for (int i = 0; i < 4; i++) {
                    p[i][a] = f.sign > 0 ? b.hi[a] : b.lo[a]; p[i][u] = i == 1 || i == 2 ? b.hi[u] : b.lo[u]; p[i][w] = i >= 2 ? b.hi[w] : b.lo[w];
                    v[i] = local(p[i][0], p[i][1], p[i][2], a == 0 ? f.sign : 0, a == 1 ? f.sign : 0, a == 2 ? f.sign : 0);
                }
                quad(f, v, p);
            }
        }

        void bevel(Rig.Box b) {
            for (Rig.Face f : b.faces) {
                if (f == null) continue;
                int a = f.axis, u = (a + 1) % 3, w = (a + 2) % 3; int[][] id = new int[4][4]; float[][][] p = new float[4][4][3];
                for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) {
                    float[] in = new float[3], off = new float[3], flat = p[i][j];
                    in[a] = f.sign > 0 ? b.hi[a] - b.r : b.lo[a] + b.r; off[a] = f.sign;
                    in[u] = i < 2 ? b.lo[u] + b.r : b.hi[u] - b.r; off[u] = i == 0 ? -1 : i == 3 ? 1 : 0;
                    in[w] = j < 2 ? b.lo[w] + b.r : b.hi[w] - b.r; off[w] = j == 0 ? -1 : j == 3 ? 1 : 0;
                    float l = b.r / (float) Math.sqrt(off[0] * off[0] + off[1] * off[1] + off[2] * off[2]);
                    for (int c = 0; c < 3; c++) flat[c] = in[c] + off[c] * b.r;
                    id[i][j] = local(in[0] + off[0] * l, in[1] + off[1] * l, in[2] + off[2] * l, off[0], off[1], off[2]);
                }
                for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) quad(f, new int[]{id[i][j], id[i + 1][j], id[i + 1][j + 1], id[i][j + 1]}, new float[][]{p[i][j], p[i + 1][j], p[i + 1][j + 1], p[i][j + 1]});
            }
        }

        void tube(Rig.Box b) {
            int a = b.longAxis, u = (a + 1) % 3, w = (a + 2) % 3, n = 6; boolean point = b.r < 0.5f; int rings = point ? 4 : 2;
            float cu = (b.lo[u] + b.hi[u]) / 2, cw = (b.lo[w] + b.hi[w]) / 2, hu = b.size(u) / 2 * 1.06f, hw = b.size(w) / 2 * 1.06f;
            int[][] id = new int[rings][n]; float[][][] p = new float[rings][n][3];
            for (int r = 0; r < rings; r++) for (int i = 0; i < n; i++) {
                float t = r / (rings - 1f), s = point ? 1.08f - 1.0f * t * t * 0.55f - 0.45f * t : 1f, an = (float) (Math.PI * 2 * (i + 0.5f) / n), co = (float) Math.cos(an), si = (float) Math.sin(an);
                float root = point ? Math.min(1f, b.size(a) * 0.2f) : 0; float[] q = p[r][i]; q[a] = b.farEnd > 0 ? Noise.lerp(b.lo[a] - root, b.hi[a], t) : Noise.lerp(b.hi[a] + root, b.lo[a], t); q[u] = cu + hu * co; q[w] = cw + hw * si;
                float[] v = new float[3], nn = new float[3]; v[a] = q[a]; v[u] = cu + hu * co * s; v[w] = cw + hw * si * s; nn[u] = co / Math.max(hu, .1f); nn[w] = si / Math.max(hw, .1f); nn[a] = point ? b.farEnd * 0.5f : 0;
                id[r][i] = local(v[0], v[1], v[2], nn[0], nn[1], nn[2]);
            }
            for (int r = 0; r < rings - 1; r++) for (int i = 0; i < n; i++) {
                int j = (i + 1) % n; float[] mid = {0, 0, 0}; for (int c = 0; c < 3; c++) mid[c] = (p[r][i][c] + p[r][j][c]) / 2; mid[a] = (b.lo[a] + b.hi[a]) / 2;
                quad(b.faceAt(mid[0], mid[1], mid[2]), new int[]{id[r][i], id[r][j], id[r + 1][j], id[r + 1][i]}, new float[][]{p[r][i], p[r][j], p[r + 1][j], p[r + 1][i]});
            }
            for (int e = 0; e < (point ? 1 : 2); e++) {
                int r = e == 0 ? 0 : rings - 1; Rig.Face f = b.faces[a * 2 + ((e == 0) == (b.farEnd > 0) ? 0 : 1)];
                for (int s = 0; s < 2; s++) { int[] k = {s * 3, s * 3 + 1, s * 3 + 2, (s * 3 + 3) % n}; quad(f, new int[]{id[r][k[0]], id[r][k[1]], id[r][k[2]], id[r][k[3]]}, new float[][]{p[r][k[0]], p[r][k[1]], p[r][k[2]], p[r][k[3]]}); }
            }
        }

        /** thin plates: cloth hangs in folds with an uneven hem, fins and membranes are lens shaped and taper outwards. Both sides, no visible rim. */
        void sheet(Rig.Box b, boolean fin) {
            int t = b.size(0) <= b.size(1) && b.size(0) <= b.size(2) ? 0 : b.size(1) <= b.size(2) ? 1 : 2, a, u;
            if (fin) { a = b.longAxis; u = 3 - t - a; } else { a = t == 1 ? 2 : 1; u = 3 - t - a; }   // a = away from where it is attached
            int far = Math.abs(b.hi[a]) >= Math.abs(b.lo[a]) ? 1 : -1, nu = fin ? 6 : Math.max(4, Math.min(12, Math.round(b.size(u)))), nv = fin ? 7 : Math.max(4, Math.min(9, Math.round(b.size(a) / 1.5f)));
            float hu = b.size(u) / 2, ht = b.size(t) / 2, cu = (b.lo[u] + b.hi[u]) / 2, ct = (b.lo[t] + b.hi[t]) / 2, len = b.size(a), ph = b.name.hashCode() % 17;
            for (int side = -1; side <= 1; side += 2) {
                int[][] id = new int[nu + 1][nv + 1]; float[][][] flat = new float[nu + 1][nv + 1][3], pos = new float[nu + 1][nv + 1][3];
                for (int i = 0; i <= nu; i++) for (int j = 0; j <= nv; j++) {
                    float x = i * 2f / nu - 1, y = j / (float) nv; float[] f = flat[i][j], p = pos[i][j];
                    f[a] = far > 0 ? b.lo[a] + len * y : b.hi[a] - len * y; f[u] = cu + hu * x; f[t] = side > 0 ? b.hi[t] : b.lo[t];
                    p[a] = f[a]; float thick, w;
                    if (fin) {
                        w = (1 - 0.62f * y * y) * (float) Math.sqrt(Math.max(0.03f, 1 - Math.pow(y, 6) * 0.95f)); thick = ht * (float) Math.sqrt(Math.max(0, 1 - x * x)) * (1.15f - 0.95f * y) + 0.04f;
                        p[u] = cu + hu * x * w + hu * 0.55f * y * y * (u == 2 ? 1 : 0); p[t] = ct + side * thick;
                    } else {
                        w = 1 + 0.07f * y; float fold = (float) (Math.sin(x * hu * 0.95f + ph) * 0.55 + Math.sin(x * hu * 0.41f + ph * 2) * 0.35) * Math.min(1.1f, 0.12f * len) * y * y;
                        thick = ht * (float) Math.sqrt(Math.max(0, 1 - Math.pow(x, 8))) * (1 - 0.45f * y);
                        p[u] = cu + hu * x * w; p[t] = ct + side * thick + fold; if (j == nv) p[a] += far * Noise.n3(x * hu * 0.9f, ph, 3) * 0.55f;
                    }
                }
                for (int i = 0; i <= nu; i++) for (int j = 0; j <= nv; j++) {
                    float[] l = pos[Math.max(0, i - 1)][j], r = pos[Math.min(nu, i + 1)][j], o = pos[i][Math.max(0, j - 1)], d = pos[i][Math.min(nv, j + 1)], p = pos[i][j];
                    float ax = r[0] - l[0], ay = r[1] - l[1], az = r[2] - l[2], bx = d[0] - o[0], by = d[1] - o[1], bz = d[2] - o[2], nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx, s = (t == 0 ? nx : t == 1 ? ny : nz) * side < 0 ? -1 : 1;
                    id[i][j] = local(p[0], p[1], p[2], nx * s, ny * s, nz * s);
                }
                Rig.Face f = b.faces[t * 2 + (side > 0 ? 1 : 0)]; if (f == null) f = b.faces[t * 2 + (side > 0 ? 0 : 1)];
                for (int i = 0; i < nu; i++) for (int j = 0; j < nv; j++) quad(f, new int[]{id[i][j], id[i + 1][j], id[i + 1][j + 1], id[i][j + 1]}, new float[][]{flat[i][j], flat[i + 1][j], flat[i + 1][j + 1], flat[i][j + 1]});
            }
        }

        /** four curled fingers and a thumb below the palm; hand == 2: a separate finger plate that already bends on its own bone */
        void fingers(Rig.Box b) {
            ox = oy = oz = 0; boolean plate = b.hand == 2; int in = plate ? 0 : b.hand, w = plate ? 0 : 2;   // w = axis the fingers are spread along
            float hw = b.size(w) / 2, len = b.size(1), y0 = plate ? b.lo[1] - b.size(1) * 0.5f : b.c[1] + b.h[1] * 0.72f;
            for (int i = 0; i < 5; i++) {
                boolean thumb = i == 4; float r = hw * (thumb ? 0.225f : 0.205f), l = plate ? len * (thumb ? 1.15f : 1.7f - 0.12f * Math.abs(i - 1.4f)) : len * (thumb ? 0.44f : new float[]{0.60f, 0.70f, 0.67f, 0.52f}[i]);
                float across = thumb ? -0.86f : -0.69f + 0.46f * i, bend = thumb ? 0.35f : 0.10f + 0.05f * i, lean = thumb ? -0.75f : (i - 1.5f) * 0.05f; int out = bind(b) > 0 ? 1 : -1;
                float x = plate ? b.c[0] + hw * across * -out : b.c[0] + (thumb ? in * b.size(0) * 0.15f : 0), y = thumb && !plate ? b.lo[1] + len * 0.24f : y0, z = plate ? b.c[2] : b.c[2] + hw * across; if (plate) { bend *= 0.3f; lean *= -out; }
                int n = 5; int[][] id = new int[5][n]; float[][][] p = new float[5][n][];
                for (int k = 0; k < 5; k++) {
                    float rr = r * (k == 4 ? 0.45f : 1 - 0.07f * k), sb = (float) Math.sin(bend), cb = (float) Math.cos(bend), sl = (float) Math.sin(lean), cl = (float) Math.cos(lean);
                    float dx = plate ? sl * cb : in * sb, dy = cb * cl, dz = plate ? -sb : sl * cb;
                    for (int q = 0; q < n; q++) {
                        double t = Math.PI * 2 * q / n; float co = (float) Math.cos(t), si = (float) Math.sin(t), px = x + co * rr, py = y - (co * dx + si * dz) * rr, pz = z + si * rr;
                        p[k][q] = new float[]{px, Math.min(py, b.hi[1] - 0.1f), pz};
                        id[k][q] = local(px, py, pz, co + (k == 4 ? dx : 0), -(co * dx + si * dz) + (k == 4 ? dy : 0), si + (k == 4 ? dz : 0));
                    }
                    float step = l * (k == 3 ? 0.10f : 0.30f); x += dx * step; y += dy * step; z += dz * step; bend += thumb ? 0.16f : plate ? 0.2f : 0.34f;
                }
                for (int k = 0; k < 4; k++) for (int q = 0; q < n; q++) {
                    int e = (q + 1) % n; double t = Math.PI * 2 * (q + 0.5) / n; Rig.Face f = Math.abs(Math.cos(t)) > 0.7 ? b.faces[Math.cos(t) > 0 ? 1 : 0] : b.faces[Math.sin(t) > 0 ? 5 : 4];
                    if (f == null) f = b.faceAt(0, 0, -9);
                    quad(f, new int[]{id[k][q], id[k][e], id[k + 1][e], id[k + 1][q]}, new float[][]{p[k][q], p[k][e], p[k + 1][e], p[k + 1][q]});
                }
            }
        }
        float bind(Rig.Box b) { return rig.bind.get(b.bone).m30(); }

        void disc(Rig.Box b) {
            int n = 20; float cx = (b.lo[0] + b.hi[0]) / 2, cz = (b.lo[2] + b.hi[2]) / 2, hx = b.size(0) / 2 * 1.04f, hz = b.size(2) / 2 * 1.04f;
            for (int s = 0; s < 2; s++) {
                float y = s == 0 ? b.lo[1] : b.hi[1], ny = s == 0 ? -1 : 1; Rig.Face f = b.faces[2 + s];
                int c = local(cx, y, cz, 0, ny, 0); int[] id = new int[n]; float[][] p = new float[n][];
                for (int i = 0; i < n; i++) { double an = Math.PI * 2 * i / n; float x = cx + hx * (float) Math.cos(an), z = cz + hz * (float) Math.sin(an); p[i] = new float[]{x, y, z}; id[i] = local(x, y + 0.35f * (float) Math.sin(an * 2 + 0.8) * 0.8f, z, (float) Math.cos(an) * 0.35f, ny, (float) Math.sin(an) * 0.35f); }
                for (int i = 0; i < n; i += 2) quad(f, new int[]{c, id[i], id[i + 1], id[(i + 2) % n]}, new float[][]{{cx, y, cz}, p[i], p[i + 1], p[(i + 2) % n]});
            }
            for (int i = 0; i < n; i++) {
                double a0 = Math.PI * 2 * i / n, a1 = Math.PI * 2 * (i + 1) / n; int[] v = new int[4]; float[][] p = new float[4][];
                for (int c = 0; c < 4; c++) { double an = c == 0 || c == 3 ? a0 : a1; float x = cx + hx * (float) Math.cos(an), y = c < 2 ? b.lo[1] : b.hi[1], z = cz + hz * (float) Math.sin(an); p[c] = new float[]{x, y, z}; v[c] = local(x, y + 0.35f * (float) Math.sin(an * 2 + 0.8) * 0.8f, z, (float) Math.cos(an), 0, (float) Math.sin(an)); }
                double am = (a0 + a1) / 2; float mx = cx + hx * (float) Math.cos(am), mz = cz + hz * (float) Math.sin(am);
                quad(Math.abs(mx - cx) / hx > Math.abs(mz - cz) / hz ? b.faces[mx > cx ? 1 : 0] : b.faces[mz > cz ? 5 : 4], v, p);
            }
        }
    }

    static final class IntList { int[] a = new int[4096]; int n; void add(int v) { if (n == a.length) a = Arrays.copyOf(a, n * 2); a[n++] = v; } int[] done() { return Arrays.copyOf(a, n); } }
    static final class FloatList { float[] a = new float[4096]; int n; void add(float v) { if (n == a.length) a = Arrays.copyOf(a, n * 2); a[n++] = v; } float[] done() { return Arrays.copyOf(a, n); } }
}
