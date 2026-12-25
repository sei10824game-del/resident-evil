package com.reevil.entity.quickmolded;

import com.reevil.entity.licker.LickerEntity;
import com.reevil.entity.ai.BioCombatGoal;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;

/** Quick Molded (RE7): lean Molded that scuttles on all fours, dodges and pounces. */
public class QuickMoldedEntity extends LickerEntity {
    public QuickMoldedEntity(EntityType<QuickMoldedEntity> type, Level level) { super(unchecked(type), level); xpReward = 10; }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static EntityType<LickerEntity> unchecked(EntityType<QuickMoldedEntity> t) { return (EntityType) t; }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
            .add(Attributes.MAX_HEALTH, 14.0).add(Attributes.MOVEMENT_SPEED, 0.408).add(Attributes.ATTACK_DAMAGE, 3.6).add(Attributes.FOLLOW_RANGE, 26);
    }

    /** it sees its prey, unlike the Licker whose four-legged rig it moves on */
    @Override
    protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this));
        goalSelector.addGoal(2, new BioCombatGoal(this, 1.0));
        goalSelector.addGoal(7, new WaterAvoidingRandomStrollGoal(this, 0.8));
        goalSelector.addGoal(8, new LookAtPlayerGoal(this, Player.class, 10f));
        goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        targetSelector.addGoal(1, new HurtByTargetGoal(this));
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    @Override protected boolean canBeta() { return false; }
    @Override protected boolean canCeiling() { return false; }
    @Override public String getTextureSuffix() { return ""; }
}
