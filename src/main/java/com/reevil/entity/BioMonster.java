package com.reevil.entity;

import com.reevil.entity.ai.BioCombatGoal;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import com.reevil.registry.ModSounds;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/**
 * Base for all Resident Evil creatures.
 *  - moves(): list of AttackMove, each with an id the client model maps to an AnimClip.
 *  - getForm()/setForm(): synced int for transformations (client reads it for model/texture switch).
 *  - hooks: onMoveStart / onMoveTick / onMoveHit / onMoveEnd for lunges, projectiles, status effects etc.
 */
public abstract class BioMonster extends Monster {
    private static final EntityDataAccessor<Integer> DATA_MOVE = SynchedEntityData.defineId(BioMonster.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> DATA_MOVE_TICK = SynchedEntityData.defineId(BioMonster.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> DATA_MOVE_DUR = SynchedEntityData.defineId(BioMonster.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> DATA_FORM = SynchedEntityData.defineId(BioMonster.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> DATA_MUT = SynchedEntityData.defineId(BioMonster.class, EntityDataSerializers.INT);
    /** how long a body stays before it is gone (it dissolves during the last second) */
    public static final int CORPSE_TICKS = 70;
    /** client only: animation memory (com.reevil.client.Motion), when and from which side (degrees, 0 = front) the last hit came */
    public Object motion; public int flinchAt = -100; public float flinchYaw;
    /** client effects, set by the client setup; stays null on a dedicated server */
    public interface Fx { void tick(BioMonster e); void hurt(BioMonster e, DamageSource src); void impact(BioMonster e); }
    public static Fx fx;
    private static final byte IMPACT_EVENT = 100;
    private int persistentStage, chrysalisTicks;
    /** next tick at which parry/dodge may trigger again */
    public int canonCd;

    protected int moveCooldown = 20;
    private AttackMove current;

    protected BioMonster(EntityType<? extends Monster> type, Level level) {
        super(type, level);
        if (canonSize() != null) refreshDimensions();
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(DATA_MOVE, 0);
        entityData.define(DATA_MOVE_TICK, 0);
        entityData.define(DATA_MOVE_DUR, 0);
        entityData.define(DATA_FORM, 0);
        entityData.define(DATA_MUT, 0);
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (DATA_MUT.equals(key) || DATA_FORM.equals(key)) refreshDimensions();
    }
    /** a body that has just grown must not suffocate in the ceiling of the room it transformed in */
    @Override
    public boolean isInWall() { return !demolishes() && super.isInWall(); }

    /** giants do not fit through doors: whatever built or grown thing they touch is crushed */
    public boolean demolishes() { return getBbWidth() >= 1.9f && getBbHeight() >= 3f; }
    /** walks straight at its prey, through the walls if need be (swimmers and flyers steer by themselves) */
    public boolean bulldozes() { return demolishes() && getMoveControl().getClass() == net.minecraft.world.entity.ai.control.MoveControl.class && getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.MOVEMENT_SPEED) > 0.01; }
    private void demolish() {
        if (!com.reevil.ReConfig.DEMOLITION.get() || getTags().contains("reevil_gentle") || !net.minecraftforge.event.ForgeEventFactory.getMobGriefingEvent(level(), this)) return;
        net.minecraft.world.phys.AABB b = getBoundingBox(); int noise = 0; double m = 0.3 + 0.25 * getBbWidth();   // m: arms, wings and tails reach beyond the box; the lowest course is stepped over (getStepHeight), which needs one free course above the head, so hills are climbed and not tunnelled
        for (net.minecraft.core.BlockPos p : net.minecraft.core.BlockPos.betweenClosed(net.minecraft.core.BlockPos.containing(b.minX - m, b.minY + 1.1, b.minZ - m), net.minecraft.core.BlockPos.containing(b.maxX + m, b.maxY + 1.3, b.maxZ + m))) {
            net.minecraft.world.level.block.state.BlockState st = level().getBlockState(p); float hard = st.getDestroySpeed(level(), p);
            if (st.isAir() || hard < 0 || hard >= 50 || st.getBlock() instanceof net.minecraft.world.level.block.LiquidBlock || !st.canEntityDestroy(level(), p, this)) continue;
            // ponytail: rubble sound and dust for a few blocks per bite only, a whole wall at once would drown everything else
            if (noise++ < 6) level().levelEvent(2001, p, net.minecraft.world.level.block.Block.getId(st));
            level().removeBlock(p, false);
        }
    }
    /** distance to the skin instead of the centre: the reach of an attack starts at the body, however wide it is */
    public float gap(net.minecraft.world.entity.Entity e) { return distanceTo(e) - Math.max(0f, getBbWidth() * 0.5f - 0.5f); }
    @Override
    public float getStepHeight() { return demolishes() ? Math.max(1.6f, super.getStepHeight()) : super.getStepHeight(); }

    /** All moves of this creature in current form. */
    public abstract List<AttackMove> moves();

    /** moves() plus data-driven canon extras (CanonMoves). */
    public List<AttackMove> allMoves() { return CanonMoves.merge(this, moves()); }
    public boolean canStart(AttackMove m) { return m.id >= 40 ? CanonMoves.can(this, m) && canStartMove(m) : canStartMove(m); }
    /** mutation stage chosen by CanonMoves passives (0 = none); synced so models can show extra parts. */
    public int getMut() { return entityData.get(DATA_MUT); }
    public void setMut(int n) { entityData.set(DATA_MUT, n); }
    public int getPersistentStage() { return persistentStage; }
    public void setPersistentStage(int n) { persistentStage = n; }
    public int getChrysalisTicks() { return chrysalisTicks; }
    public void setChrysalisTicks(int n) { chrysalisTicks = n; }

    @Override
    protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this));
        goalSelector.addGoal(2, new BioCombatGoal(this, 1.0));
        goalSelector.addGoal(7, new WaterAvoidingRandomStrollGoal(this, 0.8));
        goalSelector.addGoal(8, new LookAtPlayerGoal(this, Player.class, 8f));
        goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        targetSelector.addGoal(1, new HurtByTargetGoal(this));
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    // ---- state accessors (client + server)
    public int getMoveId() { return entityData.get(DATA_MOVE); }
    public int getMoveTick() { return entityData.get(DATA_MOVE_TICK); }
    public int getMoveDuration() { return entityData.get(DATA_MOVE_DUR); }
    public int getForm() { return entityData.get(DATA_FORM); }
    public void setForm(int f) { entityData.set(DATA_FORM, f); }
    /** appended to texture name, e.g. "_enraged". Override per form. */
    public String getTextureSuffix() { return ""; }
    public boolean isMoving() { return current != null; }
    public AttackMove currentMove() { return current; }
    public int getMoveCooldown() { return moveCooldown; }

    // ---- server-side move lifecycle
    public void startMove(AttackMove m) {
        current = m;
        entityData.set(DATA_MOVE, m.id);
        entityData.set(DATA_MOVE_TICK, 0);
        entityData.set(DATA_MOVE_DUR, m.duration);
        if (random.nextInt(3) == 0) playVoice("attack", 1.0f);
        if (m.id >= 40) CanonMoves.start(this, m);
        onMoveStart(m);
    }

    private void endMove() {
        AttackMove m = current;
        current = null;
        entityData.set(DATA_MOVE, 0);
        entityData.set(DATA_MOVE_TICK, 0);
        entityData.set(DATA_MOVE_DUR, 0);
        moveCooldown = m.cooldown;
        if (m.id >= 40) CanonMoves.end(this, m);
        onMoveEnd(m);
    }

    /** Abort the running move without cooldown (stun, death, form change). */
    public void cancelMove() {
        if (current == null) return;
        current = null;
        entityData.set(DATA_MOVE, 0);
        entityData.set(DATA_MOVE_TICK, 0);
        entityData.set(DATA_MOVE_DUR, 0);
    }

    /** Layered synthesised voice: archetype by creature, lower and slower for bigger bodies. */
    public void playVoice(String kind, float volume) {
        if (level().isClientSide) return;
        String id = BuiltInRegistries.ENTITY_TYPE.getKey(getType()).getPath();
        float big = Math.min(1f, Math.max(0f, (getBbHeight() - 1f) / 3.5f));
        float pitch = (id.equals("jill") || id.equals("mia") ? 1.55f : 1.12f) - 0.4f * big + (random.nextFloat() - 0.5f) * 0.12f;
        level().playSound(null, getX(), getY(), getZ(), ModSounds.get(id, kind), getSoundSource(), volume * (0.9f + 0.6f * big), pitch);
    }

    @Override
    protected void playStepSound(net.minecraft.core.BlockPos pos, net.minecraft.world.level.block.state.BlockState state) {
        if (getBbHeight() > 2.2f) playSound(ModSounds.STEP.get(), 0.5f + 0.15f * getBbHeight(), 1.1f - 0.08f * getBbHeight() + random.nextFloat() * 0.1f);
        else super.playStepSound(pos, state);
    }

    @Override
    public boolean hurt(DamageSource src, float amount) {
        if (src.getEntity() instanceof BioMonster b && !Factions.hostile(b, this)) return false; // no friendly fire inside a faction
        amount = CanonMoves.modifyDamage(this, src, amount);
        if (amount <= 0 && !src.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) return false;
        boolean r = super.hurt(src, amount);
        if (r && isAlive()) CanonMoves.hurt(this, src);
        if (r && isAlive() && random.nextInt(3) == 0) playVoice("hurt", 0.9f);
        return r;
    }

    @Override
    public void handleDamageEvent(DamageSource src) {
        super.handleDamageEvent(src);
        Vec3 p = src.getSourcePosition(); flinchAt = tickCount;
        flinchYaw = p == null ? 0f : net.minecraft.util.Mth.wrapDegrees((float) (Math.toDegrees(Math.atan2(p.z - getZ(), p.x - getX())) - 90.0) - yBodyRot);
        if (fx != null) fx.hurt(this, src);
    }

    @Override
    public void handleEntityEvent(byte id) { if (id == IMPACT_EVENT) { if (fx != null) fx.impact(this); } else super.handleEntityEvent(id); }

    /** bodies stay for a while and then dissolve; nothing can be hit "through" them meanwhile */
    @Override
    protected void tickDeath() { if (++deathTime >= CORPSE_TICKS && !level().isClientSide && !isRemoved()) remove(RemovalReason.KILLED); }
    @Override
    public boolean isPickable() { return super.isPickable() && !isDeadOrDying(); }

    @Override
    public void die(DamageSource src) {
        super.die(src);
        if (!level().isClientSide) CanonMoves.death(this);
        playVoice("death", 1.0f);
    }

    private boolean leaping;
    @Override
    public void aiStep() {
        super.aiStep();
        if (level().isClientSide) { if (fx != null) fx.tick(this); return; }
        leaping = isMoving() || leaping && !onGround();
        if (leaping) fallDistance = 0f;   // nobody breaks a leg on the own leap
        CanonMoves.passives(this);
        if (tickCount % 4 == 0 && isAlive() && demolishes()) demolish();
        if (tickCount % 8 == 0 && !isMoving() && com.reevil.ReConfig.RETARGET.get()) retarget();
        if (isAlive() && !isMoving() && random.nextInt(getTarget() != null ? 180 : 320) == 0) playVoice("ambient", getTarget() != null ? 1.0f : 0.7f);
        if (moveCooldown > 0 && current == null) moveCooldown--;
        if (current == null) return;
        if (!isAlive()) { cancelMove(); return; }
        int t = entityData.get(DATA_MOVE_TICK) + 1;
        entityData.set(DATA_MOVE_TICK, t);
        LivingEntity target = getTarget();
        if (current.freeze) {
            getNavigation().stop();
            setDeltaMovement(getDeltaMovement().multiply(0, 1, 0));
        }
        if (target != null && t <= current.faceUntil) {
            getLookControl().setLookAt(target, 60f, 60f);
            faceTarget(target);
        }
        AttackMove run = current;
        if (run.id >= 40) CanonMoves.tick(this, run, t, target); else onMoveTick(run, t, target);
        for (int i = 0; i < run.hitTicks.length && current == run; i++) {
            if (run.hitTicks[i] - 2 == t && run.maxRange <= 7) playSound(ModSounds.SWING.get(), 0.35f + 0.12f * getBbHeight(), 1.25f - 0.12f * Math.min(4f, getBbHeight()) + random.nextFloat() * 0.15f);
            if (run.hitTicks[i] == t) { level().broadcastEntityEvent(this, IMPACT_EVENT); if (run.id >= 40) CanonMoves.hit(this, run, i, target); else onMoveHit(run, i, target); }
        }
        if (current != run) return; // the move cancelled itself (death, mutation, suicide)
        if (t >= current.duration) endMove();
    }

    private void faceTarget(LivingEntity target) {
        double dx = target.getX() - getX(), dz = target.getZ() - getZ();
        float yaw = (float) (Math.toDegrees(Math.atan2(dz, dx)) - 90.0);
        setYRot(yaw); yBodyRot = yaw; yHeadRot = yaw;
    }

    private float[] sizeEntry; private java.util.Map<String, float[]> sizeStages; private boolean sizeLooked;
    /** canonical size entry (CreatureSizes) of the current body, or null */
    public float[] canonSize() {
        if (!sizeLooked) {
            sizeLooked = true; String id = BuiltInRegistries.ENTITY_TYPE.getKey(getType()).getPath();
            sizeEntry = CreatureSizes.of(id); sizeStages = CreatureSizes.stages(id);
        }
        float[] stage = sizeStages.isEmpty() ? null : sizeStages.getOrDefault("f" + getForm(), sizeStages.get("m" + getMut()));
        return stage != null ? stage : sizeEntry;
    }
    @Override
    public net.minecraft.world.entity.EntityDimensions getDimensions(net.minecraft.world.entity.Pose pose) {
        float[] s = canonSize();
        return s != null ? net.minecraft.world.entity.EntityDimensions.scalable(s[0], s[1]) : super.getDimensions(pose);
    }

    // ---- target switching
    private int lastRetarget;
    /**
     * Picks the most pressing enemy so a creature does not keep chasing a far target while a nearer one beats on it:
     * whoever hurt us recently and is close wins, otherwise a hostile within melee reach beats a distant target.
     */
    protected void retarget() {
        LivingEntity cur = getTarget();
        if (cur != null && !cur.isAlive()) cur = null;
        if (cur != null && tickCount - lastRetarget < 24 && distanceToSqr(cur) < 36) return;
        LivingEntity best = null; double bd = Double.MAX_VALUE;
        for (LivingEntity e : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(9), x -> x != this && x.isAlive() && !(x instanceof Player p && (p.isCreative() || p.isSpectator())) && Factions.hostile(this, x))) {
            double d = distanceToSqr(e);
            boolean attacker = e == getLastHurtByMob() && tickCount - getLastHurtByMobTimestamp() < 100;
            double score = attacker ? d * 0.35 : d;
            if (score < bd) { bd = score; best = e; }
        }
        if (best == null || best == cur) return;
        if (cur == null || bd + 6.0 < distanceToSqr(cur) || !hasLineOfSight(cur)) { setTarget(best); lastRetarget = tickCount; }
    }

