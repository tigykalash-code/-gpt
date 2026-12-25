package dev.tigykalash.herobrine.world;

import java.util.concurrent.ThreadLocalRandom;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;

import dev.tigykalash.herobrine.config.HerobrineConfig;
import dev.tigykalash.herobrine.item.ModItems;
import dev.tigykalash.herobrine.sound.HerobrineSounds;

public final class UndergroundRitualDungeonBuilder {
    public static void tryBuild(ServerLevel world, ServerPlayer player) {
        ThreadLocalRandom random = ThreadLocalRandom.current();
        int x = player.blockPosition().getX() + random.nextInt(-28, 29);
        int z = player.blockPosition().getZ() + random.nextInt(-28, 29);
        int y = player.blockPosition().getY() - random.nextInt(12, 22);
        BlockPos base = new BlockPos(x, y, z);

        // Only use an already-loaded cave; never trigger terrain generation from an encounter tick.
        if (!WorldPlacementGuard.isAreaLoaded(world, x - 4, z - 4, x + 4, z + 4, y)) return;

        for (int dx = -4; dx <= 4; dx++) {
            for (int dz = -4; dz <= 4; dz++) {
                for (int dy = 0; dy <= 4; dy++) {
                    if (!world.getBlockState(base.offset(dx, dy, dz)).isAir()) return;
                }
            }
        }

        for (int dx = -4; dx <= 4; dx++) {
            for (int dz = -4; dz <= 4; dz++) {
                world.setBlock(base.offset(dx, 0, dz), Blocks.DEEPSLATE_BRICKS.defaultBlockState(), 3);
                if (Math.abs(dx) == 4 || Math.abs(dz) == 4) {
                    for (int dy = 1; dy <= 4; dy++) {
                        world.setBlock(base.offset(dx, dy, dz),
                                Blocks.DEEPSLATE_BRICKS.defaultBlockState(), 3);
                    }
                }
            }
        }

        world.setBlock(base.above(), Blocks.CRYING_OBSIDIAN.defaultBlockState(), 3);
        world.setBlock(base.offset(0, 2, 1), Blocks.SOUL_LANTERN.defaultBlockState(), 3);
        for (BlockPos side : new BlockPos[]{base.offset(3, 1, 0), base.offset(-3, 1, 0),
                base.offset(0, 1, 3), base.offset(0, 1, -3)}) {
            world.setBlock(side, Blocks.CRYING_OBSIDIAN.defaultBlockState(), 3);
        }
        world.addFreshEntity(new ItemEntity(world, x + 0.5D, y + 2.3D, z + 0.5D,
                new ItemStack(ModItems.RITUAL_TOKEN)));
        world.playSound(null, base, HerobrineSounds.TRACK_RITUAL, SoundSource.MUSIC,
                0.30F * HerobrineConfig.musicVolume, 1.0F);
    }

    private UndergroundRitualDungeonBuilder() {}
}
