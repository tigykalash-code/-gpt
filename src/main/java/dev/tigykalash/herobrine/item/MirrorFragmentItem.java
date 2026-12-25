package dev.tigykalash.herobrine.item;
import java.util.Comparator;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;
import dev.tigykalash.herobrine.entity.HerobrineEntity;
public final class MirrorFragmentItem extends Item {
    public MirrorFragmentItem(Properties properties) { super(properties); }
    @Override public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (!level.isClientSide() && player instanceof ServerPlayer serverPlayer) {
            HerobrineEntity nearest = level.getEntitiesOfClass(HerobrineEntity.class,
                    player.getBoundingBox().inflate(48.0D), HerobrineEntity::isAlive).stream()
                    .min(Comparator.comparingDouble(entity -> entity.distanceToSqr(player))).orElse(null);
            if (nearest == null) {
                serverPlayer.sendSystemMessage(Component.literal("В осколке отражается только ваше лицо."), true);
            } else {
                double distance = Math.sqrt(nearest.distanceToSqr(player));
                String hint = distance < 12 ? "Отражение дрожит. Он совсем близко."
                        : distance < 28 ? "На краю отражения мелькнула белая фигура."
                        : "В зеркале едва заметно чужое движение.";
                serverPlayer.sendSystemMessage(Component.literal(hint), true);
            }
        }
        return InteractionResult.SUCCESS;
    }
}
