package com.reevil.entity.uroboros;

import com.reevil.entity.mrx.MrXEntity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;

/** Uroboros Mkono (RE5): a host swallowed by a hulking mass of black tentacles with one enormous arm; only fire and its glowing cysts hurt it. */
public class UroborosEntity extends MrXEntity {
    public UroborosEntity(EntityType<UroborosEntity> type, Level level) { super(unchecked(type), level); xpReward = 300; }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static EntityType<MrXEntity> unchecked(EntityType<UroborosEntity> t) { return (EntityType) t; }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
            .add(Attributes.MAX_HEALTH, 450.0).add(Attributes.MOVEMENT_SPEED, 0.24).add(Attributes.ATTACK_DAMAGE, 11.0).add(Attributes.FOLLOW_RANGE, 36).add(Attributes.KNOCKBACK_RESISTANCE, 1.0).add(Attributes.ARMOR, 4.0);
    }
    @Override protected boolean canTransform() { return false; }
    @Override public String getTextureSuffix() { return ""; }
}
