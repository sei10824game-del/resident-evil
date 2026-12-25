package com.reevil.entity.novistador;

import com.reevil.entity.chimera.ChimeraEntity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;

/** Novistador (RE4): man-sized upright insect with clawed arms and short wings; optical camouflage, wall crawling, acid vomit and leaping kicks. */
public class NovistadorEntity extends ChimeraEntity {
    public NovistadorEntity(EntityType<NovistadorEntity> type, Level level) { super(unchecked(type), level); xpReward = 20; }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static EntityType<ChimeraEntity> unchecked(EntityType<NovistadorEntity> t) { return (EntityType) t; }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
            .add(Attributes.MAX_HEALTH, 40.0).add(Attributes.MOVEMENT_SPEED, 0.32).add(Attributes.ATTACK_DAMAGE, 6.0).add(Attributes.FOLLOW_RANGE, 30);
    }

    /** Invisible except for the instant it strikes or is struck. */
    @Override
    public void aiStep() {
        super.aiStep();
        if (level().isClientSide) return;
        setInvisible(isAlive() && !isMoving() && hurtTime <= 0);
    }
}
