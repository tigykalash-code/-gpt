package dev.tigykalash.herobrine.config;
import com.google.gson.*;
import java.io.IOException;
import java.nio.file.*;
import net.fabricmc.loader.api.FabricLoader;
import dev.tigykalash.herobrine.HerobrineMod;
public final class HerobrineConfig {
    private static final Path FILE = FabricLoader.getInstance().getConfigDir().resolve("herobrine.json");
    public static boolean enabled = true, jumpscareMode = false;
    public static float ambientVolume = 0.65F, musicVolume = 0.55F;
    public static synchronized void load() {
        try {
            if (!Files.exists(FILE)) { save(); return; }
            JsonObject json = JsonParser.parseString(Files.readString(FILE)).getAsJsonObject();
            enabled = json.has("enabled") ? json.get("enabled").getAsBoolean() : true;
            jumpscareMode = json.has("jumpscareMode") && json.get("jumpscareMode").getAsBoolean();
            ambientVolume = readVolume(json, "ambientVolume", 0.65F);
            musicVolume = readVolume(json, "musicVolume", 0.55F);
        } catch (Exception ex) {
            HerobrineMod.LOGGER.warn("Could not load herobrine.json; using defaults.", ex);
            enabled = true; jumpscareMode = false; ambientVolume = 0.65F; musicVolume = 0.55F;
        }
    }
    private static float readVolume(JsonObject json, String key, float fallback) {
        return json.has(key) ? Math.max(0F, Math.min(1F, json.get(key).getAsFloat())) : fallback;
    }
    public static synchronized void save() {
        try {
            Files.createDirectories(FILE.getParent());
            JsonObject json = new JsonObject();
            json.addProperty("enabled", enabled); json.addProperty("jumpscareMode", jumpscareMode);
            json.addProperty("ambientVolume", ambientVolume); json.addProperty("musicVolume", musicVolume);
            Files.writeString(FILE, new GsonBuilder().setPrettyPrinting().create().toJson(json));
        } catch (IOException ex) { HerobrineMod.LOGGER.error("Could not save herobrine.json.", ex); }
    }
    private HerobrineConfig() {}
}
