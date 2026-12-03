package dev.ghostapartment;

import com.google.gson.JsonObject;
import net.minecraft.core.NonNullList;
import net.minecraft.core.RegistryAccess;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.inventory.CraftingContainer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.item.crafting.ShapedRecipe;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegisterEvent;

@Mod.EventBusSubscriber(modid = "ghost_apartment", bus = Mod.EventBusSubscriber.Bus.MOD)
public final class ZCopyRecipe extends ShapedRecipe {
    private static final ResourceLocation ID = new ResourceLocation("ghost_apartment", "z_copy");
    private static final ResourceLocation RED_Z = new ResourceLocation("ghost_apartment", "ghost_ball_z_red");
    private static final RecipeSerializer<ShapedRecipe> SERIALIZER = new Serializer();

    private ZCopyRecipe(ResourceLocation id, ShapedRecipe recipe) {
        // This add-on is built against Forge 1.20.1's production (SRG) names.
        super(id, recipe.m_6076_(), recipe.m_245232_(), recipe.getRecipeWidth(), recipe.getRecipeHeight(),
                recipe.m_7527_(), recipe.m_8043_(RegistryAccess.f_243945_), recipe.m_271738_());
    }

    @SubscribeEvent
    public static void register(RegisterEvent event) {
        event.register(ForgeRegistries.Keys.RECIPE_SERIALIZERS, ID, () -> SERIALIZER);
    }

    @Override
    public RecipeSerializer<?> m_7707_() {
        return SERIALIZER;
    }

    @Override
    public NonNullList<ItemStack> m_7457_(CraftingContainer grid) {
        NonNullList<ItemStack> remaining = super.m_7457_(grid);
        for (int slot = 0; slot < remaining.size(); slot++) {
            ItemStack input = grid.m_8020_(slot);
            if (RED_Z.equals(ForgeRegistries.ITEMS.getKey(input.m_41720_()))) {
                remaining.set(slot, input.m_255036_(1));
                break;
            }
        }
        return remaining;
    }

    private static final class Serializer extends ShapedRecipe.Serializer {
        @Override
        public ShapedRecipe m_6729_(ResourceLocation id, JsonObject json) {
            return new ZCopyRecipe(id, super.m_6729_(id, json));
        }

        @Override
        public ShapedRecipe m_8005_(ResourceLocation id, FriendlyByteBuf buffer) {
            return new ZCopyRecipe(id, super.m_8005_(id, buffer));
        }
    }
}
