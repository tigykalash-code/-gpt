package dev.tigykalash.herobrine.sound;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.sounds.SoundEvent;
import dev.tigykalash.herobrine.HerobrineMod;
public final class HerobrineSounds {
    public static final SoundEvent DISTANT_WHISPER = register("sfx.distant_whisper");
    public static final SoundEvent RADIO_STATIC = register("sfx.radio_static");
    public static final SoundEvent COLD_BREATH = register("sfx.cold_breath");
    public static final SoundEvent FOOTSTEPS_BEHIND = register("sfx.footsteps_behind");
    public static final SoundEvent WATCHER_STING = register("sfx.watcher_sting");
    public static final SoundEvent TRACK_WATCHFUL = register("music.watchful");
    public static final SoundEvent TRACK_APPROACHING = register("music.approaching");
    public static final SoundEvent TRACK_RITUAL = register("music.ritual");
    private static SoundEvent register(String path) {
        Identifier id = HerobrineMod.id(path);
        return Registry.register(BuiltInRegistries.SOUND_EVENT, id, SoundEvent.createVariableRangeEvent(id));
    }
    public static void initialize() {
        HerobrineMod.LOGGER.info("Registered Herobrine's original soundscape.");
    }
    private HerobrineSounds() {}
}
