package com.reevil.entity.brainsucker;

import com.reevil.entity.chimera.ChimeraEntity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;

/** Brain Sucker (RE3): two-headed relative of the Drain Deimos; claws left, right or both, grapples to feed and spits venom. */
public class BrainSuckerEntity extends ChimeraEntity {
    public BrainSuckerEntity(EntityType<BrainSuckerEntity> type, Level level) { super(unchecked(type), level); xpReward = 20; }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static EntityType<ChimeraEntity> unchecked(EntityType<BrainSuckerEntity> t) { return (EntityType) t; }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
            .add(Attributes.MAX_HEALTH, 40.0).add(Attributes.MOVEMENT_SPEED, 0.31).add(Attributes.ATTACK_DAMAGE, 6.0).add(Attributes.FOLLOW_RANGE, 28);
    }
}
