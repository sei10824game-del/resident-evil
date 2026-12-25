package com.reevil.entity.huntergamma;

import com.reevil.entity.hunter.HunterEntity;
import net.minecraftforge.common.ForgeMod;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;

/** Hunter Gamma (RE3): squat amphibian Hunter with moist translucent skin and an enormous toothless maw that swallows people whole; no tongue. Fire is its weakness. */
public class HunterGammaEntity extends HunterEntity {
    public HunterGammaEntity(EntityType<HunterGammaEntity> type, Level level) { super(unchecked(type), level); xpReward = 22; }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static EntityType<HunterEntity> unchecked(EntityType<HunterGammaEntity> t) { return (EntityType) t; }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
            .add(Attributes.MAX_HEALTH, 70.0).add(Attributes.MOVEMENT_SPEED, 0.3).add(Attributes.ATTACK_DAMAGE, 6.0).add(Attributes.FOLLOW_RANGE, 28).add(Attributes.ARMOR, 3.0).add(ForgeMod.SWIM_SPEED.get(), 2.0);
    }

    @Override protected boolean canEnrage() { return false; }
    @Override protected boolean acrobatic() { return false; }
    @Override public String getTextureSuffix() { return ""; }
    @Override public boolean canBreatheUnderwater() { return true; }
}
