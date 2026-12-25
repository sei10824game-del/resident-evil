package com.reevil.entity.moreau;

import com.reevil.entity.mrx.MrXEntity;
import net.minecraftforge.common.ForgeMod;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;

/** Salvatore Moreau (RE8): hunchback in a ragged cloak and a crown of bone; loses control and swells into a bloated many-eyed fish that floods the ground with acid. */
public class MoreauEntity extends MrXEntity {
    public MoreauEntity(EntityType<MoreauEntity> type, Level level) { super(unchecked(type), level); xpReward = 200; }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static EntityType<MrXEntity> unchecked(EntityType<MoreauEntity> t) { return (EntityType) t; }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
            .add(Attributes.MAX_HEALTH, 320.0).add(Attributes.MOVEMENT_SPEED, 0.27).add(Attributes.ATTACK_DAMAGE, 10.0).add(Attributes.FOLLOW_RANGE, 40).add(Attributes.KNOCKBACK_RESISTANCE, 0.9).add(Attributes.ARMOR, 4.0).add(ForgeMod.SWIM_SPEED.get(), 2.5);
    }
    @Override protected boolean canTransform() { return false; }
    @Override public String getTextureSuffix() { return ""; }
    @Override public boolean canBreatheUnderwater() { return true; }
}
