package com.reevil.client.organic;

import net.minecraft.client.model.geom.ModelPart;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.*;

/**
 * The build of every single creature (assets/reevil/physique.txt, written by tools/physique.py): where its joints sit, how it stands, how thick each
 * limb is and which muscles, humps and bellies it has. Applied to the shared rigs, so all attack clips keep working on very different bodies.
 */
public final class Physique {
    private Physique() {}

    static final class Bone { float[] pose, girth; final List<float[]> blobs = new ArrayList<>(); }
    static final class Body { final Map<String, Bone> bones = new HashMap<>(); float egg = -1; boolean own; float[] gait; }
    private static final Map<String, Body> BODIES = load();
    private static final Set<ModelPart> POSED = Collections.newSetFromMap(new WeakHashMap<>());
    private static final float[] ONE = {1, 1, 1};

    static Body of(String creature) { return BODIES.get(creature.replace("_", "")); }
    /** {cadence, arms, legs, body, head, limp} factors on the shared walk cycle, or null */
    public static float[] gait(String creature) { Body b = of(creature); return b == null ? null : b.gait; }

    public static float[] girth(String creature, String path) { Body b = of(creature); return b == null ? ONE : girth(b, path); }

    /** girth of a bone; costume parts inherit it from the limb they are worn on */
    static float[] girth(Body b, String path) {
        for (String p = path; !p.isEmpty(); p = p.substring(0, p.lastIndexOf('/'))) { Bone o = b.bones.get(p); if (o != null && o.girth != null) return o.girth; }
        return ONE;
    }

    /** moves the joints of a freshly baked model into this creature's stance (once per model) */
    public static synchronized void pose(ModelPart root, String creature) {
        Body b = of(creature); if (b == null || !POSED.add(root)) return;
        Set<String> paths = new TreeSet<>(Comparator.comparingInt((String s) -> (int) s.chars().filter(c -> c == '/').count()).thenComparing(s -> s));
        root.visit(new com.mojang.blaze3d.vertex.PoseStack(), (pose, path, i, cube) -> { for (String p = path; !p.isEmpty(); p = p.substring(0, p.lastIndexOf('/'))) paths.add(p); });
        for (String path : paths) {
            ModelPart p = root; for (String s : path.substring(1).split("/")) p = p.getChild(s);
            float[] g = girth(b, path.substring(0, path.lastIndexOf('/'))); p.x *= g[0]; p.y *= g[1]; p.z *= g[2];
            Bone o = b.bones.get(path); if (o == null || o.pose == null) continue;
            p.x += o.pose[0]; p.y += o.pose[1]; p.z += o.pose[2]; p.xRot += o.pose[3]; p.yRot += o.pose[4]; p.zRot += o.pose[5];
        }
    }

    private static Map<String, Body> load() {
        Map<String, Body> all = new HashMap<>(); Body b = null;
        try (InputStream in = Physique.class.getResourceAsStream("/assets/reevil/physique.txt"); BufferedReader r = in == null ? null : new BufferedReader(new InputStreamReader(in, StandardCharsets.UTF_8))) {
            for (String l; r != null && (l = r.readLine()) != null; ) {
                String[] s = l.trim().split("\\s+"); if (s[0].isEmpty() || s[0].startsWith("#")) continue;
                float[] v = new float[s.length - 2]; for (int i = 0; i < v.length; i++) v[i] = Float.parseFloat(s[i + 2]);
                switch (s[0]) {
                    case "body" -> { all.put(s[1], b = new Body()); b.egg = v[0]; b.own = v[1] > 0; }
                    case "gait" -> b.gait = v;
                    case "pose" -> b.bones.computeIfAbsent(s[1], k -> new Bone()).pose = v;
                    case "girth" -> b.bones.computeIfAbsent(s[1], k -> new Bone()).girth = v;
                    case "blob" -> b.bones.computeIfAbsent(s[1], k -> new Bone()).blobs.add(v);
                    default -> throw new IllegalStateException("physique.txt: " + l);
                }
            }
        } catch (IOException e) { throw new UncheckedIOException(e); }
        return all;
    }
}
