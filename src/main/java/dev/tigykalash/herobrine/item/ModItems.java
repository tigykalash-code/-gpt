package dev.tigykalash.herobrine.item;
import java.util.function.Function;
import net.fabricmc.fabric.api.creativetab.v1.CreativeModeTabEvents;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Item;
import dev.tigykalash.herobrine.HerobrineMod;
public final class ModItems {
    public static final Item CURSED_JOURNAL = register("cursed_journal", Item::new, 1);
    public static final Item WATCHER_SHARD = register("watcher_shard", Item::new, 64);
    public static final Item RITUAL_TOKEN = register("ritual_token", Item::new, 16);
    public static final Item MIRROR_FRAGMENT = register("mirror_fragment", MirrorFragmentItem::new, 1);
    public static final Item WARDING_CHARM = register("warding_charm", WardingCharmItem::new, 3);
    private static Item register(String path, Function<Item.Properties, Item> factory, int maxStack) {
        ResourceKey<Item> key = ResourceKey.create(Registries.ITEM, HerobrineMod.id(path));
        Item.Properties properties = new Item.Properties().setId(key).stacksTo(maxStack);
        return Registry.register(BuiltInRegistries.ITEM, key, factory.apply(properties));
    }
    public static void initialize() {
        CreativeModeTabEvents.modifyOutputEvent(CreativeModeTabs.INGREDIENTS).register(entries -> {
            entries.accept(CURSED_JOURNAL); entries.accept(WATCHER_SHARD); entries.accept(RITUAL_TOKEN);
            entries.accept(MIRROR_FRAGMENT); entries.accept(WARDING_CHARM);
        });
    }
    private ModItems() {}
}
