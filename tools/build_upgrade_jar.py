"""Add the level-two and level-three smithing upgrades to the published 0.2.0 JAR."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


BASE_SHA256 = "c552968a9f7498abdcbb8b458fb6e26c910b39eaac410d60c7ff6005a4670c69"
MOD_CLASS = "dev/ghostapartment/GhostApartment.class"
ASSETS = "assets/ghost_apartment"
RECIPES = "data/ghost_apartment/recipes"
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


def build(args):
    if hashlib.sha256(args.base.read_bytes()).hexdigest() != BASE_SHA256:
        raise ValueError("Use the published Ghost Apartment 0.2.0 JAR from this repository.")
    if args.output.resolve() == args.base.resolve():
        raise ValueError("Choose a separate path for the updated JAR.")

    with tempfile.TemporaryDirectory(dir=args.output.parent) as temporary, ZipFile(args.base) as original:
        workdir = Path(temporary)
        class_file = workdir / "GhostApartment.class"
        class_file.write_bytes(original.read(MOD_CLASS))
        subprocess.run(
            ["java", "-cp", args.asm_classpath, str(TOOLS / "AddUpgradeTemplates.java"), str(class_file)],
            check=True,
        )
        replacements = {MOD_CLASS: class_file.read_bytes()}
        langs = {
            lang: json.loads(original.read(f"{ASSETS}/lang/{lang}.json"))
            for lang in ("en_us", "ko_kr")
        }
        for level, variant in ((2, "double_x"), (3, "z")):
            template = f"ghost_ball_upgrade_template_{level}"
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
            replacements[f"{RECIPES}/ghost_ball_{variant}.json"] = json_bytes({
                "type": "minecraft:smithing_transform",
                "template": {"item": f"ghost_apartment:{template}"},
                "base": {"item": "ghost_apartment:ghost_ball_x"},
                "addition": {"item": "ghost_apartment:ghost_stone"},
                "result": {"item": f"ghost_apartment:{result}"},
            })
            key = f"item.ghost_apartment.{template}"
            langs["en_us"][key] = f"Level {level} Ghost Ball Upgrade Template"
            langs["ko_kr"][key] = f"레벨{level} 고스트볼 강화 형판"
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
    parser.add_argument("--asm-classpath", required=True, help=f"Paths to ASM and ASM Tree JARs separated by {os.pathsep!r}")
    args = parser.parse_args()
    try:
        build(args)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
