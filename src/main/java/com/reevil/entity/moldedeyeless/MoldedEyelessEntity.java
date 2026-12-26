package com.reevil.entity.moldedeyeless;

import com.reevil.entity.ganado.GanadoEntity;
import com.reevil.entity.AttackMove;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;

/** RE7 Molded without eyes; hunts by sound. */
public class MoldedEyelessEntity extends GanadoEntity {
    public MoldedEyelessEntity(EntityType<MoldedEyelessEntity> type, Level level) { super(unchecked(type), level); xpReward = 60; }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static EntityType<GanadoEntity> unchecked(EntityType<MoldedEyelessEntity> t) { return (EntityType) t; }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
            .add(Attributes.MAX_HEALTH, 30.8).add(Attributes.MOVEMENT_SPEED, 0.259).add(Attributes.ATTACK_DAMAGE, 4.6).add(Attributes.FOLLOW_RANGE, 26);
    }

    @Override protected boolean canBurst() { return false; }
    @Override protected int defaultWeapon() { return W_NONE; }
    @Override public boolean hasHat() { return false; }
    @Override public String getTextureSuffix() { return getForm() == 0 ? "" : "_plaga"; }
}
