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

import dev.tigykalash.herobrine.config.HerobrineConfig;
import dev.tigykalash.herobrine.item.ModItems;
import dev.tigykalash.herobrine.sound.HerobrineSounds;

public final class AbandonedCampBuilder {
    public static void tryBuild(ServerLevel world, ServerPlayer player) {
        ThreadLocalRandom random = ThreadLocalRandom.current();
        double angle = random.nextDouble(0.0D, Math.PI * 2.0D);
        int distance = random.nextInt(30, 49);
        int x = player.blockPosition().getX() + (int) Math.round(Math.cos(angle) * distance);
        int z = player.blockPosition().getZ() + (int) Math.round(Math.sin(angle) * distance);

        if (!WorldPlacementGuard.isAreaLoaded(world, x - 3, z - 3, x + 3, z + 3,
                player.blockPosition().getY())) return;

        int y = world.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
        BlockPos base = new BlockPos(x, y, z);
        for (int dx = -3; dx <= 3; dx++) {
            for (int dz = -3; dz <= 3; dz++) {
                for (int dy = 0; dy <= 3; dy++) {
                    if (!world.getBlockState(base.offset(dx, dy, dz)).isAir()) return;
                }
            }
        }

        for (int dx : new int[]{-2, 2}) {
            for (int dz : new int[]{-2, 2}) {
                world.setBlock(base.offset(dx, 0, dz), Blocks.COARSE_DIRT.defaultBlockState(), 3);
            }
        }
        world.setBlock(base.offset(-2, 1, -1), Blocks.SPRUCE_LOG.defaultBlockState(), 3);
        world.setBlock(base.offset(2, 1, -1), Blocks.SPRUCE_LOG.defaultBlockState(), 3);
        world.setBlock(base.offset(-2, 1, 1), Blocks.SPRUCE_LOG.defaultBlockState(), 3);
        world.setBlock(base.offset(2, 1, 1), Blocks.SPRUCE_LOG.defaultBlockState(), 3);
        world.setBlock(base.offset(-1, 2, 0), Blocks.SPRUCE_PLANKS.defaultBlockState(), 3);
        world.setBlock(base.offset(0, 2, 0), Blocks.SPRUCE_PLANKS.defaultBlockState(), 3);
        world.setBlock(base.offset(1, 2, 0), Blocks.SPRUCE_PLANKS.defaultBlockState(), 3);
        world.setBlock(base.offset(0, 1, 2), Blocks.CAMPFIRE.defaultBlockState(), 3);
        world.setBlock(base.offset(2, 1, 2), Blocks.BARREL.defaultBlockState(), 3);
        world.addFreshEntity(new ItemEntity(world, x + 2.5D, y + 1.2D, z + 2.5D,
                new ItemStack(ModItems.CURSED_JOURNAL)));
        world.playSound(null, base, HerobrineSounds.RADIO_STATIC, SoundSource.AMBIENT,
                0.35F * HerobrineConfig.ambientVolume, 0.82F);
    }

    private AbandonedCampBuilder() {}
}
