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
import dev.tigykalash.herobrine.config.HerobrineConfig;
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
        if (!HerobrineConfig.enabled || world.getGameTime() % 20L != 0L) return;

        long now = world.getGameTime();
        for (ServerPlayer player : world.players()) {
            if (!player.isAlive() || player.isCreative() || player.isSpectator()) continue;

            HerobrineProgress.tickPlayer(world, player);
            int stage = HerobrineProgress.getStage(player);

            long whisperAt = NEXT_WHISPER.computeIfAbsent(player.getUUID(),
                    id -> now + ThreadLocalRandom.current().nextLong(500L, 1100L));
            if (now >= whisperAt) {
                NEXT_WHISPER.put(player.getUUID(), now + ThreadLocalRandom.current().nextLong(900L, 1900L));
                ThreadLocalRandom random = ThreadLocalRandom.current();
                int event = random.nextInt(100);
                if (event < (stage == 1 ? 45 : 30)) {
                    world.playSound(null, player.blockPosition(), HerobrineSounds.DISTANT_WHISPER,
                            SoundSource.AMBIENT, 0.50F * HerobrineConfig.ambientVolume,
                            0.90F + random.nextFloat() * 0.18F);
                    HerobrineProgress.onWhisper(player);
                } else if (event < 64) {
                    world.playSound(null, player.blockPosition(), HerobrineSounds.RADIO_STATIC,
                            SoundSource.AMBIENT, 0.42F * HerobrineConfig.ambientVolume,
                            0.92F + random.nextFloat() * 0.15F);
                    HerobrineProgress.onStatic(player);
                } else if (event < (stage == 1 ? 82 : 92)) {
                    BlockPos behind = BlockPos.containing(
                            player.getX() - player.getLookAngle().x * 3.0D,
                            player.getY(),
                            player.getZ() - player.getLookAngle().z * 3.0D);
                    world.playSound(null, behind, HerobrineSounds.FOOTSTEPS_BEHIND,
                            SoundSource.AMBIENT, 0.55F * HerobrineConfig.ambientVolume,
                            0.88F + random.nextFloat() * 0.16F);
                } else {
                    world.playSound(null, player.blockPosition(), HerobrineSounds.COLD_BREATH,
                            SoundSource.AMBIENT, 0.40F * HerobrineConfig.ambientVolume,
                            0.85F + random.nextFloat() * 0.18F);
                }
            }

            long encounterAt = NEXT_ENCOUNTER.computeIfAbsent(player.getUUID(),
                    id -> now + ThreadLocalRandom.current().nextLong(900L, 1800L));
            if (now < encounterAt) continue;

            long delay = switch (stage) {
                case 1 -> ThreadLocalRandom.current().nextLong(4200L, 7200L);
                case 2 -> ThreadLocalRandom.current().nextLong(3000L, 5000L);
                default -> ThreadLocalRandom.current().nextLong(2400L, 4200L);
            };
            NEXT_ENCOUNTER.put(player.getUUID(), now + delay);

            int blockLight = world.getBrightness(LightLayer.BLOCK, player.blockPosition());
            if (!world.isDarkOutside() || blockLight > 8
                    || world.getDifficulty() == net.minecraft.world.Difficulty.PEACEFUL) continue;

            spawnApparition(world, player);
        }
    }

    private static void spawnApparition(ServerLevel world, ServerPlayer player) {
        ThreadLocalRandom random = ThreadLocalRandom.current();
        double angle = random.nextDouble(0.0D, Math.PI * 2.0D);
        double distance = random.nextDouble(9.0D, 34.0D);
        int x = player.blockPosition().getX() + (int) Math.round(Math.cos(angle) * distance);
        int z = player.blockPosition().getZ() + (int) Math.round(Math.sin(angle) * distance);

        // Do not call getBlockState in an unloaded chunk: that can synchronously generate terrain.
        if (!WorldPlacementGuard.isAreaLoaded(world, x, z, x, z, player.blockPosition().getY())) return;

        BlockPos spawnPos = new BlockPos(x, player.blockPosition().getY(), z);
        if (!world.getBlockState(spawnPos).isAir()) spawnPos = spawnPos.above();
        if (!world.hasChunkAt(spawnPos) || !world.hasChunkAt(spawnPos.above())) return;
        if (!world.getBlockState(spawnPos).isAir()
                || !world.getBlockState(spawnPos.above()).isAir()) return;

        int stage = HerobrineProgress.onAppearance(world, player);
        HerobrineEntity entity = new HerobrineEntity(ModEntities.HEROBRINE, world);
        entity.setStage(stage);
        entity.setPos(spawnPos.getX() + 0.5D, spawnPos.getY(), spawnPos.getZ() + 0.5D);
        world.addFreshEntity(entity);
        world.playSound(null, spawnPos, HerobrineSounds.TRACK_WATCHFUL, SoundSource.MUSIC,
                0.34F * HerobrineConfig.musicVolume, 1.0F);

        if (stage >= 3 && HerobrineConfig.jumpscareMode && random.nextInt(100) < 22) {
            world.playSound(null, player.blockPosition(), HerobrineSounds.WATCHER_STING,
                    SoundSource.HOSTILE, 0.42F * HerobrineConfig.ambientVolume, 1.0F);
            player.sendSystemMessage(net.minecraft.network.chat.Component.literal(
                    "Он оказался гораздо ближе, чем казалось."), true);
        }

        int event = random.nextInt(100);
        if (event < 7) UndergroundRitualDungeonBuilder.tryBuild(world, player);
        else if (event < 18) AbandonedCampBuilder.tryBuild(world, player);
        else if (event < 36) CursedShrineBuilder.tryBuild(world, player);
    }

    private HerobrineDirector() {}
}
