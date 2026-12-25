package dev.tigykalash.herobrine.entity;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.monster.zombie.Zombie;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import dev.tigykalash.herobrine.advancement.HerobrineProgress;
import dev.tigykalash.herobrine.config.HerobrineConfig;
public final class HerobrineEntity extends Zombie {
    private int staredAtTicks, stage = 1;
    public HerobrineEntity(EntityType<? extends Zombie> type, Level level) {
        super(type, level); this.setPersistenceRequired(); this.setCanBreakDoors(false); this.setCanPickUpLoot(false);
    }
    public static AttributeSupplier.Builder createAttributes() {
        return Zombie.createAttributes().add(Attributes.MAX_HEALTH, 40.0D)
                .add(Attributes.MOVEMENT_SPEED, 0.24D).add(Attributes.FOLLOW_RANGE, 64.0D);
    }
    public void setStage(int stage) { this.stage = Math.max(1, Math.min(3, stage)); }
    @Override protected void registerGoals() {
        this.goalSelector.addGoal(1, new LookAtPlayerGoal(this, Player.class, 64.0F));
        this.goalSelector.addGoal(2, new RandomLookAroundGoal(this));
    }
    @Override public void tick() {
        super.tick();
        if (this.level().isClientSide()) return;
        if (!HerobrineConfig.enabled || this.tickCount > 2400) { this.discard(); return; }
        Player player = this.level().getNearestPlayer(this, 48.0D);
        if (player == null) { this.staredAtTicks = 0; this.getNavigation().stop(); return; }
        this.getLookControl().setLookAt(player, 180.0F, 180.0F);
        double distance = this.distanceToSqr(player);
        if (stage == 1 || (stage == 2 && distance < 49.0D) || (stage == 3 && distance < 30.25D))
            this.getNavigation().stop();
        else this.getNavigation().moveTo(player, stage == 2 ? 0.17D : 0.27D);
        Vec3 toHerobrine = this.position().add(0.0D, 1.0D, 0.0D)
                .subtract(player.getEyePosition()).normalize();
        boolean watched = player.hasLineOfSight(this) && player.getLookAngle().dot(toHerobrine) > 0.985D;
        if (watched) staredAtTicks++; else staredAtTicks = Math.max(0, staredAtTicks - 2);
        int vanishThreshold = stage == 1 ? 14 : stage == 2 ? 19 : 25;
        if (staredAtTicks >= vanishThreshold) {
            if (player instanceof net.minecraft.server.level.ServerPlayer serverPlayer)
                HerobrineProgress.onStaredown(serverPlayer);
            this.level().playSound(null, this.blockPosition(), SoundEvents.ENDERMAN_TELEPORT,
                    SoundSource.HOSTILE, 0.55F * HerobrineConfig.ambientVolume, 0.62F);
            this.discard();
        }
    }
}
