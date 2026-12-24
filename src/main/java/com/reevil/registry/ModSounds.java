package com.reevil.registry;

import com.reevil.ReEvilMod;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

import java.util.HashMap;
import java.util.Map;

/** Creature voices: six synthesised archetypes x (ambient, hurt, death, attack), see tools/synth_sounds.py and assets/reevil/sounds.json. */
public final class ModSounds {
    public static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(ForgeRegistries.SOUND_EVENTS, ReEvilMod.MODID);
    public static final String[] KINDS = {"ambient", "hurt", "death", "attack"};
    private static final Map<String, RegistryObject<SoundEvent>> EVENTS = new HashMap<>();

    static {
        for (String a : new String[]{"groan", "growl", "hiss", "roar", "screech", "squelch", "insect", "metal", "human", "witch"})
            for (String k : KINDS) {
                String id = "voice." + a + "." + k;
                EVENTS.put(a + "." + k, SOUNDS.register(id, () -> SoundEvent.createVariableRangeEvent(new ResourceLocation(ReEvilMod.MODID, id))));
            }
    }

    public static final RegistryObject<SoundEvent> IMPACT = SOUNDS.register("misc.impact", () -> SoundEvent.createVariableRangeEvent(new ResourceLocation(ReEvilMod.MODID, "misc.impact")));
    public static final RegistryObject<SoundEvent> STEP = SOUNDS.register("misc.step", () -> SoundEvent.createVariableRangeEvent(new ResourceLocation(ReEvilMod.MODID, "misc.step")));

    public static final RegistryObject<SoundEvent> SWING = SOUNDS.register("misc.swing", () -> SoundEvent.createVariableRangeEvent(new ResourceLocation(ReEvilMod.MODID, "misc.swing")));

    private static final Map<String, String> VOICE = new HashMap<>();
    static {
        voice("groan", "zombie", "pale_head", "regenerador", "iron_maiden", "fat_molded", "molded", "arm_molded", "blade_molded", "quick_molded", "molded_eyeless", "molded_fang", "lisa_trevor", "ndesu");
        voice("growl", "cerberus", "colmillos", "adjule", "lycan", "urias", "hunter", "hunter_beta", "chimera", "crimson_head", "alligator", "napad", "verdugo");
        voice("hiss", "licker", "hunter_gamma", "yawn", "garrador");
        voice("insect", "giant_spider", "small_spider", "web_spinner", "larva", "bug_adult", "bug_large", "bug_larva", "bug_small", "giant_moth", "novistador", "kipepeo", "drain_deimos", "insect_nest", "reaper");
        voice("screech", "crow", "brain_sucker");
        voice("squelch", "plant42", "ivy", "salazar", "uroboros", "haos", "grave_digger", "neptune", "del_lago", "moreau", "gnezdo");
        voice("metal", "armadura", "soldat", "sturm");
        voice("human", "ganado", "majini", "chainsaw_majini", "gatling_majini", "zealot", "javo", "jack_baker", "heisenberg", "wesker", "krauser", "saddler", "simmons", "jill", "mia");
        voice("witch", "daughter", "dimitrescu", "marguerite", "miranda", "eveline");
    }
    private static void voice(String archetype, String... ids) { for (String id : ids) VOICE.put(id, archetype); }

    /** voice family of a creature; remake variants sound like their originals, everything big and unlisted roars */
    public static String archetype(String entityId) { return VOICE.getOrDefault(entityId.replaceFirst("^re[1-4]r_", ""), "roar"); }

    public static SoundEvent get(String entityId, String kind) { return EVENTS.get(archetype(entityId) + "." + kind).get(); }

    private ModSounds() {}
}
