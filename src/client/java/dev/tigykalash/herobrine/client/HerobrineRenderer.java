package dev.tigykalash.herobrine.client;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.ZombieRenderer;
import net.minecraft.client.renderer.entity.state.ZombieRenderState;
import net.minecraft.resources.Identifier;
import dev.tigykalash.herobrine.HerobrineMod;
public final class HerobrineRenderer extends ZombieRenderer {
    private static final Identifier TEXTURE = HerobrineMod.id("textures/entity/herobrine.png");
    public HerobrineRenderer(EntityRendererProvider.Context context) { super(context); }
    @Override public Identifier getTextureLocation(ZombieRenderState state) { return TEXTURE; }
}
