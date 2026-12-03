"""Add the Ghost Ball template progression and smithing upgrades to the 0.2.0 JAR."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


BASE_SHA256 = "c552968a9f7498abdcbb8b458fb6e26c910b39eaac410d60c7ff6005a4670c69"
MENU_CLASS = "dev/ghostapartment/GhostMenu.class"
MOD_CLASS = "dev/ghostapartment/GhostApartment.class"
ASSETS = "assets/ghost_apartment"
RECIPES = "data/ghost_apartment/recipes"
TEMPLATE = "ghost_ball_upgrade_template"
GHOST_STONE = "ghost_apartment:ghost_stone"
TOOLS = Path(__file__).resolve().parent


def json_bytes(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def texture_bytes(level):
    path = TOOLS.parent / "textures" / f"level-{level}.png"
    texture = path.read_bytes()
    png_64x64 = b"\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR\x00\x00\x00@\x00\x00\x00@"
    if not texture.startswith(png_64x64):
        raise ValueError(f"Expected a 64×64 PNG texture: {path}")
    return texture


def compile_additions(forge_server, workdir, base):
    libraries = forge_server / "libraries"
    version = "1.20.1-47.4.0"
    forge = libraries / "net/minecraftforge/forge" / version
    legacy_prefix = "-DlegacyClassPath="
    arguments = (forge / "unix_args.txt").read_text(encoding="utf-8").splitlines()
    legacy = next(line.removeprefix(legacy_prefix) for line in arguments if line.startswith(legacy_prefix))
    minecraft = "1.20.1-20230612.114412"
    classpath = [
        base,
        forge / f"forge-{version}-server.jar",
        libraries / f"net/minecraft/server/{minecraft}/server-{minecraft}-srg.jar",
        forge / f"forge-{version}-universal.jar",
        libraries / f"net/minecraftforge/fmlcore/{version}/fmlcore-{version}.jar",
        libraries / f"net/minecraftforge/javafmllanguage/{version}/javafmllanguage-{version}.jar",
        *(forge_server / path for path in legacy.split(":")),
    ]
    subprocess.run(
        ["java", "-m", "jdk.compiler/com.sun.tools.javac.Main", "-source", "17", "-target", "17",
         "-Xlint:-options", "-proc:none", "-classpath", os.pathsep.join(map(str, classpath)),
         "-d", str(workdir), str(TOOLS / "ZCopyRecipe.java"), str(TOOLS / "ChargedGhostEgg.java")],
        check=True,
    )
    return {
        path.relative_to(workdir).as_posix(): path.read_bytes()
        for path in sorted(workdir.glob("dev/ghostapartment/*.class"))
    }


def build(args):
    if hashlib.sha256(args.base.read_bytes()).hexdigest() != BASE_SHA256:
        raise ValueError("Use the published Ghost Apartment 0.2.0 JAR from this repository.")
    if args.output.resolve() == args.base.resolve():
        raise ValueError("Choose a separate path for the updated JAR.")

    with tempfile.TemporaryDirectory(dir=args.output.parent) as temporary, ZipFile(args.base) as original:
        workdir = Path(temporary)
        class_file = workdir / "GhostApartment.class"
        class_file.write_bytes(original.read(MOD_CLASS))
        menu_file = workdir / "GhostMenu.class"
        menu_file.write_bytes(original.read(MENU_CLASS))
        subprocess.run(
            ["java", "-cp", args.asm_classpath, str(TOOLS / "AddUpgradeTemplates.java"), str(class_file), str(menu_file)],
            check=True,
        )
        replacements = {
            MOD_CLASS: class_file.read_bytes(),
            MENU_CLASS: menu_file.read_bytes(),
            f"{ASSETS}/textures/gui/summon_z.png": (
                TOOLS.parent / "textures/gui/summon_z.png"
            ).read_bytes(),
            **compile_additions(args.forge_server, workdir, args.base),
            f"{ASSETS}/models/item/charged_ghost_egg.json": json_bytes({
                "parent": "minecraft:item/generated",
                "textures": {"layer0": "minecraft:item/spawn_egg", "layer1": "minecraft:item/spawn_egg_overlay"},
            }),
            f"{RECIPES}/ghost_ball_z_blue.json": json_bytes({
                "type": "ghost_apartment:z_copy",
                "category": "misc",
                "pattern": ["SSS", "SZS", "SSS"],
                "key": {
                    "S": {"item": GHOST_STONE},
                    "Z": {"item": "ghost_apartment:ghost_ball_z_red"},
                },
                "result": {"item": "ghost_apartment:ghost_ball_z_blue", "count": 1},
            }),
            f"{RECIPES}/{TEMPLATE}.json": json_bytes({
                "type": "create:haunting",
                "conditions": [{"type": "forge:mod_loaded", "modid": "create"}],
                "ingredients": [{"item": GHOST_STONE}],
                "results": [{"item": f"ghost_apartment:{TEMPLATE}"}],
            }),
        }
        langs = {
            lang: json.loads(original.read(f"{ASSETS}/lang/{lang}.json"))
            for lang in ("en_us", "ko_kr")
        }
        for level, variant, previous in ((2, "double_x", TEMPLATE), (3, "z", f"{TEMPLATE}_2")):
            template = f"{TEMPLATE}_{level}"
            result = f"ghost_ball_{variant}_red"
            model = f"{ASSETS}/models/item/{template}.json"
            existing_result_model = f"{ASSETS}/models/item/{result}.json"
            if existing_result_model not in original.namelist():
                raise ValueError(f"Upgrade result missing from 0.2.0: {result}")
            replacements[model] = json_bytes({
                "parent": "minecraft:item/generated",
                "textures": {"layer0": f"ghost_apartment:item/{template}"},
            })
            replacements[f"{ASSETS}/textures/item/{template}.png"] = texture_bytes(level)
            replacements[f"{RECIPES}/{template}.json"] = json_bytes({
                "type": "minecraft:crafting_shaped",
                "category": "misc",
                "pattern": ["#T#", "#S#", "###"],
                "key": {
                    "#": {"item": "minecraft:diamond"},
                    "T": {"item": f"ghost_apartment:{previous}"},
                    "S": {"item": GHOST_STONE},
                },
                "result": {"item": f"ghost_apartment:{template}", "count": 1},
            })
            replacements[f"{RECIPES}/ghost_ball_{variant}.json"] = json_bytes({
                "type": "minecraft:smithing_transform",
                "template": {"item": f"ghost_apartment:{template}"},
                "base": {"item": "ghost_apartment:ghost_ball_x"},
                "addition": {"item": GHOST_STONE},
                "result": {"item": f"ghost_apartment:{result}"},
            })
            key = f"item.ghost_apartment.{template}"
            langs["en_us"][key] = f"Level {level} Ghost Ball Upgrade Template"
            langs["ko_kr"][key] = f"레벨{level} 고스트볼 강화 형판"
        langs["en_us"].update({
            "gui.ghost_apartment.egg": "Egg",
            "gui.ghost_apartment.cube": "Cube",
            "item.ghost_apartment.charged_ghost_egg": "Charged Ally Ghost Spawn Egg",
            "message.ghost_apartment.charged_egg": "Created a charged ally ghost spawn egg.",
        })
        langs["ko_kr"].update({
            "item.ghost_apartment.charged_ghost_egg": "속성 아군 귀신 생성 알",
            "message.ghost_apartment.charged_egg": "속성 아군 귀신 생성 알을 만들었습니다.",
        })
        for lang, entries in langs.items():
            replacements[f"{ASSETS}/lang/{lang}.json"] = json_bytes(entries)

        pending = workdir / "updated.jar"
        with ZipFile(pending, "w", ZIP_DEFLATED) as output:
            for member in original.infolist():
                if member.filename not in replacements:
                    output.writestr(member, original.read(member))
            build_date = original.getinfo(MOD_CLASS).date_time
            for path, data in replacements.items():
                output.writestr(ZipInfo(path, build_date), data, compress_type=ZIP_DEFLATED)
        pending.replace(args.output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True, help="Original 0.2.0 JAR")
    parser.add_argument("--output", type=Path, required=True, help="Updated JAR path")
    parser.add_argument("--forge-server", type=Path, required=True, help="Forge 47.4.0 server installation")
    parser.add_argument("--asm-classpath", required=True, help=f"Paths to ASM and ASM Tree JARs separated by {os.pathsep!r}")
    args = parser.parse_args()
    try:
        build(args)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
