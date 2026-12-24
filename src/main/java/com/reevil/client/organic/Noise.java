package com.reevil.client.organic;

/** Small deterministic value / cell noise used by the mesh and material builders (thread safe, no state). */
final class Noise {
    private Noise() {}

    static float hash(int x, int y, int z) {
        int h = x * 374761393 + y * 668265263 + z * 1274126177;
        h = (h ^ (h >>> 13)) * 1103515245;
        return ((h ^ (h >>> 16)) & 0xffff) / 65535f;
    }

    /** smooth value noise, -1..1 */
    static float n3(float x, float y, float z) {
        int ix = floor(x), iy = floor(y), iz = floor(z);
        float fx = x - ix, fy = y - iy, fz = z - iz;
        fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); fz = fz * fz * (3 - 2 * fz);
        float a = lerp(hash(ix, iy, iz), hash(ix + 1, iy, iz), fx), b = lerp(hash(ix, iy + 1, iz), hash(ix + 1, iy + 1, iz), fx);
        float c = lerp(hash(ix, iy, iz + 1), hash(ix + 1, iy, iz + 1), fx), d = lerp(hash(ix, iy + 1, iz + 1), hash(ix + 1, iy + 1, iz + 1), fx);
        return lerp(lerp(a, b, fy), lerp(c, d, fy), fz) * 2 - 1;
    }

    /** 3 octaves, about -1..1 */
    static float fbm(float x, float y, float z) {
        return n3(x, y, z) * 0.57f + n3(x * 2.03f + 11, y * 2.03f + 5, z * 2.03f + 7) * 0.29f + n3(x * 4.1f + 3, y * 4.1f + 17, z * 4.1f + 1) * 0.14f;
    }

    /** ridged: 1 on thin winding lines, falling to 0 */
    static float ridge(float x, float y, float z) { float r = 1 - Math.abs(n3(x, y, z)); return r * r; }

    /** cellular noise: {distance to the nearest cell centre, distance to the cell border, cell id 0..1} */
    static void cell(float x, float y, float z, float[] out) {
        int ix = floor(x), iy = floor(y), iz = floor(z);
        float d1 = 9, d2 = 9, id = 0;
        for (int k = -1; k <= 1; k++) for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
            int cx = ix + i, cy = iy + j, cz = iz + k;
            float px = cx + 0.15f + 0.7f * hash(cx, cy, cz) - x, py = cy + 0.15f + 0.7f * hash(cy, cz, cx + 57) - y, pz = cz + 0.15f + 0.7f * hash(cz, cx, cy + 113) - z;
            float d = px * px + py * py + pz * pz;
            if (d < d1) { d2 = d1; d1 = d; id = hash(cx + 7, cy + 3, cz + 5); } else if (d < d2) d2 = d;
        }
        d1 = (float) Math.sqrt(d1); d2 = (float) Math.sqrt(d2);
        out[0] = d1; out[1] = d2 - d1; out[2] = id;
    }

    static int floor(float v) { int i = (int) v; return v < i ? i - 1 : i; }
    static float lerp(float a, float b, float t) { return a + (b - a) * t; }
    static float clamp(float v, float lo, float hi) { return v < lo ? lo : Math.min(v, hi); }
    static float smooth(float a, float b, float v) { float t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
}
