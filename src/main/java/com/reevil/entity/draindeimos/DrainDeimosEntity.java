package com.reevil.entity.draindeimos;

import com.reevil.entity.chimera.ChimeraEntity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;

/** Drain Deimos (RE3): giant mutated flea. Wingless; crawls over walls and ceilings on long legs, rakes with sickle claws, grabs and drains its prey and plants its eggs. */
public class DrainDeimosEntity extends ChimeraEntity {
    public DrainDeimosEntity(EntityType<DrainDeimosEntity> type, Level level) { super(unchecked(type), level); xpReward = 20; }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static EntityType<ChimeraEntity> unchecked(EntityType<DrainDeimosEntity> t) { return (EntityType) t; }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
            .add(Attributes.MAX_HEALTH, 44.0).add(Attributes.MOVEMENT_SPEED, 0.33).add(Attributes.ATTACK_DAMAGE, 7.0).add(Attributes.FOLLOW_RANGE, 30);
    }
}
