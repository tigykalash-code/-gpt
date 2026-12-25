package dev.tigykalash.herobrine.world;

import java.util.concurrent.ThreadLocalRandom;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.Heightmap;

import dev.tigykalash.herobrine.advancement.HerobrineProgress;
import dev.tigykalash.herobrine.config.HerobrineConfig;
import dev.tigykalash.herobrine.item.ModItems;
import dev.tigykalash.herobrine.sound.HerobrineSounds;

public final class CursedShrineBuilder {
    public static void tryBuild(ServerLevel world, ServerPlayer player) {
        ThreadLocalRandom random = ThreadLocalRandom.current();
        double angle = random.nextDouble(0.0D, Math.PI * 2.0D);
        int distance = random.nextInt(42, 67);
        int x = player.blockPosition().getX() + (int) Math.round(Math.cos(angle) * distance);
        int z = player.blockPosition().getZ() + (int) Math.round(Math.sin(angle) * distance);

        // Structure placement is allowed only in chunks already loaded by normal gameplay.
        if (!WorldPlacementGuard.isAreaLoaded(world, x - 3, z - 3, x + 3, z + 3,
                player.blockPosition().getY())) return;

        int y = world.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
        BlockPos base = new BlockPos(x, y, z);
        for (int dx = -3; dx <= 3; dx++) {
            for (int dz = -3; dz <= 3; dz++) {
                if (!world.getBlockState(base.offset(dx, 0, dz)).isAir()) return;
            }
        }

        for (int dx = -3; dx <= 3; dx++) {
            for (int dz = -3; dz <= 3; dz++) {
                boolean edge = Math.abs(dx) == 3 || Math.abs(dz) == 3;
                if (edge || (dx == 0 && dz == 0)) {
                    world.setBlock(base.offset(dx, 0, dz),
                            edge ? Blocks.MOSSY_STONE_BRICKS.defaultBlockState()
                                    : Blocks.CRYING_OBSIDIAN.defaultBlockState(), 3);
                }
            }
        }

        for (int dx : new int[]{-3, 3}) {
            for (int dz : new int[]{-3, 3}) {
                for (int dy = 1; dy <= 2; dy++) {
                    world.setBlock(base.offset(dx, dy, dz),
                            Blocks.CRACKED_STONE_BRICKS.defaultBlockState(), 3);
                }
            }
        }

        world.setBlock(base.above(), Blocks.SOUL_LANTERN.defaultBlockState(), 3);
        world.addFreshEntity(new ItemEntity(world, x + 0.5D, y + 1.25D, z + 0.5D,
                new ItemStack(ModItems.WATCHER_SHARD)));
        HerobrineProgress.onShrine(player);
        world.playSound(null, base, HerobrineSounds.TRACK_RITUAL, SoundSource.MUSIC,
                0.30F * HerobrineConfig.musicVolume, 1.0F);
    }

    private CursedShrineBuilder() {}
}
