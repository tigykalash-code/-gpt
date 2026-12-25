package dev.tigykalash.herobrine.world;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.ThreadLocalRandom;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.level.LightLayer;
import dev.tigykalash.herobrine.entity.HerobrineEntity;
import dev.tigykalash.herobrine.entity.ModEntities;
public final class HerobrineDirector {
    private static final Map<java.util.UUID, Long> NEXT_ENCOUNTER = new HashMap<>();
    private static final Map<java.util.UUID, Long> NEXT_WHISPER = new HashMap<>();
    public static void initialize() { ServerTickEvents.END_WORLD_TICK.register(HerobrineDirector::tickWorld); }
    private static void tickWorld(ServerLevel world) {
        if (world.getGameTime() % 20L != 0L) return;
        long now = world.getGameTime();
        for (ServerPlayer player : world.players()) {
            if (!player.isAlive() || player.isCreative() || player.isSpectator()) continue;
            long whisperAt = NEXT_WHISPER.computeIfAbsent(player.getUUID(), id -> now + ThreadLocalRandom.current().nextLong(500L, 1100L));
            if (now >= whisperAt) {
                NEXT_WHISPER.put(player.getUUID(), now + ThreadLocalRandom.current().nextLong(900L, 1900L));
                if (ThreadLocalRandom.current().nextInt(100) < 55) {
                    world.playSound(null, player.blockPosition(), SoundEvents.AMBIENT_CAVE, SoundSource.AMBIENT,
                        0.75F, 0.65F + ThreadLocalRandom.current().nextFloat() * 0.25F);
                }
            }
            long encounterAt = NEXT_ENCOUNTER.computeIfAbsent(player.getUUID(), id -> now + ThreadLocalRandom.current().nextLong(900L, 1800L));
            if (now < encounterAt) continue;
            NEXT_ENCOUNTER.put(player.getUUID(), now + ThreadLocalRandom.current().nextLong(4200L, 7200L));
            long timeOfDay = Math.floorMod(world.getDayTime(), 24000L);
            boolean night = timeOfDay >= 13000L && timeOfDay <= 23000L;
            int blockLight = world.getBrightness(LightLayer.BLOCK, player.blockPosition());
            if (!night || blockLight > 8 || world.getDifficulty() == net.minecraft.world.Difficulty.PEACEFUL) continue;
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
        world.playSound(null, spawnPos, SoundEvents.ENDERMAN_STARE, SoundSource.HOSTILE, 0.55F, 0.7F + random.nextFloat() * 0.2F);
        if (player.distanceToSqr(entity) < 18.0D && random.nextInt(100) < 20) {
            world.playSound(null, player.blockPosition(), SoundEvents.WARDEN_ROAR, SoundSource.HOSTILE, 0.7F, 0.72F);
            player.displayClientMessage(Component.literal("...он стоял прямо за вами."), true);
        }
        if (random.nextInt(5) == 0) CursedShrineBuilder.tryBuild(world, player.blockPosition());
    }
    private HerobrineDirector() {}
}
