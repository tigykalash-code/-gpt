package dev.tigykalash.herobrine.entity;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.monster.zombie.Zombie;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import dev.tigykalash.herobrine.advancement.HerobrineProgress;
public final class HerobrineEntity extends Zombie {
    private int staredAtTicks;
    public HerobrineEntity(EntityType<? extends Zombie> type, Level level) {
        super(type, level);
        this.setPersistenceRequired();
        this.setCanBreakDoors(false);
    }
    public static AttributeSupplier.Builder createAttributes() {
        return Zombie.createAttributes().add(Attributes.MAX_HEALTH, 40.0D)
                .add(Attributes.MOVEMENT_SPEED, 0.24D).add(Attributes.FOLLOW_RANGE, 64.0D);
    }
    @Override protected void registerGoals() {
        this.goalSelector.addGoal(1, new LookAtPlayerGoal(this, Player.class, 64.0F));
        this.goalSelector.addGoal(2, new WaterAvoidingRandomStrollGoal(this, 0.45D));
        this.goalSelector.addGoal(3, new RandomLookAroundGoal(this));
    }
    @Override public void tick() {
        super.tick();
        if (this.level().isClientSide()) return;
        if (this.tickCount > 2400) { this.discard(); return; }
        Player player = this.level().getNearestPlayer(this, 48.0D);
        if (player == null) { this.staredAtTicks = 0; return; }
        this.getLookControl().setLookAt(player, 180.0F, 180.0F);
        Vec3 toHerobrine = this.position().add(0.0D, 1.0D, 0.0D)
                .subtract(player.getEyePosition()).normalize();
        boolean watched = player.hasLineOfSight(this)
                && player.getLookAngle().dot(toHerobrine) > 0.985D;
        if (watched) this.staredAtTicks++;
        else this.staredAtTicks = Math.max(0, this.staredAtTicks - 2);
        if (this.staredAtTicks >= 14) {
            if (player instanceof net.minecraft.server.level.ServerPlayer serverPlayer) {
                HerobrineProgress.onStaredown(serverPlayer);
            }
            this.level().playSound(null, this.blockPosition(), SoundEvents.ENDERMAN_TELEPORT,
                    SoundSource.HOSTILE, 0.9F, 0.62F);
            this.discard();
        }
    }
}