    // ---- hooks
    /** extra eligibility check (airborne, form, hp threshold...). */
    public boolean canStartMove(AttackMove m) { return true; }
    protected void onMoveStart(AttackMove m) {}
    protected void onMoveEnd(AttackMove m) {}
    /** called every tick of the move; t = ticks since start (1..duration). Use for lunges: push(). */
    protected void onMoveTick(AttackMove m, int t, LivingEntity target) {}

    /** Default hit: melee damage if target within reach in front. Override for special effects. */
    protected void onMoveHit(AttackMove m, int hitIndex, LivingEntity target) {
        if (target == null) return;
        double reach = m.maxRange + 0.8;
        if (gap(target) <= reach + target.getBbWidth() * 0.5) strike(target, m.damage, m.knockback);
    }

    protected boolean strike(LivingEntity target, float dmg, double kb) {
        boolean ok = target.hurt(damageSources().mobAttack(this), dmg * (float) (double) com.reevil.ReConfig.DAMAGE_SCALE.get());
        if (ok) level().playSound(null, target.getX(), target.getY(), target.getZ(), ModSounds.IMPACT.get(), getSoundSource(), 0.6f + Math.min(0.8f, dmg / 20f), 1.15f - Math.min(0.5f, dmg / 40f));
        if (ok && level() instanceof net.minecraft.server.level.ServerLevel sl && !(target instanceof BioMonster))   // creatures bleed by themselves (Fx.hurt)
            for (int i = 0; i < 9; i++) sl.sendParticles(com.reevil.registry.ModParticles.BLOOD.get(), target.getX(), target.getY(0.65), target.getZ(), 0, (target.getX() - getX()) * 0.05 + random.nextGaussian() * 0.09, 0.05 + random.nextDouble() * 0.18, (target.getZ() - getZ()) * 0.05 + random.nextGaussian() * 0.09, 1);
        if (ok && kb > 0) {
            Vec3 d = target.position().subtract(position()).multiply(1, 0, 1).normalize().scale(kb);
            target.push(d.x, 0.15 + kb * 0.2, d.z);
            target.hurtMarked = true;
        }
        return ok;
    }

    /** Horizontal impulse toward the current look direction (lunge). */
    protected void lunge(double h, double v) {
        Vec3 f = Vec3.directionFromRotation(0, getYRot()).scale(h);
        setDeltaMovement(f.x, v > 0 ? v : getDeltaMovement().y, f.z);
        hasImpulse = true;
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putInt("Form", getForm());
        tag.putInt("Mut", getMut()); tag.putInt("MutStage", persistentStage);
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        setForm(tag.getInt("Form"));
        setMut(tag.getInt("Mut")); persistentStage = tag.getInt("MutStage");
    }
}
