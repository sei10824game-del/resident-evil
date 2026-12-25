package com.reevil.entity.ai;

import com.reevil.entity.AttackMove;
import com.reevil.entity.BioMonster;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.control.MoveControl;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;

/**
 * Chase the target; when a move's range window fits and cooldown is over, start a weighted-random eligible move (seldom the same one twice).
 * Between attacks quick creatures prowl around their prey, slow ones keep pressing on; packs close in from several sides; whoever is stuck looks for another way.
 */
public class BioCombatGoal extends Goal {
    private final BioMonster mob;
    private final double speed;
    private int repath, lastMove = -1, side = 1, turnIn, still, detour;
    private Vec3 before = Vec3.ZERO;

    public BioCombatGoal(BioMonster mob, double speed) {
        this.mob = mob; this.speed = speed;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override public boolean canUse() { LivingEntity t = mob.getTarget(); return t != null && t.isAlive(); }
    @Override public boolean canContinueToUse() { return canUse() || mob.isMoving(); }
    @Override public boolean requiresUpdateEveryTick() { return true; }   // strafing stutters otherwise
    @Override public void stop() { mob.getNavigation().stop(); mob.setXxa(0); still = detour = 0; }

    @Override
    public void tick() {
        LivingEntity t = mob.getTarget();
        mob.setXxa(0);
        if (t == null) return;
        if (mob.isMoving()) { still = 0; return; } // move runs inside BioMonster.aiStep
        double dist = Math.max(0.0, Math.sqrt(mob.distanceToSqr(t)) - t.getBbWidth() * 0.5 - mob.getBbWidth() * 0.5); // overlapping boxes count as point-blank, not negative
        mob.getLookControl().setLookAt(t, 30f, 30f);
        if (mob.getMoveCooldown() > 6 && dist < 3.5 && prowls()) { prowl(t, dist); return; }
        walk(t, dist);
        if (mob.getMoveCooldown() > 0) return;
        AttackMove m = pick(t, dist);
        if (m != null) { lastMove = m.id; mob.startMove(m); }
    }

    private void walk(LivingEntity t, double dist) {
        if (mob.bulldozes()) { mob.getNavigation().stop(); if (dist > 1) mob.getMoveControl().setWantedPosition(t.getX(), t.getY(), t.getZ(), speed); return; }
        still = dist > 2.5 && mob.position().distanceToSqr(before) < 0.0009 ? still + 1 : 0; before = mob.position();
        if (still > 60) {   // no way through: go round, then try again
            still = 0; Vec3 p = DefaultRandomPos.getPosTowards(mob, 10, 5, t.position(), Math.PI);
            if (p != null && mob.getNavigation().moveTo(p.x, p.y, p.z, speed)) { detour = 50; return; }
        }
        if (detour > 0 && --detour > 0 && !mob.getNavigation().isDone()) return;
        if (--repath > 0) return;
        repath = 12 + mob.getRandom().nextInt(12);
        if (dist > 4 && dist < 16 && mob.onGround()) {   // the pack spreads: everyone heads for an own place around the prey
            int n = 0, own = 0;
            for (BioMonster o : mob.level().getEntitiesOfClass(BioMonster.class, mob.getBoundingBox().inflate(10), o -> o.getTarget() == t)) { n++; if (o.getId() < mob.getId()) own++; }
            if (n > 1) {
                double a = Math.atan2(mob.getZ() - t.getZ(), mob.getX() - t.getX()) + (own - (n - 1) / 2.0) * Math.min(0.7, 2.4 / n), r = 2.2 + 0.5 * mob.getBbWidth();
                if (mob.getNavigation().moveTo(t.getX() + Math.cos(a) * r, t.getY(), t.getZ() + Math.sin(a) * r, speed)) return;
            }
        }
        mob.getNavigation().moveTo(t, speed);
    }

    /** quick walkers only; flyers, swimmers and crawlers on walls steer by themselves */
    private boolean prowls() { return mob.getMoveControl().getClass() == MoveControl.class && mob.onGround() && !mob.isInWater() && mob.getAttributeValue(Attributes.MOVEMENT_SPEED) >= 0.27; }

    private void prowl(LivingEntity t, double dist) {
        if (--turnIn <= 0) { turnIn = 20 + mob.getRandom().nextInt(35); if (mob.getRandom().nextInt(3) > 0) side = -side; }
        mob.getNavigation().stop(); mob.lookAt(t, 30f, 30f);
        mob.getMoveControl().strafe(dist < 1.6 ? -0.7f : dist > 2.6 ? 0.6f : 0.05f, side * 0.6f);
    }

    private AttackMove pick(LivingEntity t, double dist) {
        List<AttackMove> ok = new ArrayList<>();
        if (mob.hasLineOfSight(t)) for (AttackMove m : mob.allMoves()) if (m.weight > 0 && dist >= m.minRange && dist <= m.maxRange && mob.canStart(m)) ok.add(m);
        if (ok.isEmpty()) { // point-blank with only longer-range moves available: use the shortest-range ones anyway
            double best = Double.MAX_VALUE;
            for (AttackMove m : mob.allMoves()) if (m.weight > 0 && dist < m.minRange && mob.canStart(m)) best = Math.min(best, m.minRange);
            for (AttackMove m : mob.allMoves()) if (m.weight > 0 && m.minRange <= best + 1.0e-6 && dist < m.minRange && mob.canStart(m)) ok.add(m);
            if (ok.isEmpty()) return null;
        }
        int total = 0;
        for (AttackMove m : ok) total += weight(m);
        int r = mob.getRandom().nextInt(total);
        for (AttackMove m : ok) { r -= weight(m); if (r < 0) return m; }
        return null;
    }
    private int weight(AttackMove m) { return m.id == lastMove ? Math.max(1, m.weight / 4) : m.weight; }
}
