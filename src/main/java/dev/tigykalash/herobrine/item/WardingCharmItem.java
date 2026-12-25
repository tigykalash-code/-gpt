package dev.tigykalash.herobrine.item;
import java.util.Comparator;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import dev.tigykalash.herobrine.entity.HerobrineEntity;
public final class WardingCharmItem extends Item {
    public WardingCharmItem(Properties properties) { super(properties); }
    @Override public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (level.isClientSide() || !(player instanceof ServerPlayer serverPlayer)) return InteractionResult.SUCCESS;
        ItemStack stack = player.getItemInHand(hand);
        HerobrineEntity nearest = level.getEntitiesOfClass(HerobrineEntity.class,
                player.getBoundingBox().inflate(16.0D), HerobrineEntity::isAlive).stream()
                .min(Comparator.comparingDouble(entity -> entity.distanceToSqr(player))).orElse(null);
        if (nearest == null) {
            serverPlayer.sendSystemMessage(Component.literal("Оберег пока не на что тратить."), true);
            return InteractionResult.SUCCESS;
        }
        nearest.discard();
        if (!player.getAbilities().instabuild) stack.shrink(1);
        serverPlayer.sendSystemMessage(Component.literal("Оберег вспыхнул и прогнал наблюдателя."), true);
        return InteractionResult.SUCCESS;
    }
}
