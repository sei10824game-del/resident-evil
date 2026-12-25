package com.reevil;

import net.minecraftforge.common.ForgeConfigSpec;

/** config/reevil-common.toml */
public final class ReConfig {
    public static final ForgeConfigSpec SPEC;
    public static final ForgeConfigSpec.BooleanValue FACTIONS, RETARGET, DROPS, DEMOLITION;
    public static final ForgeConfigSpec.DoubleValue DAMAGE_SCALE;
    /** config/reevil-client.toml */
    public static final ForgeConfigSpec CLIENT;
    public static final ForgeConfigSpec.BooleanValue ORGANIC, HD_SHADER, BLOOD, TRAILS;
    public static final ForgeConfigSpec.DoubleValue DETAIL, SHAKE;
    static {
        ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
        FACTIONS = b.comment("Creatures of different games / vanilla mobs fight each other. false = they only hunt players.").define("factionHostility", true);
        RETARGET = b.comment("Creatures switch to the nearest/most dangerous enemy instead of chasing a far target.").define("smartRetarget", true);
        DROPS = b.comment("Creatures drop loot scaled by their toughness.").define("drops", true);
        DEMOLITION = b.comment("Giants and transformed bosses crush the blocks they touch (also needs the game rule mobGriefing).").define("giantsBreakBlocks", true);
        DAMAGE_SCALE = b.comment("Multiplier for all creature melee damage.").defineInRange("damageScale", 1.0, 0.1, 5.0);
        SPEC = b.build();
        ForgeConfigSpec.Builder c = new ForgeConfigSpec.Builder();
        ORGANIC = c.comment("Smooth skinned bodies and HD materials. false = classic cube models.").define("organicBodies", true);
        HD_SHADER = c.comment("Per-pixel lit creature shader (skin relief, wet highlights, glowing eyes, wounds). Switched off by itself while an Oculus shader pack is active.").define("creatureShader", true);
        DETAIL = c.comment("Distance multiplier for the detailed bodies; lower = faster.").defineInRange("detailDistance", 1.0, 0.1, 4.0);
        BLOOD = c.comment("Blood droplets and stains.").define("blood", true);
        TRAILS = c.comment("Motion trails of claws and weapons.").define("attackTrails", true);
        SHAKE = c.comment("Camera shake from heavy steps and impacts (0 = off).").defineInRange("cameraShake", 1.0, 0.0, 2.0);
        CLIENT = c.build();
    }
    private ReConfig() {}
}
