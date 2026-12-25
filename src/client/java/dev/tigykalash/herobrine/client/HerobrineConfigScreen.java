package dev.tigykalash.herobrine.client;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import dev.tigykalash.herobrine.config.HerobrineConfig;
public final class HerobrineConfigScreen extends Screen {
    private final Screen parent;
    public HerobrineConfigScreen(Screen parent) {
        super(Component.literal("Herobrine: The Watcher"));
        this.parent = parent;
    }
    @Override protected void init() {
        int left = width / 2 - 105, top = Math.max(64, height / 2 - 66);
        addRenderableWidget(Button.builder(enabledLabel(), b -> {
            HerobrineConfig.enabled = !HerobrineConfig.enabled;
            HerobrineConfig.save();
            b.setMessage(enabledLabel());
        }).bounds(left, top, 210, 20).build());
        addRenderableWidget(Button.builder(jumpscareLabel(), b -> {
            HerobrineConfig.jumpscareMode = !HerobrineConfig.jumpscareMode;
            HerobrineConfig.save();
            b.setMessage(jumpscareLabel());
        }).bounds(left, top + 26, 210, 20).build());
        addRenderableWidget(Button.builder(ambientLabel(), b -> {
            HerobrineConfig.ambientVolume = nextVolume(HerobrineConfig.ambientVolume);
            HerobrineConfig.save();
            b.setMessage(ambientLabel());
        }).bounds(left, top + 52, 210, 20).build());
        addRenderableWidget(Button.builder(musicLabel(), b -> {
            HerobrineConfig.musicVolume = nextVolume(HerobrineConfig.musicVolume);
            HerobrineConfig.save();
            b.setMessage(musicLabel());
        }).bounds(left, top + 78, 210, 20).build());
        addRenderableWidget(Button.builder(Component.literal("Готово"), b -> onClose())
                .bounds(left, top + 112, 210, 20).build());
    }
    private static float nextVolume(float value) {
        return value >= 0.99F ? 0F : Math.round((value + 0.1F) * 10F) / 10F;
    }
    private static Component enabledLabel() {
        return Component.literal("Мод: " + (HerobrineConfig.enabled ? "ВКЛ" : "ВЫКЛ"));
    }
    private static Component jumpscareLabel() {
        return Component.literal("Резкий звук: " + (HerobrineConfig.jumpscareMode ? "ВКЛ" : "ВЫКЛ"));
    }
    private static Component ambientLabel() {
        return Component.literal("Звуковые эффекты: " + Math.round(HerobrineConfig.ambientVolume * 100) + "%");
    }
    private static Component musicLabel() {
        return Component.literal("Музыка: " + Math.round(HerobrineConfig.musicVolume * 100) + "%");
    }
    @Override public void extractRenderState(GuiGraphicsExtractor graphics, int mouseX, int mouseY, float partialTick) {
        super.extractRenderState(graphics, mouseX, mouseY, partialTick);
        graphics.centeredText(font, title, width / 2, 32, 0xFFFFFFFF);
        graphics.centeredText(font, Component.literal("Настройки сохраняются автоматически"),
                width / 2, 48, 0xFFA0A0A0);
    }
    @Override public void onClose() {
        HerobrineConfig.save();
        if (minecraft != null) minecraft.gui.setScreen(parent);
    }
}
