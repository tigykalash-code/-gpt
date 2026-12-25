package dev.tigykalash.herobrine.entity;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import dev.tigykalash.herobrine.HerobrineMod;
public final class ModEntities {
    private static final ResourceKey<EntityType<?>> KEY = ResourceKey.create(Registries.ENTITY_TYPE, HerobrineMod.id("herobrine"));
    public static final EntityType<HerobrineEntity> HEROBRINE = Registry.register(
        BuiltInRegistries.ENTITY_TYPE, KEY,
        EntityType.Builder.<HerobrineEntity>of(HerobrineEntity::new, MobCategory.MONSTER)
            .sized(0.6F, 1.95F).clientTrackingRange(10).updateInterval(2).build(KEY)
    );
    public static void initialize() { FabricDefaultAttributeRegistry.register(HEROBRINE, HerobrineEntity.createAttributes()); }
    private ModEntities() {}
}
