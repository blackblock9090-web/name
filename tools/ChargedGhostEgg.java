package dev.ghostapartment;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegisterEvent;
import net.minecraftforge.registries.RegistryObject;

@Mod.EventBusSubscriber(modid = "ghost_apartment", bus = Mod.EventBusSubscriber.Bus.MOD)
public final class ChargedGhostEgg extends Item {
    private static final ResourceLocation ID = GhostApartment.id("charged_ghost_egg");
    private static final RegistryObject<Item> ITEM = RegistryObject.create(ID, ForgeRegistries.ITEMS);
    private static final String SHADOW = "GhostBallShadow";

    private ChargedGhostEgg() {
        super(new Item.Properties());
    }

    @SubscribeEvent
    public static void register(RegisterEvent event) {
        event.register(ForgeRegistries.Keys.ITEMS, ID, ChargedGhostEgg::new);
    }

    // Called after the existing server-side menu, slot, and held-item checks.
    static boolean pack(ServerPlayer owner, SimpleContainer inputs) {
        if (inputs.m_6643_() != 3 || inputs.m_8020_(2).m_41619_()) {
            return false;
        }
        boolean shadow = inputs.m_8020_(0).m_150930_(GhostApartment.SHADOW_SPAWN_EGG.get());
        ItemStack egg = new ItemStack(ITEM.get());
        if (shadow) {
            egg.m_41784_().m_128379_(SHADOW, true);
        }
        for (int slot = 0; slot < 3; slot++) {
            inputs.m_7407_(slot, 1);
        }
        owner.m_150109_().m_150079_(egg);
        owner.m_5661_(Component.m_237115_("message.ghost_apartment.charged_egg"), true);
        owner.m_6915_();
        return true;
    }

    @Override
    public InteractionResult m_6225_(UseOnContext context) {
        Level level = context.m_43725_();
        Player player = context.m_43723_();
        if (player == null) {
            return InteractionResult.PASS;
        }
        BlockPos clicked = context.m_8083_();
        BlockPos position = level.m_46805_(clicked) ? clicked : clicked.m_121945_(context.m_43719_());
        if (!level.m_7966_(player, position) || !level.m_6857_().m_61937_(position) || !level.m_46805_(position)) {
            return InteractionResult.FAIL;
        }
        if (level.f_46443_) {
            return InteractionResult.SUCCESS;
        }

        ItemStack egg = context.m_43722_();
        AllyGhost ghost = GhostApartment.ALLIED_GHOST.get().m_20615_(level);
        if (ghost == null) {
            return InteractionResult.FAIL;
        }
        ghost.m_7678_(position.m_123341_() + 0.5, position.m_123342_(),
                position.m_123343_() + 0.5, player.m_146908_(), 0.0f);
        if (!level.m_45786_(ghost) || !level.m_45933_(ghost, ghost.m_20191_()).isEmpty()) {
            return InteractionResult.FAIL;
        }
        var tag = egg.m_41783_();
        ghost.bind(player, false, tag != null && tag.m_128471_(SHADOW), true);
        if (!level.m_7967_(ghost)) {
            return InteractionResult.FAIL;
        }
        if (!player.m_150110_().f_35937_) {
            egg.m_41774_(1);
        }
        return InteractionResult.CONSUME;
    }
}
