package com.reevil.entity.simmons;

import com.reevil.entity.saddler.SaddlerEntity;
import com.reevil.entity.AttackMove;
import java.util.List;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;

/** Derek Simmons (RE6): form 0 the man, 1 the Centaur, 2 the Giganotosaurus, 3 the Mega Fly; each form fights with its own moves (CanonMoves table). */
public class SimmonsEntity extends SaddlerEntity {
    public SimmonsEntity(EntityType<SimmonsEntity> type, Level level) { super(unchecked(type), level); xpReward = 250; }

    @Override protected boolean shouldMutate() { return getForm() < 3 && getHealth() / getMaxHealth() < 0.8f - 0.25f * getForm(); }
    @Override public List<AttackMove> moves() { return getForm() == 0 ? super.moves() : BODY; }
    private static final List<AttackMove> BODY = List.of(new AttackMove(PUNCH, "claw", 26, new int[]{12}, 0, 3.5, 14, 4).dmg(11f).kb(1.4).face(12));

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static EntityType<SaddlerEntity> unchecked(EntityType<SimmonsEntity> t) { return (EntityType) t; }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
            .add(Attributes.MAX_HEALTH, 380.0).add(Attributes.MOVEMENT_SPEED, 0.27).add(Attributes.ATTACK_DAMAGE, 10.0).add(Attributes.FOLLOW_RANGE, 48).add(Attributes.KNOCKBACK_RESISTANCE, 0.85).add(Attributes.ARMOR, 6.0);
    }
}
