package dev.tigykalash.herobrine;
import net.fabricmc.api.ModInitializer;
import net.minecraft.resources.Identifier;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import dev.tigykalash.herobrine.advancement.HerobrineProgress;
import dev.tigykalash.herobrine.config.HerobrineConfig;
import dev.tigykalash.herobrine.entity.ModEntities;
import dev.tigykalash.herobrine.item.ModItems;
import dev.tigykalash.herobrine.sound.HerobrineSounds;
import dev.tigykalash.herobrine.world.HerobrineDirector;
public final class HerobrineMod implements ModInitializer {
    public static final String MOD_ID = "herobrine";
    public static final Logger LOGGER = LoggerFactory.getLogger(MOD_ID);
    public static Identifier id(String path) { return Identifier.fromNamespaceAndPath(MOD_ID, path); }
    @Override public void onInitialize() {
        HerobrineConfig.load();
        HerobrineSounds.initialize(); ModEntities.initialize(); ModItems.initialize();
        HerobrineProgress.initialize(); HerobrineDirector.initialize();
        LOGGER.info("Herobrine: The Watcher 0.3.0 is listening.");
    }
}
