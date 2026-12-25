package dev.tigykalash.herobrine.item;
import net.fabricmc.fabric.api.creativetab.v1.CreativeModeTabEvents;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Item;
import dev.tigykalash.herobrine.HerobrineMod;
public final class ModItems {
    public static final Item CURSED_JOURNAL = register("cursed_journal");
    public static final Item WATCHER_SHARD = register("watcher_shard");
    public static final Item RITUAL_TOKEN = register("ritual_token");
    private static Item register(String path) {
        ResourceKey<Item> key = ResourceKey.create(Registries.ITEM, HerobrineMod.id(path));
        Item item = new Item(new Item.Properties().setId(key));
        return Registry.register(BuiltInRegistries.ITEM, key, item);
    }
    public static void initialize() {
        CreativeModeTabEvents.modifyOutputEvent(CreativeModeTabs.INGREDIENTS).register(entries -> {
            entries.accept(CURSED_JOURNAL);
            entries.accept(WATCHER_SHARD);
            entries.accept(RITUAL_TOKEN);
        });
    }
    private ModItems() {}
}
