import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

import org.objectweb.asm.ClassReader;
import org.objectweb.asm.ClassWriter;
import org.objectweb.asm.tree.ClassNode;
import org.objectweb.asm.tree.FieldInsnNode;
import org.objectweb.asm.tree.FieldNode;
import org.objectweb.asm.tree.FrameNode;
import org.objectweb.asm.tree.InsnNode;
import org.objectweb.asm.tree.InsnList;
import org.objectweb.asm.tree.JumpInsnNode;
import org.objectweb.asm.tree.LabelNode;
import org.objectweb.asm.tree.LdcInsnNode;
import org.objectweb.asm.tree.MethodInsnNode;
import org.objectweb.asm.tree.MethodNode;
import org.objectweb.asm.tree.VarInsnNode;

import static org.objectweb.asm.Opcodes.*;

class AddUpgradeTemplates {
    private static final String MOD = "dev/ghostapartment/GhostApartment";
    private static final String ITEM = "Lnet/minecraftforge/registries/RegistryObject;";
    private static final String EVENT = "net/minecraftforge/event/BuildCreativeModeTabContentsEvent";
    private static final String ACCEPT = "(Ljava/util/function/Supplier;)V";
    private static final List<String> LEVELS = List.of("2", "3");

    public static void main(String[] args) throws Exception {
        Path classFile = Path.of(args[0]);
        ClassNode mod = new ClassNode();
        new ClassReader(Files.readAllBytes(classFile)).accept(mod, 0);
        if (!MOD.equals(mod.name)) {
            throw new IllegalArgumentException("Unexpected mod class: " + mod.name);
        }

        MethodNode register = method(mod, "<clinit>", "()V");
        MethodNode creative = method(mod, "addCreativeItems", "(L" + EVENT + ";)V");
        InsnList registrations = new InsnList();
        InsnList entries = new InsnList();
        for (String level : LEVELS) {
            String field = "UPGRADE_TEMPLATE_LEVEL_" + level;
            mod.fields.add(new FieldNode(ACC_PRIVATE | ACC_STATIC | ACC_FINAL, field, ITEM, null, null));
            registrations.add(new LdcInsnNode("ghost_ball_upgrade_template_" + level));
            registrations.add(new MethodInsnNode(INVOKESTATIC, MOD, "ingredient", "(Ljava/lang/String;)" + ITEM));
            registrations.add(new FieldInsnNode(PUTSTATIC, MOD, field, ITEM));
            entries.add(new VarInsnNode(ALOAD, 1));
            entries.add(new FieldInsnNode(GETSTATIC, MOD, field, ITEM));
            entries.add(new MethodInsnNode(INVOKEVIRTUAL, EVENT, "accept", ACCEPT));
        }

        // Reuse the level-one factory and add both items to the same creative tab.
        register.instructions.insert(templateField(register, PUTSTATIC), registrations);
        var accept = templateField(creative, GETSTATIC).getNext();
        if (!(accept instanceof MethodInsnNode call) || !EVENT.equals(call.owner)
                || !"accept".equals(call.name) || !ACCEPT.equals(call.desc)) {
            throw new IllegalArgumentException("Level-one template creative entry did not match");
        }
        creative.instructions.insert(accept, entries);

        // Both insertions start and end with an empty stack, preserving the existing frames.
        ClassWriter writer = new ClassWriter(ClassWriter.COMPUTE_MAXS);
        mod.accept(writer);
        Files.write(classFile, writer.toByteArray());
        patchSummon(Path.of(args[1]));
    }

    private static void patchSummon(Path classFile) throws Exception {
        ClassNode menu = new ClassNode();
        new ClassReader(Files.readAllBytes(classFile)).accept(menu, 0);
        MethodNode button = method(menu, "m_6366_", "(Lnet/minecraft/world/entity/player/Player;I)Z");
        for (var instruction : button.instructions) {
            if (instruction instanceof MethodInsnNode check && menu.name.equals(check.owner)
                    && "ready".equals(check.name) && "()Z".equals(check.desc)
                    && check.getNext() instanceof JumpInsnNode success && success.getOpcode() == IFNE) {
                var start = success.label.getNext();
                while (start != null && start.getOpcode() < 0) {
                    start = start.getNext();
                }
                if (!(start instanceof VarInsnNode owner) || owner.getOpcode() != ALOAD) {
                    break;
                }
                LabelNode summon = new LabelNode();
                InsnList pack = new InsnList();
                pack.add(new VarInsnNode(ALOAD, owner.var));
                pack.add(new VarInsnNode(ALOAD, 0));
                pack.add(new FieldInsnNode(GETFIELD, menu.name, "inputs", "Lnet/minecraft/world/SimpleContainer;"));
                pack.add(new MethodInsnNode(INVOKESTATIC, "dev/ghostapartment/ChargedGhostEgg", "pack",
                        "(Lnet/minecraft/server/level/ServerPlayer;Lnet/minecraft/world/SimpleContainer;)Z"));
                pack.add(new JumpInsnNode(IFEQ, summon));
                pack.add(new InsnNode(ICONST_1));
                pack.add(new InsnNode(IRETURN));
                pack.add(summon);
                pack.add(new FrameNode(F_SAME, 0, null, 0, null));
                button.instructions.insertBefore(start, pack);
                ClassWriter writer = new ClassWriter(ClassWriter.COMPUTE_MAXS);
                menu.accept(writer);
                Files.write(classFile, writer.toByteArray());
                return;
            }
        }
        throw new IllegalArgumentException("Missing validated summon button entry");
    }

    private static MethodNode method(ClassNode mod, String name, String descriptor) {
        return mod.methods.stream().filter(method -> name.equals(method.name) && descriptor.equals(method.desc))
                .findFirst().orElseThrow(() -> new IllegalArgumentException("Missing method: " + name));
    }

    private static FieldInsnNode templateField(MethodNode method, int opcode) {
        for (var instruction : method.instructions) {
            if (instruction instanceof FieldInsnNode field && field.getOpcode() == opcode
                    && MOD.equals(field.owner) && "UPGRADE_TEMPLATE".equals(field.name) && ITEM.equals(field.desc)) {
                return field;
            }
        }
        throw new IllegalArgumentException("Missing level-one template in " + method.name);
    }
}
