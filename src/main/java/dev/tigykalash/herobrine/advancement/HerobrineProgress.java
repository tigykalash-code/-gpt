package dev.tigykalash.herobrine.advancement;
import java.util.HashMap;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
public final class HerobrineProgress {
    private static final Map<UUID, Integer> DEEP_DARK_SECONDS = new HashMap<>();
    private static final Set<UUID> WITNESSED_NIGHT = new java.util.HashSet<>();
    private static final String SIGHTINGS_PREFIX = "herobrine.sightings.";
    private static final String NIGHT_TAG = "herobrine.witnessed_night";
    public static void initialize() {}
    public static void award(ServerPlayer player, String path) {
        var advancement = player.level().getServer().getAdvancements().get(
                Identifier.fromNamespaceAndPath("herobrine", path));
        if (advancement != null) player.getAdvancements().award(advancement, "completed");
    }
    public static int getStage(ServerPlayer player) { return stageFor(getSightings(player)); }
    private static int getSightings(ServerPlayer player) {
        for (String tag : player.getTags()) if (tag.startsWith(SIGHTINGS_PREFIX)) {
            try { return Integer.parseInt(tag.substring(SIGHTINGS_PREFIX.length())); }
            catch (NumberFormatException ignored) { return 0; }
        }
        return 0;
    }
    private static void setSightings(ServerPlayer player, int count) {
        for (String tag : player.getTags()) if (tag.startsWith(SIGHTINGS_PREFIX)) player.removeTag(tag);
        player.addTag(SIGHTINGS_PREFIX + count);
    }
    private static int stageFor(int sightings) { return sightings >= 6 ? 3 : sightings >= 3 ? 2 : 1; }
    public static void onAppearance(ServerLevel world, ServerPlayer player) {
        int oldStage = getStage(player), sightings = getSightings(player) + 1;
        setSightings(player, sightings);
        int newStage = stageFor(sightings);
        award(player, "the_watcher");
        WITNESSED_NIGHT.add(player.getUUID());
        player.addTag(NIGHT_TAG);
        if (sightings >= 5) award(player, "five_encounters");
        if (world.players().size() == 1) award(player, "night_solo");
        if (newStage > oldStage && newStage == 2)
            player.sendSystemMessage(Component.literal("Кажется, он научился подходить ближе."), true);
        else if (newStage > oldStage && newStage == 3)
            player.sendSystemMessage(Component.literal("Теперь он не просто наблюдает."), true);
    }
    public static void onWhisper(ServerPlayer player) { award(player, "first_whisper"); }
    public static void onStatic(ServerPlayer player) { award(player, "first_static"); }
    public static void onStaredown(ServerPlayer player) { award(player, "staredown"); }
    public static void onShrine(ServerPlayer player) { award(player, "shrine_found"); }
    public static void tickPlayer(ServerLevel world, ServerPlayer player) {
        UUID id = player.getUUID();
        if (world.isBrightOutside() && (WITNESSED_NIGHT.remove(id) || player.getTags().contains(NIGHT_TAG))) {
            player.removeTag(NIGHT_TAG); award(player, "dawn_survivor");
        }
        if (player.getY() < -20.0D &&
                world.getBrightness(net.minecraft.world.level.LightLayer.BLOCK, player.blockPosition()) <= 3) {
            int seconds = DEEP_DARK_SECONDS.merge(id, 1, Integer::sum);
            if (seconds >= 60) award(player, "under_roots");
        } else DEEP_DARK_SECONDS.remove(id);
    }
    private HerobrineProgress() {}
}
