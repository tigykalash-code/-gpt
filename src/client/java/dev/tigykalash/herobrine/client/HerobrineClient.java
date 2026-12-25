package dev.tigykalash.herobrine.client;
import net.fabricmc.api.ClientModInitializer;
import net.minecraft.client.renderer.entity.EntityRenderers;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import dev.tigykalash.herobrine.entity.ModEntities;
@SuppressWarnings({"rawtypes", "unchecked"})
public final class HerobrineClient implements ClientModInitializer {
    @Override public void onInitializeClient() {
        EntityRenderers.register(ModEntities.HEROBRINE, (EntityRendererProvider) HerobrineRenderer::new);
    }
}
