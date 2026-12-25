package dev.tigykalash.herobrine.world;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.ThreadLocalRandom;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.level.LightLayer;
import dev.tigykalash.herobrine.advancement.HerobrineProgress;
import dev.tigykalash.herobrine.entity.HerobrineEntity;
import dev.tigykalash.herobrine.entity.ModEntities;
import dev.tigykalash.herobrine.sound.HerobrineSounds;
public final class HerobrineDirector {
    private static final Map<java.util.UUID, Long> NEXT_ENCOUNTER = new HashMap<>();
    private static final Map<java.util.UUID, Long> NEXT_WHISPER = new HashMap<>();
    public static void initialize() {
        ServerTickEvents.END_LEVEL_TICK.register(HerobrineDirector::tickWorld);
    }
    private static void tickWorld(ServerLevel world) {
        if (world.getGameTime() % 20L != 0L) return;
        long now = world.getGameTime();
        for (ServerPlayer player : world.players()) {
            if (!player.isAlive() || player.isCreative() || player.isSpectator()) continue;
            HerobrineProgress.tickPlayer(world, player);
            long whisperAt = NEXT_WHISPER.computeIfAbsent(player.getUUID(),
                    id -> now + ThreadLocalRandom.current().nextLong(500L, 1100L));
            if (now >= whisperAt) {
                NEXT_WHISPER.put(player.getUUID(), now + ThreadLocalRandom.current().nextLong(900L, 1900L));
                ThreadLocalRandom random = ThreadLocalRandom.current();
                int event = random.nextInt(100);
                if (event < 44) {
                    world.playSound(null, player.blockPosition(), HerobrineSounds.DISTANT_WHISPER,
                            SoundSource.AMBIENT, 0.55F, 0.90F + random.nextFloat() * 0.18F);
                    HerobrineProgress.onWhisper(player);
                } else if (event < 66) {
                    world.playSound(null, player.blockPosition(), HerobrineSounds.RADIO_STATIC,
                            SoundSource.AMBIENT, 0.48F, 0.92F + random.nextFloat() * 0.15F);
                    HerobrineProgress.onStatic(player);
                } else if (event < 83) {
                    BlockPos behind = BlockPos.containing(
                            player.getX() - player.getLookAngle().x * 3.0D,
                            player.getY(),
                            player.getZ() - player.getLookAngle().z * 3.0D);
                    world.playSound(null, behind, HerobrineSounds.FOOTSTEPS_BEHIND,
                            SoundSource.AMBIENT, 0.62F, 0.88F + random.nextFloat() * 0.16F);
                } else {
                    world.playSound(null, player.blockPosition(), HerobrineSounds.COLD_BREATH,
                            SoundSource.AMBIENT, 0.46F, 0.85F + random.nextFloat() * 0.18F);
                }
            }
            long encounterAt = NEXT_ENCOUNTER.computeIfAbsent(player.getUUID(),
                    id -> now + ThreadLocalRandom.current().nextLong(900L, 1800L));
            if (now < encounterAt) continue;
            NEXT_ENCOUNTER.put(player.getUUID(), now + ThreadLocalRandom.current().nextLong(4200L, 7200L));
            int blockLight = world.getBrightness(LightLayer.BLOCK, player.blockPosition());
            if (!world.isDarkOutside() || blockLight > 8
                    || world.getDifficulty() == net.minecraft.world.Difficulty.PEACEFUL) continue;
            spawnApparition(world, player);
        }
    }
    private static void spawnApparition(ServerLevel world, ServerPlayer player) {
        ThreadLocalRandom random = ThreadLocalRandom.current();
        double angle = random.nextDouble(0.0D, Math.PI * 2.0D);
        double distance = random.nextDouble(17.0D, 29.0D);
        int x = player.blockPosition().getX() + (int)Math.round(Math.cos(angle) * distance);
        int z = player.blockPosition().getZ() + (int)Math.round(Math.sin(angle) * distance);
        BlockPos spawnPos = new BlockPos(x, player.blockPosition().getY(), z);
        if (!world.getBlockState(spawnPos).isAir()) spawnPos = spawnPos.above();
        if (!world.getBlockState(spawnPos).isAir() || !world.getBlockState(spawnPos.above()).isAir()) return;
        HerobrineEntity entity = new HerobrineEntity(ModEntities.HEROBRINE, world);
        entity.setPos(spawnPos.getX() + 0.5D, spawnPos.getY(), spawnPos.getZ() + 0.5D);
        world.addFreshEntity(entity);
        HerobrineProgress.onAppearance(world, player);
        world.playSound(null, spawnPos, HerobrineSounds.TRACK_WATCHFUL, SoundSource.MUSIC, 0.38F, 1.0F);
        if (player.distanceToSqr(entity) < 18.0D && random.nextInt(100) < 20) {
            world.playSound(null, player.blockPosition(), HerobrineSounds.WATCHER_STING,
                    SoundSource.HOSTILE, 0.62F, 1.0F);
            world.playSound(null, player.blockPosition(), HerobrineSounds.TRACK_APPROACHING,
                    SoundSource.MUSIC, 0.42F, 1.0F);
            player.sendSystemMessage(net.minecraft.network.chat.Component.literal(
                    "...он стоял прямо за вами."), true);
        }
        if (random.nextInt(5) == 0) CursedShrineBuilder.tryBuild(world, player);
    }
    private HerobrineDirector() {}
}
