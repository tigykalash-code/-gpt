package dev.tigykalash.herobrine.world;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;

/**
 * Prevents ambient encounters from forcing synchronous generation of distant chunks.
 * Every chunk intersecting the requested X/Z rectangle must already be loaded.
 */
public final class WorldPlacementGuard {
    public static boolean isAreaLoaded(ServerLevel world, int minX, int minZ,
                                       int maxX, int maxZ, int y) {
        int minChunkX = Math.floorDiv(Math.min(minX, maxX), 16);
        int maxChunkX = Math.floorDiv(Math.max(minX, maxX), 16);
        int minChunkZ = Math.floorDiv(Math.min(minZ, maxZ), 16);
        int maxChunkZ = Math.floorDiv(Math.max(minZ, maxZ), 16);

        for (int chunkX = minChunkX; chunkX <= maxChunkX; chunkX++) {
            for (int chunkZ = minChunkZ; chunkZ <= maxChunkZ; chunkZ++) {
                BlockPos probe = new BlockPos(chunkX * 16 + 8, y, chunkZ * 16 + 8);
                if (!world.hasChunkAt(probe)) {
                    return false;
                }
            }
        }
        return true;
    }

    private WorldPlacementGuard() {}
}
